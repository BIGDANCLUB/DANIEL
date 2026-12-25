"""選んだ録音 → pick.json（間をつめた長さの 1/r の速さ）→ 合計。 choose.py 速さ"""
import json,sys
from polish import load,tight,R
S={'10':'y2','13':'y3','22':'y2','25':'p1','26':'y1','24':'p0'}; S.update(json.load(open('s2.json')) if __import__('os').path.exists('s2.json') else {}); r=float(sys.argv[1])
P={}; tot=0; W=0
for m in json.load(open('lines.json')):
    n=m['n']; src=f"{n}_{m['who']}_{S.get(n,'y0')}"; d=len(tight(load(f'takes/{src}.wav')))/R; k=r if m['who']!='minase' else 1.08; P[n.lstrip('0')]=[src,1,0,round(max(d/k,.6),2)]; tot+=d; W+=d/k; print(n,src[-2:],round(d,2),end=' / ')
json.dump(P,open('pick.json','w'),ensure_ascii=False,indent=1); print('\n元',round(tot,1),'→',round(W,1),'本数',len(P))
