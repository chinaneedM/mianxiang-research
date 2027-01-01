# 800｜卷十18条B—C—T关系按GCA-422补齐施受字段，并修正方向校验器

2027-01-01 · GCA-423补充。承 [792](RESEARCH-NOTE-792-GCA-414-VOLUME10-NO-HARM-DIRECTIONAL-READING.md)、[793](RESEARCH-NOTE-793-GCA-414-VOLUME10-DIRECTED-RELATIONS-INSUFFICIENT-OUTCOME.md)、[798](RESEARCH-NOTE-798-GCA-422-CROSS-VOLUME-RELATION-DIRECTION-SCHEMA.md)、[799](RESEARCH-NOTE-799-GCA-423-CROSS-VOLUME-SEMANTIC-MATRIX-SCHEMA-UPDATE.md)。

## 一、按GCA-422将18条拆为两条独立关系边

新增 [GONGDU-V10-THREE-NODE-RELATION-SCHEMA-R1.csv](GONGDU-V10-THREE-NODE-RELATION-SCHEMA-R1.csv)，把D8六条、D9八条、C22四条逐项规范为：
- C—B：气色与部位的有向关系；
- C—T：气色与时令的有向关系；
- 每条边分别记录Agent、Patient、方向状态；
- I参照对象不适用，不虚构“我”；
- 原文时令范围、解析行、拆分说明和未纳入的色质条件保留。

“同”关系不强行指定单一施事者／受事者；生克关系才记录实际施受方向。

## 二、18条关系边的独立复核

按木火土金水相生次序重算，36条边（每条记录两条）全部与原表方向标签一致：
- D8冬青：C克B；T生C；
- D8冬黑：B克C；C与T同；
- D9春黑：C与T同之外的方向为C生T；
- D9秋黑：T生C；
- C22冬黄：C克B且C克T。

这里的关系标签是方向结构，不是充分结果公式。GCA-414已证明相同的两边关系仍可能因色态Q、部位语境和原文分支不同而出现不同结论，故不从36条边推导统一吉凶函数。

## 三、校验器修订

回查旧 verify_gongdu_v10_directed_relations.py 时发现两处实现问题：
1. 五行循环中相克的delta=2与delta=3曾将施受方向写反；
2. D9黑惨筛选字段应为 气色C，旧脚本使用 气色，会漏掉四季行。

现已修正相克方向，并使用正确字段名。新增 verify_gongdu_v10_relation_schema.py 检查规范化表的18条记录、两条边的Agent／Patient及方向状态，并确认I不适用时不虚填。

独立读取远端CSV复核结果：
- 原始表18条、规范化表18条，条目次序与解析行范围完全对齐；
- 36条Agent／Patient及方向状态全部一致；
- D9黑惨四季方向依次为C生T、C克T、T生C、同；
- D9春夏原文结论同组，秋冬原文结论同组。

## 四、仍然保留的限制

- D8黑色春令的原文结论此前标记待复核，不因方向表结构完整而补定。
- D9春夏、秋冬以及C22春夏秋为原文合并分支；拆成单令只是为了显式展示五行关系，不把它们误称为原文逐季分别断语。
- Q色态、轻重、浮枯、黯滞、润惨等细节尚未全部结构化；不得仅凭B—C—T两边关系推断结果。
- S-001原始扫描字节仍不可物化；本轮方向锚以S-194为主，不宣称完成S-001影像校勘。

T 卷十18条三变量关系已按GCA-422规范补齐施受字段，36条方向复核通过。H 有向关系仍不足以单独预测条内结果，色态Q及条目上下文不可省略。L 方向表不是统一吉凶公式。C 继续将卷八、十二、十三既有矩阵按同一字段规范回查，优先修正原文输出与推算关系混栏。E 所有跨卷表均明确I、Agent、Patient、方向状态、输出类型及证据限制后，再冻结统一矩阵R1候选。
