import base64,json,os,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
T={m['n']:m['text'] for m in json.load(open('lines.json'))}
def ask(f,q,model='gemini-pro-latest'):
    r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",data=json.dumps({"contents":[{"parts":[{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}},{"text":q}]}],"generationConfig":{"responseMimeType":"application/json"}}).encode(),headers={"x-goog-api-key":os.environ["GEMINI_API_KEY"],"Content-Type":"application/json"})
    for _ in range(2):
        try: return json.loads(json.load(urllib.request.urlopen(r,timeout=45))["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e: y=str(e)[:60]
    return y
def f(a):
    n,t=a; p=f'takes/{n}_kanamori_{t}.wav'; return n,t,ask(p,'聞こえたとおりに、ひらがなで書き取って。JSONだけ {"kana":""}','gemini-3.8-flash'),ask(p,f'セリフ「{T[n]}」。東京の話し言葉として、アクセント・イントネーションがどれだけ自然か1〜10（怒鳴り声・感情は減点しない）。おかしい単語があれば書く。JSONだけ {{"score":0,"bad":""}}')
J=[tuple(a.split(':')) for a in sys.argv[1:]]
with ThreadPoolExecutor(20) as e:
    for r in e.map(f,J): print(*r,flush=True)
