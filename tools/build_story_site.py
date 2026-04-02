from __future__ import annotations

from html import escape
from pathlib import Path
from urllib.parse import quote
import re


ROOT = Path(__file__).resolve().parents[1]
STORIES_DIR = ROOT / "published" / "stories"
SITE_DIR = ROOT / "site"
SITE_STORIES_DIR = SITE_DIR / "stories"
SITE_SOURCE_DIR = SITE_DIR / "source"

INLINE_CODE_RE = re.compile(r"`([^`]+)`")


def render_inline(text: str) -> str:
    parts: list[str] = []
    last = 0
    for match in INLINE_CODE_RE.finditer(text):
        parts.append(escape(text[last : match.start()]))
        parts.append(f"<code>{escape(match.group(1))}</code>")
        last = match.end()
    parts.append(escape(text[last:]))
    return "".join(parts)


def markdown_to_blocks(text: str) -> tuple[str, str, int]:
    lines = text.splitlines()
    title = "未命名小说"
    start = 0
    for idx, line in enumerate(lines):
        if line.startswith("# "):
            title = line[2:].strip()
            start = idx + 1
            break

    html_blocks: list[str] = []
    paragraph_lines: list[str] = []
    first_paragraph = ""
    body_char_count = 0

    def flush_paragraph() -> None:
        nonlocal first_paragraph, body_char_count
        if not paragraph_lines:
            return
        joined = "<br>\n".join(render_inline(line.strip()) for line in paragraph_lines)
        plain = " ".join(line.strip() for line in paragraph_lines).strip()
        if plain and not first_paragraph:
            first_paragraph = plain
        body_char_count += len(re.sub(r"\s+", "", plain))
        html_blocks.append(f"<p>{joined}</p>")
        paragraph_lines.clear()

    for raw_line in lines[start:]:
        line = raw_line.rstrip()
        stripped = line.strip()

        if not stripped:
            flush_paragraph()
            continue

        if stripped == "---":
            flush_paragraph()
            html_blocks.append("<hr>")
            continue

        if stripped.startswith("## "):
            flush_paragraph()
            text_value = stripped[3:].strip()
            body_char_count += len(re.sub(r"\s+", "", text_value))
            html_blocks.append(f"<h2>{render_inline(text_value)}</h2>")
            continue

        if stripped.startswith("### "):
            flush_paragraph()
            text_value = stripped[4:].strip()
            body_char_count += len(re.sub(r"\s+", "", text_value))
            html_blocks.append(f"<h3>{render_inline(text_value)}</h3>")
            continue

        paragraph_lines.append(line)

    flush_paragraph()
    return title, "\n".join(html_blocks), body_char_count


def render_story_page(title: str, body_html: str, char_count: int, source_name: str) -> str:
    source_url = f"../source/{quote(source_name)}"
    return f"""<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{escape(title)} | 小说阅览室</title>
    <link rel="stylesheet" href="../styles.css">
    <script src="../app.js" defer></script>
  </head>
  <body data-story-title="{escape(title)}">
    <div class="page-shell">
      <header class="site-header">
        <a class="back-link" href="../index.html">返回书架</a>
        <div class="header-meta">
          <span>独立成品稿</span>
          <span>正文约 {char_count} 字</span>
        </div>
      </header>

      <main class="story-layout">
        <article class="story-article">
          <header class="story-head">
            <p class="eyebrow">克系短篇</p>
            <h1>{escape(title)}</h1>
            <div class="story-actions">
              <a class="ghost-button" href="{source_url}">打开 Markdown</a>
            </div>
          </header>
          <section class="story-body">
{body_html}
          </section>
        </article>

        <aside class="feedback-panel">
          <div class="panel-card">
            <p class="eyebrow">阅读意见</p>
            <h2>给朋友提建议</h2>
            <p class="panel-note">草稿只保存在当前浏览器。填完后可以直接复制或下载成 Markdown 发给我。</p>

            <label class="field">
              <span>署名</span>
              <input type="text" data-feedback-field="name" placeholder="你的名字">
            </label>

            <label class="field">
              <span>最喜欢的部分</span>
              <textarea data-feedback-field="liked" rows="4" placeholder="哪一段最有感觉，为什么？"></textarea>
            </label>

            <label class="field">
              <span>不顺或出戏的地方</span>
              <textarea data-feedback-field="issues" rows="5" placeholder="哪里逻辑不顺、语气不对，或太直白？"></textarea>
            </label>

            <label class="field">
              <span>想保留或强化的点</span>
              <textarea data-feedback-field="keep" rows="4" placeholder="哪些意象、角色、段落值得继续加强？"></textarea>
            </label>

            <div class="button-row">
              <button type="button" class="solid-button" data-action="copy-feedback">复制反馈</button>
              <button type="button" class="ghost-button" data-action="download-feedback">下载反馈</button>
              <button type="button" class="ghost-button" data-action="clear-feedback">清空草稿</button>
            </div>
          </div>
        </aside>
      </main>
    </div>
  </body>
</html>
"""


