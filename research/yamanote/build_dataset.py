"""東京都統計年鑑「JRの駅別乗車人員」から山手線30駅の年度別データ(FY2000-2024)を作る。

使い方: python3 build_dataset.py
- raw/ に各年版のCSVがあればそれを使い、無ければダウンロードする
  (www.toukei.metro.tokyo.lg.jp への通信許可が必要)
- 出力: yamanote_stations_fy2000-2024.csv
"""
import csv, io, os, re, urllib.request

BASE = "https://www.toukei.metro.tokyo.lg.jp/tnenkan"
# 年版ごとに表番号・ファイル名が違う（実際に確認したもの）
def url(y):
    yy = f"{y % 100:02d}"
    if y == 2000: return f"{BASE}/2000/00qytiv1130.csv"
    if y == 2001: return f"{BASE}/2001/01qytiv1130.csv"
    if y <= 2004: return f"{BASE}/{y}/tn{yy}qytiv1130.csv"
    if y == 2005: return f"{BASE}/2005/tn05qytiv1150.csv"
    if y <= 2008: return f"{BASE}/{y}/tn{yy}qv090800.csv"
    if y <= 2023: return f"{BASE}/{y}/tn{yy}qv040800.csv"
    return f"{BASE}/{y}/tn{yy}qv040700.csv"  # 2024年版

STATIONS = ("東京 有楽町 新橋 浜松町 田町 高輪ゲートウェイ 品川 大崎 五反田 目黒 恵比寿 渋谷 原宿 代々木 "
            "新宿 新大久保 高田馬場 目白 池袋 大塚 巣鴨 駒込 田端 西日暮里 日暮里 鶯谷 上野 御徒町 秋葉原 神田").split()

def days(y):  # 年度(4月〜翌3月)の日数
    return 366 if (y + 1) % 4 == 0 else 365

def load(y):
    path = os.path.join(os.path.dirname(__file__), "raw", f"tokyo_yearbook_jr_{y}.csv")
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        urllib.request.urlretrieve(url(y), path)
    b = open(path, "rb").read()
    try: return b.decode("utf-8-sig")
    except UnicodeDecodeError: return b.decode("cp932")

def num(x):
    x = x.replace(",", "").strip()
    return float(x) if re.fullmatch(r"[\d.]+", x) else None

def main():
    out = []
    for y in range(2000, 2025):
        got = {}
        for r in csv.reader(io.StringIO(load(y))):
            if len(r) > 9 and r[1].strip() == str(y) and r[4].strip() in STATIONS:
                got.setdefault(r[4].strip(), (r[2].strip(), num(r[7]), num(r[8]), num(r[9])))
        for s in STATIONS:
            if s not in got: continue
            line, t, c, n = got[s]
            d = days(y)
            out.append([y, s, line, t, c, n, d, round(t * 1000 / d), round(c * 1000 / d), round(n * 1000 / d)])
    with open(os.path.join(os.path.dirname(__file__), "yamanote_stations_fy2000-2024.csv"), "w",
              encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["年度", "駅", "統計上の線名", "年間乗車人員_千人", "うち定期_千人", "うち定期外_千人",
                    "年度日数", "1日平均乗車人員", "1日平均_定期", "1日平均_定期外"])
        w.writerows(out)
    print(len(out), "rows")

if __name__ == "__main__":
    main()
