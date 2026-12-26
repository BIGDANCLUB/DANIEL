"""アクセントの確かめ：VOICEVOX（アクセント辞書）の読みを見本に、1音ずつ高さを比べる。 accent.py 番号...   （VOICEVOX を 50021 で起動しておく）
corr＝見本の高低との一致（1に近いほど正しい）。Geminiの採点は、見本を言葉で与えると同じ答えを返すので使わない。"""
import glob,io,json,sys,urllib.parse,urllib.request,wave
import numpy as np, pyworld as pw
from polish import load,tight,R
B='http://127.0.0.1:50021/'
SAY=json.load(open('accent_text.json'))          # 番号 → 見本に読ませる文
import os
KANA=json.load(open('accent_kana.json')) if os.path.exists('accent_kana.json') else {}
def post(p,d=None): return urllib.request.urlopen(urllib.request.Request(B+p,data=json.dumps(d).encode() if d else b'',headers={'Content-Type':'application/json'},method='POST'),timeout=40).read()
H=240; WIN=np.hanning(1024)
mel=np.linspace(0,2595*np.log10(1+8000/700),42); hz=700*(10**(mel/2595)-1); fb=np.fft.rfftfreq(1024,1/R); FB=np.array([np.clip(np.minimum((fb-a)/(b-a),(c-fb)/(c-b)),0,None) for a,b,c in zip(hz,hz[1:],hz[2:])])
DCT=np.cos(np.pi/40*(np.arange(40)+.5)[None]*np.arange(1,14)[:,None])
def feat(x):
    x=np.pad(x,512); n=(len(x)-1024)//H; S=np.abs(np.fft.rfft(np.stack([x[i*H:i*H+1024]*WIN for i in range(n)]),axis=1))**2; m=np.log(S@FB.T+1e-6)@DCT.T; return (m-m.mean(0))/(m.std(0)+1e-6)
def f0(x): f,t=pw.harvest(x,R,70,750,10.); return np.where(f>0,12*np.log2(np.maximum(f,1)),np.nan)
def dtw(A,Bm):
    D=((A[:,None]-Bm[None])**2).sum(-1)**.5; n,m=D.shape; C=np.full((n+1,m+1),np.inf); C[0,0]=0
    for i in range(1,n+1):
        for j in range(1,m+1): C[i,j]=D[i-1,j-1]+min(C[i-1,j-1],C[i-1,j]+.3,C[i,j-1]+.3)
    i,j=n,m; P=[]
    while i and j: P.append((i-1,j-1)); k=np.argmin([C[i-1,j-1],C[i-1,j],C[i,j-1]]); i,j=(i-1,j-1) if k==0 else (i-1,j) if k==1 else (i,j-1)
    return P[::-1]
def ref(n):
    q=json.loads(post('audio_query?speaker=13&text='+urllib.parse.quote(SAY.get(n,'あ'))))
    if n in KANA: q['accent_phrases']=json.loads(post('accent_phrases?speaker=13&is_kana=true&text='+urllib.parse.quote(KANA[n])))   # 人が決めた正しいアクセント（辞書はまちがうことがある）
    q['prePhonemeLength']=q['postPhonemeLength']=.05; q['outputSamplingRate']=R; q['outputStereo']=False; w=wave.open(io.BytesIO(post('synthesis?speaker=13',q))); x=np.frombuffer(w.readframes(10**9),'<i2')/32768.; t=.05; M=[]
    for p in q['accent_phrases']:
        for k,m in enumerate(p['moras']):
            d=(m['consonant_length'] or 0); a=t+d; t+=d+m['vowel_length']; hi=(k>0 or p['accent']==1) and k<p['accent']; M.append((m['text'],a,t,hi,m['pitch'],k==0))
        if p.get('pause_mora'): t+=p['pause_mora']['vowel_length']
    return x,M
if __name__=='__main__':
    DIR='takes'
    if sys.argv[1]=='lines': DIR='lines'; sys.argv.pop(1)     # accent.py lines 番号…＝いま使っている声
    for n in sys.argv[1:]:
        x,M=ref(n); X=feat(x); print('##',n,SAY[n],' 見本:',''.join(('｜' if s else '')+(m if not h else f'[{m}]') for m,_,_,h,_,s in M)); rows=[]
        for f in sorted(glob.glob(f'{DIR}/{n}_*.wav')):
            y=tight(load(f)); P=dtw(X,feat(y)); g=f0(y); v=[]
            for m,a,b,h,p,s in M: J=[j for i,j in P if a*R/H<=i<b*R/H and j<len(g)]; z=g[J] if J else np.array([np.nan]); v.append(np.nanmedian(z) if np.any(~np.isnan(z)) else np.nan)
            v=np.array(v); e=np.array([12*np.log2(np.exp(p)) if p>0 else np.nan for *_,p,_ in M]); ok=~np.isnan(v)&~np.isnan(e); c=np.corrcoef(v[ok],e[ok])[0,1] if ok.sum()>3 else 0; hi=np.array([h for *_,h,_,_ in M]); gap=np.nanmean(v[hi])-np.nanmean(v[~hi]); md=np.nanmedian(v); rows.append((c,f[6:-4].replace('_kanamori',''),gap,len(y)/R,' '.join(f"{m}{'..' if np.isnan(q) else f'{q-md:+.0f}'}" for (m,*_),q in zip(M,v))))
        for c,f,gap,d,s in sorted(rows,reverse=True): print(f'  {f:7s} corr{c:+.2f} 高低差{gap:+.1f} {d:.2f}s | {s}')
