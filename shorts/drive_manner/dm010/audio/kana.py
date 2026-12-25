import base64,json,os,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
W=lambda f:{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}
def f(m):
    P=[{"text":"見本（金森の声）："},W('../../dm009/audio/lines/09_kanamori.wav'),{"text":"録音："},W(m['file']),{"text":"録音の、聞こえた発音をひらがなだけで（推測で補わない）。続けて空白を1つあけ、見本と同じ人物に聞こえるかを1〜10の数字で。それだけ返す。"}]
    r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":P}]}).encode(),headers={"x-goog-api-key":os.environ["GEMINI_API_KEY"],"Content-Type":"application/json"})
    for _ in range(3):
        try: return m['n'],m['text'],json.load(urllib.request.urlopen(r,timeout=20))["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception as e: x=str(e)[:50]
    return m['n'],m['text'],x
L=[m for m in json.load(open('lines.json')) if m['n'] in sys.argv[1:]]
with ThreadPoolExecutor(8) as ex: [print(*x,sep=' | ') for x in ex.map(f,L)]
