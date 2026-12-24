import base64,glob,json,os,urllib.request
J={l['n']:l for l in json.load(open('lines.json'))}
W=lambda f:{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}
from concurrent.futures import ThreadPoolExecutor
import random
def ask(n):
    l=J[n];F=[l['file']]+sorted(glob.glob(f"takes/{n}_*w?.wav"));random.seed(3);random.shuffle(F)
    who='低い地声で高圧的な元ヤンのギャルママ（29歳）。声が高すぎるのはだめ' if l['who']=='kirara' else 'まじめで人のよい40代後半の男性警察官。気持ちの変化がはっきり分かる'
    P=[{"text":f"役：{who}。"}]+([{"text":"同じ人物の合格済みの声の見本："},W('approved_kirara/21_kirara.wav')] if l['who']=='kirara' else [])+[{"text":f"セリフ「{l['text']}」の録音候補。accent=イントネーションの自然さ、act=感情、same=役と見本に合う声か（各1〜10、点に差をつける）、heard、note=15字以内。JSON配列だけ [{{\"i\":0,\"accent\":0,\"act\":0,\"same\":0,\"heard\":\"\",\"note\":\"\"}}]"}]
    for i,f in enumerate(F): P+=[{"text":f"候補{i}"},W(f)]
    r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":P}],"generationConfig":{"responseMimeType":"application/json"}}).encode(),headers={"x-goog-api-key":os.environ["GEMINI_API_KEY"],"Content-Type":"application/json"})
    for _ in range(3):
        try: return n,F,json.loads(json.load(urllib.request.urlopen(r,timeout=50))["candidates"][0]["content"]["parts"][0]["text"])
        except Exception: pass
    return n,F,[]
with ThreadPoolExecutor(6) as ex:
    for n,F,R in ex.map(ask,['13','16','25']):
        print('##',n,J[n]['text']);[print('  ','今の声' if F[x['i']].startswith('lines') else F[x['i']][-8:-4],x['accent'],x['act'],x['same'],x['heard'],'|',x['note']) for x in sorted(R,key=lambda x:-x['accent']*1.3-x['act']-x['same'])]
