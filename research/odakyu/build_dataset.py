"""小田急70駅の1日平均乗降人員（FY2001-2024）をまとめる。
都内23駅：東京都統計年鑑（乗車+降車、千人/年 ÷ 日数）。神奈川47駅：Wikipedia各駅記事の年度別表（二次資料）。
使い方: python3 -I build_dataset.py <Wikipedia本文(駅名.txt)のフォルダ>"""
import csv,glob,re,sys,os,unicodedata as U
H=os.path.dirname(os.path.abspath(__file__));W=sys.argv[1]
LINES={"小田原線":"新宿 南新宿 参宮橋 代々木八幡 代々木上原 東北沢 下北沢 世田谷代田 梅ヶ丘 豪徳寺 経堂 千歳船橋 祖師ヶ谷大蔵 成城学園前 喜多見 狛江 和泉多摩川 登戸 向ヶ丘遊園 生田 読売ランド前 百合ヶ丘 新百合ヶ丘 柿生 鶴川 玉川学園前 町田 相模大野 小田急相模原 相武台前 座間 海老名 厚木 本厚木 愛甲石田 伊勢原 鶴巻温泉 東海大学前 秦野 渋沢 新松田 開成 栢山 富水 螢田 足柄 小田原",
"江ノ島線":"東林間 中央林間 南林間 鶴間 大和 桜ヶ丘 高座渋谷 長後 湘南台 六会日大前 善行 藤沢本町 藤沢 本鵠沼 鵠沼海岸 片瀬江ノ島","多摩線":"五月台 栗平 黒川 はるひ野 小田急永山 小田急多摩センター 唐木田"}
T={};num=lambda s:float(s.replace(',','').strip())
def norm(s):
    s=re.sub(r'\s','',U.normalize('NFKC',s)).replace('ケ','ヶ')
    return {'祖師谷大蔵':'祖師ヶ谷大蔵'}.get(s,s).replace('多摩センタ-','多摩センター')
for f in glob.glob(H+'/raw/*.csv'):
    y=int(f[-8:-4])
    for r in csv.reader(open(f)):
        if len(r)>14 and '小田急' in r[2] and r[6].strip():T.setdefault(norm(r[6]),{})[y]=round((num(r[9])+num(r[12]))*1000/(366 if (y+1)%4==0 else 365))
def cell(s):
    s=re.sub(r'<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->|\{\{[^{}]*\}\}','',s,flags=re.S);s=re.sub(r"'''|^[^|]*=[^|]*\|",'',s)
    m=re.search(r'\d{1,3}(?:,\d{3})+|\d{3,}',s);return int(m[0].replace(',','')) if m else None
def wiki(n):
    """小田急の列が見出しに出る表を返す: {年:乗降}。見出しは確認用に残す"""
    t=open(f'{W}/{n}.txt').read();out=[]
    t=re.sub(r'<ref[^>]*/>|<ref.*?</ref>','',t,flags=re.S)
    for tb in re.findall(r'\{\|.*?\n\|\}',t,flags=re.S):
        if '乗降人員' not in tb and '乗車人員' not in tb:continue
        rows=re.split(r'\n\|-.*',tb);d={}
        for r in rows:
            m=re.search(r'(20[0-2]\d)年',r)
            if not m:continue
            c=[x for ln in r.split('\n')[1:] if ln.startswith('|') for x in re.split(r'\|\|',ln[1:])][1:]
            d[int(m[1])]=[cell(x) for x in c]
        if d:out.append((re.sub(r'\s+',' ',rows[0]+(rows[1] if len(rows)>1 else ''))[:400],d))
    return out
# 乗車表の列位置（見出しを目視確認）。書いていない駅は小田急単独で 0=乗降,1=乗車
BOARD={'登戸':[1],'相模大野':[0,1],'海老名':[0],'厚木':[0],'小田原':[2],'中央林間':[0],'湘南台':[0],'藤沢':[1],'大和':[0]}
def kana(s):
    """{年:(乗降,乗車)}（小田急分のみ）"""
    out={}
    for h,d in wiki(s):
        cap=h[:h.find('!')]if '!' in h else h
        combo='乗降・乗車' in h or ('乗降' in h and '乗車' in h)
        for y,c in d.items():
            a=out.setdefault(y,[None,None])
            if combo and s not in BOARD:
                a[0]=a[0] or (c[0] if c else None);k=3 if '順位' in h else 1
                a[1]=a[1] or (c[k] if len(c)>k else None)
            elif '乗降' in h:a[0]=a[0] or (c[0] if c else None)
            else:
                v=[c[k] if len(c)>k else None for k in BOARD.get(s,[0])]
                if all(v):a[1]=a[1] or sum(v)
    return out
if __name__=='__main__':
    rows=[];wide=[]
    for l,ss in LINES.items():
        for s in ss.split():
            if s in T:src='東京都統計年鑑';g=lambda y:(T[s].get(y),'乗降')
            else:
                k=kana(s);src='Wikipedia(二次資料)'
                def g(y,k=k):
                    a=k.get(y,[None,None]);return (a[0],'乗降') if a[0] else (a[1]*2,'乗車×2推定') if a[1] else (None,'なし')
            for y in range(2001,2025):
                v,b=g(y);wide.append((l,s,y,v or '',b,src))
            (a,ba),(m,_),(z,_)=g(2001),g(2019),g(2024);rows.append((l,s,a,ba,m,z,src))
    with open(H+'/odakyu_stations_fy2001-2024.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['路線','駅','年度','1日平均乗降人員','数字の種類','出典']);w.writerows(wide)
    print('2001か2024が無い駅:',[(r[1],r[2],r[5]) for r in rows if not(r[2] and r[5])])
    ok=[r for r in rows if r[2] and r[5]];print(len(rows),'駅中',len(ok))
    for t,key in(('人数順',lambda r:r[5]-r[2]),('率順',lambda r:r[5]/r[2])):
        o=sorted(ok,key=key,reverse=True);print('##',t)
        for r in o[:16]+o[-14:]:print(r[1],f'{r[2]:,}{"*" if "推定" in r[3] else ""}',f'{r[4]:,}' if r[4] else '-',f'{r[5]:,}',f'{r[5]-r[2]:+,}',f'{(r[5]/r[2]-1)*100:+.1f}%')
