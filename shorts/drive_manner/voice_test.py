"""短い比較用の音声のみ。VOICEVOX エンジンを起動後に実行。"""
import io, json, urllib.parse, urllib.request, wave
from pathlib import Path
import numpy as np
OUT=Path('/home/user/out/drive_manner')
OUT.mkdir(parents=True,exist_ok=True)
def post(api,data=b'',**kw):
    url='http://127.0.0.1:50021/'+api+'?'+urllib.parse.urlencode(kw)
    req=urllib.request.Request(url,data,{'Content-Type':'application/json'})
    return urllib.request.urlopen(req,timeout=120).read()
sr=24000
sound=np.zeros(round(sr*6.4))
for start,end,role,line in [
    (.02,2.1,8,'そこ、二台分ですよ！'),
    (2.1,3.4,82,'知ってるよ。'),
    (3.4,6.4,82,'隣に停められんの、嫌なんだよ。')]:
    q=json.loads(post('audio_query',speaker=role,text=line))
    q.update(prePhonemeLength=.05,postPhonemeLength=.08,outputSamplingRate=sr,speedScale=1.09)
    for attempt in range(3):
        wav=post('synthesis',json.dumps(q).encode(),speaker=role)
        with wave.open(io.BytesIO(wav)) as w:
            x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)
        if len(x)<=sr*(end-start):break
        q['speedScale']*=len(x)/sr/(end-start)*1.04
    print(role,len(x)/sr)
    at=round(sr*start)
    sound[at:at+len(x)]=x*(23500/abs(x).max())
with wave.open(str(OUT/'voice.wav'),'wb') as w:
    w.setparams((1,2,sr,0,'NONE',''))
    w.writeframes(sound.astype('<i2').tobytes())
