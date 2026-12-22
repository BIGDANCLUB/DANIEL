"""第6版の指定カットを既存の --still で撮り、静止画と一覧を対応させる。"""
import json
import subprocess
import sys
from PIL import Image,ImageDraw,ImageFont
from review_v6 import TL,OUT,ROOT,DEST,save

def load(p):
    return json.loads(p.read_text(encoding='utf8'))
def lines(tl):
    return {l['id']:l for s in tl['scenes'] for l in s['lines']}
current=lines(TL)
old=lines(load(ROOT/'v5'/'timeline.json'))
changed=[id for id,q in current.items() if q['text']!=old[id]['text']]
assert len(changed)==22
pages=load(DEST/'text.json')['subtitles']
assert all(''.join(t for seg in pages[id] for t in seg['lines'])==l['text'] for id,l in current.items())
# ページ内の切り替えを別に採る。時刻は各発話内の画面が読める位置。
inside={'0-3':[11.61],'OS-1b':[62.45],'AK-2b':[131.78],'NP-3b':[188.83],
        'TK-1b':[358.29],'RC-1':[424.89,426.96],'SG-3':[216.93,219.12],
        'Z-3':[742.89],'Z-4':[747.15]}
proofs={}
for id in changed:
    picks=[round((q['start']+q['end'])/2,2) for q in pages[id]]
    for q in inside.get(id,[]):
        if min(abs(q-r) for r in picks)>.2:picks.append(q)
    proofs[id]=sorted(picks)
defs=[('1-2　乗車人員',20.86),('1-2　降車は対象外',22.55),('1-4　私鉄・地下鉄から',26.07),
      ('1-4　JR同士',29.36),('1-5　推定の注記',31.81)]
pins=[('0-1　渋谷',0),('0-2　駅名を伏せる',7.61),('1-4　乗り換え図',26.07),
      ('p1_osaki　大崎',84.02),('p1_akiba　秋葉原',143.29),('p1_nippori　日暮里',185.04),
      ('p1_shinagawa　品川',219.12),('ET-1　新大久保',229.03),('D1-4　渋谷',265.35),
      ('p2_shinokubo　新大久保',331.71),('p2_tokyo　東京',367.23),('p2_otsuka　大塚',414.83),
      ('p2_yurakucho　有楽町',485.08),('p2_shibuya　渋谷',517.35),('SB-3c　乗り換え図',539.78),
      ('SB-5　渋谷',555.46),('D2-2　品川',582.59),('R-4　品川',687.60),
      ('R-4b　東京',694.76),('R-4c　日暮里',701.75),('R-5　新大久保',709.15),
      ('R-5b　秋葉原',715.75),('R-6　大崎',726.75)]
scenes=[]
for idx,s in enumerate(TL['scenes'],1):
    a,b=s['start'],s['end']
    stamps=[0 if idx==1 else s['lines'][0]['start']+.48,(a+b)/2,
            b-.04 if s['id']=='credits' else s['lines'][-1]['end']-.48]
    for label,t in zip(['頭','中','終'],stamps):
        scenes.append((f"{idx:02}　{s['id']}　{label}",round(t,2)))
extra=[('OS-5',96.12),('OS-5b',100.08),('AK-4',149.78),('AK-4',152.21),('OT-2',412.19),
       ('R-6 発表直前',719.37),('R-6 発表直後',719.38),('R-6 降下',720.96),('R-6b',727.71)]
sets={'defs':defs,'landmarks':pins,'details':extra}
for i in range(3):sets[f'scenes_{i+1}']=scenes[24*i:24*(i+1)]
for i in range(3):
    sets[f'lines_{i+1}']=[(id,t) for id in changed[i*8:(i+1)*8] for t in proofs[id]]
times=sorted(set(t for rows in sets.values() for _,t in rows))
save('stills.json',dict(count=len(times),times=times,sheets=sets,changed=proofs))
def sheet(name,rows):
    font=ImageFont.truetype('C:/Windows/Fonts/NotoSansJP-VF.ttf',22)
    font.set_variation_by_axes([750])
    cols,w=(1,1120) if name=='defs' else (3,704)
    h=round(w*9/16)
    page=Image.new('RGB',((w+12)*cols+12,((len(rows)+cols-1)//cols)*(h+53)+14),'#0e1929')
    draw=ImageDraw.Draw(page)
    for i,(text,t) in enumerate(rows):
        x,y=12+(i%cols)*(w+12),5+i//cols*(h+53)
        draw.text((x,y),f'{t:06.2f} 秒',font=font,fill='#b4f786')
        draw.text((x+155,y),text,font=font,fill='#ebf3fc')
        with Image.open(OUT/'stills'/f't_{t:07.2f}.png') as im:
            assert im.size==(1920,1080)
            page.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y+40))
    page.save(DEST/(name+'.jpg'),quality=95,subsampling=0)
if __name__=='__main__':
    print('原寸',len(times),'枚',flush=True)
    if 'stills' in sys.argv:
        subprocess.run([sys.executable,'-B',str(ROOT/'tools'/'render.py'),'--still',*map(str,times)],check=True,stdout=subprocess.DEVNULL)
    for name,rows in sets.items():sheet(name,rows)
    print('画像一覧',len(sets),flush=True)
