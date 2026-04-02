# Workflows 目录说明

这里放的是“写作流程模板”，不是素材库。

## 文件

- `story_brief_template.yaml`：结构化写作 brief 模板
- `cthulhu_quality_rubric.yaml`：克系写作质检标准
- `revision_feedback_template.md`：改稿反馈模板

## 使用方式

典型流程：

1. 先基于 `story_brief_template.yaml` 建一份本次故事的 brief
2. 用 `tools/writer_kb.py prepare-session` 组装上下文和批量生成计划
3. 生成多个开头、结构或结尾版本
4. 用 `cthulhu_quality_rubric.yaml` 或 `review-draft` 做质检
5. 你给出反馈后，把“这次反馈能抽象出的规则”写入 pattern candidates
