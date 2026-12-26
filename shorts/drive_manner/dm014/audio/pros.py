# 抑揚：声の高さの幅（半音）と強弱の幅（dB）。 pros.py a.wav b.wav ...
import sys, subprocess, numpy as np
def load(f): return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f,'-ar','16000','-ac','1','-f','s16le','-']),'<i2')/32768.
def f0(x,lo=120,hi=1100):
    n=640;h=160;out=[];w=np.hanning(n)
    for i in range(0,len(x)-n,h):
        s=x[i:i+n]*w;e=np.sqrt((s*s).mean())
        S=np.fft.rfft(s,2048);r=np.fft.irfft(abs(S)**2);r/=r[0]+1e-9;a,b=int(16000/hi),int(16000/lo);k=a+int(np.argmax(r[a:b]))
        cand=[j for j in range(a+1,b-1) if r[j]>r[j-1] and r[j]>=r[j+1] and r[j]>.88*r[k]];k=cand[0] if cand else k
        out.append((e,16000/k if r[k]>.45 else 0))
    return np.array(out)
def stats(f):
    x=load(f);a=f0(x);ref=np.percentile(a[:,0],92);v=(a[:,1]>0)&(a[:,0]>.12*ref);p=a[v,1]
    if len(p)<5:return None
    s=12*np.log2(p/np.median(p));d=20*np.log10(a[a[:,0]>.05*ref,0]/ref+1e-6)
    return dict(sec=round(len(x)/16000,2),med=round(float(np.median(p))),lo=round(float(np.percentile(p,8))),hi=round(float(np.percentile(p,95))),range=round(float(np.percentile(s,95)-np.percentile(s,8)),1),dyn=round(float(np.percentile(d,90)-np.percentile(d,15)),1))
if __name__=='__main__':
    for f in sys.argv[1:]: print(f.split('/')[-1],stats(f))
