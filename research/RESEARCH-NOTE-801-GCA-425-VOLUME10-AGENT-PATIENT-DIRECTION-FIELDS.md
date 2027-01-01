# 801｜卷十18个B-C-T组合补齐施事者与受事者：两条关系边分别记录

2027-01-01 · GCA-425 · WP-002P跨卷矩阵校验。承 [792](RESEARCH-NOTE-792-GCA-414-VOLUME10-NO-HARM-DIRECTIONAL-READING.md)、[795](RESEARCH-NOTE-795-GCA-417-VOLUME10-PAGES242-251-IMAGE-COVERAGE.md)、[798](RESEARCH-NOTE-798-GCA-422-CROSS-VOLUME-RELATION-DIRECTION-SCHEMA.md)、[799](RESEARCH-NOTE-799-GCA-423-CROSS-VOLUME-SEMANTIC-MATRIX-SCHEMA-UPDATE.md)、[800](RESEARCH-NOTE-800-GCA-424-VOLUME9-COMPOSITE-RELATIONS-IN-CROSS-VOLUME-MATRIX.md)。

## 一、将每个三变量例拆成两条关系边

卷十B-C-T模型中：
- B＝部位五行；
- C＝气色五行；
- T＝时令五行。

同一条观察至少要分别记录：
1. C与B的关系；
2. C与T的关系。

因此，仅写“色对部克／色对令生”仍不够。每条关系必须另列施事者Agent与受事者Patient。若为同气，则不虚填单向施受。

本轮扩展 [GONGDU-V10-THREE-NODE-DIRECTED-RELATIONS-R1.csv](GONGDU-V10-THREE-NODE-DIRECTED-RELATIONS-R1.csv)，新增：
- C-B施事者；
- C-B受事者；
- C-T施事者；
- C-T受事者；
- 方向状态。

## 二、18条关系边的记录规则

| 关系标签 | Agent | Patient |
|---|---|---|
| C克B／C生B | C | B |
| B克C／B生C | B | C |
| C克T／C生T | C | T |
| T克C／T生C | T | C |
| 同 | 不适用（同气） | 不适用（同气） |

D8、D9、C22共18个季节组合继续按原文范围分组：
- D8六条：冬、春、夏、秋等分支；
- D9八条：黄黯与黑惨分支；
- C22四条：春夏秋合说、冬令另说。

C22春夏秋逐季拆分仍只是关系结构分析，不把原文合说句拆成三条独立判语；D9春夏、秋冬两组也保留原文合说范围。

## 三、独立校验

更新 [verify_gongdu_v10_directed_relations.py](verify_gongdu_v10_directed_relations.py)，按木火土金水循环复算：
- 18条关系记录数量；
- D8 6、D9 8、C22 4；
- C-B与C-T有向关系；
- 每条Agent／Patient与关系方向一致；
- D9黑惨四季方向组；
- D8夏青C生T（木气受泄）与秋青T克C（金令克木）两条新增分支。

本轮远端表结构复核：18条方向标签均能由五行循环重算；两条边的Agent／Patient字段与方向相符。

## 四、跨卷矩阵的对应

GCA-423的44行跨卷矩阵仍只保存卷十总则层的四类关系条件；本表保存D8、D9、C22的18个实例分支。二者层级不同：
- 总则矩阵：概括双克、单克及无害范围；
- 18例方向表：保留具体部位、气色、时令、原文分支和两个有向边。

不可把18条实例直接替代总则，也不能将总则的“相同相生”套回每条实例而忽略色态Q。

T 卷十18个B-C-T组合现均有两条关系边及Agent／Patient字段。H “相同相生”的完整范围仍未穷举。L 同气不虚构单向施受；合说季节不拆成独立判语。C 将18例方向表与44行跨卷矩阵交叉核对。E 18例方向表与矩阵字段一致、无缺失或错误方向后，冻结卷十R1方向数据。
