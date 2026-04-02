from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import sys
import textwrap
import unicodedata
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
MEMORY_DIR = ROOT / "memory"
KB_DIR = ROOT / "kb"
WORKFLOWS_DIR = ROOT / "workflows"
SESSIONS_DIR = ROOT / "sessions"
RAW_DIR = KB_DIR / "raw"
CARDS_DIR = KB_DIR / "cards"
CHUNKS_DIR = KB_DIR / "chunks"
INDEX_DIR = KB_DIR / "index"
SEARCH_DOCS_PATH = INDEX_DIR / "search_documents.jsonl"
MANIFEST_PATH = INDEX_DIR / "source_manifest.json"
VECTOR_STATUS_PATH = INDEX_DIR / "vector_status.json"
RETRIEVAL_CONFIG_PATH = INDEX_DIR / "retrieval_config.json"
ASSEMBLED_CONTEXT_PATH = INDEX_DIR / "assembled_context.md"
BRIEF_TEMPLATE_PATH = WORKFLOWS_DIR / "story_brief_template.yaml"
RUBRIC_PATH = WORKFLOWS_DIR / "cthulhu_quality_rubric.yaml"
REVISION_TEMPLATE_PATH = WORKFLOWS_DIR / "revision_feedback_template.md"
PATTERN_CANDIDATES_PATH = MEMORY_DIR / "pattern_candidates.md"
REUSABLE_PATTERNS_PATH = MEMORY_DIR / "reusable_patterns.yaml"

SECTION_MAP = {
    "summary": {"摘要", "summary", "概述"},
    "motifs": {"意象", "母题", "motifs"},
    "setting_patterns": {"场景模式", "场景设计", "setting patterns"},
    "creature_presentation": {"生物呈现", "异常呈现", "怪物呈现", "creature presentation"},
    "character_archetypes": {"人物原型", "人物设计", "character archetypes"},
    "scene_functions": {"场景功能", "结构功能", "scene functions"},
    "tone_notes": {"语气说明", "文风说明", "tone notes"},
    "anti_copy_notes": {"禁忌", "防复用说明", "借鉴边界", "anti copy notes"},
}


