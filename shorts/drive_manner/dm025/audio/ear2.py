"""番号ごとに候補を続けて聞かせ、どれがいちばん自然かを選ばせる（1本ずつの採点より、ちがいが出やすい）。5回の多数決。 ear.py 16:np2,np8,np1 ..."""
import json,subprocess,sys,wave,collections
import numpy as np
from concurrent.futures import ThreadPoolExecutor as TP
from polish import load,tight,R
import random
T={m['n']:(m['who'],m['text']) for m in json.load(open('lines.json'))}; W=['A','B','C','D','E']
def g(a):
    n,c,k=a; r=random.Random(k); o=c[:]; r.shuffle(o); x=[]
    for t in o: y=tight(load(f'takes/{n}_{T[n][0]}_{t}.wav'),.16); x+=[y/abs(y).max()*.8,np.zeros(int(.9*R))]
    f=f'/tmp/claude-0/s/472038201879/scratchpad/ear_{n}_{k}.wav'; x=np.concatenate(x)
    with wave.open(f,'wb') as w: w.setparams((1,2,R,0,'NONE','')); w.writeframes((x*32767).astype('<i2').tobytes())
    q=f"同じセリフ「{T[n][1]}」の録音が{len(c)}本、続けて入っています（順に{'・'.join(W[:len(c)])}）。コメディのショート動画に使います。①東京の人が聞いて単語のアクセントが不自然な物、かんだ物、言葉が違う物は選ばない。②残った中で、抑揚がいちばん大きく、感情がゆたかで、棒読みに聞こえない物を1つ選ぶ。JSONだけで答える：{{\"best\":\"A\",\"worst\":\"B\",\"why\":\"短い理由\"}}"
    s=subprocess.run(['python3','/tmp/claude-0/s/472038201879/scratchpad/judge9.py',f,q],capture_output=True,text=True).stdout
    try: d=json.loads(s[s.index('{'):s.rindex('}')+1]); return n,o[W.index(d['best'])],o[W.index(d['worst'])],d.get('why','')
    except Exception: return n,None,None,''
J=[(a.split(':')[0],a.split(':')[1].split(','),k) for a in sys.argv[1:] for k in range(5)]
B=collections.defaultdict(collections.Counter)
with TP(24) as e:
    for n,b,w,y in e.map(g,J):
        if b: B[n][b]+=1; B[n][w]-=1
for a in sys.argv[1:]: n=a.split(':')[0]; print(n,T[n][1],dict(B[n].most_common()))
