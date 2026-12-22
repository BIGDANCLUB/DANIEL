"""駅の一覧 graphics/stations.js を作る。取り上げる 14 か所（scene）と、ワイプに出す隣の駅。
  python tools/stations_make.py <Wikipedia 本文のフォルダ>   （隣の駅の位置だけに使う）"""
import json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent;D=Path(sys.argv[1])
M=json.load(open(R.parent/'map/odakyu_map.json'))['stations']
SC=[('新宿','shinjuku','小田原線',['南新宿']),('代々木上原','yoyogiuehara','小田原線',['代々木八幡','東北沢']),('下北沢','shimokitazawa','小田原線',['東北沢','世田谷代田']),
 ('経堂','kyodo','小田原線',['豪徳寺','千歳船橋']),('登戸','noborito','小田原線',['和泉多摩川','向ヶ丘遊園']),('向ヶ丘遊園','mukogaokayuen','小田原線',['登戸','生田']),
 ('小田急多摩センター','tama','多摩線',['小田急永山','唐木田']),('町田','machida','小田原線',['玉川学園前','相模大野']),('中央林間','chuorinkan','江ノ島線',['東林間','南林間']),
 ('湘南台','shonandai','江ノ島線',['長後','六会日大前']),('藤沢','fujisawa','江ノ島線',['藤沢本町','本鵠沼']),('本厚木','honatsugi','小田原線',['厚木','愛甲石田']),
 ('開成','kaisei','小田原線',['新松田','栢山']),('小田原','odawara','小田原線',['足柄'])]
def coord(n):
    if n in M:return M[n]['lat'],M[n]['lon']
    for f in(D/f'{n}.txt',D/f'{n}駅.txt',D/f'ev_{n}駅.txt'):
        if not f.exists():continue
        t=f.read_text('utf-8')
        for m in re.finditer(r'(?:Coord|ウィキ座標2段度分秒)\|(\d+)\|(\d+)\|([\d.]+)\|N?\|?(\d+)\|(\d+)\|([\d.]+)',t):
            a=list(map(float,m.groups()));la,lo=a[0]+a[1]/60+a[2]/3600,a[3]+a[4]/60+a[5]/3600
            if 35.2<la<35.75 and 139.05<lo<139.75:return round(la,6),round(lo,6)
    import pickle,shapely
    for q in pickle.load(open(R/'geo_raw/ov/infrastructure_near.pkl','rb')):   # OpenStreetMap の駅の点
        if q['class']=='railway_station' and ((q.get('names') or {}).get('primary'))==n:c=shapely.from_wkb(q['geometry']).centroid;return round(c.y,6),round(c.x,6)
    raise SystemExit('位置が無い: '+n)
out=[];seen={}
for n,slug,line,near in SC:
    la,lo=coord(n);seen[n]=1;out.append(dict(name=n,slug=slug,lat=la,lon=lo,line=line,scene=True,near=near))
for *_,near in SC:
    for n in near:
        if n in seen:continue
        seen[n]=1;la,lo=coord(n);out.append(dict(name=n,slug='x%d'%len(out),lat=la,lon=lo))
(R/'graphics/stations.js').write_text('// 小田急線の駅の位置（tools/stations_make.py が作る）。scene＝取り上げる駅。\nwindow.STATIONS = '+json.dumps(out,ensure_ascii=False,indent=1)+';\n',encoding='utf-8')
print(len(out),[(s['name'],s['lat'],s['lon']) for s in out if not s.get('scene')])
