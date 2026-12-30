# 研究札记 344｜只看到“上一下二”，能决定是哪一式吗

2026-12-30 · WP-002P。以 S-194 [物 110](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=110>)第二十一式和[113](<https://www.vr-d.com/pdf-file/%E7%9B%B8%E6%9C%AF%2F%E5%85%AC%E7%AC%83%E7%9B%B8%E6%B3%95.pdf#page=113>)第三十式为例。将一句未提的条件保留为空，空表示没有指定。先比较明文，另查条件能否承接。图中位置符号均为本次所制。

[放大图](GONGDU-PILLOW-THREE-POSITIONS-R1.svg) · [按文字条件复算并重画](verify_pillow_three_positions.py) · [式次与首称](RESEARCH-NOTE-254-BONE-HEADINGS-ORDINALS-AND-PLATE-CHECK.md)

![第21式和第30式的四种文字条件](GONGDU-PILLOW-THREE-POSITIONS-R1.svg)

## 先不加原文以外的条件

| 已知信息 | 四条明文中还相容的候选 | 依据 |
|---|---|---|
| 只知上一下二 | A、B、C | D 的上二下一已排除 |
| 再知上圆大、下二圆小，高低符合耳位 | A、C | B 明说上方。C 未限定方圆 |
| 改为上方、下二圆，其余不变 | B、C | A 明说上圆。C 仍未指定形状 |
| 上下三圆大小相同，上一下二 | C | A 要求上大下小，B 要求上方 |
| 只知上二下一 | D | 限于这四条 |

A 的题名是三星福寿骨。B 在同一式内起于“如”，后面又以承露骨与三星骨分别讨论。物 110 放大后“露”下一字右侧为折笔，左侧横画，读**秉**。初摘作乘，见[254](RESEARCH-NOTE-254-BONE-HEADINGS-ORDINALS-AND-PLATE-CHECK.md)。同页“后脑海王部”的王也不据其他条自动改正。C、D 属碧玉品字骨，按顺、反分称。

**承前的限度。** 即使假定 B 沿用 A 的大小及耳位，把上面第二、三行的大小和位置全部保留，第三行仍会同时合 B、C。若进一步规定哪个名称享有优先权，必须另列依据。现有例子反驳“各式仅凭明列的上下数目即可互斥”，并未证明作者要求同一人重复计入两式。

**书外复核。** [天津本第五册 4、5](RESEARCH-NOTE-338-HENGZHEN-THIRTY-THREE-FORMS-BEFORE-AND-AFTER-YUEBO.md)前段第 9 三星、第 11 乘露，后段品字为全序第 27。三星与品字在小图中都能见三圆上一下二。乘露的上方、下二圆更接近陈氏 B 的明文。另查[《太清》幅 48](RESEARCH-NOTE-337-TAIQING-EIGHTEEN-FORMS-AND-THE-FIRST-THIRTEEN-LAST-FIVE.md)垂露作“上方下圆”，图上下一对，不能只因“露”字相同就当作三点的全同见证。

检验程序只回答给定文句与输入有无矛盾。默认不承前，未作判断的格子允许两种情况。未提供人像、测量法或概率。用 `python -B research/verify_pillow_three_positions.py` 验证，另加 `--write` 重画。