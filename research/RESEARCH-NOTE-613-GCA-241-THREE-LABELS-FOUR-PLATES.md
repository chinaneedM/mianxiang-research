# 613｜天真、命宫、三阴能否从别图移入疾厄图

2027-01-01 · WP-002P · GCA-241。接 [84](RESEARCH-NOTE-084-GONGDU-CHART-241-AND-TAIYANG.md)、[126](RESEARCH-NOTE-126-GONGDU-CORRECTION-AND-RELATION-WORDS-ORIGINAL-PAGE-AUDIT.md)、[300](RESEARCH-NOTE-300-THREE-YANG-THREE-YIN-LOCATION-AND-COLOUR-SCOPE.md)、[548](RESEARCH-NOTE-548-GCA-211-WANGGONG-MINGGONG-AND-HOUWEI.md)。S-194 物理页[177](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=177>)、[239](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=239>)、[241](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=241>)、[253](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=253>)。复用既有四张图签坐标表。读者左右，字心为近似值。

![四幅图的局部题签位置](../assets/research/gongdu-v10-three-labels-r1.svg)

## 哪些是名称证据，哪些是位置证据

[十二格复核表](GONGDU-V10-THREE-LABELS-R1.csv)按完整签名查全部145处题字，零值表示现有题签表里无独签。图只画一个局部窗口，四栏各自平移至印堂或元首字心，未缩放校脸。S-194 物理页[245](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=245>)、[246](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=246>)、[247](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=247>)、[248](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=248>)、[255](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=255>)可接分条。

| 疾厄分条 | 177 | 239 | 241 | 253 | 能从别图确定什么 |
|---|---|---|---|---|---|
| D10 天真 | 0 | 2 | 0 | 0 | 239双题与枢、机分列，图左低12 pt，图右低12.75 pt；上排读字仍有疑 |
| D11 命宫 | 1 | 0 | 0 | 0 | 177在印堂下28 pt，年寿上29 pt。246用的是印堂与山根两个界标，不能用年寿取代山根 |
| L5 三阴 | 2 | 0 | 0 | 2 | 在177、253都成对。后一图还有屏藩双签，说明同幅可以分题 |

机枢在247从两目整体立说，天真在245涉及瞳人。即使大处包含小处，也不能据此把241的两个单字再计成两个天真。三阴在248另称卧蚕，177另有暂读蚕囊的题字，不能据一个蚕字合并。三名均保留文字索引，不往241添上推拟坐标。

## 为什么只看高度会误判

以两签平均纵坐标减去该图印堂或元首的纵坐标，177三阴约低48 pt，253约低48.1 pt。这个相似性足以提出一个检验。若画工只是把同一图作平移和统一缩放，任意两组横向间距之比应当不变。

| 物理页 | 三阴横距 | 命门横距 | 三阴／命门 |
|---|---:|---:|---:|
| 177 | 301 − 212 = 89 | 349 − 164 = 185 | 48.1% |
| 253 | 280.25 − 232 = 48.25 | 346.5 − 166.5 = 180 | 26.8% |

按命门缩放，253的三阴横距应约86.6 pt，实记约48.3 pt。另作一次敏感性检验，假设每个横坐标可偏2 pt，取最利于接近的方向。177下界为85/189，约45.0%，253上界为52.25/176，约29.7%，仍不重叠。2 pt 是人为设定的试验量，未测出实际读点误差。此检验只排除这两对字心可由同一比例直接移置，未排除同一人物线稿上重新排字。题签发生移动也不能证明陈氏改动了三阴的身体范围。

[复算和出图脚本](verify_gongdu_v10_three_labels.py)默认比对四表、27条、十二格与图文件。加 `--write` 重建两份派生件。试将241的机改挂D10、177命宫改命官、253左三阴移位、239右天真改机，四次均被拒。源表见[177](GONGDU-177-LABELS-R1.csv)、[239](GONGDU-239-LABELS-R1.csv)、[241](GONGDU-241-LABELS-R1.csv)、[253](GONGDU-253-LABELS-R1.csv)。
