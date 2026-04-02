# raw

这里放原始文本文件。

建议命名规则：

- 公版文本：`public_<title>.md`
- 自写笔记：`note_<topic>.md`
- 合法提供材料：`legal_<title>.md`

支持的常见格式：

- `.md`
- `.txt`

导入命令示例：

```powershell
python .\tools\writer_kb.py ingest --input .\kb\raw\note_example.md --title "示例" --rights-status user_notes --source-type notes
```
