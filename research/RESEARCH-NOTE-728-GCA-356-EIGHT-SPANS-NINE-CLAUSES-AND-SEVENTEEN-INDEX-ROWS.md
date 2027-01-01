# 728｜八段、九条、十七个索引区间如何同居一张逐岁图

2027-01-01 · WP-002P · GCA-356。接 [72](RESEARCH-NOTE-072-GONGDU-99-AGE-INDEX-AND-RANK-GROUPS.md)、[575](RESEARCH-NOTE-575-GCA-223-AGE-EYE-ORDER-AND-GROUPS.md)、[727](RESEARCH-NOTE-727-GCA-355-RENZHONG-SHUIXING-AND-TWO-STOPS.md)。S-001 物7、288–291。S-194 物理页[7](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=7>)、[288](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=288>)、[289](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=289>)、[290](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=290>)、[291](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=291>) 行119–126、6830–6890。[S-234 下](<https://www.quanxue.cn/qt_mingxiang/gongduxf/gongduxf26.html>) 行72–86、[S-865](<https://nangwol.com/post/2893>) 行189–203。

![卷一段长、卷十二条号、统率与名义岁次](../assets/research/gongdu-v12-age-spans-r1.svg)

[17段及分界根据](GONGDU-V12-AGE-SPANS-R1.csv) · [99岁原索引](GONGDU-AGE-INDEX-R1.csv) · [复核和重绘](verify_gongdu_age_spans.py)

### 整段、条号、查找单位各数一次

卷一的八段参 [71](RESEARCH-NOTE-071-GONGDU-AGE-SHIFT-AND-OBSERVATION-TIMES.md)，按本轮古法句读累计，先不加定根数。卷十二第一条说两耳，第二条说额部前七年，第三条列司空、中正、印堂。后三者管辖到几岁，依后一个起点回推。第三条末没有原句“至三十岁止”。以第四条两眉三十一起为界，第三条占九个位置。故八段变九条，差的一条来自额部的七年与九年。各段长相合，不保证段名相同。

第三层沿用逐岁表。按同一统率名连续覆盖几岁计一段，九条分出 **2、2、3、1、2、2、2、2、1** 个区间。第九条将四正合记一行，书中列出八个正受岁，却没有划定子、卯、午、酉各自管哪六年。把最后一行平分为四行会多加一条规则。“十七”因此是索引的行数，不是作者宣布有十七个部位。

### 图中三种颜色的证据强度

- 深绿24格。原条中能把统率名系到具体岁次。含同名两岁和四正合列的岁次。山根、人中分别由同条的起岁名与前五年统率名对读。
- 杏色7格。天中、天庭各有一段但该条没有把主位特系到一岁。旧歌或卷一图可以单独查询，不把七格全当正受，也不把七格全当附带。
- 浅灰68格。已有明系岁次的区间里其余格子。包括文字只说“其余”的情形，不能据浅灰倒称原段逐岁点名。

同一深绿色还不能推出卷十三组次。例如36、58、64在卷十三均列第三组。末段四正岁与卷十三按支序推排的第一组对上，有一部分来自同一个支序假设，不可当作八份独立一致证据。

### 校验

新表给每条的 S-194 行号、分界根据及附带词组。两目条原文合写四个附带名，本表据 [575](RESEARCH-NOTE-575-GCA-223-AGE-EYE-ORDER-AND-GROUPS.md) 和秦校物18拆作两行。第七条“在虎耳”暂以虎耳索引。第九条“辰已”“末申”按原排留字。

运行 `python3 -B research/verify_gongdu_age_spans.py` 与既有逐岁表逐行核对，再比对图。加 `--write` 重绘。另在内存中试把16强标成该条明系、地阁换为70、司空段尾延至25，三处都应失败，实测均拒绝。检查只验证本索引的取证口径。

T 各层依次覆盖1至99，段数来源不同。H 第三条段末由后项回推，地支合列。L 不作实龄、方向与人生事件推算。C 待明列第三条段尾、末段各自主受范围的异本。E 无。

> 2027-01-01　[729 两目倍发与中岳遥应](RESEARCH-NOTE-729-GCA-357-EYE-LINKS-AND-NOSE-DELAY.md)、[730 虎耳归来的左右图证](RESEARCH-NOTE-730-GCA-358-HUER-GUILAI-AND-CHEEK-SIDES.md)。主位与显现处分读。物6八对字签以46、47定方向，58在疑左另有同条复述，68不补字。

> 2027-01-01　[731 地阁颂阁与后七年余位](RESEARCH-NOTE-731-GCA-359-CHIN-SEVEN-PLACES-AND-TWO-READINGS.md)、[732 两卷地支原字和拟读](RESEARCH-NOTE-732-GCA-360-BRANCH-GLYPHS-AND-CONDITIONAL-RESTORATION.md)。卷十二地阁71明列，颂阁70须借外围五格推得。物298原排辰戍丑末，物291辰已、末申，两末同指方能按缺支合校。
