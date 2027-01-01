# 516｜若要求时令相同、色词也相同，还剩多少处可对读

2027-01-01 · WP-002P · 接[166](RESEARCH-NOTE-166-THE-FOURTH-EARTH-MONTH-IN-A-SICHUAN-CALENDAR.md)、[168](RESEARCH-NOTE-168-TWO-STEP-READING-AND-FOUR-WHITE-COLOR-EXCEPTIONS.md)、[172](RESEARCH-NOTE-172-SEASONAL-ORDER-AND-THE-SUBJECT-OF-KE-IN-THREE-VOLUMES.md)、[514](RESEARCH-NOTE-514-V8-QINGZHONG-SEVEN-TOPICS-IN-THREE-SERIES.md)。卷八据 S-194 [190](https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=190)、[191](https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=191) 页图及 [S-524卷八下](https://www.quanxue.cn/qt_mingxiang/gongduxf/gongduxf18.html) 行5–16。卷十三据[既有125条分释](GONGDU-FIVE-ELEMENT-SEASONAL-CLAUSES-R1.csv)，本次重算，不作新见后卷原图。

![卷八第六七条与卷十三五形的五十格对读](../assets/research/gongdu-v8-v13-color-terms-r1.svg)

## 先按五行找候选，再核字

卷八第五章第六、第七条各有五个令色组合。卷十三按形、令、色三项索引。从125格中，每个组合先选同一时令、同一五行色类的五形共五格，得50格。土令按166，紫红归红，但字面仍写紫红。去掉「某形得」「某形以」及色、之色、气为本质等框架字，保留「青润浮腻」四字，不拆出两个候选。

第六条严格相合8处，为秋白莹5、冬黑润2、土黄明1。第七条合5处，为冬黄黯1、土青腻4。十个条件中，五个没有一格完全同词。这些格子共用25个色题，不能按50个相互独立的例证计票。

## 宽读会多出哪些格子

| 只增加这一项检索 | 比13多出的格子 | 为什么不能悄悄并入原字 |
|---|---|---|
| 夏红躁也查红燥 | 金、水、土三形 | 足旁与火旁在书内并见，详[185](RESEARCH-NOTE-185-TWO-YOU-WEI-CLAUSES-AT-THE-NOSE-AND-RED-VARIANTS.md) |
| 冬黄黯也查黄暗 | 火形一格 | 卷八列暗黯异名，卷十三题字仍各有其形 |
| 春青润允许更长色词以它起头 | 木形一格 | 会丢掉浮腻二字，属宽检索 |

三项都放开得18。三项独立开关的八种结果已复算。这只是列明放宽哪一种字面条件，并无证据把18解释为所有可能对读的上限。

## 选词改变了能看到的反例

仅按五行取候选，以卷十三分释时令一栏作比较，第六条25格都为相，第七条23格为囚，另两格为废。后者恰是木形与火形的春白莹。若加上完全同词的限制，13格分释均落在上述常见关系。但春令所忌是白惨，五个白莹全部落选，连两处例外也一起消失。故限制后的整齐不能证明已解决168的异读。夏白不属于本图十个候选，另两处旧异读仍在原表。

比较仅说明两个词表和分释的对应，不把相、囚翻译成卷八某种吉凶。火形黑润一格仍存第九条连文，金形黑润与黄黯按分释取字，未把配对先后当作施受顺序。

[复算及重绘](verify_gongdu_v8_v13_color_terms.py) 默认核对SVG与表，附加 `--write` 才重绘。原有 `verify_gongdu_seasonal_clauses.py` 同时通过。续见[517](RESEARCH-NOTE-517-SUMMER-RED-AND-WINTER-BLACK-MODIFIERS.md)。
