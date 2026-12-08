# KDS 数据模型与审核边界

## 1. 正式知识库

正式数据仍以现有 CSV 为主：
- data/sources.csv：来源登记。
- data/entities.csv：稳定实体。
- data/relations.csv：关系三元组。
- data/configurations.csv：历代衣裳章数配置。

KDS 不替换这些文件，也不重新解释既有历史内容。

## 2. 新增审核层

### claims.csv

一条 claim 对应现有 relations.csv 中的一条关系陈述，字段：
- claim_id：系统内 claim ID。
- relation_id：对应的正式关系 ID。
- subject_id / predicate / object_id：关系三元组。
- claim_text：原关系陈述文本。
- claim_type：原关系类别。
- source_ids：来源编号。
- review_status：初始为 pending_review。
- origin：标记为 legacy_relation_export。
- review_note：解释其待核状态。

这些 claim 是已有关系的审核工作项，不是新增的 104 条独立历史事实。

### evidence.csv

一行代表一个 claim 与一个来源的对应关系，字段：
- evidence_id：证据记录 ID。
- claim_id：对应陈述。
- source_id：来源编号。
- source_span：精确页码、段落、行号或网页小节。
- original_quote：原文逐字引句。
- claim_scope：证据能够支持的范围。
- independence_group：来源独立性分组。
- review_status：审核状态。
- accessed_date：网页访问日期。
- review_note：核验备注。

现有关系表只记录来源编号，因此首次生成的 evidence 行不填造原文和页码，统一为 pending_locator_review。

## 3. 证据状态

- pending_locator_review：缺少精确定位或逐字引句，尚未完成核验。
- verified：原文定位、引句、陈述范围和来源独立性均已人工核对。
- insufficient：来源存在，但不足以支持当前陈述。
- conflict：来源之间存在未解决冲突。

禁止仅凭来源数量、关键词相似或 AI 自信程度提升证据状态。

## 4. 关系类别

系统沿用现有关系类型，并按用途区分：
- 项目分类：归类于。
- 解释性关系：象征/寓意。
- 设计分析：视觉转译方向、方法依据。
- 来源指针：证据关联、阶段证据。
- 历史制度：历史应用阶段、衣章数配置、裳章数配置及服饰分配关系。
- 研究综合：阶段比较/演变线索。
- 争议处理：争议证据。

“证据关联”仅表示数据中登记了来源，不等于该来源已经证明陈述。现代设计分析也不得标注为古代历史事实。

## 5. 人机职责

AI 只能提出候选、辅助规范化和提示可能关系；人工对原文和关系作最终判断。脚本只检查格式、编号、端点、字段与图谱生成，不负责裁决历史解释。
