import base64,json,os,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
J=[l for l in json.load(open('lines.json')) if l['who']!='child' and (len(sys.argv)<2 or l['n'].lstrip('0') in sys.argv[1:])]
def W(f): return {"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}
def ask(l):
    q=f"アニメのセリフ「{l['text']}」の録音が2つあります（語尾の伸ばしは自由）。それぞれ heard=聞こえたとおりの書き起こし、emotion=感情と抑揚(1-10)、clean=機械っぽさやノイズのなさ(1-10) を、JSON {{\"A\":{{\"heard\":\"\",\"emotion\":0,\"clean\":0}},\"B\":{{...}},\"note\":\"20字以内\"}} だけで。"
    n=os.path.basename(l['file'])[:-4]
    b={"contents":[{"parts":[{"text":q},{"text":"A"},W(f'takes/{n}_now.wav'),{"text":"B"},W(l['file'])]}],"generationConfig":{"responseMimeType":"application/json"}}
    r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps(b).encode(),headers={"x-goog-api-key":os.environ["GEMINI_API_KEY"],"Content-Type":"application/json"})
    for _ in range(3):
        try: return l,json.loads(json.load(urllib.request.urlopen(r,timeout=45))["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e: x={"note":"ERR "+str(e)[:60]}
    return l,x
with ThreadPoolExecutor(8) as ex:
    for l,x in ex.map(ask,J):
        a,b=x.get('A',{}),x.get('B',{}); print(l['n'],l['text'],'| 前',a.get('emotion'),a.get('clean'),'| 新',b.get('emotion'),b.get('clean'),b.get('heard'),'|',x.get('note'))