def ensure_structure() -> None:
    for path in [MEMORY_DIR, KB_DIR, WORKFLOWS_DIR, SESSIONS_DIR, RAW_DIR, CARDS_DIR, CHUNKS_DIR, INDEX_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(read_text(path))


def save_json(path: Path, data: Any) -> None:
    write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def load_profile(path: Path) -> dict[str, Any]:
    return json.loads(read_text(path))


def append_text(path: Path, content: str) -> None:
    existing = read_text(path) if path.exists() else ""
    write_text(path, existing + content)


def write_json_compatible_yaml(path: Path, data: Any) -> None:
    save_json(path, data)


def load_rubric() -> dict[str, Any]:
    return load_profile(RUBRIC_PATH)


def load_reusable_patterns() -> dict[str, Any]:
    return load_profile(REUSABLE_PATTERNS_PATH)


def ensure_session_dir(story_id: str) -> Path:
    session_dir = SESSIONS_DIR / story_id
    session_dir.mkdir(parents=True, exist_ok=True)
    return session_dir


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", ascii_value).strip("-").lower()
    if slug:
        return slug
    return f"source-{dt.datetime.now().strftime('%Y%m%d%H%M%S')}"


def stable_source_id(preferred_text: str, fallback_text: str) -> str:
    primary = slugify(preferred_text)
    if not primary.startswith("source-"):
        return primary
    secondary = slugify(fallback_text)
    if not secondary.startswith("source-"):
        return secondary
    return primary


def parse_tags(tag_string: str) -> list[str]:
    if not tag_string:
        return []
    return [item.strip() for item in re.split(r"[,\uFF0C]", tag_string) if item.strip()]


def extract_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        match = re.match(r"^\s*#\s+(.+?)\s*$", line)
        if match:
            return match.group(1).strip()
    return fallback


def extract_sections(text: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {"__root__": []}
    current = "__root__"
    for line in text.splitlines():
        heading = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*$", line)
        if heading:
            current = heading.group(1).strip()
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(line)
    return sections


def map_sections(sections: dict[str, list[str]]) -> dict[str, list[str]]:
    mapped = {key: [] for key in SECTION_MAP}
    for heading, lines in sections.items():
        normalized = heading.strip().lower()
        for field, aliases in SECTION_MAP.items():
            if normalized in {alias.lower() for alias in aliases}:
                cleaned: list[str] = []
                for raw_line in lines:
                    stripped = raw_line.strip()
                    if not stripped:
                        continue
                    bullet = re.match(r"^[-*+]\s+(.+)$", stripped)
                    cleaned.append((bullet.group(1) if bullet else stripped).strip())
                mapped[field].extend(cleaned)
                break
    return mapped


def extract_summary(text: str, mapped: dict[str, list[str]]) -> str:
    if mapped.get("summary"):
        return " ".join(mapped["summary"])[:500].strip()
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    return " ".join(paragraphs[:2])[:500].strip()


def chunk_text(text: str, max_chars: int = 1100) -> list[dict[str, Any]]:
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[dict[str, Any]] = []
    current: list[str] = []
    start = 1
    length = 0
    para_index = 1
    for paragraph in paragraphs:
        p_len = len(paragraph)
        if current and length + p_len + 2 > max_chars:
            chunks.append(
                {
                    "text": "\n\n".join(current),
                    "paragraph_start": start,
                    "paragraph_end": para_index - 1,
                }
            )
            current = [paragraph]
            start = para_index
            length = p_len
        else:
            current.append(paragraph)
            length += p_len + 2
        para_index += 1
    if current:
        chunks.append(
            {
                "text": "\n\n".join(current),
                "paragraph_start": start,
                "paragraph_end": para_index - 1,
            }
        )
    return chunks


def build_card_search_text(card: dict[str, Any]) -> str:
    fields = [
        card.get("title", ""),
        card.get("summary", ""),
        " ".join(card.get("tags", [])),
        " ".join(card.get("motifs", [])),
        " ".join(card.get("setting_patterns", [])),
        " ".join(card.get("creature_presentation", [])),
        " ".join(card.get("character_archetypes", [])),
        " ".join(card.get("scene_functions", [])),
        " ".join(card.get("tone_notes", [])),
        " ".join(card.get("anti_copy_notes", [])),
    ]
    return "\n".join(item for item in fields if item).strip()


def token_candidates(text: str) -> list[str]:
    english = re.findall(r"[a-zA-Z0-9_-]{2,}", text.lower())
    chinese_sequences = re.findall(r"[\u4e00-\u9fff]{2,}", text)
    tokens = english[:]
    for seq in chinese_sequences:
        tokens.append(seq)
        if len(seq) >= 4:
            for idx in range(len(seq) - 1):
                tokens.append(seq[idx : idx + 2])
    return list(dict.fromkeys(tokens))


def keyword_score(query: str, title: str, search_text: str) -> float:
    score = 0.0
    lowered_title = title.lower()
    lowered_text = search_text.lower()
    for token in token_candidates(query):
        lowered_token = token.lower()
        if lowered_token in lowered_title:
            score += 4.0
        elif lowered_token in lowered_text:
            score += 1.5
    if query and query in search_text:
        score += 2.5
    return score


def load_cards() -> list[dict[str, Any]]:
    return [load_json(path, {}) for path in sorted(CARDS_DIR.glob("*.json"))]


def load_chunks() -> list[dict[str, Any]]:
    all_chunks: list[dict[str, Any]] = []
    for path in sorted(CHUNKS_DIR.glob("*.json")):
        all_chunks.extend(load_json(path, []))
    return all_chunks


def build_search_documents() -> list[dict[str, Any]]:
    documents: list[dict[str, Any]] = []
    for card in load_cards():
        payload = {
            "doc_id": f"card::{card['source_id']}",
            "kind": "card",
            "source_id": card["source_id"],
            "title": card["title"],
            "summary": card.get("summary", ""),
            "tags": card.get("tags", []),
            "raw_path": card.get("raw_path", ""),
        }
        documents.append(
            {
                "doc_id": payload["doc_id"],
                "kind": "card",
                "source_id": card["source_id"],
                "title": card["title"],
                "search_text": build_card_search_text(card),
                "payload": payload,
            }
        )
    for chunk in load_chunks():
        payload = {
            "doc_id": chunk["chunk_id"],
            "kind": "chunk",
            "source_id": chunk["source_id"],
            "title": chunk["title"],
            "paragraph_start": chunk["paragraph_start"],
            "paragraph_end": chunk["paragraph_end"],
            "tags": chunk.get("tags", []),
        }
        documents.append(
            {
                "doc_id": payload["doc_id"],
                "kind": "chunk",
                "source_id": chunk["source_id"],
                "title": chunk["title"],
                "search_text": chunk["text"],
                "payload": payload,
            }
        )
    return documents


def save_search_documents(documents: list[dict[str, Any]]) -> None:
    lines = [json.dumps(doc, ensure_ascii=False) for doc in documents]
    write_text(SEARCH_DOCS_PATH, "\n".join(lines) + ("\n" if lines else ""))


def load_search_documents() -> list[dict[str, Any]]:
    if not SEARCH_DOCS_PATH.exists():
        return []
    docs: list[dict[str, Any]] = []
    for line in read_text(SEARCH_DOCS_PATH).splitlines():
        stripped = line.strip()
        if stripped:
            docs.append(json.loads(stripped))
    return docs


def update_manifest(entry: dict[str, Any]) -> None:
    manifest = load_json(MANIFEST_PATH, {"manifest_version": 1, "sources": []})
    current = [item for item in manifest.get("sources", []) if item.get("source_id") != entry["source_id"]]
    current.append(entry)
    manifest["sources"] = sorted(current, key=lambda item: item["source_id"])
    save_json(MANIFEST_PATH, manifest)


def maybe_build_vector_index(documents: list[dict[str, Any]]) -> dict[str, Any]:
    config = load_json(RETRIEVAL_CONFIG_PATH, {})
    preferred_engine = config.get("preferred_engine", "qdrant_fastembed")
    local_path = ROOT / config.get("vector_backend", {}).get("local_path", "kb/index/qdrant_local")
    collection_name = config.get("vector_backend", {}).get("collection_name", "writer_kb")
    try:
        from qdrant_client import QdrantClient
    except Exception as exc:
        status = {
            "preferred_engine": preferred_engine,
            "active_engine": "keyword",
            "vector_ready": False,
            "documents_indexed": len(documents),
            "last_built_at": dt.datetime.now().isoformat(timespec="seconds"),
            "reason": f"qdrant/fastembed 不可用，已回退关键词检索: {exc}",
        }
        save_json(VECTOR_STATUS_PATH, status)
        return status

    if not documents:
        status = {
            "preferred_engine": preferred_engine,
            "active_engine": "keyword",
            "vector_ready": False,
            "documents_indexed": 0,
            "last_built_at": dt.datetime.now().isoformat(timespec="seconds"),
            "reason": "没有可索引文档",
        }
        save_json(VECTOR_STATUS_PATH, status)
        return status

    try:
        client = QdrantClient(path=str(local_path))
        if client.collection_exists(collection_name):
            client.delete_collection(collection_name)
        client.add(
            collection_name=collection_name,
            documents=[doc["search_text"] for doc in documents],
            metadata=[doc["payload"] for doc in documents],
            ids=list(range(1, len(documents) + 1)),
        )
        status = {
            "preferred_engine": preferred_engine,
            "active_engine": "qdrant_fastembed",
            "vector_ready": True,
            "documents_indexed": len(documents),
            "last_built_at": dt.datetime.now().isoformat(timespec="seconds"),
            "reason": f"索引已写入 {local_path}",
        }
        save_json(VECTOR_STATUS_PATH, status)
        return status
    except Exception as exc:
        status = {
            "preferred_engine": preferred_engine,
            "active_engine": "keyword",
            "vector_ready": False,
            "documents_indexed": len(documents),
            "last_built_at": dt.datetime.now().isoformat(timespec="seconds"),
            "reason": f"向量索引构建失败，已回退关键词检索: {exc}",
        }
        save_json(VECTOR_STATUS_PATH, status)
        return status


def rebuild_index() -> dict[str, Any]:
    docs = build_search_documents()
    save_search_documents(docs)
    return maybe_build_vector_index(docs)


def vector_search(query: str, limit: int) -> list[dict[str, Any]]:
    status = load_json(VECTOR_STATUS_PATH, {})
    if not status.get("vector_ready"):
        return []
    config = load_json(RETRIEVAL_CONFIG_PATH, {})
    local_path = ROOT / config.get("vector_backend", {}).get("local_path", "kb/index/qdrant_local")
    collection_name = config.get("vector_backend", {}).get("collection_name", "writer_kb")
    try:
        from qdrant_client import QdrantClient

        client = QdrantClient(path=str(local_path))
        results = client.query(collection_name=collection_name, query_text=query, limit=limit)
        parsed: list[dict[str, Any]] = []
        for item in results:
            payload = getattr(item, "metadata", {}) or {}
            parsed.append(
                {
                    "doc_id": payload.get("doc_id", ""),
                    "kind": payload.get("kind", "chunk"),
                    "source_id": payload.get("source_id", ""),
                    "title": payload.get("title", ""),
                    "payload": payload,
                    "search_text": getattr(item, "document", "") or "",
                    "score": round(float(getattr(item, "score", 0.0)), 3),
                }
            )
        return parsed
    except Exception:
        return []


def keyword_search(query: str, limit: int) -> list[dict[str, Any]]:
    ranked: list[dict[str, Any]] = []
    for doc in load_search_documents():
        score = keyword_score(query, doc["title"], doc["search_text"])
        if score > 0:
            item = dict(doc)
            item["score"] = round(score, 3)
            ranked.append(item)
    return sorted(
        ranked,
        key=lambda item: (item["score"], 1 if item["kind"] == "card" else 0, item["title"]),
        reverse=True,
    )[:limit]


def split_results(results: list[dict[str, Any]], card_limit: int, chunk_limit: int) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    cards = [item for item in results if item.get("kind") == "card"][:card_limit]
    chunks = [item for item in results if item.get("kind") == "chunk"][:chunk_limit]
    return cards, chunks


def run_search(query: str, card_limit: int, chunk_limit: int) -> tuple[str, list[dict[str, Any]], list[dict[str, Any]]]:
    search_limit = max(card_limit + chunk_limit, 8)
    vector_results = vector_search(query, search_limit)
    if vector_results:
        cards, chunks = split_results(vector_results, card_limit, chunk_limit)
        return "qdrant_fastembed", cards, chunks
    keyword_results = keyword_search(query, search_limit)
    cards, chunks = split_results(keyword_results, card_limit, chunk_limit)
    return "keyword", cards, chunks


def format_card_result(item: dict[str, Any]) -> str:
    payload = item.get("payload", {})
    lines = [
        f"- {payload.get('title', item.get('title', ''))} | source_id={payload.get('source_id', item.get('source_id', ''))} | score={item.get('score', 0)}"
    ]
    if payload.get("tags"):
        lines.append(f"  tags: {', '.join(payload['tags'])}")
    if payload.get("summary"):
        lines.append(f"  summary: {payload['summary']}")
    return "\n".join(lines)


def format_chunk_result(item: dict[str, Any]) -> str:
    payload = item.get("payload", {})
    excerpt = item.get("search_text", "").strip().replace("\n", " ")
    excerpt = excerpt[:220] + ("..." if len(excerpt) > 220 else "")
    lines = [
        f"- {payload.get('title', item.get('title', ''))} | chunk={payload.get('doc_id', item.get('doc_id', ''))} | score={item.get('score', 0)}"
    ]
    if excerpt:
        lines.append(f"  excerpt: {excerpt}")
    return "\n".join(lines)


def ingest_source(args: argparse.Namespace) -> int:
    ensure_structure()
    input_path = (ROOT / args.input).resolve() if not Path(args.input).is_absolute() else Path(args.input)
    if not input_path.exists():
        print(f"[ERROR] 输入文件不存在: {input_path}", file=sys.stderr)
        return 1

    text = read_text(input_path)
    title = args.title or extract_title(text, input_path.stem)
    source_id = args.source_id or stable_source_id(title, input_path.stem)
    input_in_raw = RAW_DIR in input_path.parents or input_path.parent == RAW_DIR
    target_raw_path = input_path if input_in_raw else RAW_DIR / f"{source_id}{input_path.suffix or '.md'}"
    if not input_in_raw and input_path.resolve() != target_raw_path.resolve():
        shutil.copyfile(input_path, target_raw_path)

    mapped = map_sections(extract_sections(text))
    tags = parse_tags(args.tags)
    card = {
        "source_id": source_id,
        "title": title,
        "rights_status": args.rights_status,
        "source_type": args.source_type,
        "tags": tags,
        "summary": extract_summary(text, mapped),
        "motifs": mapped.get("motifs") or tags,
        "setting_patterns": mapped.get("setting_patterns", []),
        "creature_presentation": mapped.get("creature_presentation", []),
        "character_archetypes": mapped.get("character_archetypes", []),
        "scene_functions": mapped.get("scene_functions", []),
        "tone_notes": mapped.get("tone_notes", []),
        "anti_copy_notes": mapped.get("anti_copy_notes", []) or ["只借鉴共性，不复用具体表达。"],
        "raw_path": str(target_raw_path.relative_to(ROOT)).replace("\\", "/"),
    }
    chunks = []
    for index, chunk in enumerate(chunk_text(text), start=1):
        chunks.append(
            {
                "chunk_id": f"chunk::{source_id}::{index:03d}",
                "source_id": source_id,
                "title": title,
                "text": chunk["text"],
                "tags": tags,
                "paragraph_start": chunk["paragraph_start"],
                "paragraph_end": chunk["paragraph_end"],
            }
        )

    card_path = CARDS_DIR / f"{source_id}.json"
    chunk_path = CHUNKS_DIR / f"{source_id}.json"
    save_json(card_path, card)
    save_json(chunk_path, chunks)
    update_manifest(
        {
            "source_id": source_id,
            "title": title,
            "rights_status": args.rights_status,
            "source_type": args.source_type,
            "tags": tags,
            "raw_path": str(target_raw_path.relative_to(ROOT)).replace("\\", "/"),
            "card_path": str(card_path.relative_to(ROOT)).replace("\\", "/"),
            "chunk_path": str(chunk_path.relative_to(ROOT)).replace("\\", "/"),
        }
    )
    status = rebuild_index()
    print(f"[OK] 已导入: {title}")
    print(f"source_id: {source_id}")
    print(f"engine: {status.get('active_engine')}")
    print(f"reason: {status.get('reason')}")
    return 0


def search_command(args: argparse.Namespace) -> int:
    ensure_structure()
    if not SEARCH_DOCS_PATH.exists():
        rebuild_index()
    engine, cards, chunks = run_search(args.query, args.card_limit, args.chunk_limit)
    print(f"engine: {engine}")
    print("cards:")
    print("\n".join(format_card_result(item) for item in cards) if cards else "- 无结果")
    print("chunks:")
    print("\n".join(format_chunk_result(item) for item in chunks) if chunks else "- 无结果")
    return 0


def build_memory_summary(author_profile: dict[str, Any], project_profile: dict[str, Any]) -> list[str]:
    lines = ["## 作者记忆", "### 硬约束"]
    for item in author_profile.get("hard_constraints", []):
        lines.append(f"- {item}")
    lines.append("### 软偏好")
    for item in author_profile.get("soft_preferences", []):
        lines.append(f"- {item}")
    lines.append("## 项目覆盖项")
    lines.append("### 当前硬约束")
    for item in project_profile.get("hard_constraints", []):
        lines.append(f"- {item}")
    lines.append("### 当前偏好")
    for item in project_profile.get("soft_preferences", []):
        lines.append(f"- {item}")
    return lines


def normalize_request(args: argparse.Namespace, project_profile: dict[str, Any]) -> dict[str, str]:
    defaults = project_profile.get("writing_input_protocol", {}).get("auto_fill_defaults", {})
    return {
        "characters": args.characters or "",
        "creature_or_anomaly_source": args.creature or "",
        "length": args.length or defaults.get("length", ""),
        "era": args.era or defaults.get("era", ""),
        "point_of_view": args.point_of_view or defaults.get("point_of_view", ""),
        "version_count": args.version_count or str(defaults.get("version_count", "")),
        "commerciality": args.commerciality or defaults.get("commerciality", ""),
    }


def compose_query(request: dict[str, str], explicit_query: str | None) -> str:
    if explicit_query:
        return explicit_query
    ordered = [
        "characters",
        "creature_or_anomaly_source",
        "length",
        "era",
        "point_of_view",
        "commerciality",
    ]
    return " ".join(request[key] for key in ordered if request.get(key)).strip()


def fallback_query_from_project(project_profile: dict[str, Any]) -> str:
    seed_parts = [
        "克系",
        "海港",
        "广播",
        "现实职业",
        "不直呼异常专名",
    ]
    seed_parts.extend(project_profile.get("soft_preferences", [])[:2])
    return " ".join(seed_parts)


def story_id_from_title(title: str) -> str:
    return stable_source_id(title, title)


def build_default_brief(
    project_profile: dict[str, Any],
    story_id: str,
    working_title: str,
    characters: str,
    creature: str,
    length: str | None,
    era: str | None,
    point_of_view: str | None,
    version_count: str | None,
    commerciality: str | None,
) -> dict[str, Any]:
    defaults = project_profile.get("writing_input_protocol", {}).get("auto_fill_defaults", {})
    return {
        "template_version": 1,
        "story_id": story_id,
        "working_title": working_title,
        "goal": {
            "audience": "喜欢现实锚点强、克味慢渗、制度性余味的读者",
            "deliverable": "5个版本试写或单篇成稿",
            "target_quality": "达到愿意署名的质量线",
        },
        "inputs": {
            "characters": parse_tags(characters) if characters else [],
            "creature_or_anomaly_source": creature or "",
            "length": length or defaults.get("length", ""),
            "era": era or defaults.get("era", ""),
            "point_of_view": point_of_view or defaults.get("point_of_view", ""),
            "version_count": int(version_count or defaults.get("version_count", 5) or 5),
            "commerciality": commerciality or defaults.get("commerciality", ""),
        },
        "creative_targets": {
            "reality_anchor": "从真实职业、真实机构或真实事务切入",
            "anomaly_entry": "通过公共系统、基础设施、基金会、保险、广播、管道、住房更新等渠道慢慢渗出",
            "reveal_policy": "不直呼异常专名，先给征象、后给社会后果、最后留拼图空间",
            "ending_residue": "结尾保留制度、秩序或公共系统层面的余波",
            "tone": "现实质感优先，避免为了氛围刻意搭景",
        },
        "hard_constraints": project_profile.get("hard_constraints", []),
        "variant_batches": {
            "structure_variants": 3,
            "opening_variants": 5,
            "ending_variants": 3,
        },
        "retrieval_hints": ["海港", "广播", "现实职业", "间接显形"],
        "feedback_focus": ["你最希望我优先听取哪类修改意见，后续就重点往这个方向抽象成模式"],
    }


def load_brief(path: Path) -> dict[str, Any]:
    return load_profile(path)


def compose_query_from_brief(brief: dict[str, Any]) -> str:
    inputs = brief.get("inputs", {})
    parts: list[str] = []
    characters = inputs.get("characters", [])
    if isinstance(characters, list):
        parts.extend(str(item) for item in characters if item)
    elif characters:
        parts.append(str(characters))
    for key in ["creature_or_anomaly_source", "length", "era", "point_of_view", "commerciality"]:
        value = inputs.get(key)
        if value:
            parts.append(str(value))
    hints = brief.get("retrieval_hints", [])
    if isinstance(hints, list):
        parts.extend(str(item) for item in hints if item)
    return " ".join(parts).strip()


def detect_term_hits(text: str, terms: list[str]) -> list[str]:
    hits: list[str] = []
    lowered_text = text.lower()
    for term in terms:
        if term.lower() in lowered_text:
            hits.append(term)
    return hits


def count_term_hits(text: str, terms: list[str]) -> int:
    lowered_text = text.lower()
    count = 0
    for term in terms:
        count += lowered_text.count(term.lower())
    return count


def assemble_context(args: argparse.Namespace) -> int:
    ensure_structure()
    if not SEARCH_DOCS_PATH.exists():
        rebuild_index()

    author_profile = load_profile(MEMORY_DIR / "author_profile.yaml")
    project_profile = load_profile(MEMORY_DIR / "project_profile.yaml")
    request = normalize_request(args, project_profile)
    query = compose_query(request, args.query)
    card_limit = args.card_limit or project_profile.get("output_preferences", {}).get("default_card_limit", 4)
    chunk_limit = args.chunk_limit or project_profile.get("output_preferences", {}).get("default_chunk_limit", 2)
    engine, cards, chunks = run_search(query, int(card_limit), int(chunk_limit))
    effective_query = query
    if not cards and not chunks and not args.query:
        effective_query = fallback_query_from_project(project_profile)
        engine, cards, chunks = run_search(effective_query, int(card_limit), int(chunk_limit))

    lines = ["# Writing Context Packet", "", "## Normalized Request"]
    for key, value in request.items():
        if value:
            lines.append(f"- {key}: {value}")
    lines.extend(["", f"- retrieval_query: {effective_query}", f"- retrieval_engine: {engine}", ""])
    lines.extend(build_memory_summary(author_profile, project_profile))
    lines.extend(["", "## Retrieved Cards"])
    if cards:
        for item in cards:
            payload = item.get("payload", {})
            lines.append(f"### {payload.get('title', item.get('title', ''))}")
            lines.append(f"- source_id: {payload.get('source_id', item.get('source_id', ''))}")
            if payload.get("tags"):
                lines.append(f"- tags: {', '.join(payload['tags'])}")
            if payload.get("summary"):
                lines.append(f"- summary: {payload['summary']}")
            lines.append("")
    else:
        lines.extend(["- 无卡片命中", ""])
    lines.append("## Retrieved Chunks")
    if chunks:
        for item in chunks:
            payload = item.get("payload", {})
            lines.append(f"### {payload.get('doc_id', item.get('doc_id', ''))}")
            lines.append(f"- source_id: {payload.get('source_id', item.get('source_id', ''))}")
            excerpt = item.get("search_text", "").strip()
            if excerpt:
                lines.append("- excerpt:")
                lines.append("")
                lines.append(textwrap.indent(excerpt[:700], prefix="  "))
            lines.append("")
    else:
        lines.extend(["- 无片段命中", ""])
    lines.extend(
        [
            "## Generation Checklist",
            "- 先遵守硬约束，再利用软偏好微调风格。",
            "- 参考卡片优先用来借鉴结构共性与技巧，不直接复述。",
            "- 若片段与记忆冲突，以正式记忆文件为准。",
        ]
    )

    output_path = (ROOT / args.output).resolve() if args.output else ASSEMBLED_CONTEXT_PATH
    write_text(output_path, "\n".join(lines).strip() + "\n")
    print(f"[OK] 已写出上下文包: {output_path}")
    print(f"engine: {engine}")
    print(f"cards: {len(cards)} | chunks: {len(chunks)}")
    return 0


def init_brief(args: argparse.Namespace) -> int:
    ensure_structure()
    project_profile = load_profile(MEMORY_DIR / "project_profile.yaml")
    title = args.title or "untitled-story"
    story_id = args.story_id or story_id_from_title(title)
    brief = build_default_brief(
        project_profile=project_profile,
        story_id=story_id,
        working_title=title if title != "untitled-story" else "",
        characters=args.characters or "",
        creature=args.creature or "",
        length=args.length,
        era=args.era,
        point_of_view=args.point_of_view,
        version_count=args.version_count,
        commerciality=args.commerciality,
    )
    output_path = (ROOT / args.output).resolve() if args.output else ensure_session_dir(story_id) / "story_brief.yaml"
    write_json_compatible_yaml(output_path, brief)
    print(f"[OK] 已生成 brief: {output_path}")
    print(f"story_id: {story_id}")
    return 0


def prepare_session(args: argparse.Namespace) -> int:
    ensure_structure()
    if not SEARCH_DOCS_PATH.exists():
        rebuild_index()
    author_profile = load_profile(MEMORY_DIR / "author_profile.yaml")
    project_profile = load_profile(MEMORY_DIR / "project_profile.yaml")
    patterns = load_reusable_patterns()
    brief_path = (ROOT / args.brief).resolve() if not Path(args.brief).is_absolute() else Path(args.brief)
    brief = load_brief(brief_path)
    story_id = brief.get("story_id", story_id_from_title(brief.get("working_title", "untitled-story")))
    query = args.query or compose_query_from_brief(brief)
    card_limit = args.card_limit or project_profile.get("output_preferences", {}).get("default_card_limit", 4)
    chunk_limit = args.chunk_limit or project_profile.get("output_preferences", {}).get("default_chunk_limit", 2)
    engine, cards, chunks = run_search(query, int(card_limit), int(chunk_limit))
    if not cards and not chunks and not args.query:
        query = fallback_query_from_project(project_profile)
        engine, cards, chunks = run_search(query, int(card_limit), int(chunk_limit))

    session_dir = ensure_session_dir(story_id)
    output_path = (ROOT / args.output).resolve() if args.output else session_dir / "session_packet.md"
    inputs = brief.get("inputs", {})
    targets = brief.get("creative_targets", {})
    batches = brief.get("variant_batches", {})

    lines = [
        "# Story Session Packet",
        "",
        "## Story Brief",
        f"- story_id: {story_id}",
        f"- working_title: {brief.get('working_title', '')}",
    ]
    for key, value in inputs.items():
        if isinstance(value, list):
            lines.append(f"- {key}: {', '.join(str(item) for item in value)}")
        else:
            lines.append(f"- {key}: {value}")
    lines.extend(["", "## Creative Targets"])
    for key, value in targets.items():
        lines.append(f"- {key}: {value}")
    lines.extend(["", "## Effective Constraints"])
    for item in author_profile.get("hard_constraints", []):
        lines.append(f"- {item}")
    for item in brief.get("hard_constraints", []):
        lines.append(f"- {item}")
    lines.extend(["", "## Reusable Patterns"])
    for pattern in patterns.get("confirmed_patterns", []):
        lines.append(f"- {pattern.get('name')}: {pattern.get('summary')}")
    lines.extend(["", "## Retrieval"])
    lines.append(f"- query: {query}")
    lines.append(f"- engine: {engine}")
    lines.append("")
    lines.append("## Retrieved Cards")
    if cards:
        for item in cards:
            payload = item.get("payload", {})
            lines.append(f"### {payload.get('title', item.get('title', ''))}")
            if payload.get("summary"):
                lines.append(f"- summary: {payload['summary']}")
            if payload.get("tags"):
                lines.append(f"- tags: {', '.join(payload['tags'])}")
            lines.append("")
    else:
        lines.extend(["- 无卡片命中", ""])
    lines.append("## Retrieved Chunks")
    if chunks:
        for item in chunks:
            payload = item.get("payload", {})
            excerpt = item.get("search_text", "").strip()
            lines.append(f"### {payload.get('doc_id', item.get('doc_id', ''))}")
            lines.append(f"- excerpt: {excerpt[:450]}{'...' if len(excerpt) > 450 else ''}")
            lines.append("")
    else:
        lines.extend(["- 无片段命中", ""])
    lines.extend(
        [
            "## Batch Generation Plan",
            f"1. 先产出 {batches.get('structure_variants', 3)} 套结构版本。",
            "   结构差异至少覆盖：现实入口类型、异常渗透路径、结尾余味类型。",
            f"2. 基于优胜结构，再产出 {batches.get('opening_variants', 5)} 个开头版本。",
            "   开头差异至少覆盖：信息密度、职业切入口、第一处异样的显现方式。",
            f"3. 单独产出 {batches.get('ending_variants', 3)} 个结尾残留版本。",
            "   结尾差异至少覆盖：文件残留、广播残留、住房/机构残留、人物语言残留。",
            "4. 选出最优组合后再扩正文，不直接一步写整篇。",
            "",
            "## Selection Checklist",
            "- 现实空间与职业是否先成立？",
            "- 异常是否间接显形，而不是报菜名？",
            "- 公共系统或制度是否真的参与了恐怖扩散？",
            "- 结尾是否留下秩序层面的余味？",
            "- 语言是否稳定，没有明显 AI 味和空泛总结？",
            "",
            "## Revision Loop",
            "- 你看完版本后，把修改意见写进 feedback.md 或直接口述给我。",
            "- 我会把可反复套用的部分抽象成 pattern candidate。",
            "- 只有你确认后，它才会进入 reusable_patterns.yaml。",
        ]
    )

    write_text(output_path, "\n".join(lines).strip() + "\n")
    print(f"[OK] 已生成 session packet: {output_path}")
    print(f"cards: {len(cards)} | chunks: {len(chunks)}")
    return 0


def review_draft(args: argparse.Namespace) -> int:
    ensure_structure()
    draft_path = (ROOT / args.draft).resolve() if not Path(args.draft).is_absolute() else Path(args.draft)
    if not draft_path.exists():
        print(f"[ERROR] 草稿文件不存在: {draft_path}", file=sys.stderr)
        return 1

    brief = {}
    session_dir: Path | None = None
    if args.brief:
        brief_path = (ROOT / args.brief).resolve() if not Path(args.brief).is_absolute() else Path(args.brief)
        brief = load_brief(brief_path)
        session_dir = brief_path.parent

    rubric = load_rubric()
    text = read_text(draft_path)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    automation = rubric.get("automation", {})
    direct_hits = detect_term_hits(text, automation.get("direct_name_blocklist", []))
    cliche_hits = detect_term_hits(text, automation.get("cliche_watchlist", []))
    reality_anchor_count = count_term_hits(text, automation.get("reality_anchor_terms", []))
    public_system_count = count_term_hits(text, automation.get("public_system_terms", []))

    output_path = (
        (ROOT / args.output).resolve()
        if args.output
        else (session_dir / "draft_review.md" if session_dir else draft_path.with_name(f"{draft_path.stem}_review.md"))
    )

    lines = [
        "# Draft Review",
        "",
        "## Draft Stats",
        f"- draft_path: {draft_path}",
        f"- char_count: {len(text)}",
        f"- paragraph_count: {len(paragraphs)}",
    ]
    if brief:
        lines.append(f"- story_id: {brief.get('story_id', '')}")
        lines.append(f"- working_title: {brief.get('working_title', '')}")
    lines.extend(
        [
            "",
            "## Auto Signals",
            f"- direct_name_hits: {', '.join(direct_hits) if direct_hits else 'none'}",
            f"- cliche_watch_hits: {', '.join(cliche_hits) if cliche_hits else 'none'}",
            f"- reality_anchor_term_count: {reality_anchor_count}",
            f"- public_system_term_count: {public_system_count}",
            "",
            "## Quick Verdict",
        ]
    )

    if direct_hits:
        lines.append("- 高风险：正文出现了被 blocklist 标记的异常专名。")
    else:
        lines.append("- 通过：没有发现直接报异常专名的问题。")
    if reality_anchor_count <= 1:
        lines.append("- 注意：现实锚点词命中偏少，可能需要复查空间与职业落地感。")
    if public_system_count <= 1:
        lines.append("- 注意：公共系统渗透词命中偏少，可能需要补制度或基础设施层面的恐怖扩散。")
    if cliche_hits:
        lines.append("- 注意：出现了 rubric 里标记的陈词滥调句式，建议人工复查。")

    lines.extend(["", "## Rubric Checklist"])
    for dimension in rubric.get("dimensions", []):
        lines.append(f"### {dimension.get('id')} | weight={dimension.get('weight')}")
        lines.append(f"- question: {dimension.get('question')}")
        lines.append("- pass_signals:")
        for item in dimension.get("pass_signals", []):
            lines.append(f"  - {item}")
        lines.append("- fail_signals:")
        for item in dimension.get("fail_signals", []):
            lines.append(f"  - {item}")
        lines.append("- reviewer_score: ")
        lines.append("- reviewer_notes: ")
        lines.append("")

    lines.extend(
        [
            "## Revision Notes",
            "- 先修高风险项，再修风格项。",
            "- 若这次修改能抽象成长期规则，请运行 propose-pattern 或让我来提炼。",
        ]
    )

    write_text(output_path, "\n".join(lines).strip() + "\n")
    print(f"[OK] 已生成草稿评审: {output_path}")
    return 0


def propose_pattern(args: argparse.Namespace) -> int:
    ensure_structure()
    timestamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    applies_to = ", ".join(parse_tags(args.applies_to))
    keep = ", ".join(parse_tags(args.keep))
    avoid = ", ".join(parse_tags(args.avoid))
    block = textwrap.dedent(
        f"""

        ### {timestamp} | proposed
        - source: {args.source}
        - pattern_name: {args.pattern_name}
        - applies_to: {applies_to}
        - generalized_rule: {args.generalized_rule}
        - keep: {keep}
        - avoid: {avoid}
        - reason: {args.reason}
        - user_confirmation: pending
        """
    )
    append_text(PATTERN_CANDIDATES_PATH, block)
    print("[OK] 已追加候选模式到 memory/pattern_candidates.md")
    return 0


def propose_memory(args: argparse.Namespace) -> int:
    ensure_structure()
    timestamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    block = textwrap.dedent(
        f"""

        ### {timestamp} | proposed
        - source: {args.source}
        - target_file: {args.target_file}
        - target_field: {args.target_field}
        - candidate: {args.candidate}
        - reason: {args.reason}
        - user_confirmation: pending
        """
    )
    append_text(MEMORY_DIR / "pending_updates.md", block)
    print("[OK] 已追加候选记忆到 memory/pending_updates.md")
    return 0


def validate(args: argparse.Namespace) -> int:
    ensure_structure()
    required = [
        MEMORY_DIR / "author_profile.yaml",
        MEMORY_DIR / "project_profile.yaml",
        MEMORY_DIR / "pending_updates.md",
        MEMORY_DIR / "reusable_patterns.yaml",
        MEMORY_DIR / "pattern_candidates.md",
        RETRIEVAL_CONFIG_PATH,
        MANIFEST_PATH,
        VECTOR_STATUS_PATH,
        RAW_DIR / "seed_cthulhu_writing_notes.md",
        BRIEF_TEMPLATE_PATH,
        RUBRIC_PATH,
        REVISION_TEMPLATE_PATH,
    ]
    missing = [str(path.relative_to(ROOT)).replace("\\", "/") for path in required if not path.exists()]
    if missing:
        print("[ERROR] 缺少文件:")
        for item in missing:
            print(f"- {item}")
        return 1
    manifest = load_json(MANIFEST_PATH, {"sources": []})
    vector_status = load_json(VECTOR_STATUS_PATH, {})
    print("[OK] 目录结构完整")
    print(f"sources: {len(manifest.get('sources', []))}")
    print(f"vector_ready: {vector_status.get('vector_ready')}")
    print(f"active_engine: {vector_status.get('active_engine')}")
    print(f"reason: {vector_status.get('reason')}")
    if args.rebuild:
        status = rebuild_index()
        print(f"rebuild_engine: {status.get('active_engine')}")
        print(f"rebuild_reason: {status.get('reason')}")
    return 0


def rebuild_command(args: argparse.Namespace) -> int:
    status = rebuild_index()
    print(json.dumps(status, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="写作记忆与克系知识库工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    brief_parser = subparsers.add_parser("init-brief", help="基于默认协议生成一份 story brief")
    brief_parser.add_argument("--title")
    brief_parser.add_argument("--story-id")
    brief_parser.add_argument("--characters")
    brief_parser.add_argument("--creature")
    brief_parser.add_argument("--length")
    brief_parser.add_argument("--era")
    brief_parser.add_argument("--point-of-view")
    brief_parser.add_argument("--version-count")
    brief_parser.add_argument("--commerciality")
    brief_parser.add_argument("--output")
    brief_parser.set_defaults(func=init_brief)

    ingest_parser = subparsers.add_parser("ingest", help="导入原始文本，生成卡片、分块和索引")
    ingest_parser.add_argument("--input", required=True)
    ingest_parser.add_argument("--title")
    ingest_parser.add_argument("--source-id")
    ingest_parser.add_argument("--rights-status", required=True)
    ingest_parser.add_argument("--source-type", required=True)
    ingest_parser.add_argument("--tags", default="")
    ingest_parser.set_defaults(func=ingest_source)

    rebuild_parser = subparsers.add_parser("rebuild-index", help="重建搜索文档和索引状态")
    rebuild_parser.set_defaults(func=rebuild_command)

    search_parser = subparsers.add_parser("search", help="搜索卡片和分块")
    search_parser.add_argument("--query", required=True)
    search_parser.add_argument("--card-limit", type=int, default=4)
    search_parser.add_argument("--chunk-limit", type=int, default=2)
    search_parser.set_defaults(func=search_command)

    assemble_parser = subparsers.add_parser("assemble-context", help="组装写作上下文包")
    assemble_parser.add_argument("--query")
    assemble_parser.add_argument("--characters")
    assemble_parser.add_argument("--creature")
    assemble_parser.add_argument("--length")
    assemble_parser.add_argument("--era")
    assemble_parser.add_argument("--point-of-view")
    assemble_parser.add_argument("--version-count")
    assemble_parser.add_argument("--commerciality")
    assemble_parser.add_argument("--card-limit", type=int)
    assemble_parser.add_argument("--chunk-limit", type=int)
    assemble_parser.add_argument("--output")
    assemble_parser.set_defaults(func=assemble_context)

    session_parser = subparsers.add_parser("prepare-session", help="基于 brief 生成一份批量写作工作包")
    session_parser.add_argument("--brief", required=True)
    session_parser.add_argument("--query")
    session_parser.add_argument("--card-limit", type=int)
    session_parser.add_argument("--chunk-limit", type=int)
    session_parser.add_argument("--output")
    session_parser.set_defaults(func=prepare_session)

    review_parser = subparsers.add_parser("review-draft", help="按克系 rubric 生成草稿评审文件")
    review_parser.add_argument("--draft", required=True)
    review_parser.add_argument("--brief")
    review_parser.add_argument("--output")
    review_parser.set_defaults(func=review_draft)

    memory_parser = subparsers.add_parser("propose-memory", help="写入待确认记忆池")
    memory_parser.add_argument("--source", required=True)
    memory_parser.add_argument("--target-file", required=True)
    memory_parser.add_argument("--target-field", required=True)
    memory_parser.add_argument("--candidate", required=True)
    memory_parser.add_argument("--reason", required=True)
    memory_parser.set_defaults(func=propose_memory)

    pattern_parser = subparsers.add_parser("propose-pattern", help="把改稿反馈抽象成待确认写作模式")
    pattern_parser.add_argument("--source", required=True)
    pattern_parser.add_argument("--pattern-name", required=True)
    pattern_parser.add_argument("--applies-to", required=True)
    pattern_parser.add_argument("--generalized-rule", required=True)
    pattern_parser.add_argument("--keep", default="")
    pattern_parser.add_argument("--avoid", default="")
    pattern_parser.add_argument("--reason", required=True)
    pattern_parser.set_defaults(func=propose_pattern)

    validate_parser = subparsers.add_parser("validate", help="校验目录和配置")
    validate_parser.add_argument("--rebuild", action="store_true")
    validate_parser.set_defaults(func=validate)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
