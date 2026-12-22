"""東京都統計年鑑「私鉄の駅別乗降車人員」各年版を raw/ に保存する（年版で表番号が変わるので候補を順に試す）。"""
import urllib.request,os
from concurrent.futures import ThreadPoolExecutor
B="https://www.toukei.metro.tokyo.lg.jp/tnenkan"
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),"raw")
def one(y):
    p=f"{H}/tokyo_yearbook_private_{y}.csv"
    if os.path.exists(p):return y,"保存済み"
    k=f"{y%100:02d}"
    c=[f"{k}qytiv{n}.csv" for n in(1160,1170,1180)] if y==2001 else [f"tn{k}qytiv{n}.csv" for n in(1160,1170,1180)]+[f"tn{k}qv{a}{n:02d}00.csv" for a in("04","09") for n in(12,13,11,14,10)]
    for u in c:
        try:d=urllib.request.urlopen(f"{B}/{y}/{u}",timeout=15).read()
        except Exception:continue
        t=d.decode("utf-8-sig","replace")
        if "小田急" in t and "唐木田" in t:
            open(p,"w").write(t);return y,u
    return y,"見つからず"
with ThreadPoolExecutor(4) as e:
    for r in e.map(one,range(2001,2025)):print(*r)
