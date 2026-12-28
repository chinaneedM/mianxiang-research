# 研究札记 053｜清江书堂十二卷本的馆藏号、图像清单与眉相图

> 2026-12-28 续核见 [061 安永本与藏书编号](../research/RESEARCH-NOTE-061-JAPANESE-AND-QING-EDITION-IDENTIFIERS.md)。

> 2026-12-28 补校见 [058 万历十卷与十二卷](../research/RESEARCH-NOTE-058-WANLI-IMPRINTS-AND-VOLUME-TITLES.md)。

2026-12-28 · WP-002P · GCA-001 · [四册画幅清单](NAJ-305-0290-CANVASES.csv) · [六卷本页表](NLC-18794-PAGE-INDEX.csv)

**十二卷本有一幅可以落实到馆藏号的书影。** 它与中国国家图书馆六卷本扫描第 7 页的人物、题签和下栏篇序相合，头盔、须发与飘带刻法有别。两本共用图文题材的证据，比仅凭同题判断强。现有材料还无法确定谁据谁翻刻，更不能用它补配六卷本所缺的卷首。

## 一、书目与刊年

| 可查出处 | 字段或图注 | 能确认的范围 |
|---|---|---|
| 日本国立公文书馆 [S-130](https://www.digital.archives.go.jp/file/en/1076361) | 305-0290，陆位崇编，十二卷四册，昌平坂学问所旧藏。刊本字段含明万暦、130000、清江書堂 | 有明确馆藏对象。仅凭编码不猜月日 |
| 高山節也编[《國立公文書館內閣文庫『林家書目』漢籍對照表並書誌》](https://www.nishogakusha-u.ac.jp/eastasia/pdf/book-hayashi.pdf#page=73)，2012，印页 80，子部五行類 2 第 25 条，S-148 | 人相編、4、唐、新刊圖像人相編、4、萬曆13刊、昌、305.290、子／術數 | 点分与连字符号可对应。凡例 PDF 12 印页 13 释「昌」指昌平坂学问所。「唐」为唐本分类，不能作唐代年代 |
| Lucille Chia，[Mediaevalia 41 (2020)](https://doi.org/10.1353/mdi.2020.0005)，[页 143 图 3b 及图注](https://www.academia.edu/123633848/Printing_and_Publishing_in_East_Asia_through_circa_1600_An_Extremely_Brief_Survey)，S-149 | 图注列 1585、Qingjiang shutang、Naikaku bunko 305 函 290 號 | 书影与函号、刊者同见。书影为论文转印，未见此书刊记原叶 |

目录层据此记 **明万历十三年（1585）刊**。三个入口指一个藏本，未证明三项判断来自彼此独立的刊年证据。1585 早于十卷本 06591 的著录刊年 1587。谁先编成、是否递相增补，须另查原序、牌记、卷题和篇次。

## 二、哪几幅属于分册

从 [Japan Search](https://jpsearch.go.jp/api/item/search/jps-cross?keyword=新刊図像人相編) 以馆名、题名与请号互核。每册第一幅起算为 1。下表给各册请求号的末四位和画幅编号首尾，完整请求号前缀为 305-0290。CSV 的 position 是扫描顺序，不是书内叶码。

| 册及馆方入口 | IIIF 清单 | 幅数 | 起讫标签 |
|---|---|---:|---|
| [0001](https://www.digital.archives.go.jp/item/4772324) | [4772324](https://www.digital.archives.go.jp/api/iiif/4772324/manifest.json) | 92 | C103075475800–C103075484900 |
| [0002](https://www.digital.archives.go.jp/item/4772325) | [4772325](https://www.digital.archives.go.jp/api/iiif/4772325/manifest.json) | 63 | C103075485000–C103075491200 |
| [0003](https://www.digital.archives.go.jp/item/4772326) | [4772326](https://www.digital.archives.go.jp/api/iiif/4772326/manifest.json) | 112 | C103075491300–C103075502400 |
| [0004](https://www.digital.archives.go.jp/item/4772327) | [4772327](https://www.digital.archives.go.jp/api/iiif/4772327/manifest.json) | 70 | C103075502500–C103075509400 |

四册合计 337 幅，清单标注每幅 5900 × 4000。另有[总记录](https://www.digital.archives.go.jp/api/iiif/1076361/manifest.json)的一幅 C103075475700，单列，不作分册第 1 幅。CSV 逐条保留画幅标签、底图文件名及尺寸，可按清单中的 sequences[0].canvases 顺序回查。**此次可以读取清单，馆方阅览器的图像请求返回 HTTP 403**。未读到的图像不判为空白或缺叶。纸本四册如何分十二卷、程敏政序的位置、十三部位图和流年图的确切幅号都待原图。

## 三、同一题材，是否同版

对比 S-149 [图 3b](https://figures.academia-assets.com/118019867/figure_003.jpg) 与 S-132 [六卷本 PDF 7](https://upload.wikimedia.org/wikipedia/commons/6/68/NLC892-411999031500-74336_新刊圖像人相編.pdf#page=7)。按读者视角写左右。六卷本推排为卷一 12b／13a，十二卷本暂不移植此叶码。

| 项目 | 十二卷本的刊物书影 | 六卷本原扫描 |
|---|---|---|
| 右半上图 | 正面男子，左右竖题可读「眉稜高起」「性勇好非」，衣领交叠 | 同向、同题。胡须、衣褶、发际的刻线不尽同 |
| 左半上图 | 披甲人物，两手在胸前相合，两侧飘带向上卷，右题「眉毛旋生」 | 武人及题签同位。盔顶装饰轮廓、飘带回卷及双手线条有差别 |
| 右半下栏 | 眉相正文和双行注，下栏与上图分区，稜高起句起字以清晰图再校 | 大字可读「骨稜高起性勇好為非」。图题的「眉」与正文的「骨」、图题省去的「為」分别记录 |
| 左半下栏 | 可见「論曰運限者兩眉管四年」等字 | 同段处在左下，末有年龄字样。图下接运限论不等于上图是一张年龄分区图 |

上图构图和下栏次序同时对应，支持对同一段作平行校读。若主张使用同块书版，还须比对版框、版心、缺笔、断线、文字行款与可能的挖改。刊物缩印、黑白阈值和透印对细线影响较大，当前不以线条差异单独判定翻刻方向。

## 四、识典的图能用到哪一层

[NA09049 卷一](https://www.shidianguji.com/book/NA09049/chapter/1m5wvxtrpg1f6)（S-131）图文分开取证。该页面可见题为「十三部位總要圖」的单脸图，正中可追读天中、天庭、司空、中正、印堂。侧额密签未达到逐字校定条件。迁移诗附近另有两人上图，与第 4 页六卷本的官禄、福德两人构图可对看。页面排图顺序没有提供馆方画幅号，不能据插图在文字前后的位置反推原叶。

「二曰眉为保寿官」后数字文本检得「骨棱高起性勇好为非」。六卷本同页既刻眉又刻骨，提醒校者先分图与正文，再判断异文。平台文本、平台插图、刊物书影和馆方分册清单，只有找到可复核的同页细节和来源链后才可归并。

见[052 缺页与原叶](RESEARCH-NOTE-052-NLC-18794-FOLIOS-AND-GAPS.md)及[054 迁移与六府](RESEARCH-NOTE-054-MIGRATION-PALACE-SIX-RESIDENCES-AND-SHANLIN.md)。
