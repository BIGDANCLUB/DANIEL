"""tokaido_stations_fy2000-2024.csv から動画用の graphics/data.js を作る（数字はすべてこの CSV から計算）。
定期・定期外の内訳は 2012 年度から。それより前の年度は teiki / other が null。根府川は掲載がないので 20 駅。"""
import csv
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "tokaido_stations_fy2000-2024.csv"
rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
order, st = [], defaultdict(dict)
for r in sorted(rows, key=lambda r: (int(r["駅順"]), int(r["年度"]))):
    y, s = int(r["年度"]), r["駅"]
    if s not in order:
        order.append(s)
    num = lambda c: int(r[c]) if r[c] not in ("", None) else None
    st[s][y] = {"all": num("1日平均乗車人員"), "teiki": num("1日平均_定期"), "other": num("1日平均_定期外")}
years = sorted({int(r["年度"]) for r in rows})
assert len(order) == 20 and years == list(range(2000, 2025))


def tot(y, k):
    v = [st[s][y][k] for s in order]
    return None if any(x is None for x in v) else sum(v)


def pct(a, b):
    return round((b / a - 1) * 100, 1)


change = []
for s in order:
    a = st[s]
    change.append({"station": s, "y2001": a[2001]["all"], "y2012": a[2012]["all"], "y2019": a[2019]["all"], "y2024": a[2024]["all"],
                   "chg": pct(a[2001]["all"], a[2024]["all"]), "chg1": pct(a[2001]["all"], a[2012]["all"]), "chg2": pct(a[2012]["all"], a[2024]["all"]),
                   "diff": a[2024]["all"] - a[2001]["all"], "diff1": a[2012]["all"] - a[2001]["all"], "diff2": a[2024]["all"] - a[2012]["all"],
                   "rec": round(a[2024]["all"] / a[2019]["all"] * 100, 1), "fall2020": round(a[2020]["all"] / a[2019]["all"] * 100, 1),
                   "teiki": pct(a[2019]["teiki"], a[2024]["teiki"]), "other": pct(a[2019]["other"], a[2024]["other"]),
                   "teiki_share2024": round(a[2024]["teiki"] / a[2024]["all"] * 100, 1),
                   "peak_year": max(years, key=lambda y: a[y]["all"])})
change.sort(key=lambda x: -x["chg"])
data = {"years": years, "split_from": 2012,
        "total": [{"year": y, "all": tot(y, "all"), "teiki": tot(y, "teiki"), "other": tot(y, "other")} for y in years],
        "stations": order, "nodata": ["根府川"],
        "series": {s: [{"year": y, **st[s][y]} for y in years] for s in order},
        "change": change}
(HERE / "graphics").mkdir(exist_ok=True)
(HERE / "graphics" / "data.js").write_text("window.DATA = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
for c in change:
    print(c["station"], c["chg1"], c["chg2"], c["chg"], "diff", c["diff"], "peak", c["peak_year"])
