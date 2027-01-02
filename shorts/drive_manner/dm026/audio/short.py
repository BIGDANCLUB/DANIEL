import glob,json,numpy as np,pyworld
from polish import load,tight,R
from concurrent.futures import ProcessPoolExecutor
def f(p):
    x=tight(load(p),.12); f0,_=pyworld.harvest(x,R,f0_floor=60,f0_ceil=700,frame_period=10.); v=f0[f0>0]; e=np.sqrt(np.convolve(x*x,np.ones(480)/480,'same'))[::240]; e=e[e>e.max()*.05]
    return p,round(float(12*np.log2(np.percentile(v,95)/np.percentile(v,8))),1) if len(v)>8 else 0,round(float(20*np.log10(np.percentile(e,95)/np.percentile(e,20))),1),round(len(x)/R,2)
if __name__=='__main__':
    S={r[0]:(r[1],r[2]) for r in json.load(open('scan_nat.json'))}
    with ProcessPoolExecutor(4) as ex: G={p:[a,b,c] for p,a,b,c in ex.map(f,S,chunksize=4)}
    json.dump(G,open('range.json','w')); C=[]
    def sc(p): a,b=S[p]; r,e,s=G[p]; return max(-1,a)+.5*max(-1,b)+.10*min(r,20)+.02*min(e,25)-.35*max(0,s-2.6)
    for m in json.load(open('lines.json')):
        n=m['n']; c=sorted([p for p in S if p.startswith(f"takes/{n}_")],key=sc,reverse=True); k=4 if m['who']!='trucker' else 12
        print(n,m['text'],' '.join(f"{p[9:-4]}[{S[p][0]}/{S[p][1]} 幅{G[p][0]} {G[p][2]}s]" for p in c[:k][:6]))
        if m['who']!='trucker': C.append(n+':'+','.join(p.split('_')[-1][:-4] for p in c[:4]))
    open('cand.txt','w').write(' '.join(C))
