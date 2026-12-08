# 处理区

- inbox/：由 kds prepare 生成的本地文献提示包。请勿将未经许可的受版权保护全文提交到公开仓库。
- candidates.jsonl：由 kds import-batch 写入的 AI 候选知识元，初始状态为 pending_human_review。
- review_log.csv：人工审核记录。

处理区候选不会自动合并进 data/entities.csv 或 data/relations.csv。只有完成原文核验并经维护者手动合并后，才可成为正式知识数据。


## S04真实文献蒸馏案例

- `experiments/S04_case_bundle.json`：来源元数据、提示包、15条候选、证据定位、关系映射和AI预审记录。
- `experiments/S04_case_report.md`：实验报告。
- `candidates.jsonl`：15 条候选，均经批准并已关联正式关系。
- `ai_precheck_log.csv`：AI预审记录；不等同于人工审核日志。
- `graphs/s04_candidate_preview.*`：初轮 AI 候选图谱预览归档。人工终审后的正式图谱见 `graphs/graph.html`。
