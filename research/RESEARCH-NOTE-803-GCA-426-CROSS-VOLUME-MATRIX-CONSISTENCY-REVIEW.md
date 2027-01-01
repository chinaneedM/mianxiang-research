# 803｜44行跨卷关系矩阵与17行方向规范表交叉复核

2027-01-01 · GCA-426 · WP-002P第二轮字段验收。承 [798](RESEARCH-NOTE-798-GCA-422-CROSS-VOLUME-RELATION-DIRECTION-SCHEMA.md)、[799](RESEARCH-NOTE-799-GCA-423-CROSS-VOLUME-SEMANTIC-MATRIX-SCHEMA-UPDATE.md)、[800](RESEARCH-NOTE-800-GCA-423-VOLUME10-AGENT-PATIENT-DIRECTION-SCHEMA.md)、[801](RESEARCH-NOTE-801-GCA-424-VOLUME9-MULTIVARIABLE-RELATIONS-IN-CROSS-VOLUME-MATRIX.md)、[802](RESEARCH-NOTE-802-GCA-425-VOLUME10-GENERAL-TO-CASE-AUDIT.md)。

## 一、交叉复核对象

本轮将四类数据并列检查：
1. [GONGDU-CROSS-VOLUME-RELATION-SEMANTICS-R1.csv](GONGDU-CROSS-VOLUME-RELATION-SEMANTICS-R1.csv)：44行、14字段；
2. [GONGDU-CROSS-VOLUME-RELATION-DIRECTION-SCHEMA-R1.csv](GONGDU-CROSS-VOLUME-RELATION-DIRECTION-SCHEMA-R1.csv)：17行、13字段；
3. 卷十18条B—C—T详细施受关系表；
4. 卷十二五关系输出对照、卷十三两步五关系统一术语表。

## 二、远端数据结构结果

| 数据资产 | 记录数 | 本轮检查 |
|---|---:|---|
| 跨卷关系矩阵 | 44 | 卷八20、卷九5、卷十4、卷十二5、卷十三10 |
| 方向规范表 | 17 | 卷八3、卷九5、卷十2、卷十二5、卷十三2 |
| 卷十B—C—T细表 | 18 | D8六条、D9八条、C22四条 |
| 卷十二／卷十三输出对照 | 5 | 五种形音关系逐项对照 |
| 卷十三两步统一术语表 | 5 | 第一步I=F、第二步I=T |

所有已读取CSV均列数一致、无短行；卷九五组合度在矩阵与方向规范表中逐项对应。

## 三、五卷关键边界均保留

### 卷八
- 五形前五条的“最忌令／次忌令”作为原文输出；
- T克F、T生F只标记为五行推算边；
- Agent、Patient仍为未明写；
- 第六、七项明确为T—C规则，五组同气与五组克制分别保存。

### 卷九
- 五组两项合度逐条记录；
- Agent／Patient不适用，方向状态为非五行有向边；
- 未列的第六组色声合度不补写。

### 卷十
- 总则四行摘要与18条具体B—C—T案例分开；
- “相同相生”完整范围未穷举；
- 方向关系必要但非充分，Q色态和条目上下文不能省略。

### 卷十二
- 五种形音关系保留E/F施受方向；
- F克E输出“得／减”受V正／不正声音类别影响；
- 得减不与卷十三死废囚旺相互换。

### 卷十三
- 第一步参照对象I=F；
- 第二步参照对象I=T；
- “我生”第一步总说大吉、第二步大旺；
- 125段分释与卷末吐气类名分层保存。

## 四、校验脚本

新增 [verify_gongdu_cross_volume_relation_consistency.py](verify_gongdu_cross_volume_relation_consistency.py)，同时检查：
- 44行矩阵和五卷分组；
- 17行方向规范及卷九五组变量配对；
- 卷十18条详细案例清单；
- 卷十二五关系输出层；
- 卷十三两步I=F/T与“大吉／大旺”差异。

原 [verify_gongdu_cross_volume_semantic_matrix.py](verify_gongdu_cross_volume_semantic_matrix.py)继续检查44行矩阵内的卷八、卷九、卷十、卷十二、卷十三分组与关键未决状态。

本轮用远端数据读取结果复核：44/17/18/5/5各表数量正确；卷八最忌／次忌各5条；卷八第六、七项分别5条；卷九五组合度和17行方向规范的五组变量配对一致；卷十三参照对象只有F、T两类。

T 跨卷矩阵与方向规范表的字段结构、卷次分组及关键边界通过本轮远端复核。H 语义未决项仍按原状态保留，结构校验不等于原意定案。L 数据表行数不是现实样本数，也不代表预测效验。C 下一步核对各表的原文输出是否均与推算边分列，并形成WP-002P第二轮综合报告的最终验收清单。E 只有原文、方向、输出、版本、未决边界均可回溯时，才冻结矩阵R1候选。
