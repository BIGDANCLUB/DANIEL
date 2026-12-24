"""候補を聞きくらべて点をつける。 pick.py [番号...]"""
import base64,glob,json,os,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
from pros import stats
J={l['n']:l for l in json.load(open('lines.json'))};N=[n for n in J if len(sys.argv)<2 or n in sys.argv[1:]]
W=lambda f:{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}
REF={'kirara':['../../dm008/audio/approved_kirara/21_kirara.wav','../../dm008/audio/approved_kirara/14b_kirara.wav'],'kanamori':['../../dm005/audio/lines/01_kanamori.wav']}
WHO={'kirara':'低い地声で高圧的、平然として冷たい、元ヤンのギャルママ（29歳）','kanamori':'だみ声で、感情の起伏がとても激しい、ガラの悪い39歳の男'}
def ask(n):
    l=J[n];F=sorted(glob.glob(f"takes/{n}_*.wav"))
    P=[{"text":f"役：{WHO[l['who']]}。まず同じ人物の合格済みの声の見本です。"},*[W(f) for f in REF[l['who']] if os.path.exists(f)],{"text":f"次はセリフ「{l['text']}」の録音候補です。accent=イントネーションの自然さ、act=役に合った感情・迫力、tempo=テンポの良さ、same=見本と同じ人物か（各1〜10、点に差をつける）、heard=聞こえたとおり、note=15字以内。JSON配列だけ [{{\"i\":0,\"accent\":0,\"act\":0,\"tempo\":0,\"same\":0,\"heard\":\"\",\"note\":\"\"}}]"}]
    for i,f in enumerate(F): P+=[{"text":f"候補{i}"},W(f)]
    r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":P}],"generationConfig":{"responseMimeType":"application/json"}}).encode(),headers={"x-goog-api-key":os.environ["GEMINI_API_KEY"],"Content-Type":"application/json"})
    for _ in range(3):
        try: return n,F,json.loads(json.load(urllib.request.urlopen(r,timeout=50))["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e: pass
    return n,F,[]
with ThreadPoolExecutor(8) as ex:
    for n,F,R in ex.map(ask,N):
        print('##',n,J[n]['text'])
        for x in sorted(R,key=lambda x:-(x['accent']*1.2+x['act']*1.2+x['tempo']*.6+x['same'])):
            if x['i']<len(F): s=stats(F[x['i']]) or {};print('  ',F[x['i']].split('_')[-1][:-4],*[x[k] for k in('accent','act','tempo','same')],x['heard'],'|',x['note'],s.get('sec'),s.get('med'))
