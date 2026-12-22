"""画面上の引き出し線の根元を OSM の代表点と照合し、PLATEAU の遮蔽を調べる。"""
import csv
import json
import math
from pathlib import Path
import numpy as np

root=Path(__file__).resolve().parents[1]
out=root/'out'/'review8'
def read(path):
    return json.loads(path.read_text(encoding='utf8'))
# OSMの要素IDと画面名。OSM原名は毎回その駅の取得済みファイルから読む。
names={
    'shibuya':{617560918:'渋谷スクランブルスクエア',204091879:'渋谷ヒカリエ',521438304:'渋谷ストリーム'},
    'osaki':{161163423:'ニューオータニイン',187653009:'ThinkPark Tower',187653513:'ソニーシティ大崎',
             606439146:'ゲートシティ大崎'},
    'akihabara':{47072154:'ヨドバシAkiba',173022743:'秋葉原UDX',313984424:'秋葉原ダイビル'},
    'nippori':{162043813:'本行寺',2271528:'ステーションガーデンタワー'},
    'shinagawa':{5753699582:'アトレ品川',448631252:'品川グランドコモンズ'},
    'shin-okubo':{4716326648:'皆中稲荷神社',12525787601:'ガロアホテル新大久保'},
    'tokyo':{4856156:'丸の内駅舎',145394391:'JPタワー（KITTE）'},
    'otsuka':{176502701:'アトレヴィ大塚',5925563785:'星野リゾート OMO5',8989245905:'ホテルベルクラシック東京'},
    'yurakucho':{39169051:'有楽町マリオン',144508545:'東京国際フォーラム',149371750:'東京交通会館'}
}

def inspect(vertices,lo,hi,origin,cameras):
    # 各視線の最低仰角の円錐と、三角形の外接箱で先に絞る。
    rays=cameras-origin
    slope=np.min(rays[:,1]/np.linalg.norm(rays[:,[0,2]],axis=1))
    gap=np.maximum(0,np.maximum(lo-origin,origin-hi))
    visible=hi[:,1]+.02>=origin[1]+slope*np.hypot(gap[:,0],gap[:,2])
    a,b,c=vertices[visible].astype(float).transpose(1,0,2)
    u,v=b-a,c-a
    n=np.cross(u,v)
    delta=a-origin
    vx,vy=np.cross(delta,v),np.cross(u,delta)
    num=(n*delta).sum(1)
    def hit(r):
        den=n@r
        den[np.abs(den)<1.e-7]=np.nan
        w=-(vx@r)/den
        h=-(vy@r)/den
        return (num/den)[(w>=-1e-5)&(h>=-1e-5)&(w+h<=1.00001)]
    # 元のXYZをmmまたはcmで丸めた誤差を許す。屋根の表面自体を遮蔽にしない。
    error=np.min(np.abs(hit([0.,1.,0.])),initial=1.e6)
    hidden=0
    for r in rays:
        t=hit(r)
        hidden+=int(np.any((t>.10/np.linalg.norm(r))&(t<1)))
    return round(error,4),hidden

def main():
    f=(root/'graphics'/'stations.js').read_text(encoding='utf8')
    stations={s['slug']:s for s in json.loads(f[f.index('['):f.rindex(']')+1]) if s.get('slug')}
    shots=read(out/'layout.json')['result']
    rows=[]
    for slug,ids in names.items():
        elements=read(root/'geo_raw'/'osm_named'/f'{slug}.json')['elements']
        # 同じ頂点と面を geo_write.py が名札の有無に応じて分割して GLB に保存する。
        with np.load(root/'geo_raw'/'built'/f'{slug}.npz') as z:
            vertices=z['P'][z['F']]
        lo,hi=vertices.min(1),vertices.max(1)
        st=stations[slug]
        for osm,name in ids.items():
            source=next(e for e in elements if e['id']==osm)
            p=source.get('center',source)
            x=(p['lon']-st['lon'])*111320*math.cos(math.radians(st['lat']))
            z=(st['lat']-p['lat'])*110946
            for key,d in shots.items():
                if name not in d['names']:continue
                xyz=np.array(d['roofs'][name])
                times=np.array(d['samples'])
                times=times[times[:,4]>d['names'].index(name)]
                error,hidden=inspect(vertices,lo,hi,xyz,times[:,1:4])
                rows.append([key,slug,osm,source['tags']['name'],name,round(x,2),round(z,2),*xyz,error,len(times),hidden])
                if error>.02 or hidden:print('確認',rows[-1],flush=True)
    assert len(rows)==sum(len(s['names']) for s in shots.values())
    assert sum(r[-2] for r in rows)==sum(s['labels'] for s in shots.values())
    with (out/'roofs.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ショット','ファイル名','OSM ID','原名','画面名','OSM東','OSM南','屋根東','高さ','屋根南',
                    '鉛直誤差m','視線数','遮蔽数'])
        w.writerows(rows)
    print(len(rows),'名札',sum(r[-2] for r in rows),'視線',sum(r[-1] for r in rows),'遮蔽')

if __name__=='__main__':main()
