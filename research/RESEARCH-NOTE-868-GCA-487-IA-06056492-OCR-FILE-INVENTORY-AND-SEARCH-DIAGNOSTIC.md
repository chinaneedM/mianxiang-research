# 868｜GCA-487：IA 06056492.cn OCR文件清单与《论声》检索能力诊断

2027-01-02 · WP-003。承GCA-483、GCA-486。直接查看Internet Archive `06056492.cn`目录清单、条目元数据及DJVU全文页面，对该扫描对象的OCR衍生文件进行盘点，并测试WP-003关键声论语句的全文检索能力。

## 一、IA文件清单与处理时间

IA目录页显示：

| 文件 | IA目录大小／信息 | 用途 |
|---|---|---|
| `06056492.cn.pdf` | 4.5 MB；2024-02-22更新 | 可搜索PDF派生文件 |
| `06056492.cn_djvu.txt` | 23.1 KB；2024-02-22更新 | 纯文本OCR |
| `06056492.cn_djvu.xml` | 566.3 KB；2024-02-22更新 | 带页／区域结构的DjVu XML OCR |
| `06056492.cn_hocr.html` | 1.3 MB；2024-02-22更新 | hOCR及文字区域坐标 |
| `06056492.cn_hocr_pageindex.json.gz` | 977 bytes | hOCR页内偏移索引 |
| `06056492.cn_hocr_searchtext.txt.gz` | 10.9 KB | 全文检索文本 |
| `06056492.cn_page_numbers.json` | 16.0 KB | 自动识别页码候选 |
| `06056492.cn_scandata.xml` | 30.2 KB | 扫描页结构及页序元数据 |
| `06056492.cn_tif.zip` | 6.6 MB；2009-10-27 | 单页TIFF扫描图像集合 |
| `06056492.cn_cnbook.zip` | 10.0 MB；2009-10-09 | 原始中文书扫描包 |

条目元数据另记：96页、PPI 600、语言zh、OCR引擎Tesseract 5.3.0-6-g76ae、识别语言置信字段1.0000、识别文字脚本Han、脚本置信字段0.7866、Page_number_confidence 0。上述confidence字段分别指语言／脚本识别和页码识别，不是逐字OCR准确率。

## 二、全文检索测试

在IA `06056492.cn_djvu.txt`页面对以下精确字符串进行全文查找：
- “先迟而后急”；
- “声未止”；
- “三主”；
- “初声”；
- “神定”；
- “言有”；
- “初全终散”；
- 以上若干繁体对应字串（如“先遲”“聲未”“三主”“初聲”）。

均未检出匹配。与此同时，全文页面可见OCR输出大量乱码、错字、断裂列序和混合字符；纯文本文件仅23.1 KB，却覆盖96页扫描。故当前OCR对竖排古籍的文本保真度不足，至少不适合对上述关键术语做可靠的阴性检索。

重要边界：
1. OCR未检出不等于原书没有该语句；不能把本轮搜索结果写成“06056492原页不存在三主段／动态语句”。
2. 精确检索没有匹配，只能说明该OCR文字层未提供可用命中。
3. hOCR、DjVu XML、Page Index、Page Numbers JSON仍有结构化复核价值，但必须回原始页面图像。
4. `page_number_confidence=0`说明自动印页码识别字段不可直接用作原书叶码；PDF扫描页序与原书印页仍须分别记录。

## 三、对S-900和GCA-486的影响

- S-900的用途进一步收窄：可以检索平台的AI转录和英文翻译，也可查看Source Library页面；但其OCR状态不能仅凭“99% OCR”宣传字段视为可用的古籍精确检索层。
- GCA-486确认的IA来源链不变：Source Library所链接扫描对象为IA `06056492.cn`，与CADAL06056492编号、96页及浙江大学来源相吻合。
- 本轮确认IA OCR衍生文件更新时间为2024-02-22，原始中文书扫描包和TIFF ZIP日期为2009年10月；这表明后期OCR衍生层与早期扫描图像是不同处理时间层，不能将OCR日期误当扫描日期。
- 本轮未取得TIFF ZIP或原始中文扫描包的具体页图，未完成第21、26、27页像素级配准。

## 四、下一步最小可行路径

1. 优先取用IA `06056492.cn_cnbook.zip`或`06056492.cn_tif.zip`中的第21、26、27幅原始图像；记录ZIP内文件名、页序、像素尺寸和SHA-256。
2. 将原始图像与Commons CADAL06056492的第21、26、27幅、CADAL06066052对应幅及Source Library page 21/26/27进行图像配准。
3. 如果TIFF ZIP下载受限，改用Commons公开的DjVu页图，先核版框、行列、污损和裁边，再决定是否可认定同一底图。
4. 对第26页《论声》及第27页后续声论，手工按行列转录；OCR只作局部提示，不作缺文判断。
5. 在完成原图核验前，所有关键语句的检索状态保持“数字OCR未命中，原页待查”。

## 来源

- Internet Archive条目元数据与文件清单：https://archive.org/details/06056492.cn
- IA文件目录：https://archive.org/download/06056492.cn
- IA纯文本OCR：https://archive.org/stream/06056492.cn/06056492.cn_djvu.txt
- IA官方OCR文件格式说明：https://doc-tools.readthedocs.io/en/ia-test-gsod/ocr.html
- IA元数据API说明：https://doc-tools.readthedocs.io/en/ia-test-gsod/md-read.html

**结论**：IA 06056492.cn具备OCR、hOCR、页索引、页码JSON、DjVu XML及原始图像ZIP等多层衍生文件；但当前DjVu纯文本仅23.1 KB覆盖96页，实测关键声论术语精确检索均无命中，且可见OCR乱码严重。此OCR不适合做阴性证据。下一步应优先取得原始TIFF／中文扫描包中的第21、26、27页，回到图像手工核校。