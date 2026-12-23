import sys,json,base64,os,urllib.request,wave,io,numpy as np
from polish import load,R
F=[f"takes/{n}_minase_{k}o.wav" for k in 'abc' for n in ('01','11','15','27')]
S=[]
for f in F:
    x=load(f);h=240;n=len(x)//h;e=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-6);on=e>-42;i=0
    while i<n:
        if on[i]:
            j=i
            while j<n and on[j:j+22].any(): j+=1
            if j-i>12: S.append((f,x[max(0,i-5)*h:(j+5)*h]))
            i=j
        i+=1
def b64(x):
    b=io.BytesIO();w=wave.open(b,'wb');w.setparams((1,2,R,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes());w.close();return base64.b64encode(b.getvalue()).decode()
P=[{"text":"短い日本語の音声が並びます。候補ごとに聞こえたとおり書き起こし、JSON配列だけ [{\"i\":0,\"t\":\"\"}]"}]
for i,(f,x) in enumerate(S): P+=[{"text":f"候補{i}"},{"inlineData":{"mimeType":"audio/wav","data":b64(x)}}]
r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":P}],"generationConfig":{"responseMimeType":"application/json"}}).encode(),headers={"x-goog-api-key":os.environ["GEMINI_API_KEY"],"Content-Type":"application/json"})
T={x['i']:x['t'] for x in json.loads(json.load(urllib.request.urlopen(r,timeout=70))["candidates"][0]["content"]["parts"][0]["text"])}
for i,(f,x) in enumerate(S):
    print(i,f[6:-4],round(len(x)/R,2),T.get(i)); w=wave.open(f'takes/pk/s{i:02}.wav','wb');w.setparams((1,2,R,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes());w.close()
