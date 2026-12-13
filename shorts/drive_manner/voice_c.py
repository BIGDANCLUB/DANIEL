"""VOICEVOX で試作Cの声と口の開き幅を作る。"""
import io, json, urllib.parse, urllib.request, wave
from pathlib import Path
import numpy as np

work = Path(__file__).resolve().parent / '.work'
work.mkdir(exist_ok=True)
def post(api, speaker, body=None, **kw):
    url='http://127.0.0.1:50021/'+api+'?'+urllib.parse.urlencode(dict(speaker=speaker,**kw))
    req=urllib.request.Request(url,b'' if body is None else json.dumps(body).encode(),{'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=120) as res:
        return res.read()

sr=24000
sound=np.zeros(round(sr*8.4))
for start,end,role,line in [
    (.02,2.1,0,'そこ、二台分ですよ！'),
    (2.1,3.4,82,'知ってるよ。'),
    (3.4,6.4,82,'隣に停められんの、嫌なんだよ。'),
    (6.4,8.4,0,'もう一台、待ってますよ。')]:
    q=json.loads(post('audio_query',role,text=line))
    q.update(prePhonemeLength=.06,postPhonemeLength=.09,outputSamplingRate=sr,speedScale=1.04)
    for attempt in range(4):
        with wave.open(io.BytesIO(post('synthesis',role,q))) as w:
            x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)
        if len(x)<=sr*(end-start):break
        q['speedScale']*=len(x)/sr/(end-start)*1.025
    assert len(x)<=sr*(end-start)
    print(role, q['kana'],len(x)/sr)
    at=round(sr*start)
    sound[at:at+len(x)]=x*(24500/abs(x).max())
# 口は声だけで動かす
rms=np.sqrt((sound.reshape(-1,sr//30)**2).mean(axis=1))
lip=np.clip((np.convolve(rms,[.17,.66,.17],mode='same')-280)/4300,0,1)
(work/'lips.json').write_text(json.dumps(lip.round(3).tolist()))
# 駐車場の遠い車とアイドリング
t=np.arange(len(sound))/sr
rng=np.random.default_rng(11)
air=np.convolve(rng.normal(size=t.size),np.hanning(31),mode='same')
bed=air*(26+23*np.cos(2*t)) + sum(108*np.sin(2*np.pi*t*39*i+np.sin(7*t)*.4) for i in range(1,5))
sound+=bed*np.minimum(1,np.minimum(t,8.4-t)*14)
with wave.open(str(work/'voice_c.wav'),'wb') as w:
    w.setparams((1,2,sr,0,'NONE',''))
    w.writeframes(sound.astype('<i2').tobytes())
