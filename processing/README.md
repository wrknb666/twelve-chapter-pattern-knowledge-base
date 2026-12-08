# 处理区

- inbox/：由 kds prepare 生成的本地文献提示包。请勿将未经许可的受版权保护全文提交到公开仓库。
- candidates.jsonl：由 kds import-batch 写入的 AI 候选知识元，初始状态为 pending_human_review。
- review_log.csv：人工审核记录。

处理区候选不会自动合并进 data/entities.csv 或 data/relations.csv。只有完成原文核验并经维护者手动合并后，才可成为正式知识数据。
