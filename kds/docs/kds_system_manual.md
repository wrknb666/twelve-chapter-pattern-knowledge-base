# 十二章纹知识蒸馏系统（KDS）使用手册

## 1. 系统定位

本系统围绕中国古代冕服十二章纹知识库运行，目标是把文献、馆藏资料和研究成果转化为可追溯的知识陈述、知识实体与关系网络。

系统采用“AI 做语义、人做核验、脚本做机械”的分工：
- AI：阅读来源、提出候选知识元、生成关系候选、归纳视觉与设计线索。
- 人工：核对原文、判断陈述范围、审定关系和异说。
- Python：检查数据结构、引用编号、实体端点、配置数值，生成索引统计和图谱文件。

系统不自动把 AI 输出写入正式知识库，也不把图谱连线等同于历史事实。

## 2. 环境

- Python 3.10 或更高版本。
- 仅使用 Python 标准库，无需安装第三方依赖。
- 不要求 API Key。AI 阅读步骤通过复制提示包到用户选择的模型中完成，模型供应商不限。

## 3. 快速开始

在仓库根目录运行：

```bash
python -m kds stats
python -m kds validate
python -m unittest discover -s tests -v
python -m kds graph
```

执行图谱命令后生成：
- graphs/graph.json：机器可读的节点与关系数据。
- graphs/graph.html：自包含交互式图谱页面，无需外部 JavaScript 库。

## 4. 文献蒸馏流程

### 第一步：准备来源文本

确认该文献允许用于个人研究处理。将已获得的文本保存为 UTF-8 TXT 或 Markdown 文件。不要把受版权保护的全文未经许可上传到公开仓库。

### 第二步：生成 AI 提示包

示例以 S04（故宫博物院“十二章”词条）为来源编号：

```bash
python -m kds prepare --source-id S04 --input ./source.txt --output ./processing/inbox/S04_prompt.md
```

系统会把来源元数据和文本装入提示包。若原文没有页码或段落定位，AI 不得猜测。

### 第三步：使用 AI 提取候选

将提示包交给任意 AI 模型，要求严格按 kds/schemas/distillation_batch.schema.json 输出 JSON。每条候选必须包含：
- 实体类型与名称；
- 一条范围明确的知识陈述；
- 原文定位；
- 原文逐字引句；
- 陈述类别；
- 必要的异说和限制。

### 第四步：导入候选池

把 AI 输出保存为 batch.json：

```bash
python -m kds import-batch --input ./batch.json
```

候选写入 processing/candidates.jsonl，状态统一为 pending_human_review。正式实体和关系表不会被自动修改。

### 第五步：人工审核

按 kds/prompts/review_claim.md 检查原文、定位、陈述范围和关系方向，然后记录：

```bash
python -m kds review --candidate-id CAND-S04-001 --decision approved --reviewer 人工审核者 --note "原文与页码已核对"
```

decision 可选 approved、rejected、needs_revision。审核日志只记录决定；维护者仍需人工将通过的内容合并到正式数据表。

## 5. 证据模型

data/claims.csv 将现有 104 条关系陈述登记为可审阅 claim。data/evidence.csv 按“claim—source”组合展开来源记录。

首次导入时，现有关系表只提供来源编号，没有为每条陈述提供逐字引文和精确页码/行号。因此，274 条证据记录初始状态为 pending_locator_review，而不是 verified。这是有意保留的证据缺口，不是系统故障。

补齐原文位置、逐字引句、claim_scope、independence_group 并经人工审核后，才能把 evidence 记录标记为 verified。运行严格门禁：

```bash
python -m kds validate --strict-evidence
```

在待核证据未处理完之前，该命令预期不会通过。

## 6. 数据校验与图谱

```bash
python -m kds validate
python -m kds graph
```

普通校验检查：
- 来源、实体、关系 ID 是否唯一；
- 关系两端实体是否存在；
- 实体、关系、配置和 claim 的来源编号是否存在；
- 明代与清代配置记录的衣裳章数合计是否为 12；
- claims.csv 是否与 relations.csv 一一对应；
- evidence.csv 是否引用有效 claim 和 source；
- 已标记 verified 的证据是否具有原文定位和引文。

图谱页面可搜索实体、按实体类型筛选、点击节点查看说明和关联关系。图谱中所有关系边默认显示审核状态，不会把待核边伪装为已证实关系。

## 7. 现有知识库边界

当前基础数据规模为 16 个来源、76 个实体、104 条关系、5 条历史配置记录。新增 claims/evidence 是对现有关系记录的审核化整理，不增加历史事实数量。

本系统当前没有直接调用外部大模型 API；它提供模型无关的提示包、JSON 导入和人工审核流程。后续可增加可选 API 适配器，但不得绕过证据审核门禁。
