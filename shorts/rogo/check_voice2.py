# 声の2周目：台本を見せずに書き起こし、読みを照らす（check_voice.py とは別の見方）。python3 check_voice2.py ep11
import json,subprocess,base64,os,urllib.request,concurrent.futures as cf,time,sys
ep=sys.argv[1];URL="https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent"
L=[(it['wav'],it['say'],round(it['t'],1)) for c in json.load(open(ep+'/timeline.json'))['cuts'] for it in c['items'] if 'wav' in it]
def ask(parts):
    b={"contents":[{"parts":parts}],"generationConfig":{"temperature":0,"responseMimeType":"application/json"}}
    for _ in range(4):
        try:
            r=urllib.request.Request(URL,data=json.dumps(b).encode(),headers={"Content-Type":"application/json","x-goog-api-key":os.environ["GEMINI_API_KEY"]})
            return json.loads(json.load(urllib.request.urlopen(r,timeout=90))["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e: time.sleep(4)
    return None
def f(a):
    p=subprocess.run(['ffmpeg','-v','error','-i',ep+'/'+a[0],'-ac','1','-ar','16000','-f','mp3','-'],capture_output=True).stdout
    return a,ask([{"inlineData":{"mimeType":"audio/mp3","data":base64.b64encode(p).decode()}},{"text":'この日本語を、発音どおり全部ひらがなで書き起こして。JSONで {"kana":"…"} だけ。'}])
T=[]
with cf.ThreadPoolExecutor(10) as ex:
    for a,j in ex.map(f,L): T.append({"t":a[2],"script":a[1],"heard":(j[0] if isinstance(j,list) else j or {}).get('kana')})
json.dump(T,open('/tmp/heard_voice2.json','w'),ensure_ascii=False)
bad=[]
def g(ch): return ask([{"text":"台本と、実際に聞こえた発音の一覧です。読みまちがい（宿=しゅく、10時=きゅうじ、人名のまちがい、数え方の誤り）、抜け、よけいな文があるものだけ選んで。ため息・のばし・助詞のはわ、をお・書き方のちがいは無視。JSON配列で [{\"t\":秒,\"why\":\"…\"}]。なければ []。\n"+json.dumps(ch,ensure_ascii=False)}])
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(g,[T[i:i+30] for i in range(0,len(T),30)]): bad+=r or []
for b in bad:
    x=next((x for x in T if abs(x['t']-float(b['t']))<0.06),{})
    print(b['t'],b['why'][:80],'|',x.get('script','')[:40],'=>',(x.get('heard') or '')[:60])
print(len(T),'行 / 要確認',len(bad))
