"""直す前と後の聞きくらべ（順番は毎回入れかえる）。 ab.py 番号...""" 
import base64,json,random,subprocess,sys,urllib.request,os
from concurrent.futures import ThreadPoolExecutor
P=json.load(open('picks.json')); T={m['n']:m for m in json.load(open('lines.json'))}
wav=lambda f:{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}
def f(n):
    w=T[n]['who']; a,b=f'takes/{n}_{w}_{P[n][0]}.wav',f'fixed/{n}_{w}.wav'; sw=random.random()<.5; A,B=(b,a) if sw else (a,b)
    q=[{"text":f"同じセリフ「{T[n]['text']}」の2つの録音です。A："},wav(A),{"text":"B："},wav(B),{"text":'標準語（東京）の話者として厳しく聞いてください。JSONだけで：{"accA":0-10の単語アクセントの正しさ,"accB":同,"natA":0-10の声の自然さ（機械っぽさ・加工のにごりがないほど高い）,"natB":同,"note":"おかしい語があれば短く"}'}]
    r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":q}],"generationConfig":{"responseMimeType":"application/json","temperature":0}}).encode(),headers={"Content-Type":"application/json","x-goog-api-key":os.environ["GEMINI_API_KEY"]})
    for _ in range(3):
        try:
            d=json.loads(json.load(urllib.request.urlopen(r,timeout=30))["candidates"][0]["content"]["parts"][0]["text"]); x=('B','A') if sw else ('A','B'); return n,'前',d['acc'+x[0]],d['nat'+x[0]],'後',d['acc'+x[1]],d['nat'+x[1]],('(A=後)' if sw else '(A=前)'),d.get('note')
        except Exception as e: y=str(e)[:60]
    return n,'ERR',y
with ThreadPoolExecutor(14) as ex:
    for r in ex.map(f,sys.argv[1:] or sorted(P)): print(*r)
