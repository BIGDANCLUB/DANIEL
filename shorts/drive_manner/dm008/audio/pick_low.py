import base64,glob,json,os,urllib.request
from concurrent.futures import ThreadPoolExecutor
from pros import stats
T={l['n'].lstrip('0'):l['text'] for l in json.load(open('lines.json')) if l['who']=='kirara'}
W=lambda f:{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}
REF='../../dm006/audio/lines/'
def ask(n):
    F=sorted(glob.glob(f"takes/{n if n[-1] in 'ab' else n.zfill(2)}_kirara_L[xy][05-9].wav"))
    P=[{"text":"低い地声ですごむ、高圧的な元ヤンのギャルママ（29歳）の役です。まず、合格している同じ人物の声の見本を2つ聞かせます。"},W(REF+'20_kirara.wav'),W(REF+'04_kirara.wav'),
     {"text":f"次は、セリフ「{T[n]}」の録音候補です。①accent：日本語のアクセント・イントネーションの自然さ ②power：高圧的で、低くすごむ所があり、感情の上げ下げがはっきりしているか（キンキン高いだけの声・棒読みは低い点） ③same：見本と同じ人物に聞こえるか、を各1〜10。heard：聞こえたとおり。note：20字以内。点に差をつける。JSON配列だけ [{{\"i\":0,\"accent\":0,\"power\":0,\"same\":0,\"heard\":\"\",\"note\":\"\"}}]"}]
    for i,f in enumerate(F): P+=[{"text":f"候補{i}"},W(f)]
    r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":P}],"generationConfig":{"responseMimeType":"application/json"}}).encode(),headers={"x-goog-api-key":os.environ["GEMINI_API_KEY"],"Content-Type":"application/json"})
    for _ in range(3):
        try: R=json.loads(json.load(urllib.request.urlopen(r,timeout=60))["candidates"][0]["content"]["parts"][0]["text"]);return n,F,R
        except Exception as e: err=str(e)[:80]
    return n,F,[]
import sys
if len(sys.argv) > 1: T = {k: v for k, v in T.items() if k in sys.argv[1:]}
with ThreadPoolExecutor(6) as ex:
    for n,F,R in ex.map(ask,T):
        print('##',n,T[n])
        for x in sorted(R,key=lambda x:-(x['accent']*1.3+x['power']+.6*x['same'])):
            s=stats(F[x['i']]);print('  ',F[x['i']][-7:-4],'ac',x['accent'],'pw',x['power'],'same',x['same'],x['heard'],'|',x['note'],s['sec'],s['med'],s['lo'],s['dyn'])
