# 写作记忆与克系知识库

这套仓库内方案分成两层：

- `memory/`：沉淀稳定创作偏好、项目覆盖项、待确认记忆。
- `kb/`：存放参考文本、摘要卡片、分块结果、检索索引。

默认工作流：

1. 把长期偏好放进 `memory/author_profile.yaml`。
2. 把当前项目覆盖项放进 `memory/project_profile.yaml`。
3. 把公版文本、你自己的笔记、或你合法提供的材料放进 `kb/raw/`，再执行导入。
4. 用 `search` 或 `assemble-context` 先召回记忆与参考片段。
5. 再基于组装好的上下文去生成小说，不再整本塞进 prompt。

## 目录

- `memory/author_profile.yaml`：稳定偏好
- `memory/project_profile.yaml`：当前项目默认覆盖项
- `memory/pending_updates.md`：待你确认的候选记忆
- `memory/reusable_patterns.yaml`：已确认可反复套用的写作模式
- `memory/pattern_candidates.md`：待你确认的候选写作模式
- `published/stories/`：已经定稿、准备展示给朋友看的小说成品
- `site/`：静态阅读站点产物
- `kb/raw/`：原始文本
- `kb/cards/`：摘要卡片
- `kb/chunks/`：可检索分块
- `kb/index/`：检索配置、搜索文档、向量状态、组装上下文
- `workflows/`：brief、rubric、反馈模板
- `sessions/`：单次创作任务的工作包
- `tools/writer_kb.py`：命令行入口
- `tools/build_story_site.py`：把 `published/stories/` 里的成品稿生成成静态阅读站

## 快速开始

先验证结构：

```powershell
python .\tools\writer_kb.py validate
```

先建一份故事 brief：

```powershell
python .\tools\writer_kb.py init-brief `
  --title "港口夜班广播" `
  --story-id "port-night-broadcast" `
  --characters "记者,女教师" `
  --creature "海中类人异常"
```

导入一个文本源：

```powershell
python .\tools\writer_kb.py ingest `
  --input .\kb\raw\seed_cthulhu_writing_notes.md `
  --title "克系创作种子笔记" `
  --rights-status user_notes `
  --source-type notes `
  --tags "克系,海港,广播,现实职业,间接显形"
```

搜索参考：

```powershell
python .\tools\writer_kb.py search --query "海港 广播 现实职业 不直呼怪物名"
```

组装一次写作上下文：

```powershell
python .\tools\writer_kb.py assemble-context `
  --characters "记者,女教师" `
  --creature "海中类人异常" `
  --length "5000字" `
  --era "上世纪美国海港城"
```

基于 brief 生成一份 session 工作包：

```powershell
python .\tools\writer_kb.py prepare-session `
  --brief .\sessions\gang-kou-ye-ban-guang-bo\story_brief.yaml
```

按 rubric 评审一篇草稿：

```powershell
python .\tools\writer_kb.py review-draft `
  --draft .\your_draft.md `
  --brief .\sessions\gang-kou-ye-ban-guang-bo\story_brief.yaml
```

把候选偏好写进待确认记忆池：

```powershell
python .\tools\writer_kb.py propose-memory `
  --source "用户改文反馈" `
  --target-file memory/project_profile.yaml `
  --target-field hard_constraints `
  --candidate "正文不直接点出神话生物专名" `
  --reason "用户明确要求通过外貌、动作、声音间接呈现"
```

把一次具体改稿意见抽象成可复用模式：

```powershell
python .\tools\writer_kb.py propose-pattern `
  --source "用户对第一版成稿的反馈" `
  --pattern-name "现实入口先成立" `
  --applies-to "克系短篇,调查型怪谈" `
  --generalized-rule "开头先把职业、机构与现实事务写实，再慢慢放出异常" `
  --keep "真实职业逻辑,慢渗透" `
  --avoid "先有恐怖布景,后补现实逻辑" `
  --reason "用户明确反对为氛围而搭假景"
```

生成小说展示网站：

```powershell
python .\tools\build_story_site.py
```

## 推荐流程

1. 用 `init-brief` 建本次故事的结构化 brief
2. 用 `prepare-session` 生成批量写作工作包
3. 先做 `3 套结构 + 5 个开头 + 3 个结尾残留`
4. 组合成正文后，用 `review-draft` 做一轮克系质检
5. 你给我改稿意见，我再把可反复使用的部分写进 `pattern_candidates.md`
6. 你确认后，再把它们提升进 `reusable_patterns.yaml`

## 小说展示站

成品稿统一放在：

- `published/stories/`

执行下面命令后，会自动生成一个可阅读的小网站：

```powershell
python .\tools\build_story_site.py
```

生成结果在：

- `site/index.html`

本地预览：

```powershell
cd C:\Users\14776\Desktop\PLAY\novel
python -m http.server 8000
```

然后打开：

```text
http://localhost:8000/site/
```

### GitHub Pages 部署

仓库已经包含 GitHub Pages 工作流：

- `.github/workflows/deploy-pages.yml`

默认规则：

1. 你把仓库推到 GitHub。
2. 推送到 `main` 或 `master` 时，Actions 会自动执行 `python ./tools/build_story_site.py`。
3. 生成后的 `site/` 会自动部署到 GitHub Pages。

你还需要在 GitHub 仓库页面手动确认一次：

1. 打开仓库 `Settings`
2. 打开 `Pages`
3. 在 `Build and deployment` 里选择 `Source: GitHub Actions`

之后公网地址一般会是：

```text
https://<你的用户名>.github.io/<仓库名>/
```

注意：

- 如果你的默认分支不是 `main` 或 `master`，把 `.github/workflows/deploy-pages.yml` 里的分支名改一下。
- 网站里的“查看源稿”会直接打开同站点里的 Markdown 文件，不依赖仓库外路径。

## 向量检索

仓库当前默认是“文件优先 + 本地可运行”。如果你想启用本地向量检索增强，可以安装可选依赖：

```powershell
python -m pip install -r .\requirements-vector.txt
```

安装后再次执行：

```powershell
python .\tools\writer_kb.py rebuild-index
```

脚本会优先尝试本地 `Qdrant + FastEmbed`，若依赖不可用则自动回退到关键词检索，不会阻塞日常使用。

## 版权与使用边界

- 公版文本：可保留原文分块与摘要卡片。
- 你自己的笔记：可完整入库。
- 非公版商业作品：默认不做整本原文库。若后续需要，优先由你合法提供文本，再提炼为摘要卡片、标签和少量可检索片段。
- 生成时只借鉴共性与技巧，不复用具体句式、专有设定或标志性桥段。
