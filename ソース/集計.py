"""データ フォルダのCSVから、記事の主な数字を計算し直す。標準ライブラリだけで動く。"""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

DATA = Path(__file__).resolve().parent.parent / "データ"

def load(name, key="年"):
    out = defaultdict(list)
    with open(DATA / name, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            out[int(r[key])].append((r["名前"], float(r["年齢"]) if r["年齢"] else None))
    return out

ages = lambda rows: [a for _, a in rows if a is not None]
count = lambda v, lo, hi: sum(lo <= a < hi for a in v)
BANDS = ((0, 35), (35, 45), (45, 55), (55, 200))

kohaku, chart, mst = load("紅白出演者.csv", "回"), load("ヒットチャート.csv"), load("Mステ年末特番.csv")
K = lambda year: ages(kohaku[year - 1949])  # 1954年以降は「回 = 年 - 1949」

print("のべ組数", sum(map(len, kohaku.values())), "うち年齢判明", sum(len(ages(v)) for v in kohaku.values()))
print("35〜44歳がゼロの回", [n for n in sorted(kohaku) if count(ages(kohaku[n]), 35, 45) == 0])
print("2026年 34歳以下/35〜44/45〜54/55歳以上", [count(K(2026), *b) for b in BANDS])
print("2025年 同", [count(K(2025), *b) for b in BANDS])
print("2016〜19年の平均 同", [mean(count(K(y), *b) for y in range(2016, 2020)) for b in BANDS])
print("2026年 平均", round(mean(K(2026)), 1), "中央値", median(K(2026)))
c = ages(chart[2026])
print("2026年のチャート 35〜44歳", count(c, 35, 45), "/", len(c))
print("\n年   紅白の35〜44歳  Mステの35〜44歳")
for y in range(2008, 2027):
    k, m = K(y), ages(mst[y])
    print(y, f"{count(k,35,45):>3}/{len(k)} {count(k,35,45)/len(k):6.0%}", f"   {count(m,35,45):>3}/{len(m)} {count(m,35,45)/len(m):6.0%}")

# 翌年も出た組。常連は前の年にも出ていた組、新しく入った組は前の年に出ていない組
kohaku_by_year = {n + 1949: dict(v) for n, v in kohaku.items() if n >= 5}
mst_by_year = {y: dict(v) for y, v in mst.items()}


def stayed(src, first, last, lo, hi, regular):
    v = [n in src[y + 1] for y in range(first, last + 1) for n, a in src[y].items()
         if a is not None and lo <= a < hi and (n in src[y - 1]) == regular]
    return f"{len(v)}組中{sum(v)}組 {sum(v) / len(v):.0%}"


print("\n翌年も出た組  2000〜09年 / 2010〜19年 / 2020〜25年（Mステは2010年から）")
for label, src, lo, hi in (("紅白 34歳以下", kohaku_by_year, 0, 35), ("紅白 35〜44歳", kohaku_by_year, 35, 45),
                           ("紅白 45歳以上", kohaku_by_year, 45, 200), ("Mステ 35〜44歳", mst_by_year, 35, 45)):
    for kind, reg in (("常連", True), ("新しく入った組", False)):
        spans = [(2000, 2009), (2010, 2019), (2020, 2025)][0 if src is kohaku_by_year else 1:]
        print(label, kind, " / ".join(stayed(src, a, b, lo, hi, reg) for a, b in spans))

print("\n年間50位以内の35〜44歳")
for a, b in ((2010, 2019), (2020, 2025), (2026, 2026)):
    v = [x for y in range(a, b + 1) for x in ages(chart[y])]
    print(f"{a}〜{b}年 {len(v)}組中{count(v, 35, 45)}組 {count(v, 35, 45) / len(v):.0%}")


def quart(v, p):
    """四分位。並べた値のあいだは直線でつなぐ（記事の図と同じ計算）"""
    v = sorted(v)
    k = (len(v) - 1) * p
    i = int(k)
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (k - i)


print("\n真ん中の半分が入る年齢（下端〜上端）、中央値、平均、平均の前後5歳に入る組")
for y in (1970, 1972, 1973, 1991, 1999, 2001, 2002, 2004, 2009, 2019, 2023, 2025, 2026):
    v = K(y)
    m = mean(v)
    print(y, f"{quart(v, .25):.1f}〜{quart(v, .75):.1f} 中央値{median(v):.1f} 平均{m:.1f} {sum(abs(a - m) <= 5 for a in v)}/{len(v)}組")

print("\n紅白とチャートの差（下端、上端）の平均")
for a, b in ((1968, 1979), (1980, 1989), (1990, 1999), (2000, 2009), (2010, 2019), (2020, 2026)):
    print(f"{a}〜{b}年", *(round(mean(quart(K(y), p) - quart(ages(chart[y]), p) for y in range(a, b + 1)), 1) for p in (.25, .75)))

print("\n特別企画を除いた上端")
regular = defaultdict(list)
with open(DATA / "紅白出演者.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["区分"] != "特別企画" and r["年齢"]:
            regular[int(r["回"]) + 1949].append(float(r["年齢"]))
print({y: round(quart(regular[y], .75), 1) for y in (2000, 2005, 2010, 2015, 2020, 2024, 2025, 2026)})

print("\n10年前に25〜34歳で出た組のうち、その年も出た組")
for y in (2010, 2018, 2026):
    old = [n for n, a in kohaku[y - 10 - 1949] if a is not None and 25 <= a < 35]
    now = {n for n, _ in kohaku[y - 1949]}
    print(y, f"{len(old)}組中{sum(n in now for n in old)}組")

first = {}
for n in sorted(kohaku):
    for name, a in kohaku[n]:
        first.setdefault(name, (n, a))
print("\n35〜44歳の年平均と、そのうち34歳以下で先に出ていた組")
for a, b in ((2002, 2009), (2016, 2019)):
    v = [n for y in range(a, b + 1) for n, g in kohaku[y - 1949] if g is not None and 35 <= g < 45]
    print(f"{a}〜{b}年 {len(v) / (b - a + 1):.1f}組 {sum(first[n][1] is not None and first[n][1] < 35 for n in v) / (b - a + 1):.1f}組")

print("\n55歳以上のうち 前の年も出た組/返り咲き/初出場")
for y in (2009, 2026):
    n = y - 1949
    prev = {x for x, _ in kohaku[n - 1]}
    v = [x for x, a in kohaku[n] if a is not None and a >= 55]
    print(y, sum(x in prev for x in v), sum(x not in prev and first[x][0] < n for x in v), sum(first[x][0] == n for x in v))

print("\n35〜44歳に入った組（35歳になった常連/前の年にいなかった組/平均が45歳を下回って戻った組）、抜けた組（出なくなった組/45歳になった組）")
regulars = {}
for y in range(1954, 2027):
    p = {x: a for x, a in kohaku[y - 1950] if a is not None}
    q = {x: a for x, a in kohaku[y - 1949] if a is not None}
    now = [x for x, a in q.items() if 35 <= a < 45]
    old = [x for x, a in p.items() if 35 <= a < 45]
    regulars[y] = [x for x in now if x in p and p[x] < 35]
    if y >= 1990:
        print(y, len(regulars[y]), sum(x not in p for x in now), sum(p.get(x, 0) >= 45 for x in now), "|", sum(x not in q for x in old), sum(q.get(x, 0) >= 45 for x in old), *regulars[y])

print("\n前の年も出ていて35歳になった組の合計")
for a, b in ((2000, 2007), (2008, 2019), (2020, 2026)):
    print(f"{a}〜{b}年 {sum(len(regulars[y]) for y in range(a, b + 1))}組")

print("\n34歳で出た組と、そのうち翌年も出た組")
for a, b in ((2008, 2018), (2019, 2025)):
    v = [(x, y) for y in range(a, b + 1) for x, g in kohaku[y - 1949] if g is not None and 34 <= g < 35]
    print(f"{a}〜{b}年 {len(v)}組中{sum(x in {n for n, _ in kohaku[y - 1948]} for x, y in v)}組", *(x for x, _ in v))

names = {y: {n for n, _ in kohaku[y - 1949]} for y in range(1951, 2027)}
# 紅白には連名で出た歌手。ヒットチャートでは1人（1組）ずつ数えている
REN = {"速水けんたろう": "茂森あゆみ・速水けんたろう", "茂森あゆみ": "茂森あゆみ・速水けんたろう",
       "ポケットビスケッツ": "ポケットビスケッツ&ブラックビスケッツ・スペシャルバンド", "ブラックビスケッツ": "ポケットビスケッツ&ブラックビスケッツ・スペシャルバンド",
       "藤谷美和子": "藤谷美和子 大内義昭", "大内義昭": "藤谷美和子 大内義昭"}
print("\n年間50位以内に入った35〜44歳のうち、その年の紅白に出た組（のべ）")
for a, b in ((1978, 1987), (1988, 1997), (1998, 2007), (2008, 2015), (2016, 2022), (2023, 2025), (2026, 2026)):
    v = [(n, y) for y in range(a, b + 1) for n, g in chart[y] if g is not None and 35 <= g < 45]
    print(f"{a}〜{b}年 {len(v)}組中{sum(n in names[y] or REN.get(n) in names[y] for n, y in v)}組")

print("\n25〜34歳で出た組のうち、10年後にも出た組（のべ）")
for a, b in ((1980, 2004), (2005, 2012), (2013, 2016)):
    v = [(n, y) for y in range(a, b + 1) for n, g in kohaku[y - 1949] if g is not None and 25 <= g < 35]
    print(f"{a}〜{b}年 {len(v)}組中{sum(n in names[y + 10] for n, y in v)}組")

print("\n新しく入った35〜44歳のうち、翌年も出た組（のべ）")
for a, b in ((1980, 1989), (1990, 1999), (2000, 2009), (2010, 2019), (2020, 2025)):
    v = [(n, y) for y in range(a, b + 1) for n, g in kohaku[y - 1949] if g is not None and 35 <= g < 45 and n not in names[y - 1]]
    print(f"{a}〜{b}年 {len(v)}組中{sum(n in names[y + 1] for n, y in v)}組")

print("\n特別企画を除いた平均と中央値")
for y in (2024, 2025, 2026):
    print(y, round(mean(regular[y]), 1), round(median(regular[y]), 1))
