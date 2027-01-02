# 867｜GCA-486：Source Library—Internet Archive—CADAL06056492扫描传播链定位

2027-01-02 · WP-003。承GCA-483/484、S-900。沿Source Library条目的“Scans from Internet Archive”链接追溯到Internet Archive馆藏对象，发现其identifier为`06056492.cn`，与Commons/CADAL文件号`CADAL06056492`直接对应。这使此前“Source Library是否与CADAL06056492或06066052同源”的问题得到重要缩小。

## 一、直接定位结果

Source Library条目《太清神鉴·卷四~卷六》在书目页明确列出：
- Held by：浙江大学图书馆；
- 页面说明：此本由浙江大学图书馆数字化，来源CADAL；
- Scans from：Internet Archive。

点击该“Scans from Internet Archive”链接后，落到Internet Archive条目：
- 标题：《太清神鑑·卷四~卷六》；
- URL：https://archive.org/details/06056492.cn；
- Identifier：`06056492.cn`；
- Contributor：浙江大学图书馆；
- Collection：Universal Library；
- Item Size：23.6 MB；
- Pages：96；
- Scanningcenter：浙江大学；
- Addeddate：2009-10-12 07:17:20；
- IA说明：本书六卷，拆分成两册；影印古籍，钦定四库全书·子部七·术数类。

Commons文件CADAL06056492的页面也著录：卷四至卷六、96页、957×1359像素、4.33 MB、Source为CADAL编号06056492、Zhejiang University。两端编号一致，页数一致，馆藏来源一致。

## 二、传播链当前可确认到哪一步

可建立以下来源链：

浙江大学馆藏／扫描（CADAL项目号06056492） → Internet Archive条目`06056492.cn`（2009年上传，96页） → Source Library页面所链接的扫描来源与OCR／翻译再呈现。

其中Source Library页面另显示“Digitized by Zhejiang University Library”与“Scans from Internet Archive”，与IA条目的Contributor、Scanningcenter字段相互吻合。因此，Source Library所指扫描源可具体定位到IA `06056492.cn`，而不是泛泛的“可能来自CADAL某一对象”。

但必须保留最后一层技术限定：本轮尚未对Source Library每一张页面图像与IA／Commons的对应页做像素级比对；故已确认的是**来源对象标识和元数据链**，不是每张页面图像文件字节完全相同。Source Library是否对扫描作过裁切、缩放、去背景、重新编码，仍待页面图像对照。

## 三、与CADAL06066052的区分

CADAL06066052同样是卷四至卷六96页的另一数字对象，Commons文件页显示其独立编号、独立SHA-1及文件大小。Source Library的IA链接明确为`06056492.cn`，所以本轮来源映射首先指向CADAL06056492，而非06066052。

06066052仍可作为同题同卷、同馆藏来源的平行数字对象进行图像配准；但不能因为它与06056492内容相同、页数相同，就把它写成Source Library的直接来源。

## 四、与OCR审计的关系

- Source Library OCR仍明确未逐页对照扫描校核；其99% OCR不是准确率声明。
- IA条目另有OCR Search Text、Full Text、HOCR、OCR Page Index、Page Numbers JSON、PDF和Single Page Processed TIFF ZIP等衍生文件入口。这些可作为后续检索和页序对照工具，但OCR文字仍不是原页见证。
- IA记录Page_number_confidence为0，提醒其自动页码识别不能直接替代原书叶码校核。
- Source Library的“1660–1710”作者成年期／Composition仍不采信；GCA-484已说明王朴959年卒，四库提要否定旧本王朴题署并推测文本疑出宋人。

## 五、下一步

1. 取得IA `06056492.cn` 的OCR Search Text、OCR Page Index、Page Numbers JSON和原始PDF／TIFF页面，记录各文件的校验值与页数。
2. 以第21、26、27页（S-157既有目标页序）为锚点，对齐IA页序、Commons CADAL06056492的DjVu页序、CADAL06066052页序与Source Library page参数。
3. 逐页比较原图的版框、行款、墨迹、污损、折痕和裁边，确认Source Library页面是IA图像的原样引用还是派生重制。
4. OCR只用于定位“先迟而后急”“声未止”“声未举”“初全终散”；回到原图核字后才更新四版本异文矩阵。

## 来源

- Source Library书目页：https://sourcelibrary.org/book/vol-2-1782365954658
- Source Library所链接Internet Archive对象：https://archive.org/details/06056492.cn
- Commons CADAL06056492：https://commons.wikimedia.org/wiki/File:CADAL06056492_太清神鑑·卷四~卷六.djvu
- Commons CADAL06066052：https://commons.wikimedia.org/wiki/File:CADAL06066052_太清神鑑·卷四~卷六.djvu

**结论**：GCA-486把Source Library的扫描来源从不确定的CADAL对象范围，缩小并定位到Internet Archive `06056492.cn`，其元数据与CADAL06056492的编号、页数、浙江大学来源吻合。来源对象链已建立；逐页图像是否完全相同、是否经过裁切或重编码仍待像素级核验。