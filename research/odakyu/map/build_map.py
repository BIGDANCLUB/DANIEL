import json,re,collections
S='/tmp/claude-0/s/543040583316/scratchpad/'
R=json.load(open(S+'rail_raw.geojson'))['features'];P=json.load(open(S+'station_raw.geojson'))['features']
from PIL import Image,ImageDraw
W={'小田原線':'小田急小田原線','江ノ島線':'小田急電鉄江ノ島線','多摩線':'小田急電鉄多摩線'}
lines={k:[[[round(a,6) for a in c[:2]] for c in f['geometry']['coordinates']] for f in R if f['properties']['name']==v and f['geometry']['type']=='LineString'] for k,v in W.items()}
allp=[c for l in lines.values() for s in l for c in s]
st={}
for n in '新宿 代々木上原 下北沢 経堂 登戸 向ヶ丘遊園 小田急永山 小田急多摩センター 町田 中央林間 湘南台 藤沢 本厚木 開成 小田原 新百合ヶ丘 相模大野 黒川'.split():
    b=None
    for f in P:
        if f['properties']['name'] not in(n,n+'駅') or f['properties']['class'] in('bus_stop',) :continue
        g=f['geometry'];c=g['coordinates']
        while isinstance(c[0],list):c=c[0]
        d,q=min((((x-c[0])*.81)**2+(y-c[1])**2,(x,y)) for x,y in allp)
        if b is None or d<b[0]:b=(d,q,f['properties']['class'])
    st[n]=dict(lon=b[1][0],lat=b[1][1]) if b else None;print(n,b and (round(b[0]**.5*111000),'m',b[2]))
json.dump(dict(source='Overture Maps / OpenStreetMap contributors (ODbL)',lines=lines,stations=st),open('odakyu_map.json','w'),ensure_ascii=False)
X=[c[0] for c in allp];Y=[c[1] for c in allp];k=1500/((max(X)-min(X))*.813);T=lambda c:(50+(c[0]-min(X))*.813*k,50+(max(Y)-c[1])*k)
im=Image.new('RGB',(1600,int((max(Y)-min(Y))*k)+100),'white');d=ImageDraw.Draw(im)
from PIL import ImageFont;ft=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',22)
for (n,l),c in zip(lines.items(),('#0a6fc2','#e07b00','#2a9d4a')):
    for s in l:d.line([T(q) for q in s],fill=c,width=5)
for n,s in st.items():
    x,y=T((s['lon'],s['lat']));d.ellipse((x-7,y-7,x+7,y+7),fill='white',outline='black',width=2);d.text((x+10,y-26),n,fill='black',font=ft)
im.save(S+'map.png');print({n:len(l) for n,l in lines.items()},im.size)
