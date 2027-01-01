# 511｜两眉「正当略」是否应当补一个字

2027-01-01 · WP-002P · 接[085](RESEARCH-NOTE-085-COMPLEXION-CHAPTER-SEQUENCE-AND-GAP.md)、[123](RESEARCH-NOTE-123-GONGDU-CHAPTER-GAP-CHENGJIANG-AND-RIJIAO.md)、[261](RESEARCH-NOTE-261-GONGDU-PAGES-193-194-AND-SECTION-BOUNDARY.md)。仅核《部位应验》25条与《气色断验秘诀》24条。所见数字文本可分为两组。对照组中18处「谋」在另一组逐处空缺，包括同一条内的三处。底本字样、传播路径和缺字原因尚待早印本。

## 样本边界

| 编号 | 入口 | 《秘诀》章次 | 25条码位 | 24条码位 |
|---|---|---:|---:|---:|
| S-524 | [劝学网卷八下](https://www.quanxue.cn/qt_mingxiang/gongduxf/gongduxf18.html) 行19–64、67–104 | 七 | 1544 | 4160 |
| S-190 | [加拿大国际风水命理研究中心](https://www.cafengshuinet.com/show_detail.php?id=2817) 行46两个编号段 | 七 | 1544 | 4160 |
| S-186 | 法海经藏 [17](https://www.qiwentop.com/yizang/shu-shu/gong-du-xiang-fa/17/) 和 [18](https://www.qiwentop.com/yizang/shu-shu/gong-du-xiang-fa/18/) | 十 | 1537 | 4145 |
| S-191 | [中华典藏](https://www.diancangwang.cn/xuanxuewushu/14e94f0e3908/32c6cfee0a11.html) 行72–116、120–155范围内的编号段 | 十 | 1537 | 4145 |

取两次「一．天岳华盖」至各次承浆末句，逐段包含编号与标点，去题、注水印、空白与末尾公笃曰。S-191段尾所见站名串 vIo中华典藏网 不计。没有繁简转换、标点转换和校补。每段在清理后的网页内做连续子串复核。行号为本次检索定位，复查以正文起讫为准。

## 逐位差异

以 S-524 作坐标底稿，仅为便于计数。S-190有11处不同，均属阳／陽、阴／陰、淫／婬三组。S-186与S-191两段逐字相同。后二者与底稿相较，共22处少一字与18处一字互异，没有多字插入。这40处与前述11处没有重合。

| 范围 | 另一组缺位 | 另一组换字 |
|---|---|---|
| 部位 | 谋5、贼1、运1 | 无 |
| 秘诀 | 谋13、贼1、诚1 | 绦对绛17、他对它1 |

四个缺位字在前组的全部出现都落在缺位上。另查「略」四份均11次，「谟」均1次，不能扩大为谋略相关词一概脱失。后一组共5682码位逐字相同，加上相同的章号和罕见缺口，提示文本依赖。不能据两个站点给「正当略」算两票。缺口可能来自共用上游、转录或网页加工，未定传抄方向，也未证是哪一次处理造成。

## 可复核性

[逐字异文表](GONGDU-V8-FOUR-WEB-VARIANTS-R1.csv) 共51行，∅表示比对空位。pos524 按两段各自从1计，pos_in_entry 从条号的全角点后第一个字计1。[八段指纹](GONGDU-V8-FOUR-WEB-DIGESTS-R1.csv) 仅识别本次清理后的文本。[脚本](verify_gongdu_v8_web_variants.py) 无参数只验表。按上述口径把两段各存为一行，依次传入四个UTF-8文件可重新比对。

```sh
python3 research/verify_gongdu_v8_web_variants.py 524.txt 190.txt 186.txt 191.txt
```

本次已运行带四份输入的复算并核对表与指纹。源文本未入库。网页改动导致不匹配时须先查边界、水印与字形，不能直接覆盖表。两眉、色名和原页旁证见[512](RESEARCH-NOTE-512-V8-BROW-PARALLELISM-AND-COLOR-VARIANT.md)。

> 2027-01-01 续核　[667 第五份转录](RESEARCH-NOTE-667-GCA-295-FIFTH-WITNESS-AT-FIXED-SITES.md)用旧表51处复查，国印三处谋中间缺一处。另见[668 奸门重文](RESEARCH-NOTE-668-GCA-296-JIANMEN-REPEATED-CLAUSES.md)，位次偏移33字，原表仍按原四份计。
