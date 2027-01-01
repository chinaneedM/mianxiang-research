# 504｜卷七110项编号条目怎样复核

2027-01-01 · WP-002P。承[214](RESEARCH-NOTE-214-GONGDU-VOLUME-SEVEN-SECTION-SPANS-AND-VIEW-GAP.md)。范围为旧表内的编号条目，物137–150。不是卷七全部段落数。[旧页次表](GONGDU-VOLUME-7-NUMBERED-CLAUSE-SPANS-R1.csv)记S-001-view178，本轮以S-194实图逐条另制分表，再比对旧表。本次未重新核对S-001原始文件的字节。

|分组|起止物页|项数|跨页项|分表|
|---|---|---:|---|---|
|K 口前段|137|5|无|[口](GONGDU-V7-MOUTH-19-R1.csv)|
|M 口后段|137–139|14|无|同上|
|F 发|141–142|16|11 浓发|[发](GONGDU-V7-HAIR-16-R1.csv)|
|P 人中|142–143|16|无|[人中](GONGDU-V7-RENZHONG-16-R1.csv)|
|T 齿|144–145|17|无|[齿](GONGDU-V7-TEETH-17-R1.csv)|
|H 髭|145–147|19|2 柔细，14 粗浓|[髭](GONGDU-V7-BEARD-19-R1.csv)|
|Z 足|148–149|15|无|[足](GONGDU-V7-FOOT-15-R1.csv)|
|N 项|149–150|8|2 短项|[项](GONGDU-V7-NECK-8-R1.csv)|

## 验证方式

在仓库根运行 `python3 -B research/verify_gongdu_v7_spans.py`。[脚本](verify_gongdu_v7_spans.py)调用[口篇程序](verify_gongdu_v7_mouth.py)，逐项核对标识、组别、组内顺序、起止页，再检查合表唯一性、全局顺序与四项跨页清单。合计110项，其中106项页内完成。按页逐项登记会出现114次，不能把四个续页再计一次。程序不识别书影，也不裁决题名疑字。

临时副本分别试改短项止页、发篇编号、足心痣题名、齿篇组名、髭篇末号、旧表人中序数。六次均被拒绝，改前改后净本均通过。没有把故障副本放入仓库。

[篇目表](GONGDU-VOLUME-7-SECTION-SPANS-R1.csv)另列卷七各篇。额、颧、舌、脐、肩等无编号篇未计入分母。髭篇目录末字与排本的区别见[499](RESEARCH-NOTE-499-BEARD-19-AND-FOUR-LOCATION-NAMES.md)。隐私身体篇只留目录边界。研究范围不延伸到个人命运判断。
