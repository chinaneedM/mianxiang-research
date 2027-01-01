# 575｜第6页能读出哪个“太”更靠鼻侧吗

2027-01-01 · WP-002P · GCA-223。续[72](RESEARCH-NOTE-072-GONGDU-99-AGE-INDEX-AND-RANK-GROUPS.md)、[221](RESEARCH-NOTE-221-GONGDU-PURPOSE-SPECIFIC-YIN-YANG-AXES-AND-NAMING-LEVELS.md)、[269](RESEARCH-NOTE-269-GONGDU-AGE-EAR-FOREHEAD-CHIN-CHART-VERSUS-THREE-LISTS.md)、[539](RESEARCH-NOTE-539-GCA-209-HENGZHEN-LEFT-RIGHT-AND-THE-EYE-PASS.md)、[573](RESEARCH-NOTE-573-GCA-223-SANYANG-AXES-AND-JIAOMU.md)。本轮按S-194公开排本另做[六行校表](GONGDU-EYE-AGE-PLACEMENT-R1.csv)，不把新读图签填入旧文件的实测坐标栏。

![位置用法和流年图排字](../assets/research/gongdu-sanyang-sanyin-locations-r1.svg)

## 可以定的是运限图的排字方向

S-194 物理页[6](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=6>)、[10](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=10>)。先认印堂与山根的中线，两边分别从鼻侧向外看。画面右边依次太阳、中阳、少阳，画面左边依次太阴、中阴、少阴。两侧都在眼形上方。字旁蓝数逐对为35、36，37、38，39、40。第九条运限用左阳右阴，若以图中人的左右读，恰与本图相合。气色用的上阳下阴不能解释同图的两组字为什么都在上面。

S-194 物理页[118](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=118>)、[125](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=125>)的角目与眉相第六现在有可比较的方向。太阳靠鼻侧，中阳比太阳靠外，能解释作者为什么以大眼角上方为两者之间的位置线索。这一解释以角目沿用流年图的排列为条件。图上没有标那个锐角的顶点，也没有三条皮肤边界。**排序可核，跨篇定位仍有条件。** 若发现专画角目的图，先以专图检验。旧[573](RESEARCH-NOTE-573-GCA-223-SANYANG-AXES-AND-JIAOMU.md)中“本条未说”的限定仍成立。

## 比较同一批数字的三种次序

| 依据 | 实际排列 | 与图的关系 |
|---|---|---|
| S-146 秦校卷一[物17](<https://upload.wikimedia.org/wikipedia/commons/a/a0/NLC416-12jh002690-44091_麻衣相法_第1卷.pdf#page=17>)、[物18](<https://upload.wikimedia.org/wikipedia/commons/a/a0/NLC416-12jh002690-44091_麻衣相法_第1卷.pdf#page=18>)《流年运气部位歌》 | 35–40按太、中、少逐对先阳后阴，前接彩霞，后接山根 | 六组数名都对得上。顺岁读会在两侧交替，不是从纸左向纸右直读 |
| S-194 物理页[289](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=289>)、[290](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=290>)第五条 | 前三年以36太阴统率，后三年以38中阴统率 | 每段包括两侧字签。首尾两名仍是35太阳、40少阴 |
| S-194 物理页[296](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=296>)、[297](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=297>)第四条 | 原列第一组37、38，第二组35、39，第三组36、40 | 第一组跨两侧，另两组各自同侧而隔开中间一签。此处保留原列，不把后面另述的逆用次序倒填 |

以36一项作反查。它在卷十二是前三年统率，卷十三是第三组的一员。若拿三组直接替代两段，同一个数字就被给了两个不同的层级。卷十三的“第一组”不能解作第一个年龄段。

## 验证范围

从仓库根运行 `python3 research/verify_gongdu_eye_age_placement.py`。以六条转录比秦校歌名、既有[岁次索引](GONGDU-AGE-INDEX-R1.csv)及示意图下排文字横序。试改首行纸侧、顺序、图名、数字、歌名、统率、组号，七次均被拒。校验只查人工录入后的相互一致性，无法代替识字。纸左、纸右均指读者所见。

T 新核图歌与两种分组，H 不能由同数同名推定翻刻，L 图签顺序可定，C 名次、组别、统率分存，E 无。岁次限作原书索引。

> 2027-01-01　[727 人中运与水星运的断句](RESEARCH-NOTE-727-GCA-355-RENZHONG-SHUIXING-AND-TWO-STOPS.md)、[728 八段九条十七区间对照图](RESEARCH-NOTE-728-GCA-356-EIGHT-SPANS-NINE-CLAUSES-AND-SEVENTEEN-INDEX-ROWS.md)。卷一人中、水星两处重断。卷一八段、卷十二九条与十七个索引区间对齐，卷十二单指水星为六十，不能由段长推移单岁。

> 2027-01-01　[729 两目倍发与中岳遥应](RESEARCH-NOTE-729-GCA-357-EYE-LINKS-AND-NOSE-DELAY.md)、[730 虎耳归来的左右图证](RESEARCH-NOTE-730-GCA-358-HUER-GUILAI-AND-CHEEK-SIDES.md)。主位与显现处分读。物6八对字签以46、47定方向，58在疑左另有同条复述，68不补字。

> 2027-01-01　[737 眉段衰世与提前异读](RESEARCH-NOTE-737-GCA-365-BROW-TRANSITION-AND-RECOURSE.md)、[738 八段四十八条条件对照图](RESEARCH-NOTE-738-GCA-366-EIGHT-SECTIONS-AND-48-PHRASES.md)。S-187另作如在、衰世、提前。八段十六行中五行三组同词。两目与归来好评语同序，承浆与归来同词异评。
