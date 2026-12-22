# raw/jreast_passenger_fy2000-2024.txt から CSV を作る。検査: 行ごとの合計、定期外+定期=合計（±1）
import csv, sys
from pathlib import Path
HERE = Path(__file__).parent
ORDER = "東京,新橋,品川,川崎,横浜,戸塚,大船,藤沢,辻堂,茅ケ崎,平塚,大磯,二宮,国府津,鴨宮,小田原,早川,真鶴,湯河原,熱海".split(",")
data = {}
bad = []
for line in (HERE / "raw/jreast_passenger_fy2000-2024.txt").read_text(encoding="utf-8").splitlines():
    if not line or line.startswith("#"):
        continue
    kind, y, vals, chk = line.split(" ")
    v = [int(x) for x in vals.split(",")]
    if len(v) != 20 or sum(v) != int(chk[1:]):
        bad.append(("checksum", kind, y))
    data[(kind, int(y))] = v
rows = []
for y in range(2000, 2025):
    T = data[("T", y)]
    N = data.get(("N", y)); P = data.get(("P", y))
    for i, st in enumerate(ORDER):
        if N and abs(N[i] + P[i] - T[i]) > 1:
            bad.append(("split", y, st))
        rows.append([y, i + 1, st, T[i], P[i] if P else "", N[i] if N else ""])
if bad:
    sys.exit(f"NG {bad}")
with open(HERE / "tokaido_stations_fy2000-2024.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["年度", "駅順", "駅", "1日平均乗車人員", "1日平均_定期", "1日平均_定期外"])
    w.writerows(rows)
print("OK", len(rows), "行")
