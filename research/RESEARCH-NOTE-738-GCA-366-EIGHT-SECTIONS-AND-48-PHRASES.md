# 738｜三组轻重能否只按组号读

2027-01-01 · WP-002P · GCA-366。接 [72](RESEARCH-NOTE-072-GONGDU-99-AGE-INDEX-AND-RANK-GROUPS.md)、[109](RESEARCH-NOTE-109-ERA-GROUP-TRANSFORMATION-SCOPE-AUDIT.md)、[121](RESEARCH-NOTE-121-GONGDU-ERA-PERMUTATIONS-AND-TIME-EXAMPLES-ORIGINAL-PAGES.md)、[575](RESEARCH-NOTE-575-GCA-223-AGE-EYE-ORDER-AND-GROUPS.md)、[737](RESEARCH-NOTE-737-GCA-365-BROW-TRANSITION-AND-RECOURSE.md)。S-001 物295–298。S-194 物理页[295](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=295>)、[296](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=296>)、[297](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=297>)、[298](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=298>)行6990–7050。[S-559](<https://www.quanxue.cn/qt_mingxiang/gongduxf/gongduxf27.html>)行52–64，[S-235](<https://nangwol.com/post/2894>)行108–120。只核陈氏用语，不把历史评语当作人群或个人结论。

![原段、组别和成对用词](../assets/research/gongdu-v13-group-wording-r1.svg)

[24行条件与评语摘词](GONGDU-V13-GROUP-WORDING-R1.csv) · [复核及重绘](verify_gongdu_group_wording.py) · [盛衰条款](GONGDU-ERA-GROUP-CLAUSES-R1.csv)

### 怎么取这48条

物296第一段末用“好、不好”概括前面三组。借此作图的分栏，保留各组实际用词。前三段原文先说不佳再说好，后五段次序相反。每组各取两组相连的条件与评语，省略主词、连接词及部分并列断语。地支只援引上列，没有写这六项，留在图外。此图不含时代换组。

图中“平稳”只摘两耳第二组有关运的词，原句另有“刑人丁”，不能据图概括为全句无不利。中岳第二与第三组也另有后句。需要引用断语时按表中行号回查。

### 同一横行，什么条件真正相同

|三组条件|行数|所在行|
|---|---:|---|
|三组逐字相同|5|两目好，承浆与归来各两行|
|只有两组相同|4|两眉不好、两目不好、中岳两行|
|三个都不同|7|两耳两行、南岳两行、两眉好、人中两行|

两目好的一行都是清润充聚，评语却从加倍、减等到平稳之小吉。不好的一行只有第一、三组是浊淡不足，第二组写浊浮不足。[S-187](<https://www.scribd.com/document/935621865/公笃相法>)行3679–3685和S-235行112也有淡、浮、淡之分。故不能把该行全当相同条件。两眉第二、第三组同写粗浓散乱，才适合追问同词之后为什么一处减等、一处加倍。南岳首末组把突、奇倒序，图中按字序保留差别，暂不推断形态一定不同。

### 跨段有两个相反的对照

1. **条件相同，评语改变。** 承浆与归来连着六次用丰隆宽突。对齐组号，三组评语摘词没有一组相同。尤其第三组一作平常、一作平稳。两词可能近义，表中仅断字面不同。保留部名、组次和语境才可还原原句。
2. **评语相同，条件改变。** 两目与归来三组的好评语逐位相同，所写条件却分别是清润充聚、丰隆宽突。不能据同一结果词把二者合为一种观察指标。

这两组对照足以说明只给组号无法复原原文。它们不能反过来证明三组之间没有轻重。耳段确有概括次序，两目确有同条件分三说，但从“倍、减等、小”到统一数值仍缺少共同基准和换算句。

### 可复核范围

`python3 research/verify_gongdu_group_wording.py` 复查段序、组序、同词关系、两组跨段对照及图表一致性。加 `--write` 重新制图。另加 `--texts 文件甲 文件乙` 可验两份自备原文。甲为S-194行6990–7050，每行十进制行号、空格、文字，保留跨页并行。乙为S-559行52–64正文，去行号。去空白、含标点，自一计两份各2059字位，仅451冢／塚、1317复／覆两异。逐项在甲中按原组号和先后定位，未以近义词代换。两份实测通过，试改淡浮、突奇次序、承浆第一组评语或南岳第三组行界均被拒。

T 记录48组对应。H 局部有次序，共用量尺待证。L 同字不保证同部位同形态。C 待逐项比较轻重的解释与异刊原字。E 无。

> 2027-01-01　[739 晋阳两次察变与相书注](RESEARCH-NOTE-739-GCA-367-JINYANG-IN-REN-LUN-AND-SHUO-YUAN.md)、[740 察盗两问与周谚的位置](RESEARCH-NOTE-740-GCA-368-THE-PROVERB-BEFORE-AND-AFTER-THE-DEATH.md)。《人伦大统赋》注兼收忧色和视端趋疾，陈氏只取前者。《御览》睫条把周谚列在事前，《治要》所见在事后。
