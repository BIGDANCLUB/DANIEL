"""確認ページの WAV と静止画、および試写ファイル内音声の時刻を照合する。"""
from review_tokaido import *
from tokaido_sync import pcm
import base64

def page():
    (DEST/'trials').mkdir(exist_ok=True)
    c=Chrome(1600,920)
    try:
        c.call('Page.navigate',url=(DEST/'index.html').as_uri())
        for _ in range(130):
            time.sleep(.1)
            try:
                if c.eval('typeof voices!=="undefined" && voices.size===175'):break
            except RuntimeError:pass
        assert c.eval('ids')==[line['id'] for s in TL['scenes'] for line in s['lines']]
        assert c.eval('document.querySelectorAll("[data-voice]").length')==326
        first=c.call('Runtime.evaluate',expression="document.querySelector('[data-correction]').click()",userGesture=True)
        assert 'exceptionDetails' not in first
        for _ in range(70):
            time.sleep(.1)
            if c.eval('modal.open&&!player.paused&&player.currentTime>0&&ids[activeVoice]==="SN-4"'):break
        else:raise ValueError(c.eval('[modal.open,player.readyState,player.paused,player.src,player.error?.message,player.currentTime,ids[activeVoice],document.getElementById("listenState").textContent]'))
        c.eval('player.pause()')
        timings={q['id']:q for q in read('voice.json')['lines']}
        results=[]
        for i in range(0,175,10):
            rows=c.eval("""(async()=>{
              const wait=ms=>new Promise(r=>setTimeout(r,ms)),part=[];
              for(const id of ids.slice(%d,%d)){
                const correct=document.querySelector('[data-correction="'+id+'"]');
                if(correct)correct.click();else listen(id);
                for(let k=0;k<150&&player.readyState<2;k++)await wait(20);
                player.pause();
                if(!modal.open||!player.duration||player.error)throw Error(id+' 音声の読込');
                const out={id,duration:player.duration,frames:[],shortcut:!!correct};
                for(const [j,frame] of frames.entries()){
                  player.currentTime=frame.at+.02;
                  for(let k=0;k<150&&(player.seeking||current!==j);k++)await wait(10);
                  await photo.decode();
                  if(photo.src!==frame.img.src||activeVoice!==ids.indexOf(id)||photo.naturalWidth!==1920||photo.naturalHeight!==1080)
                    throw Error(id+' 試聴と表示の不一致 '+j);
                  out.frames.push([j,frame.at,photo.src.split('/').pop()]);
                }
                part.push(out);
              }
              return part;
            })()"""%(i,i+10))
            for q in rows:
                meta=timings[q['id']]
                assert abs(q['duration']-meta['end']+meta['start'])<.001,q
            results.extend(rows)
        assert c.eval('nextVoice.disabled')
        for id in ['SN-4','OD-1','AT-6b','W2-5']:
            c.eval('listen('+json.dumps(id)+')')
            time.sleep(.24)
            c.eval('player.pause();player.currentTime=frames[frames.length-1].at+.02')
            time.sleep(.18)
            c.eval('photo.decode()')
            assert c.eval('current===frames.length-1&&modal.getBoundingClientRect().bottom<=innerHeight')
            path=DEST/'trials'/('listen_'+id+'.jpg')
            path.write_bytes(base64.b64decode(c.call('Page.captureScreenshot',format='jpeg',quality=90)['data']))
        c.eval('prevVoice.click()')
        time.sleep(.1)
        assert c.eval('ids[activeVoice]')==list(timings)[list(timings).index('W2-5')-1]
        c.eval('nextVoice.click()')
        time.sleep(.1)
        assert c.eval('ids[activeVoice]')=='W2-5'
        c.eval('modal.close()')
        time.sleep(.1)
        assert c.eval('!modal.open&&player.paused')
        save('listen.json',results)
        print('試聴',len(results),'行',sum(len(q['frames']) for q in results),'枚',sum(q['shortcut'] for q in results),'か所')
    finally:
        c.close()

def tracks():
    # AAC の先頭パディングを含め、コンテナの時刻表どおりに復号した音を調べる。
    rate=48000
    original=np.frombuffer(pcm(OUT/'narration.wav'),'<i2').astype('f')/32768
    results=[]
    for a,b in RANGES:
        p=OUT/'parts'/f'range_{a:07.2f}_{b:07.2f}.mp4'
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
            'stream=start_time,codec_type,duration,nb_frames','-of','json',str(p)]))['streams']
        sv=next(x for x in probe if x['codec_type']=='video')
        sa=next(x for x in probe if x['codec_type']=='audio')
        assert float(sa['start_time'])==float(sv['start_time'])==0
        assert abs(float(sa['duration'])-(b-a))<1/fps and abs(float(sv['duration'])-(b-a))<1/fps
        aac=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-ac','1','-ar',str(rate),'-f','f32le','-']),'<f4')
        matches=[]
        for i in range(0,round((b-a)*rate),rate):
            w=4800
            part=aac[i:min(i+rate,round((b-a)*rate))]
            if len(part)<w:continue
            amps=np.square(part[:len(part)//w*w].reshape(-1,w)).mean(axis=1)
            if amps.max()<1.e-5:continue
            j=i+w*int(amps.argmax())
            t=round(a*rate)+j
            start=max(0,t-w)
            ref=original[start:t+2*w]
            corr=cv2.matchTemplate(ref[None,:],aac[None,j:j+w],cv2.TM_CCOEFF_NORMED).ravel()
            matches.append(dict(t=round(t/rate,4),shift=int(corr.argmax())+start-t,score=round(float(corr.max()),6)))
        lag=max(abs(m['shift']) for m in matches)
        score=min(m['score'] for m in matches)
        results.append(dict(file=p.name,video=float(sv['duration']),audio=float(sa['duration']),maxLag=lag,minScore=score,matches=matches))
        print(p.name,len(matches),'最大ずれ',lag,'標本 最小相関',score)
    save('aac.json',results)
    assert all(q['maxLag']<=48 and q['minScore']>.93 for q in results)

if __name__=='__main__':
    if 'page' in sys.argv:page()
    if 'tracks' in sys.argv:tracks()
