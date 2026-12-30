"""録音の読みまちがいを落とす：台本を見せずに、ひらがなで書き取らせ、台本の読みとくらべる（1本2回）。dmXXX/audio で python3 ../../yomi.py [上位の数] → yomi.json（録音: 一致 0〜1）"""
import base64,difflib,io,json,os,re,sys,urllib.request,wave,glob
from concurrent.futures import ThreadPoolExecutor as TP
sys.path.insert(0,'.')
from polish import load,tight,R
from accent import KANA
N=int(sys.argv[1]) if len(sys.argv)>1 else 8; rank=json.load(open('rank.json')); L=json.load(open('lines.json')); O=json.load(open('yomi.json')) if os.path.exists('yomi.json') else {}
def norm(k):
    k=''.join(chr(ord(c)-0x60) if 'ァ'<=c<='ン' else c for c in str(k)); k=re.sub('[^ぁ-んー]','',k).replace('を','お').replace('は','わ').replace('へ','え').replace('づ','ず').replace('ぢ','じ'); k=re.sub('[っー]','',k); k=k.translate(str.maketrans('ぁぃぅぇぉ','あいうえお')); k=re.sub('([おこそとのほもよろごぞどぼぽょ])う',r'\1お',k); k=re.sub('([えけせてねへめれげぜでべぺ])い',r'\1え',k); return re.sub(r'([あいうえお])\1+',r'\1',k)
def hear(a):
    f,_=a; x=tight(load(f),.16); b=io.BytesIO(); w=wave.open(b,'wb'); w.setparams((1,2,R,0,'NONE','')); w.writeframes((x/abs(x).max()*.9*32767).astype('<i2').tobytes()); w.close()
    q='この音声を、聞こえたとおりに、ひらがなだけで書き取ってください。言いまちがい・かみ・音のぬけも、直さずそのまま書く。ひらがな以外は書かない。'
    r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":[{"text":q},{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(b.getvalue()).decode()}}]}]}).encode(),headers={"Content-Type":"application/json","x-goog-api-key":os.environ["GEMINI_API_KEY"]})
    for _ in range(3):
        try: return f,json.load(urllib.request.urlopen(r,timeout=30))["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception as e: pass
    return f,''
J=[(f"takes/{m['n']}_{m['who']}_{t}.wav",k) for m in L for t in rank.get(m['n'],[])[:N] for k in(0,1) if f"takes/{m['n']}_{m['who']}_{t}.wav" not in O]
G={}
with TP(40) as e:
    for f,s in e.map(hear,J): G.setdefault(f,[]).append(s)
for f,s in G.items():
    n=f[6:8]; v=[difflib.SequenceMatcher(None,norm(a),norm(KANA[n])).ratio() for a in s if a]; O[f]=[round(sum(v)/len(v),2) if v else 0,s[0][:40]]
json.dump(O,open('yomi.json','w'),ensure_ascii=False,indent=0)
for m in L: print(m['n'],' '.join(f"{t}:{O[f][0]}" for t in rank.get(m['n'],[])[:N] for f in [f"takes/{m['n']}_{m['who']}_{t}.wav"] if f in O))