def render_index(cards: list[str]) -> str:
    joined_cards = "\n".join(cards)
    return f"""<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>小说阅览室</title>
    <link rel="stylesheet" href="./styles.css">
  </head>
  <body>
    <div class="page-shell">
      <header class="hero">
        <p class="eyebrow">Story Room</p>
        <h1>小说阅览室</h1>
        <p class="hero-copy">这里放当前成品稿。可以先读，再把意见整理成反馈发回来，我们继续往下打磨。</p>
        <p class="hero-tip">建议在仓库根目录运行 <code>python -m http.server 8000</code>，然后打开 <code>http://localhost:8000/site/</code>。</p>
      </header>

      <main class="card-grid">
{joined_cards}
      </main>
    </div>
  </body>
</html>
"""


def story_card(title: str, excerpt: str, char_count: int, page_name: str, source_name: str) -> str:
    preview = excerpt[:120].rstrip()
    if len(excerpt) > 120:
        preview += "……"
    page_url = f"./stories/{quote(page_name)}"
    source_url = f"./source/{quote(source_name)}"
    return f"""        <article class="story-card">
          <p class="eyebrow">成品稿</p>
          <h2>{escape(title)}</h2>
          <p class="card-copy">{escape(preview)}</p>
          <div class="card-meta">
            <span>正文约 {char_count} 字</span>
            <span>{escape(source_name)}</span>
          </div>
          <div class="card-actions">
            <a class="solid-button" href="{page_url}">开始阅读</a>
            <a class="ghost-button" href="{source_url}">查看源稿</a>
          </div>
        </article>"""


def main() -> None:
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    SITE_STORIES_DIR.mkdir(parents=True, exist_ok=True)
    SITE_SOURCE_DIR.mkdir(parents=True, exist_ok=True)

    cards: list[str] = []
    for story_file in sorted(STORIES_DIR.glob("*.md")):
        text = story_file.read_text(encoding="utf-8")
        title, body_html, char_count = markdown_to_blocks(text)
        excerpt = ""
        for line in text.splitlines():
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                excerpt = stripped
                break
        story_page_name = f"{story_file.stem}.html"
        story_html = render_story_page(title, body_html, char_count, story_file.name)
        (SITE_STORIES_DIR / story_page_name).write_text(story_html, encoding="utf-8")
        (SITE_SOURCE_DIR / story_file.name).write_text(text, encoding="utf-8")
        cards.append(story_card(title, excerpt, char_count, story_page_name, story_file.name))

    index_html = render_index(cards)
    (SITE_DIR / "index.html").write_text(index_html, encoding="utf-8")
    (SITE_DIR / "404.html").write_text(index_html, encoding="utf-8")
    (SITE_DIR / ".nojekyll").write_text("", encoding="utf-8")
    print(f"[OK] built {len(cards)} story pages into {SITE_DIR}")


if __name__ == "__main__":
    main()
