# 知识图谱输出

运行：

```bash
python -m kds graph
```

将从 data/entities.csv、data/relations.csv、data/claims.csv 生成：
- graph.json：完整机器可读节点和关系。
- graph.html：无外部依赖的交互式图谱。

当前图谱包含 81 个节点和 111 条登记关系。边的审核状态来自 claims.csv；S04 新增关系已获批准，既有陈述保留各自审核状态。关系被绘出只代表数据中登记了该关系，不代表其已经完成逐条证据核验。


## S04候选图谱预览

- `s04_candidate_preview.json` / `s04_candidate_preview.html`：基于故宫博物院S04《十二章》词条生成的候选图谱预览，包含10个拟新增实体和12条拟新增关系。新增边均为 `ai_prechecked`，不是正式入库数据；此预览保留 AI 预审时的快照。
