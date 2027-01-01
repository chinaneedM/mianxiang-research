"""Compare examples by direction; no date or person input."""
import csv
from hashlib import sha256
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
MAP = "篤笃 於于 頗颇 佔占 蓋盖 運运 論论 亂乱 識识 開开 單单 與与 併并 後后 聲声 內内 為为 氣气 難难 暫暂 項项 雖虽 類类 詳详 註注 藝艺 術术 書书 視视 時时 採采 茲兹 極极 蘊蕴 渾浑 發发 達达 豐丰 應应 質质 勻匀 長长 進进 韻韵 穩稳 則则 潤润 離离 權权 變变 證证 勢势 黃黄 險险 陰阴 謀谋 詐诈 銳锐 瑩莹 頭头 機机 徑径 紋纹 會会 誠诚 歟欤 實实 驗验 兩两 輕轻 虛虚 無无 細细 當当 駁驳 雜杂 萬万 絲丝 縷缕 滯滞 雙双 關关 係系 僅仅 間间 過过 減减 見见 壞坏 經经 災灾 禍祸 現现 計计 濁浊 員员 鑑鉴 須须".split()


# Raw, whitespace-free extracts before any traditional-to-simplified mapping.
DIGESTS = [
    "53ef6048e4bb2c340c100115172ff1081375a2a11e0ae8f51f35faf95f342db3",
    "78c9a2b48e9378cdba9889baf9e90f7c70b71e74e4e5a661c48bc114bb2549cf",
    "71672b56ad63f3d56d1bb15d5de9972907ee621e143bb84cfece1cf234fda966",
    "f4f36132b7472a1885fc489f378cc0bd507ff025245677136544769a2896160f",
    "2a8cef5224fc56f45415f0385f4658681c8d0bd82207cf5c4707f8339e4ccd50",
    "66f97bffd3a2c9f99b87e03f8fb0dcb56124bd6b76d295b5d3893f5dcaf7e6ac",
    "a0907f1c0f03e493c29c7669a190b1f897f43d0195ae88a57c15413e6797f46e",
    "9a8dd19874c6a3215b75fd425dfe43312b5502256f0114b4f9fccd9073040ce4",
    "a0907f1c0f03e493c29c7669a190b1f897f43d0195ae88a57c15413e6797f46e",
    "0fe8c5a706fb1827afe4d12bb997b5dd01f13b305de78f07deeb578149d28770",
]


def check(ok, label):
    if not ok:
        raise ValueError(label)


def read(name):
    with (HERE / f"GONGDU-{name}-R1.csv").open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def years(cell):
    return tuple(map(int,cell.split("|"))) if cell else ()


def run(paths):
    eras = read("FIVE-ERA-TERMS")
    modes = read("V13-SHENGJI")
    check([r["时代原称"] for r in eras] == "极盛 次盛 一治一乱 极乱 次乱".split(), "五时")
    check([r["连接"] for r in modes] == ["或","或","并述"],"三项")
    check([(r["正厄"],r["傍厄"],r["应证厄"]) for r in modes] ==
          [("反发达","必见破坏","未列"),("必经挫折","反乘时机","未列"),
           ("均为平安","均为平安","必见灾祸")],"分句")
    examples = [(years(r["列举提前年数"]),years(r["列举后应年数"])) for r in eras]
    shifts = [(years(r["提前"]),years(r["延后"])) for r in modes]
    check(shifts == [((12,8,5),()),((),(12,8,5)),((2,),(2,))],"三组例数")
    check(examples == [((),(15,10,8)),((),(10,8,5)),((2,3),(2,3)),
                       ((12,10,8),()),((8,5,3),())],"五组例数")
    check(not set(examples) & set(shifts), "同向全等")
    # Compare only amounts explicitly named, without interpolating intervals.
    shared = [(i+1,j+1,k,sorted(set(x)&set(y))) for i,a in enumerate(examples)
              for j,b in enumerate(shifts) for k,(x,y) in enumerate(zip(a,b)) if x and y]
    check(shared == [(1,2,1,[8]),(1,3,1,[]),(2,2,1,[5,8]),(2,3,1,[]),
                     (3,1,0,[]),(3,2,1,[]),
                     (3,3,0,[2]),(3,3,1,[2]),(4,1,0,[8,12]),
                     (4,3,0,[]),(5,1,0,[5,8]),(5,3,0,[])],"同向交集")
    print("Five periods, three clauses. No equal paired lists.")
    if not paths:
        return
    check(len(paths)==10,"先天道五份、后生机五份")
    t,q,h,l,s,m,n,o,p,r = ["".join(Path(x).read_text(encoding="utf-8-sig").split()) for x in paths]
    check(list(map(len,(t,q,h,l,s,m,n,o,p,r))) == [862,860,860,824,854]+[543]*5,"篇幅")
    for pos,(text,expected) in enumerate(zip((t,q,h,l,s,m,n,o,p,r),DIGESTS),1):
        check(sha256(text.encode()).hexdigest()==expected,f"raw extract {pos}")
    check(len(dict(MAP)) == 98, "单字表")
    table = str.maketrans(dict(MAP))
    check(t.index("快捷方式")==782 and t.replace("快捷方式","捷径")==q==h.translate(table),
          "捷径")
    check(q.endswith(l) and "十二年。及十年八年者" in q,"后824位")
    check("开化之早迟" in s and "声长。逸韵" in s and "机智而捷径" in s and
          "有提前十二年，及十年者" in s,"异录")
    check(m==o.translate(table) and m.index("持鉴")==530 and m.replace("持鉴","持监")==n==p,
          "生机")
    for site in ("则知其现行何运","神倍于形藏气含真","每应于此五项格局之中"):
        check(site in r,site)
    for raw in (m,r):
        check(re.findall(r"(?:均可|或)(?:提前|延后)([一二五八十年]+)",raw) ==
              ["十二年八年五年"]*2+["二年"]*2,"时移")
    for row in modes:
        check(row["语境甲"]+"。"+("或" if row["连接"]=="或" else "")+row["语境乙"]+"。" in m,
              row["项"])
    print("Ten extracts compared. 98 character pairs, no phrase conversion.")


if __name__ == "__main__":
    run(sys.argv[1:])
