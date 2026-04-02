# index

这里存放检索配置与中间产物：

- `retrieval_config.json`：检索配置
- `source_manifest.json`：来源清单
- `search_documents.jsonl`：统一搜索文档
- `vector_status.json`：向量索引状态
- `assembled_context.md`：最近一次组装出的写作上下文

默认策略：

- 首选 `Qdrant + FastEmbed`
- 若本地未安装相关依赖，则自动回退到关键词检索
