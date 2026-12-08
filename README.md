# 中国古代冕服十二章纹知识库

**研究重点：视觉形态分析与现代服饰设计转化**

本仓库整理中国古代冕服十二章纹的历史文献、象征解释、服饰应用及现代设计转化知识。核心纹样包括日、月、星辰、山、龙、华虫、宗彝、藻、火、粉米、黼、黻。

## 数据规模
- 来源条目：16
- 知识实体：76
- 关系三元组：104
- 核心纹样：12
- 历史阶段：8
- 历史配置记录：5

## 目录
- `data/sources.csv`：文献、馆藏与图像来源
- `data/entities.csv`：知识实体及属性
- `data/relations.csv`：知识关系及证据来源
- `data/configurations.csv`：历代衣裳章数配置
- `data/knowledge_base.json`：完整结构化知识库
- `docs/`：数据字典、方法与来源政策
- `graphs/`：`graph.json` 机器可读图谱与 `graph.html` 交互式图谱页面
- `report/`：研究报告文本版及课程提交说明
- `kds/`：知识蒸馏系统代码、规则、提示词、数据模式与操作手册
- `processing/`：AI 候选池与人工审核记录
- `tests/`：自动化测试
- `.github/workflows/kds-check.yml`：GitHub Actions 自动校验

## 证据与使用原则
1. 区分经典文本、后世注释、博物馆解释、学术研究与现代设计分析。
2. 每条关系保留来源编号；摘要级来源只使用摘要明确支持的信息。
3. 《尚书·益稷》的十二章名目不直接等同于《周礼·司服》所述周代九章制度。
4. 明代洪武/嘉靖相关定制衣六章、裳六章；永乐三年曾改衣八章、裳四章；清代皇帝朝服衣八章、裳四章。不同制度节点分别记录。
5. 现代设计转译属于设计分析，不代表古代纹样原貌复原。

## 研究范围与限制
本项目为课程专题知识库原型，不等同于覆盖全部朝代、馆藏实物与相关学术研究的权威数据库。来源访问状态和使用边界见 `data/sources.csv`。

## 版权
馆藏图像与论文版权归原作者及机构所有。本仓库仅发布来源元数据、结构化索引和原创分析内容；未经许可不重新发布受版权保护的馆藏图像。

## 知识蒸馏系统（KDS）

本仓库已增加轻量级、可复现的知识蒸馏流程，遵循“AI 做语义、人做核验、脚本做机械”的分工。系统不自动把模型输出写入正式知识库。

### 快速运行

环境：Python 3.10+，仅使用标准库。

```bash
python -m kds stats
python -m kds validate
python -m unittest discover -s tests -v
python -m kds graph
```

### 文献蒸馏流程

1. 准备已获准使用的 UTF-8 文献文本。
2. 运行 `python -m kds prepare --source-id S04 --input source.txt --output processing/inbox/S04_prompt.md` 生成模型无关的提示包。
3. 将提示包交给 AI，要求按 `kds/schemas/distillation_batch.schema.json` 输出 JSON。
4. 运行 `python -m kds import-batch --input batch.json`，候选进入待审池。
5. 按 `kds/prompts/review_claim.md` 人工核验，再用 `python -m kds review` 记录审核决定。
6. 人工确认后才将内容合并进正式实体/关系表，并重新校验和生成图谱。

### 新增审核数据

- `data/claims.csv`：将现有 104 条关系陈述转为待审核工作项。
- `data/evidence.csv`：274 条 claim—source 证据关联记录。由于原关系表未提供逐条引文和精确定位，全部保持待核状态，不伪造引文或页码。
- `graphs/graph.html`：自包含交互式知识图谱。
- `kds/docs/kds_system_manual.md`：完整操作手册。
- `kds/docs/kds_data_model.md`：数据字段与证据审核边界。

严格证据门禁：`python -m kds validate --strict-evidence`。在待核证据全部完成前，该命令应报告未通过。


## S04真实文献蒸馏实验

已基于故宫博物院S04《十二章》词条完成第一轮AI预审案例：15条候选、10个拟新增实体、12条拟新增关系。实验报告见 `processing/experiments/S04_case_report.md`；完整提示包、候选批次、证据锚点和关系映射见 `processing/experiments/S04_case_bundle.json`；交互式候选图谱见 `graphs/s04_candidate_preview.html`。

**审核边界：** 本轮候选状态为 `pending_human_review`，AI预审记录为 `ai_prechecked`，尚未获得人工终审。正式主图谱保持76个节点、104条关系；候选预览图为86个节点、116条关系。候选不得在人工批准前合并进正式数据表。
