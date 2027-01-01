# 527｜卷九纹名十二处订读与六个缺字位置

2027-01-01 · WP-002P。承[261](RESEARCH-NOTE-261-GONGDU-PAGES-193-194-AND-SECTION-BOUNDARY.md)。实见 S-194 物205–210页图。卷九[首轮笔记](GONGDU-VOLUME-9-STUDY-NOTE-001-FAMILY-WEALTH-AND-LINES.md)的十一组词本为待校记录。下表只改研究笔记，底本字不倒改。旧稿可查[订正前版本](https://github.com/chinaneedM/mianxiang-research/blob/db439b2d9351f23d42694526244ad93923e51441/research/GONGDU-VOLUME-9-STUDY-NOTE-001-FAMILY-WEALTH-AND-LINES.md)。

| 图说及物理页 | 旧记 | 公开本据读与位置 |
|---|---|---|
| 一 [205](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=205>) | 优月纹 | 偃月纹。额上二横下曲 |
| 二、三 [206](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=206>) | 朝委纹、罗睺纹 | 朝笏纹，首末重出。罗侯纹，左眉头。侯保留排字，不以星名规范化 |
| 七 [208](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=208>) | 三阳交关纹 | 三阳有交爻纹。后文断为名曰三阳／纹主，暂不造合称 |
| 八 [209](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=209>) | 腾蛇入门 | 腾蛇入口。下接复出，门与口牵涉具体位置 |
| 九 209 | 边隆纹、大阴鸦纹 | 边陲纹、大阴骘纹。前接鬓发处，后接元武外颧之间 |
| 十 [210](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=210>) | 印堂窗舟纹、小阴路纹 | 印堂覆舟纹、小阴骘纹。题在前页底，字在本页上半 |
| 十一 210 | 笋纹、履舟纹、六交纹 | 煞纹、覆舟纹、六爻纹。依次接三阳、口角、三阴 |

另补[物207](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=207>)悬针痕与悬针纹成对。第一段法命、第四段分犀及分尸、第五段被相、第十一段煞纹后驭字都仍待异刊。未重新提取 S-001。不把三处电子文本相同当作三种独立刊本。

## 少一个浅字会丢掉哪一层

S-194 物207第五段先列一条直纹，按深浅分为痕、纹，再分别沿用两名。S-186 在第二个“者为”前短一字，仍保留后文两种称呼，单看它只能看出两名，不能从句面恢复第二个判别条件。物208第七段末又由两对相反的形容词变成三字。两处均可用页图和 S-527 核对。深与浅仅是该处的对举，不能由此定出量值或给全书每一个“痕”强加深度。

| 相对 S-194 | 段号与段内位置，从1起 | 复核结果 |
|---|---|---|
| S-527 劝学 | 一99、182，八378 | 征作徵 |
| 同上 | 一320，十一311 | 复作覆 |
| S-186 法海 | 一331、五17、六236、七271、十142与192 | 分别短运、浅、贼、浅、诚、诚 |

从 S-194 本段删去全部运、浅、贼、诚，余下4148位与法海相等。三个深均保留。与[515](RESEARCH-NOTE-515-V8-SECOND-PASSAGE-MOU-AND-ZEI.md)、[526](RESEARCH-NOTE-526-V9-EIGHTEEN-SLEEP-HEADINGS-AND-OLDER-PARALLELS.md)相比，浅是这里另行检出的字。不能拿卷八所列字表作完备的补字规则。缺字环节与传播方向未明。

## 重做比较

取公开本提取行4842–4978至卷十题前，劝学216–247，法海252–283。保留首段“纹相图说”，第二到第十一段去各自红题。去网页标题符、行号与空白，保留原有标点、错疑字及异体。每份十一行，每段一行。第十正文从物210起。三份以 UTF-8 编码连接各行、不夹换行取摘要，原文不随库发布。

```sh
python3 research/verify_gongdu_v9_lines.py
python3 research/verify_gongdu_v9_lines.py 194.txt 527.txt 186.txt
```

[脚本](verify_gongdu_v9_lines.py)无参查结构，带三份输入查全部锚字、异位及全文摘要。本次两种均跑过，4154、4154、4148位，前两份五个替换，第三份六个缺位。另在副本分别补浅、换壽、改徵、井印改井字、分犀改分尸，五次均被拒绝。页界、词义及字形仍需人工检查。

> 2027-01-01　[701 覆舟口与纹及睡时开合](RESEARCH-NOTE-701-GCA-329-CHUIHUO-FUZHOU-AND-SLEEP.md)、[702 分犀与分尸及井灶例外](RESEARCH-NOTE-702-GCA-330-FENXI-FENSHI-AND-JINGZAO.md)。实看物204、207、210，补[四品与前卷对读](GONGDU-V12-MOUTH-LINE-CONTROLS-R1.csv)。估、犀均保留。
