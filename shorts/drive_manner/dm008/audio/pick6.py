"""6話の声を見本に、同じ人物に聞こえる録音を選ぶ。 pick6.py [番号...]（dm008/audio か dm009/audio で実行。今の声 z も混ぜる）"""
import base64,json,os,random,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
W=lambda f:{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}
REF=['../../dm006/audio/lines/'+x+'_kirara.wav' for x in('02','04','09b','20')]
S=[x for x in json.load(open('v6/src.json')) if len(sys.argv)<2 or x[0] in sys.argv[1:]]
def ask(x):
    n,t,*_=x; F=[f'v6/{n}_{k}.wav' for k in 'abcdef' if os.path.exists(f'v6/{n}_{k}.wav')]+[f'lines/{n}_kirara.wav']; random.Random(n).shuffle(F)
    P=[{"text":"アニメのギャル系ママ「キララ」（29歳）の、初登場の回の声です。見本を4つ聞かせます。"},*map(W,REF),{"text":f"次は別の回のセリフ「{t}」の録音候補です。same：見本と同じ人物・同じ声質に聞こえるか、accent：日本語のイントネーションの自然さ、emo：怒りや見下しの感情の強さと上げ下げ、clean：最初と最後が切れていないか・余計な音がないか、を各1〜10。heard：聞こえたとおり。note：20字以内。点に差をつける。JSON配列だけ [{{\"i\":0,\"same\":0,\"accent\":0,\"emo\":0,\"clean\":0,\"heard\":\"\",\"note\":\"\"}}]"}]
    for i,f in enumerate(F): P+=[{"text":f"候補{i}"},W(f)]
    r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":P}],"generationConfig":{"responseMimeType":"application/json"}}).encode(),headers={"x-goog-api-key":os.environ["GEMINI_API_KEY"],"Content-Type":"application/json"}); err=''
    for _ in range(3):
        try: return n,t,F,json.loads(json.load(urllib.request.urlopen(r,timeout=45))["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e: err=str(e)[:80]
    return n,t,F,err
with ThreadPoolExecutor(10) as ex:
    for n,t,F,R in ex.map(ask,S):
        print('##',n,t)
        if isinstance(R,str): print(R); continue
        for x in sorted(R,key=lambda x:-(x['same']*1.3+x['accent']*1.2+x['emo']+.6*x['clean'])): print('  ',F[x['i']][-7:-4].replace('ara','今 '),*[k+str(x[k]) for k in('same','accent','emo','clean')],x['heard'],'|',x['note'])
