# 知识图谱输出

运行：

```bash
python -m kds graph
```

将从 data/entities.csv、data/relations.csv、data/claims.csv 生成：
- graph.json：完整机器可读节点和关系。
- graph.html：无外部依赖的交互式图谱。

当前图谱包含 76 个节点和 104 条登记关系。边的审核状态来自 claims.csv；当前基线均为 pending_review。关系被绘出只代表数据中登记了该关系，不代表其已经完成逐条证据核验。
