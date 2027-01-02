"""録音が見本（金森）と同じ人に聞こえるか＋かな書き起こし。 who.py ファイル...（順番は混ぜて、1本ずつ別々に聞かせる）"""
import base64,json,os,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
W=lambda f:{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}
def f(x):
    P=[{"text":"見本A・B（同じ人物の声）："},W('../../dm010/audio/lines/16_kanamori.wav'),W('../../dm010/audio/lines/07_kanamori.wav'),{"text":"録音："},W(x),{"text":"録音が見本と同じ人物に聞こえるか1〜10、聞こえた発音（ひらがな）、電子音のような雑音の有無。JSONだけ {\"same\":0,\"kana\":\"\",\"noise\":false}"}]
    r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":P}],"generationConfig":{"responseMimeType":"application/json"}}).encode(),headers={"x-goog-api-key":os.environ["GEMINI_API_KEY"],"Content-Type":"application/json"})
    for _ in range(3):
        try: return x,json.loads(json.load(urllib.request.urlopen(r,timeout=20))["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e: y=str(e)[:50]
    return x,y
with ThreadPoolExecutor(12) as ex: [print(a[6:-4],b) for a,b in ex.map(f,sys.argv[1:])]
