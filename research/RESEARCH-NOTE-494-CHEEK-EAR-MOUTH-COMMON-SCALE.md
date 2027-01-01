# 494｜耳、口、两颧三项能否从同一张表换算

2027-01-01 · WP-002P。S-194 [物140](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=140>)实图，提取3261–3278行，S-522 [卷七上](https://www.quanxue.cn/qt_mingxiang/gongduxf/gongduxf14.html)59–66行。接[393](RESEARCH-NOTE-393-GCA-067-CHEEKBONE-HEIGHT-AND-RELATIVE-POSITION.md)、[487](RESEARCH-NOTE-487-EAR-17-LABELS-AND-THREE-PERCENT.md)、[491](RESEARCH-NOTE-491-MOUTH-19-AND-EAR-WEIGHT-JOINT-TEST.md)。原页作“得百分之十分”。以下暂依百分取十份读，给两颧合项，不拆成每侧十分。

## 从固定分母放宽到任意统一换算

[录表](GONGDU-MEASUREMENT-WEIGHT-TRANSCRIPTION-R1.csv)中两耳、水星、两颧依次如下。原页与各法范围见[120](RESEARCH-NOTE-120-GONGDU-WEIGHTS-AND-PARTIAL-SUMS-IN-THE-338-PAGE-COPY.md)、[473](RESEARCH-NOTE-473-GCA-020-EYE-WEIGHTS-HEAD-AND-FACE-DENOMINATORS.md)。先保留491的宽松前提，两次“不过”可按上限读，两颧“得”仍是具体报数。

|卷十二口径|两耳 %|水星 %|两颧 %|
|---|---:|---:|---:|
|第四法按全身|2|4|6|
|第四法按头面70另归一|20/7|40/7|60/7|
|第五法面部|4|4|8|

第四法全身可满足耳口两个上限，却不能给出两颧10%。把第四法强行调到两颧10%，口便到20/3%。第五法同调，耳口都成5%。这和逐项改分母是两个问题。

还可不预设分母。设每个原分都乘同一个正数 k，甚至容许耳不超过3.5、口不超过4.5、颧至少9.5，恰逢半分时一律朝有利于相容的方向处理。

- 第四法由颧得 k ≥ 19/12，由口得 k ≤ 9/8，无交集。
- 第五法由颧得 k ≥ 19/16，由耳得 k ≤ 7/8，无交集。

所以单改统一分母或给整分附近留半分余量都不足。若把三句都当宽泛概数、容许各篇另计项目，或能找出另一张表，需另立假设。这里没有证明排印失误，也没有推断成书先后。运行 `python3 research/verify_gongdu_v7_forehead_cheek.py` 同查本札与493。

## 四段中三种不能并入分数的关系

1. 首段“强宾压主”同时写两颧大、中岳低小。末段“不辅”与“倍大”由或连接。倍大未说明比较宽度、高度、投影或体积，不能拿表中的两颧分除中岳分来解释。
2. 第二段分别以山林、边城、玉堂为上插所入。三个分句并列，未给连续经过三地的路径。卷五第16式玉堂云垒的横线也不能替代这三个去向。
3. 第三段另以眼角、法令为近处参照，延续[393](RESEARCH-NOTE-393-GCA-067-CHEEKBONE-HEIGHT-AND-RELATIVE-POSITION.md)。同页见右观、两观，后又见左颧、右颧。语境支持校读为颧，但保留排本原字。末段的平与女格高厚而平限定不同。

计量、相对位置和评价三层分别保留。没有转成个人分值，也不应用于亲属、职业、健康或行为判断。
