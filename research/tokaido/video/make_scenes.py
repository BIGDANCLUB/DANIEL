"""scenes.json を作る（題の数字は CSV から計算）。場面の割り当てを変えるときはここを直して実行する。"""
import csv, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
V = {}
for r in csv.DictReader(open(HERE.parent / "tokaido_stations_fy2000-2024.csv", encoding="utf-8-sig")):
    V[(r["駅"], int(r["年度"]))] = int(r["1日平均乗車人員"])


def pc(s, a, b):
    p = (V[(s, b)] / V[(s, a)] - 1) * 100
    return ("+" if p >= 0 else "−") + f"{abs(p):.1f}".replace(".0", "") + "%"


S = []


def sc(id, kind, title, lines, stations=None, fr=None, to=None, lead=0.6, tail=0.45, mood="neutral", **kw):
    d = {"id": id, "kind": kind, "title": title, "lines": lines.split(), "lead": lead, "tail": tail, "mood": mood}
    if stations: d["stations"] = stations.split()
    if fr: d["from"], d["to"] = fr, to
    d.update(kw); S.append(d)


sc("opening", "overview", "東海道線 東京〜熱海 伸びた駅・減った駅 2001→2024", "0-1 0-2 0-3 0-4", "熱海 辻堂", lead=0.2, tail=0.4)
sc("defs", "panels", "乗車人員の数え方", "1-1 1-2 1-3 1-4 1-5", "横浜 根府川", lead=0.4, tail=0.5)
sc("scale", "scale", "20駅の規模", "SC-1 SC-2 SC-3 SC-4", "東京 早川 新橋 品川 川崎 横浜", 2024, 2024, lead=0.5)
sc("p1_replay", "replay", "第1部 2001年度→2012年度", "P1-1 P1-2 P1-3", None, 2001, 2012, lead=0.8, tail=0.5)
sc("p1_table", "table", "2001→2012 駅別の増減", "P1-4 P1-4b", None, 2001, 2012, lead=0.5, tail=0.6)
sc("p1_shinagawa", "station", f"品川 {pc('品川',2001,2012)}", "S1-1 S1-2 S1-3 S1-4 S1-5", "品川", 2001, 2012, lead=1.0, tail=0.5, mood="growth")
sc("p1_tsujido", "station", f"辻堂 {pc('辻堂',2001,2012)}", "TJ-0 TJ-1 TJ-2 TJ-3 TJ-4 TJ-4b TJ-5 TJ-6 TJ-6b TJ-6c TJ-7", "辻堂", 2001, 2012, lead=1.0, tail=0.5, mood="growth")
sc("p1_kawasaki", "station", f"川崎 {pc('川崎',2001,2012)}", "KW-0 KW-1 KW-2 KW-3 KW-4 KW-5 KW-6", "川崎", 2001, 2012, lead=0.9, tail=0.5, mood="growth")
sc("p1_tokyo", "station", f"東京 {pc('東京',2001,2012)}", "T1-1 T1-2 T1-3", "東京", 2001, 2012, lead=0.9, tail=0.45, mood="growth")
sc("p1_shimbashi", "station", f"新橋 {pc('新橋',2001,2012)}", "T1-4 T1-5", "新橋", 2001, 2012, lead=0.8, tail=0.45, mood="growth")
sc("p1_yokohama", "station", f"横浜 {pc('横浜',2001,2012)}", "Y1-1 Y1-2 Y1-3 Y1-4", "横浜", 2001, 2012, lead=0.9, tail=0.5)
sc("p1_ofuna", "station", f"大船 {pc('大船',2001,2012)}", "SN-1 SN-1b", "大船", 2001, 2012, lead=0.8, tail=0.4, mood="growth")
sc("p1_fujisawa", "station", f"藤沢 {pc('藤沢',2001,2012)}", "SN-2", "藤沢", 2001, 2012, lead=0.8, tail=0.4, mood="growth")
sc("p1_totsuka", "station", f"戸塚 {pc('戸塚',2001,2012)}", "SN-2b SN-2c", "戸塚", 2001, 2012, lead=0.8, tail=0.4, mood="growth")
sc("p1_shonan", "overview", "湘南新宿ライン 2001年12月〜", "SN-3 SN-4 SN-5", "戸塚 大船 藤沢", 2001, 2012, lead=0.5, tail=0.45, mood="growth")
sc("p1_mid", "overview", "茅ケ崎・平塚・大磯", "MD-1 MD-2 MD-3", "茅ケ崎 平塚 大磯", 2001, 2012, lead=0.5, tail=0.4)
sc("p1_odawara", "station", f"小田原 {pc('小田原',2001,2012)}", "OD-1 OD-2 OD-3 OD-4", "小田原 鴨宮", 2001, 2012, lead=0.9, tail=0.45, mood="growth")
sc("p1_west", "overview", "平塚より西 減った6駅", "W1-1 W1-1b W1-1c W1-2 W1-2b W1-3 W1-4", "二宮 国府津 早川 真鶴 湯河原 熱海", 2001, 2012, lead=0.5, tail=0.5, mood="decline")
sc("p2_replay", "replay", "第2部 2012年度→2024年度", "P2-1 P2-1b P2-2 P2-3 P2-4", None, 2012, 2024, lead=1.0, tail=0.5)
sc("p2_atami", "station", f"熱海 {pc('熱海',2012,2024)}", "AT-0 AT-1 AT-2 AT-3 AT-4 AT-5 AT-6 AT-6b AT-6c AT-6d AT-7 AT-8 AT-9", "熱海", 2012, 2024, lead=1.0, tail=0.5, mood="growth")
sc("p2_tokyo", "station", f"東京 {pc('東京',2012,2024)}", "TO-1 TO-2 TO-2b TO-2c TO-3 TO-4 TO-5", "東京", 2012, 2024, lead=0.9, tail=0.5, mood="growth")
sc("p2_yokohama", "station", f"横浜 {pc('横浜',2012,2024)}", "YK-1 YK-2 YK-3 YK-4 YK-5 YK-6 YK-6b YK-7", "横浜", 2012, 2024, lead=0.9, tail=0.5, mood="decline")
sc("p2_kawasaki", "station", f"川崎 {pc('川崎',2012,2024)}", "KT-1 KT-2 KT-2b KT-2c KT-3", "川崎", 2012, 2024, lead=0.9, tail=0.45, mood="growth")
sc("p2_tsujido", "station", f"辻堂 {pc('辻堂',2012,2024)}", "KT-4 KT-4b KT-5", "辻堂", 2012, 2024, lead=0.8, tail=0.45, mood="growth")
sc("p2_shinagawa", "station", f"品川 {pc('品川',2012,2024)}", "SG-1 SG-2 SG-3", "品川", 2012, 2024, lead=0.9, tail=0.45, mood="decline")
sc("p2_shimbashi", "station", f"新橋 {pc('新橋',2012,2024)}", "SG-4 SG-4b SG-5", "新橋", 2012, 2024, lead=0.8, tail=0.45, mood="decline")
sc("p2_shonan", "overview", "戸塚・大船・藤沢 2012→2024", "S2-1 S2-2 S2-3", "戸塚 大船 藤沢", 2012, 2024, lead=0.5, tail=0.4, mood="decline")
sc("p2_fujisawa", "station", f"藤沢 {pc('藤沢',2012,2024)}", "S2-4 S2-5", "藤沢", 2012, 2024, lead=0.8, tail=0.45)
sc("p2_hiratsuka", "station", f"平塚 {pc('平塚',2012,2024)}", "M2-1 M2-2 M2-3 M2-4", "平塚 茅ケ崎", 2012, 2024, lead=0.9, tail=0.45, mood="decline")
sc("p2_odawara", "station", f"小田原 {pc('小田原',2012,2024)}", "O2-1 O2-2 O2-3 O2-4", "小田原 鴨宮 早川", 2012, 2024, lead=0.9, tail=0.45, mood="decline")
sc("p2_recovery", "recovery", "2020年度の落ち込み方", "RC-1 RC-2 RC-3 RC-4 RC-5 RC-6 RC-7", "東京 品川 藤沢 辻堂 茅ケ崎 平塚 鴨宮 二宮 熱海", 2019, 2024, lead=0.5, tail=0.5)
sc("p2_west", "overview", "西の小さな駅 2012→2024", "W2-1 W2-2 W2-2b W2-3 W2-3b W2-4", "真鶴 国府津 二宮 湯河原", 2012, 2024, lead=0.5, tail=0.45, mood="decline")
sc("p2_yugawara", "overview", "湯河原と熱海 隣どうしの駅", "W2-5 W2-6", "湯河原 熱海", 2012, 2024, lead=0.5, tail=0.5)
sc("p2_teiki", "overview", "定期と定期外 2019→2024", "TE-1 TE-2 TE-3 TE-4", None, 2019, 2024, lead=0.5, tail=0.7, mood="decline")
sc("ranking", "ranking", "総括 2001年度→2024年度", "R-1 R-2 R-3 R-3b R-3c R-3d R-3e R-3f R-4 R-4b R-5 R-5b R-6 R-6b", None, 2001, 2024, lead=0.6, tail=0.9, mood="finale", gap_before={"R-4": 0.8, "R-6": 1.0})
sc("summary", "overview", "増えた人数の順位", "Z-1 Z-1b Z-1c Z-1d Z-2 Z-3 Z-4 Z-5 Z-6", "東京 川崎 品川 辻堂 横浜 熱海", 2001, 2024, lead=0.4, tail=0.4, mood="finale", gap_before={"Z-2": 0.8, "Z-5": 0.7})
sc("credits", "credits", "あなたの駅は", "Z-8", lead=0.4, tail=8.0, mood="credits")
(HERE / "scenes.json").write_text(json.dumps({"fps": 60, "width": 1920, "height": 1080, "line_gap": 0.45, "scenes": S}, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(S), "場面")
