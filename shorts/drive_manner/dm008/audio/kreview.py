import base64,json,os,urllib.request,wave,sys,numpy as np
from polish import load
def reel(F,o):
    x=np.concatenate([np.concatenate([load(f)/np.abs(load(f)).max()*.8,np.zeros(12000)]) for f in F]);w=wave.open(o,'wb');w.setparams((1,2,24000,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes());w.close()
import glob
N=[l['file'] for l in json.load(open('lines.json')) if l['who']=='kirara']
reel(N,'takes/pk/knew.wav');reel([f"takes/old/lines_v2/{os.path.basename(f)}" for f in N],'takes/pk/kold.wav');reel(sorted(glob.glob('../../dm006/audio/lines/*kirara*.wav')),'takes/pk/k6.wav')
W=lambda f:{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}
q="高圧的な元ヤンのギャルママの声の、3つの版です。Aは別の話（合格済み）。BとCは同じセリフ12本（ちょっと何してんの／子供の迎えなんだけど／ほら泣いちゃったじゃん／ちょっとくらい待てないの／まだ30分よ／ママ友と話してただけ／遠いの歩けっての／子供の迎えも許されないわけ／だから少子化が進むんでしょ／あんた子育ての敵よ／あんたが泣かせたんでしょ／聞いてんの）。A・B・Cそれぞれ、low=低くすごむ感じ、accent=イントネーションの自然さ、emotion=感情の強さ、clean=機械っぽさのなさ、を1〜10で。そのあと、いちばん新しい版Cで直した方がよいセリフを、理由つきで短く（最大3つ）。日本語で。"
r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":[{"text":q},{"text":"A"},W('takes/pk/k6.wav'),{"text":"B"},W('takes/pk/kold.wav'),{"text":"C"},W('takes/pk/knew.wav')]}]}).encode(),headers={"x-goog-api-key":os.environ["GEMINI_API_KEY"],"Content-Type":"application/json"})
print(json.load(urllib.request.urlopen(r,timeout=80))["candidates"][0]["content"]["parts"][0]["text"])
