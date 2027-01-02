import base64,json,os,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
T={m['n']:m['text'] for m in json.load(open('lines.json'))}
def ask(f,q,model='gemini-pro-latest'):
    r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",data=json.dumps({"contents":[{"parts":[{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}},{"text":q}]}],"generationConfig":{"responseMimeType":"application/json"}}).encode(),headers={"x-goog-api-key":os.environ["GEMINI_API_KEY"],"Content-Type":"application/json"})
    for _ in range(2):
        try: return json.loads(json.load(urllib.request.urlopen(r,timeout=45))["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e: y=str(e)[:60]
    return y
Q=lambda n:f'セリフ「{T[n]}」。だみ声の男が怒鳴ったり、あせったりしている演技です。東京の人が聞いて、単語のアクセントと文のイントネーションがどれだけ自然か1〜10。JSONだけ {{"score":0,"bad":""}}'
J=[(a.split(':')[0],t,k) for a in sys.argv[1:] for t in a.split(':')[1].split(',') for k in range(4)]
import collections; D=collections.defaultdict(list); X=collections.defaultdict(collections.Counter)
with ThreadPoolExecutor(24) as e:
    for (n,t,k),r in zip(J,e.map(lambda j: ask(f'takes/{j[0]}_{j[1]}.wav',Q(j[0])),J)):
        if isinstance(r,dict): D[n,t].append(r.get('score',0)); r.get('bad') and X[n,t].update([str(r['bad'])[:24]])
for k,v in D.items(): print(*k,round(sum(v)/len(v),1),v,dict(X[k]))
