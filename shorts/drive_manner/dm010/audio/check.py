"""録音を1本ずつ、聞こえた発音のかな・余計な声・声の自然さで確かめる。 check.py [番号...]"""
import base64,glob,json,os,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
from pros import stats
T={m['n']:m for m in json.load(open('lines.json'))}; W=lambda f:{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}
REF={'kanamori':['../../dm009/audio/lines/09_kanamori.wav','../../dm009/audio/lines/05_kanamori.wav'],'minase':['../../dm008/audio/lines/11_minase.wav','../../dm007/audio/lines/'+[f for f in os.listdir('../../dm007/audio/lines') if 'minase' in f and f.endswith('.wav')][0]]}
F=[f for f in sorted(glob.glob('takes/*.wav')) if len(sys.argv)<2 or os.path.basename(f).split('_')[0] in sys.argv[1:]]
def ask(f):
    m=T[os.path.basename(f).split('_')[0]]; P=[]
    if m['who'] in REF: P=[{"text":"同じ人物の声の見本："},*map(W,REF[m['who']])]
    P+=[{"text":"次の録音を評価。kana：聞こえた発音をそのままひらがなで（推測で補わない・指示文など余計な声も書く）。accent：日本語のイントネーションの自然さ、emo：感情のはっきりさ、same：見本と同じ人物に聞こえるか（見本がなければ、おだやかな30代男性らしさ）、各1〜10。note：15字以内。JSONだけ {\"kana\":\"\",\"accent\":0,\"emo\":0,\"same\":0,\"note\":\"\"}"},W(f)]
    r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":P}],"generationConfig":{"responseMimeType":"application/json"}}).encode(),headers={"x-goog-api-key":os.environ["GEMINI_API_KEY"],"Content-Type":"application/json"}); e=''
    for _ in range(3):
        try: x=json.loads(json.load(urllib.request.urlopen(r,timeout=40))["candidates"][0]["content"]["parts"][0]["text"]); return f,m,x
        except Exception as ex_: e=str(ex_)[:60]
    return f,m,{'kana':'ERR '+e}
with ThreadPoolExecutor(12) as ex:
    for f,m,x in ex.map(ask,F): print(os.path.basename(f)[:-4],stats(f)['sec'],'|',m['text'],'|',x.get('kana'),'|',x.get('accent'),x.get('emo'),x.get('same'),x.get('note'))
