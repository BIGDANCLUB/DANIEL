"""自然な録音を、高低・長さ・速さで並べる。dmXXX/audio で：python3 ../../rank.py [出す数] → rank.json（番号: 上位の録音）"""
import json,re,sys
sys.path.insert(0,'.')
from polish import load,tight,R
from accent import KANA
N=int(sys.argv[1]) if len(sys.argv)>1 else 6; Z={}; O={}
for r in json.load(open('scan_nat.json')): Z.setdefault(r[0][6:8],[]).append(r)
mora=lambda k:len(re.sub("[ャュョァィゥェォ_'/、？]",'',k))
for n in sorted(Z):
    o=[]
    for r in Z[n]:
        x=load(r[0]); L=len(tight(x,.16))/R; v=mora(KANA[n])/max(.2,len(tight(x,.0))/R); o.append((round(max(-1,r[1])+.6*max(-1,r[2])-max(0,v-8)*.3,2),r[0].split('_')[-1][:-4],r[1],r[2],round(L,2),round(v,1)))
    o.sort(reverse=True); O[n]=[a[1] for a in o]; print(n,KANA[n],' '.join(f'{a[1]}:{a[2]}/{a[3]}/{a[4]}s/{a[5]}' for a in o[:N]))
json.dump(O,open('rank.json','w'))
