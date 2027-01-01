# 653｜四份数字材料能作几组文字证据

2027-01-01 · WP-002P · GCA-281。续 [614](RESEARCH-NOTE-614-GCA-242-UNRECOVERED-DOUBT-MARKS.md)、[617](RESEARCH-NOTE-617-GCA-245-WANG-WEN-AND-FIVE-SOUNDS.md)、[651](RESEARCH-NOTE-651-GCA-279-BAOPING-GAP-AND-TWO-READINGS.md) 及[两种提取坐标的更正](GONGDU-S824-LOCATIONS-R1.md)。本次把宝屏一处查异扩到卷十连续27条。严格以简体字、异体字、条号、标点均照录为前提。

## 先划同一窗口

从祖脉的条号起，到生化关「不足月故也。」末点止。保留流连、暂时两个居中的组题。死亡类组题在开头之前，公笃曰在结尾之后，均不并进。按提取结果删行号和分隔符，仅连接行尾，未统一标点或删除正文空格。下表字数含标点。

|来源|当次检索行|提取行数|字符数|串接结果|
|---|---:|---:|---:|---|
|S-194 物理页[242](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=242>)、[251](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=251>)|5726–5959|234|7844|甲|
|[S-824](<https://www.scribd.com/document/935621865/公笃相法>) 总6123行|2104–2380|277|7836|乙|
|[S-845](<https://www.scribd.com/document/974044599/公笃相法>)|6144–6386|243|7844|甲|
|[S-846](<https://www.scribd.com/document/963753147/fs010504-公笃相法>)|6161–6403|243|7844|甲|

程序直接逐字比对甲组，再按三个组题位置与编号顺序切条。S-845 与 S-846 在此窗口还逐行吻合。S-194 比它们少九个行界，连接以后完全相同。乙比甲短八个字符只是长度净差，不能据此报告八处脱字。乙有阿拉伯编号，还有另写、少字、多字，见 [645](RESEARCH-NOTE-645-GCA-273-LIP-PARALLEL-READINGS.md) 与 [651](RESEARCH-NOTE-651-GCA-279-BAOPING-GAP-AND-TWO-READINGS.md)。完整文本不入仓。

此处可将甲组折作一种文字表现。不能从相同字串推定三者谁抄谁，也未证明乙来自独立刊本。S-001 是无可直接提取正文的页图，本次只按札记所列页面目核，不计入逐字相同的三份。

## 卷末收语另验

S-001 物251第26行末「说」，252首行「明」相接。S-194 物理页[251](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=251>)、[252](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=252>)、S-845 第6387–6391行、S-846 第6404–6408行同可检查。[S-824](<https://www.scribd.com/document/935621865/公笃相法>) 第2381–2386行，前面同样回数二十七，后半有望闻／里闻、探求／深求、原理／原人、利己／利已之异。首组依据见 [617](RESEARCH-NOTE-617-GCA-245-WANG-WEN-AND-FIVE-SOUNDS.md)，其余据本件存探、理、己。前表的同串结论止于T4，不外延至卷末或全书。

## 如何重跑

[程序](verify_gongdu_v10_cause_words.py) 默认核[27条表](GONGDU-V10-CAUSE-WORDS-R1.csv)及609行界表中的条名顺序。加 `--stdin` 输入四组临时原文，每行是来源数字、制表符、正文，按各自原顺序，不带检索号。输入已验证。分开「祖脉」为两行仍通过，S-845添一句号被拒，给 S-824 接回宝屏的外因句则报 T3。摘要用于检测输入变化，不据摘要判断版本年代。下接[654](RESEARCH-NOTE-654-GCA-282-V10-CAUSE-WORDS-AND-SCOPE.md)。

T 有界全文对读。H 刊本独立性未定。L 不涉及图位。C 先划界再计。E 无。
