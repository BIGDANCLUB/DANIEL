"""アクセント（単語の高低）の測定と修正。見本＝VOICEVOX（アクセント辞書）。声の質・速さ・息はそのまま、高さの線だけを Praat の PSOLA で直す。
accfix.py score 番号...        takes の全部を採点（句ごとの一致 pc、-1〜1）
使う側：fix(x, n, gain, keep) → 直した音"""
import glob,json,os,sys
import numpy as np, pyworld as pw, numba, parselmouth
from parselmouth.praat import call
from accent import ref,feat,H
from polish import load,tight,R
@numba.njit(cache=True)
def _dtw(D):
    n,m=D.shape; C=np.full((n+1,m+1),np.inf); C[0,0]=0
    for i in range(1,n+1):
        for j in range(1,m+1): C[i,j]=D[i-1,j-1]+min(C[i-1,j-1],C[i-1,j]+.3,C[i,j-1]+.3)
    i,j=n,m; P=[]
    while i>0 and j>0:
        P.append((i-1,j-1)); a,b,c=C[i-1,j-1],C[i-1,j],C[i,j-1]
        if a<=b and a<=c: i-=1; j-=1
        elif b<=c: i-=1
        else: j-=1
    return P[::-1]
def dtw(A,B): return _dtw(np.sqrt(np.maximum((A**2).sum(1)[:,None]+(B**2).sum(1)[None]-2*A@B.T,0)))
_ref={}
def reference(n):      # 見本は1回だけ作って .ref/ に置く
    if n not in _ref:
        import hashlib,pickle; from accent import KANA,SAY
        k='.ref/'+hashlib.sha1((n+KANA.get(n,SAY.get(n,''))).encode()).hexdigest()[:16]
        if os.path.exists(k): _ref[n]=pickle.load(open(k,'rb'))
        else:
            x,M=ref(n); _ref[n]=(feat(x),M); os.makedirs('.ref',exist_ok=True); pickle.dump(_ref[n],open(k+f'.{os.getpid()}','wb')); os.replace(k+f'.{os.getpid()}',k)
    return _ref[n]
def pitch(x):      # 半音。フレーム10ms。Praat の自己相関（オクターブのとびちがいを抑える）
    p=parselmouth.Sound(x,R).to_pitch_ac(time_step=.01,pitch_floor=75,pitch_ceiling=800,octave_cost=.02,octave_jump_cost=.9,voiced_unvoiced_cost=.14); f=p.selected_array['frequency']; t=p.xs(); n=len(x)//H+1; o=np.full(n,np.nan)
    for a,v in zip(t,f):
        i=int(round(a*R/H))
        if v>0 and 0<=i<n: o[i]=12*np.log2(v)
    return o
def align(x,n):
    X,M=reference(n); P=dtw(X,feat(x)); P=np.array(P); g=pitch(x); out=[]; ph=-1
    for m,a,b,h,p,s in M:
        ph+=bool(s); q=(P[:,0]>=a*R/H)&(P[:,0]<b*R/H); J=P[q,1]; J=J[J<len(g)]; z=g[J] if len(J) else np.array([np.nan]); v=np.nanmedian(z) if np.any(~np.isnan(z)) else np.nan
        out.append(dict(m=m,ph=ph,hi=h,e=12*np.log2(np.exp(p)) if p>3 else np.nan,v=v,a=J.min()*H/R if len(J) else np.nan,b=(J.max()+1)*H/R if len(J) else np.nan))
    return out,g
def score(x,n):
    A,_=align(x,n); r=[]; w=[]
    for k in range(A[-1]['ph']+1):
        z=[(q['v'],q['e']) for q in A if q['ph']==k and not np.isnan(q['v']) and not np.isnan(q['e'])]
        if len(z)<3: continue
        v,e=np.array(z).T
        if v.std()<.05 or e.std()<.05: continue
        r.append(np.corrcoef(v,e)[0,1]); w.append(len(z))
    v=np.array([q['v'] for q in A]); e=np.array([q['e'] for q in A]); ok=~np.isnan(v)&~np.isnan(e); c=np.corrcoef(v[ok],e[ok])[0,1] if ok.sum()>3 else 0
    return (float(np.average(r,weights=w)) if r else float(c)),float(c),float(np.nanpercentile(v,95)-np.nanpercentile(v,8)),A
def fix(x,n,gain=1.5,keep=.0,step=None):
    """句の中の高低は見本×gain、句ごとの高さは録音のまま（行きすぎは狭める）。keep＝もとの線を残す割合"""
    A,g=align(x,n); K=A[-1]['ph']+1; med=np.nanmedian([q['v'] for q in A]); E=np.nanmean([q['e'] for q in A]); T=[]
    for k in range(K):
        q=[a for a in A if a['ph']==k]; v=np.nanmean([a['v'] for a in q]) if any(not np.isnan(a['v']) for a in q) else med; e=np.nanmean([a['e'] for a in q]) if any(not np.isnan(a['e']) for a in q) else E
        base=med+np.clip(.6*(v-med)+.6*(e-E),-4,5)
        for a in q:
            if np.isnan(a['a']) or np.isnan(a['e']): continue
            T.append(((a['a']+a['b'])/2,(1-keep)*(base+gain*(a['e']-e))+keep*(a['v'] if not np.isnan(a['v']) else base)))
    T=sorted(T); s=parselmouth.Sound(x,R); lo,hi=2**((np.nanpercentile(g,3)-5)/12),2**((np.nanpercentile(g,98)+5)/12); M=call(s,'To Manipulation',.01,max(65,lo),min(900,hi)); t=call('Create PitchTier','t',0,s.duration)
    for a,b in T: call(t,'Add point',float(a),float(2**(b/12)))
    call([t,M],'Replace pitch tier'); return call(M,'Get resynthesis (overlap-add)').values[0]
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    def one(n):
        rows=[]
        for f in sorted(glob.glob(f'takes/{n}_*_np*.wav')+glob.glob(f'lines/before/{n}_*.wav')+glob.glob(f'lines/{n}_*.wav')):
            try: p,c,r,_=score(tight(load(f)),n); rows.append((round(p,2),round(c,2),round(r,1),f.replace('takes/','')))
            except Exception as e: rows.append((-9,0,0,f+str(e)[:60]))
        return n,rows
    from accent import KANA
    with ProcessPoolExecutor(4) as ex:
        for n,rows in ex.map(one,sys.argv[2:] or sorted(KANA)): print(n,KANA[n],'|',' '.join(f"{q[3].split('_')[-1][:-4] if 'lines' not in q[3] else ('前' if 'before' in q[3] else 'いま')}:{q[0]}/{q[1]}/{q[2]}" for q in sorted(rows,key=lambda q:-(q[0]+q[1]))))
