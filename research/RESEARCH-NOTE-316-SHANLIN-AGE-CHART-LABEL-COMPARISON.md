# 研究札记 316｜六张流年图里的山林在边城哪一边

2026-12-30 · WP-002P · GCA-001。接[315](RESEARCH-NOTE-315-SHANLIN-TWO-MING-CHARTS-AND-THE-MIDDLE-ROW.md)、[064](RESEARCH-NOTE-064-GONGDU-SHANLIN-AND-BIANCHENG-INTERNAL-EVIDENCE.md)、[268](RESEARCH-NOTE-268-SHENXIANG-AGE-CHART-PAIRS-AND-MARGINAL-GLOSS.md)、[269](RESEARCH-NOTE-269-GONGDU-AGE-EAR-FOREHEAD-CHIN-CHART-VERSUS-THREE-LISTS.md)。只回答字签之间的方向。下图是按原页取点绘制的比较图，不能充作人体定位图。

![图左、图右各六组。五张旧图的山林在边城外侧，公笃本在上方。](SHANLIN-AGE-CHART-COMPARISON-R1.svg)

**相同的岁次可以排出不同方位。** 六图都以廿、廿一配辅角，廿三、廿四配边城，廿九、三十配山林。前五幅图左右两侧都是从内向外排辅角、边城、山林。公笃本将后两签排成近乎上下。把龄数录成一列会丢掉这个差异。

## 一、重查原页

旧图见[逐侧取点表](SHANLIN-AGE-CHART-ANCHORS-R1.csv)，坐标以整幅图像为准，S-650 用 1920 像素宽的整页渲染件，其他旧本用 PDF 内的整页原图，左上角为零，右、下为正。明刊小圈取题签旁的圈心。另四图这三签各自未见该式小圈，取首字横向中央和上缘的近似值，不取周围大地支圈。S-001 采用[原有两字框](GONGDU-06-AGE-LABEL-WINDOWS.csv)中心，原画面与复核方法见 064 第五节。没有把 S-194 当成第二份同图。

| 书影 | 读者左侧山林减边城 (x, y) | 右侧同差 | 复查说明 |
|---|---:|---:|---|
| [S-079 物 6](https://upload.wikimedia.org/wikipedia/commons/0/0d/NCL-06591_新刊校正增釋合併麻衣先生人相編.pdf#page=6) | −22，+6 | +24，+13 | 右半图。圈只作该签的纸面参照 |
| [S-097 一册物 5](https://upload.wikimedia.org/wikipedia/commons/1/15/Harvard_drs_53261098_新刋京本風鑑相法人相編_v.1一卷.pdf#page=5) | −50，+5 | +58，+16 | 右半图。画左挤字，按约值复查 |
| [S-650 物 2 下左](https://upload.wikimedia.org/wikipedia/commons/0/0a/GGZBCK424_新刊校正增釋合併麻衣先生人相編_神相水鏡集_太極數_太極數.pdf#page=2) | −29，+6 | +32，+18 | 2026-12-30 增核京都文兴堂本。取点图宽 1920，未以原刻尺寸换算 |
| [S-099 物 63](https://upload.wikimedia.org/wikipedia/commons/2/22/NLC416-13jh001662-59167_神相全編.pdf#page=63) | −36，+5 | +44，+22 | 印二五《流年運氣之圖》。不是札记 268 表中 HY1392 的嵌图 |
| [S-146 一册物 4](https://upload.wikimedia.org/wikipedia/commons/a/a0/NLC416-12jh002690-44091_麻衣相法_第1卷.pdf#page=4) | −37，+5 | +45，+22 | 印二《流年運氣部位圖》。与前一件接近，传刻关系待查 |
| S-001 物 6 | +3.5，−64.5 | +0.5，−63 | 724 × 841 截图框内坐标。前五幅不可与此直接比像素距离 |

## 二、怎样判断“向外”与“向上”

图左取负横差为外，图右取正横差为外。向外分量超过纵差绝对值，记主要向外。向上分量超过横差绝对值，记主要向上。图中每组三点仅平移、同比缩放，不旋转，辅角与边城横距调到 75 个绘图单位。不把左右镜像合并。

若两个点各轴独立移动不超过 e 像素，主次方向差至多减少 4e。最紧的是 S-079 画右，24 − 13 = 11，e 小于 2.75 时外向仍占优。全表试 e = 2 都保持原判。试到 3，首图右侧已不能保证。此为扰动试验，不是对取点误差的估计。特别是 S-097，笔画相压和取首字还是取全签，均可带来更大偏移。

[复算及重绘程序](verify_shanlin_age_layout.py)默认只检查。仓库根目录执行 `python -B research/verify_shanlin_age_layout.py --write` 可重绘。程序不识字，若首字未看清应回原页修订。

## 三、能否据此判定陈氏驳错了书

不能。旧图中山林在边城外侧，使“边城之上”很难当成这几图上印字的直述。公笃图反而把山林签排在上方，与[同书迁移宫和天门](RESEARCH-NOTE-064-GONGDU-SHANLIN-AND-BIANCHENG-INTERNAL-EVIDENCE.md)上下用字可对。陈氏有可能反对先定边城再向上量取的做法，同时接受鬓曲所定的山林恰好居上。另一可能是文字与后来的排图并不完全一致。要区分这两种解释，仍需要早期《简明相法》本条原文及其图、或明确写出取点步骤的旧本。五幅旧图不能计成五条独立传承。

> 2026-12-30 续核　本图和复算程序已由五图扩至六图。新增长宽、取点及两侧扰动验算详[356](RESEARCH-NOTE-356-WENXINGTANG-PAGE-TWO-TWO-CHARTS-AND-THE-AGE-LABELS.md)。
