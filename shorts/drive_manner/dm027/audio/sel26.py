import json,glob,sys
from concurrent.futures import ProcessPoolExecutor as P
from rank3 import f0
from scan import one
if __name__=='__main__':
    F=sorted(sum([glob.glob(f'takes/{n}_kanamori_[vw]*.wav') for n in sys.argv[1:]],[]))
    with P(4) as e: A=list(e.map(f0,F,chunksize=4)); B=list(e.map(one,F,chunksize=4))
    G={a[0]:(a[1],a[2],a[3],b[1],b[2]) for a,b in zip(A,B)}; json.dump(G,open('sel26.json','w')); C=[]
    T={m['n']:m['text'] for m in json.load(open('lines.json'))}
    for n in sorted({f.split('/')[1][:2] for f in F}):
        K=[f for f in F if f[6:8]==n]; L=sorted(G[f][0] for f in K)[len(K)//3]
        sc=lambda f: G[f][3]+.5*G[f][4]-2.2*max(0,G[f][2]-.05)-.35*max(0,G[f][0]-L)-max(0,200-G[f][1][1])/150
        K.sort(key=sc,reverse=True); print(n,T.get(n),' '.join(f"{f.split('_')[-1][:-4]}[{G[f][3]}/{G[f][4]} 高{G[f][1][1]} 低{G[f][2]} {G[f][0]}s]" for f in K[:6])); C.append(n+':'+','.join(f.split('_')[-1][:-4] for f in K[:6]))
    open('cand26.txt','w').write(' '.join(C))
