"""録り直しの選び方：高低（句ごと・文全体）→ 上位だけ、発音・アクセント・自然さを聞いて採点。 sel.py [番号...]  → sel.json"""
import base64,glob,json,os,re,sys,urllib.request
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
from accent import KANA
from accfix import load,tight,score,R
T={m['n']:m for m in json.load(open('lines.json'))}; TOP=int(os.environ.get('TOP',4))
def one(f):
    n=os.path.basename(f).split('_')[0]
    try: x=tight(load(f)); p,c,r,_=score(x,n); return n,f,round(p,2),round(c,2),round(r,1),round(len(x)/R,2)
    except Exception as e: return n,f,-9,-9,0,0
wav=lambda f:{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}
def hear(a):
    n,f,*_=a; q=[{"text":f"セリフ「{T[n]['text']}」のつもりの録音です。標準語（東京）の話者として厳しく聞いてください。"},wav(f),{"text":'JSONだけで：{"kana":"聞こえたとおりのひらがな","acc":0-10（単語アクセントとイントネーションの自然さ）,"nat":0-10（人の声としての自然さ）,"emo":0-10（感情の伝わりやすさ）,"extra":余計な音や言葉があれば短く}'}]
    r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":q}],"generationConfig":{"responseMimeType":"application/json","temperature":0}}).encode(),headers={"Content-Type":"application/json","x-goog-api-key":os.environ["GEMINI_API_KEY"]})
    for _ in range(3):
        try: return a,json.loads(json.load(urllib.request.urlopen(r,timeout=25))["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e: y=str(e)[:50]
    return a,{'kana':'ERR '+y,'acc':0,'nat':0,'emo':0}
if __name__=='__main__':
    N=sys.argv[1:] or sorted(KANA); F=[f for n in N for f in sorted(glob.glob(f'takes/{n}_*_np*.wav'))+glob.glob(f'takes/{n}_*_nq*.wav')]
    from accfix import reference; [reference(n) for n in N]
    with ProcessPoolExecutor(4) as ex: S=list(ex.map(one,F,chunksize=4))
    top=[a for n in N for a in sorted([s for s in S if s[0]==n],key=lambda s:-(s[2]+s[3]))[:TOP]]
    with ThreadPoolExecutor(20) as ex: H=list(ex.map(hear,top))
    out={}
    for a,d in H: out.setdefault(a[0],[]).append((a,d))
    J={}
    for n in N:
        print(n,T[n]['text'])
        for a,d in out.get(n,[]):
            t=a[1].split('_')[-1][:-4]; print(f"   {t:5s} {a[2]:+.2f}/{a[3]:+.2f} 幅{a[4]} {a[5]}s | {d.get('kana')} | {d.get('acc')} {d.get('nat')} {d.get('emo')} {d.get('extra') or ''}"[:150]); J.setdefault(n,[]).append([t,*a[2:],d])
    json.dump(J,open('sel.json','w'),ensure_ascii=False,indent=1)
