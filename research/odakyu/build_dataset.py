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
if __name__=='__main__':
    res=[]
    for l,ss in LINES.items():
        for s in ss.split():
            if s in T:res.append((l,s,'yearbook',T[s]));continue
            p=f'{W}/{s}.txt'
            if not os.path.exists(p):print('未取得',s);continue
            w=wiki(s);print(s,[(h[:0]+str(len(d)),d.get(2001),d.get(2024)) for h,d in w])
    print({s:len(d) for _,s,_,d in res})
