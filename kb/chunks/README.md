# chunks

这里存放原文分块结果，供检索时精确召回。

每个来源对应一个 `.json` 文件，里面是多个 chunk 对象，常见字段：

- `chunk_id`
- `source_id`
- `title`
- `text`
- `tags`
- `paragraph_start`
- `paragraph_end`
