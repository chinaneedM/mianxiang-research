# 研究札记 335｜同页两条玉柱能否接起来

2026-12-30 · WP-002P。图为本次按原文制作的对照图，不是古籍原图、人体测量或正式教学底板。

![天柱与玉柱的十五条文字对照](PILLAR-PASSAGES-R1.svg)

[十五条逐项数据](PILLAR-PASSAGES-R1.csv) · [检验程序与制图代码](verify_pillar_passages.py)

## 一、哪一页足以支持完整说法

如果图例要写“山根上贯印堂而入百会”，可直接取[物 172 浙江段](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=172>)。请逐字核原页，图例用的是压缩表述。[物 175](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=175>)同样搜得到这三个词，却分属廿一和廿三。前者明确从印堂说到百会，后者从山根说到印堂，所处条目不同。

图中甲组只选能确定起止的五个片段。[物 170 山东](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=170>)另有分等句和省主语现象，刻意留在[札记 325](RESEARCH-NOTE-325-GONGDU-TIANZHU-YUZHU-FRONT-BACK-AND-TWO-PILLARS.md)细读，不进入同句检验。空白表示本句没有写到，不表示作者否认其存在。

## 二、把错误的拼法也做一次

四条短句拆成两组。只要求“上句末词等于下句首词”，A1、A2 分别都能与 A3、A4 相接，共四组。要求同一页还有 A1 接 A3 一组。再要求同一段落，四组都排除。A5 原句包含三处，无须相接。

这项反例说明，只保存书名、页码和部位，仍会产生看似连贯的误引。后续条目应至少保存篇题或条次，并用原句复核。四种拼法重现了 A5 的词序，不代表书中另有四次完整叙述。

## 三、乙丙两组怎样使用

- 乙组见[双柱诗](RESEARCH-NOTE-332-LONGJIAO-SHUANGZHU-AND-YULOU-THREE-VERSE-PAIRS.md)、[金神与金城](RESEARCH-NOTE-329-JINSHEN-JINCHENG-AND-THE-FIVE-PILLARS-OF-THE-FOREHEAD.md)、[吴缉校刻本](RESEARCH-NOTE-334-HUIGU-JISHUO-VOLUME-SEVEN-PRINT-VERSUS-TRANSCRIPTION.md)。两根属于第五式明说的数量。双柱诗的“如”引入比较，五柱骨的“一曰”给出别名。数据列分别用二、喻双、名五，不能直接转成一次计数。
- 丙组见[《相骨》](RESEARCH-NOTE-326-TIANZHU-TO-FUXI-HOU-AND-CONG-IN-XIANGGU.md)及[《水镜集》](RESEARCH-NOTE-328-LONGGU-RIYUEJIAO-AND-FUXI-IN-THREE-CONTEXTS.md)。称名、批文解释和以天柱比喻分列。其后“覆盆”“横贯两耳”的玉楼条有断句问题，未强加起止。
- 代码从相对目录读取数据，校验十五个条目、所链札记、四个跨段组合、同页组合与图中标记，并逐字比对 SVG。它不能替代原图识字或裁定哪种解释符合人体。

在仓库根目录运行 `python -B research/verify_pillar_passages.py`。修订数据并完成原页复核后可加 `--write` 重新生成图，再按原命令验收。
