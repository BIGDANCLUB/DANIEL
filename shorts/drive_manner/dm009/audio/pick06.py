import base64,glob,json,os,urllib.request,random
W=lambda f:{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}
F=sorted(glob.glob('takes/06_kanamori_K*.wav')); random.Random(3).shuffle(F)
P=[{"text":"金森（ガラの悪い39歳男性）の声の見本："},W('lines/05_kanamori.wav'),W('lines/09_kanamori.wav'),{"text":"次は「そっち、はいれって！通れねぇよ！」の録音候補です。kana：聞こえた発音をひらがなで正確に（『はいれ』か『いれ』かに注意。推測で補わない）。same：見本と同じ声か、accent：イントネーションの自然さ、emo：怒りの勢い、各1〜10、点に差をつける。JSON配列だけ [{\"i\":0,\"kana\":\"\",\"same\":0,\"accent\":0,\"emo\":0,\"note\":\"\"}]"}]
for i,f in enumerate(F): P+=[{"text":f"候補{i}"},W(f)]
r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":P}],"generationConfig":{"responseMimeType":"application/json"}}).encode(),headers={"x-goog-api-key":os.environ["GEMINI_API_KEY"],"Content-Type":"application/json"})
for x in json.loads(json.load(urllib.request.urlopen(r,timeout=60))["candidates"][0]["content"]["parts"][0]["text"]): print(F[x['i']],x)
