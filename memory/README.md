# Memory 目录说明

这里保存的是“长期复用的创作记忆”，不是一次性的聊天记录。

## 文件说明

- `author_profile.yaml`：稳定偏好，跨作品可复用。
- `project_profile.yaml`：当前项目的默认覆盖项，可按项目修改。
- `pending_updates.md`：改文后新提炼出来、但尚未被你确认的候选记忆。

## 格式说明

为了让脚本保持零依赖，这里的 `.yaml` 文件采用“JSON 兼容 YAML”写法。

也就是说：

- 文件扩展名是 `.yaml`
- 内容使用 JSON 语法
- 这样既可读，也能被 Python 标准库直接读取

## 更新规则

- 已确认的长期偏好，写入 `author_profile.yaml` 或 `project_profile.yaml`
- 临时偏好、待确认偏好，先写入 `pending_updates.md`
- 只有用户明确确认后，待确认项才移入正式记忆
