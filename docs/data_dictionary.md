# 数据字典

## entities.csv
- entity_id：稳定实体编号
- name：实体名称
- entity_type：实体类型
- category：分类标签
- period：时代或时间范围
- description：实体说明
- visual_form：视觉形态描述
- symbolic_meaning：象征解释
- source_ids：来源编号
- evidence_status：证据状态
- notes：异说、限制或补充信息

## relations.csv
- relation_id：关系编号
- source_entity_id：关系起点
- relation_type：关系类型
- target_entity_id：关系终点
- evidence_source_ids：证据来源编号
- statement：关系说明
- claim_type：史料/馆方事实、学术研究、项目分类或设计分析
- confidence：定性证据强度提示，不是统计概率
- notes：关系限制或核验说明

## sources.csv
登记来源编号、标题、作者/机构、年份、来源类型、出版信息、页码/网页位置、访问状态、URL和使用边界。

## configurations.csv
记录具体历史制度节点的上衣/下裳章数。明代洪武、永乐、嘉靖之间存在阶段性变化，不应将单一节点推广为全明代规则。
