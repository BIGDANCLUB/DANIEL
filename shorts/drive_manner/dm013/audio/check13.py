"""13話の録音の採点：聞こえた発音、同じ人の声か（見本つき）、感情。1本ずつ別々に。 check11.py"""
import base64,glob,json,os,re,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
W=lambda f:{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}
A='../../dm006/audio/lines/'; B='../../dm008/audio/lines/'; REF={'kanamori':['../../dm010/audio/lines/08_kanamori.wav','../../dm010/audio/lines/16_kanamori.wav','../../dm010/audio/lines/24_kanamori.wav'],'kowamote':['../../dm005/audio/lines/07_kowamote.wav','../../dm005/audio/lines/09_kowamote.wav']}
T={m['n']:m for m in json.load(open('lines.json'))}
def f(x):
    n,w=os.path.basename(x)[:-4].split('_')[:2]; P=([{"text":"見本（同じ人物の声）："},*map(W,REF[w])] if w in REF else [])+[{"text":f"録音（セリフ「{T[n]['text']}」のつもり）："},W(x),{"text":"kana：聞こえた発音をひらがなで（推測で補わず、余計な声も書く）。same："+("見本と同じ人物に聞こえるか" if w in REF else "役（"+{'tokuda':'50歳くらいの図々しい普通のおばさん','clerk':'気の弱い20代女性の店員','manager':'腰の低い50代男性の店長','guest':'30代男性の客','machine':'感情のない案内音声'}[w]+"）に合うか")+"、emo：感情のはっきりさ、accent：イントネーションの自然さ、各1〜10。JSONだけ {\"kana\":\"\",\"same\":0,\"emo\":0,\"accent\":0}"}]
    r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":P}],"generationConfig":{"responseMimeType":"application/json"}}).encode(),headers={"x-goog-api-key":os.environ["GEMINI_API_KEY"],"Content-Type":"application/json"}); y=''
    for _ in range(3):
        try: return x,json.loads(json.load(urllib.request.urlopen(r,timeout=20))["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e: y=str(e)[:40]
    return x,{'kana':'ERR '+y}
F=sys.argv[1:] or sorted(glob.glob('takes/*.wav'))
with ThreadPoolExecutor(16) as ex:
    for x,d in ex.map(f,F): print(x[6:-4],'|',T[x[6:].split('_')[0]]['text'],'|',d.get('kana'),'|',d.get('same'),d.get('emo'),d.get('accent'))
