"""東海道線の検査。render.py の起動・撮影処理を使用。"""
import json, sys, re, hashlib, time, subprocess, shutil
from contextlib import contextmanager
import numpy as np
import cv2
from render import ROOT, OUT, Chrome, serve
sys.stdout.reconfigure(encoding="utf-8")
DEST=OUT/'review4'
DEST.mkdir(exist_ok=True)
TL=json.loads((OUT/'timeline.json').read_text(encoding='utf-8'))
fps=TL['fps']

def save(file,data):
    (DEST/file).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf-8')

def read(file):
    return json.loads((DEST/file).read_text(encoding='utf-8'))

@contextmanager
def browser():
    c=Chrome(TL['width'],TL['height'])
    try:
        c.open(serve()+'?review')
        yield c
    finally:
        try:
            c.close()
        except subprocess.TimeoutExpired:
            # 他の試写と同時に終了する際は Chrome の解放に10秒以上かかる場合がある。
            # 終了要求を発行済みのこの検査用プロセスだけを追加で待つ。
            c.proc.wait(timeout=50)

def text():
    with browser() as c:
        assert c.eval('TIMELINE')==TL
        script=re.findall(r'^- \x60([^\x60]+)\x60 (.+)$',(ROOT/'script.md').read_text(encoding='utf8'),re.M)
        assert script==[(line['id'],line['text']) for s in TL['scenes'] for line in s['lines']]
        result=c.eval((ROOT/'tools/tokaido_text.js').read_text(encoding='utf-8'))
        save('stills.json',{'pages':result.pop('stills'),'scenes':result.pop('scenes')})
        save('screen.json',result.pop('records'))
        save('text.json',result)
        print(json.dumps(result,ensure_ascii=False)[:3800],flush=True)
        assert not result['errors']

def sheet(rows,filename,columns=3,w=576):
    h=w*9//16
    im=np.zeros((((len(rows)+columns-1)//columns)*(h+25),columns*w,3),np.uint8)
    for i,q in enumerate(rows):
        t=q['t']
        pic=cv2.imread(str(OUT/'stills'/f't_{t:07.2f}.png'))
        assert pic.shape==(1080,1920,3)
        x,y=i%columns*w,i//columns*(h+25)
        im[y:y+h,x:x+w]=cv2.resize(pic,(w,h),interpolation=cv2.INTER_AREA)
        cv2.putText(im,f"{t:07.2f}   {q['id']}    {q['scene']}",(x+10,y+h+18),cv2.FONT_HERSHEY_SIMPLEX,.5,(210,240,240),1,cv2.LINE_AA)
    cv2.imwrite(str(DEST/filename),im,[cv2.IMWRITE_JPEG_QUALITY,92])

def stills(reshoot=True):
    # 第4版は実際のカット表から代表フレームを決め、撮り直したファイルだけを採用。
    cmd=[sys.executable,'-X','utf8',str(ROOT/'tools/tokaido_cuts.py')]
    if not reshoot:cmd.append('load')
    cmd.append('all')
    if not reshoot:cmd.append('sheets')
    subprocess.run(cmd,check=True)

def overview():
    stills(False)

def sweep():
    times=[i*.5 for i in range(int(TL['duration']*2)+1)]+[TL['duration']]
    with browser() as c:
        begin=time.monotonic()
        for i in range(0,len(times),40):
            r=c.eval("""(async()=>{const gl=reviewFrame.renderer.getContext();
            for(const t of %s){
              await renderAt(t);
              const error=gl.getError();
              if(error||gl.isContextLost()||window.__error)return [t,error,window.__error];
            }gl.finish();return null;})()"""%json.dumps(times[i:i+40]))
            if r:raise RuntimeError(r)
            if i%400==0: print('描画',i,flush=True)
        save('sweep.json',dict(frames=len(times),end=times[-1],seconds=time.monotonic()-begin,errors=0))

def pixel_diff(a,b):
    delta=cv2.absdiff(a,b)
    yy,xx=np.where(delta.max(2)>0)
    return dict(maximum=int(delta.max()),pixels=len(xx),
                samples=[[int(x),int(y),a[y,x,::-1].tolist(),b[y,x,::-1].tolist()] for x,y in zip(xx[:12],yy[:12])])

def seek():
    ts=[0,2,6.7,12.4,17.2,21,36,72,90,1074.31,1074.34,1080,1112,1116,1119,1122,TL['duration']]
    ts=sorted(set(ts+[(s['start']+s['end'])/2 for s in TL['scenes']]+[(s['start']+s['end'])/2 for s in read('shots.json')]))
    ss={}
    with browser() as c:
        for t in ts:
            ss[t]=c.shot(t,'png')
        report=[]
        for t in reversed(ts):
            a=ss[t];b=c.shot(t,'png')
            row=dict(t=round(t,5),forward=hashlib.sha256(a).hexdigest(),reverse=hashlib.sha256(b).hexdigest(),equal=a==b)
            if a!=b:
                row.update(pixel_diff(*[cv2.imdecode(np.frombuffer(d,'B'),1) for d in (a,b)]))
            report.append(row)
    save('seek.json',report)
    print('逆シーク差', [q['t'] for q in report if not q['equal']],flush=True)

def cuts():
    ss={};rows=[]
    def frame(c,t):return cv2.imdecode(np.frombuffer(c.shot(t,'png'),np.uint8),cv2.IMREAD_COLOR)
    with browser() as c:
        for t in range(60,int(TL['duration']),60):
            a=[frame(c,t+dt/fps) for dt in range(-3,3)]
            ss[t]=a[3]
            gaps=[float(cv2.absdiff(x,y).mean()) for x,y in zip(a,a[1:])]
            rows.append(dict(t=t,gaps=gaps,ratio=gaps[2]/max(.0000001,float(np.median(gaps[:2]+gaps[3:])))))
    with browser() as c:
        for row in reversed(rows):
            t=row['t']
            row.update(pixel_diff(ss[t],frame(c,t)))
    save('cuts.json',rows)
    print('境界',[(r['t'],r['pixels'],round(r['ratio'],2)) for r in rows])

def scene_time(name,field='start'):
    return next(s[field] for s in TL['scenes'] if s['id']==name)
def onset(name):
    return next(l['start'] for s in TL['scenes'] for l in s['lines'] if l['id']==name)
RANGES=[(0,25),
        (scene_time('p1_west'),scene_time('p1_west','end')),
        (scene_time('p2_west'),scene_time('p2_yugawara','end')),
        (scene_time('ranking'),onset('R-4b')),(scene_time('credits'),TL['duration'])]

def ranges(indices=None):
    timings={}
    if indices and (DEST/'timings.json').exists():
        timings={(q['start'],q['end']):q for q in read('timings.json')}
    for i,(a,b) in enumerate(RANGES):
        if indices and i not in indices:continue
        cmd=[sys.executable,str(ROOT/'tools/render.py'),'--range',str(a),str(b)]
        # 同じ秒指定で再撮影しても第3版の確認ページの参照は保つ。
        name=f'range_{a:07.2f}_{b:07.2f}.mp4'
        src=OUT/'parts'/name
        dest=DEST/'parts'/name
        dest.parent.mkdir(exist_ok=True)
        backup=DEST/'before'/name
        if src.exists() and not backup.exists():
            backup.parent.mkdir(exist_ok=True)
            shutil.copy2(src,backup)
        stamp=time.time()
        start=time.monotonic()
        print('試写開始',a,b,flush=True)
        try:
            r=subprocess.run(cmd,stdout=subprocess.PIPE,check=True)
            assert src.stat().st_mtime>=stamp
            shutil.copy2(src,dest)
        finally:
            if backup.exists() and src.exists() and src.stat().st_mtime>=stamp:
                shutil.copy2(backup,src)
        printed=r.stdout.decode('utf-8').strip().splitlines()[-1]
        n=round((b-a)*fps)
        seconds=int(re.search(r'\((\d+) 秒\)',printed)[1])
        timings[a,b]=dict(start=a,end=b,frames=n,seconds=seconds,ms=round(1000*seconds/n,2),elapsed=round(time.monotonic()-start,2))
        print(printed, timings[a,b],flush=True)
        save(f'timing_{i+1}.json',timings[a,b])
        if (DEST/'timings.json').exists():
            for previous in read('timings.json'):timings.setdefault((previous['start'],previous['end']),previous)
        for j,rng in enumerate(RANGES):
            if (DEST/f'timing_{j+1}.json').exists():timings[rng]=read(f'timing_{j+1}.json')
        save('timings.json',[timings[key] for key in RANGES if key in timings])

def motion(preview=0):
    from tokaido_motion import Temporal
    cv2.setNumThreads(2)
    table=[]
    ranges=RANGES[:preview] if preview else RANGES
    gallery=np.zeros((270*len(ranges)*3,480*4,3),np.uint8)
    for a,b in ranges:
        path=DEST/'parts'/f'range_{a:07.2f}_{b:07.2f}.mp4'
        info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
            'stream=codec_type,codec_name,width,height,r_frame_rate','-of','json',str(path)]))['streams']
        assert any(s.get('width')==1920 and s.get('height')==1080 and s['r_frame_rate']=='60/1' for s in info)
        assert any(s['codec_name']=='aac' for s in info)
        v=cv2.VideoCapture(str(path))
        prev=None;gaps=[];i=0
        a0=b0=None;noise=[];means=[];tracking=Temporal();far=Temporal()
        n=round((b-a)*fps)
        picks=np.rint(np.linspace(0,n-1,12)).astype(int)
        # 右側へ切り替わる最初のフレームを記録する。前後の画面は意図した編集点でのみ別々に調べる。
        cuts={int(np.ceil((q['start']-a)*fps-1e-8)) for q in read('shots.json') if a<q['start']<b}
        cuts={j for j in cuts if 0<j<n}
        while True:
            ok,im=v.read()
            if not ok:break
            if i in picks:
                x=list(picks).index(i)%4*480;y=(len(table)*3+list(picks).index(i)//4)*270
                gallery[y:y+270,x:x+480]=cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA)
            x=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
            if prev is not None:gaps.append(float(cv2.absdiff(x,prev).mean()))
            # パネル・字幕・左上のタイトルを除外。4×4平均でサブピクセルの縁をならす。
            crop=x[18:394,1150:1890] if a==scene_time('credits') else x[304:756,24:1056]
            if i%10!=2 or (i not in cuts and i-1 not in cuts):
                tracking.add(i,crop)
                far.add(i,crop if a==scene_time('credits') else x[4:232,32:1056])
            m=cv2.resize(crop,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
            means.append(float(m.mean()))
            if a0 is not None:
                # 前後がほぼ同じ明るさで、中間の1コマだけが明滅するブロック。
                flash=(cv2.absdiff(a0,m)<=8)&(cv2.absdiff(b0,a0)>32)&(cv2.absdiff(b0,m)>32)
                noise.append(float(flash.mean()*100))
            a0,b0=b0,m
            prev=x;i+=1
        v.release()
        assert i==n,(i,n)
        inner=np.array([j for j in range(1,n) if j not in cuts])
        centers=np.array([j for j in range(1,n-1) if j not in cuts and j+1 not in cuts])
        pulses=np.abs(np.diff(means,2))[centers-1]
        diffs=np.array(gaps)[inner-1]
        noise=np.array(noise)[centers-1]
        table.append(dict(path=path.name,n=i,streams=info,duplicates=gaps.count(0),endDuplicates=gaps[-60:].count(0),
          cuts=[dict(i=j,t=round(a+j/fps,5),delta=round(gaps[j-1],4)) for j in sorted(cuts)],
          shotMax=round(float(np.max(diffs)),5),shotMaxTime=round(a+inner[np.argmax(diffs)]/fps,4),
          shotP99=round(float(np.percentile(diffs,99)),5),
          tracks=tracking.report(),distant=far.report(),flashPercentiles=np.percentile(noise,[50,95,99,100]).round(5).tolist(),
          peakFlashTime=round(a+centers[np.argmax(noise)]/fps,4),maxPulse=round(float(pulses.max()),4),
          maxPulseTime=round(a+centers[np.argmax(pulses)]/fps,4),
          minimum=min(gaps),maxTime=a+(int(np.argmax(gaps))+1)/fps,maximum=max(gaps)))
        print(path.name,i, table[-1]['flashPercentiles'],table[-1]['tracks']['all'],flush=True)
    if preview:
        cv2.imwrite(str(DEST/'motion_preview.jpg'),gallery,[cv2.IMWRITE_JPEG_QUALITY,90])
        save('motion_preview.json',table)
        return
    cv2.imwrite(str(DEST/'motion.jpg'),gallery,[cv2.IMWRITE_JPEG_QUALITY,92])
    cv2.imwrite(str(DEST/'motion_small.jpg'),cv2.resize(gallery,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    save('motion.json',table)

def index():
    """一覧はファイルとして直接開ける。画像は選んだ場面だけ読む。"""
    from html import escape
    data=read('stills.json')
    events=json.loads((OUT/'visual_events.json').read_text(encoding='utf8'))
    times=set()
    line_starts={l['id']:l['start'] for s in TL['scenes'] for l in s['lines']}
    assert {q['id'] for q in data['pages']}==set(line_starts)
    assert all((OUT/'voice'/f'{uid}.wav').is_file() for uid in line_starts)
    def card(q):
        t=q['t']
        times.add(t)
        path=f'full/t_{t:07.2f}.png'
        assert (DEST/path).is_file()
        line=escape(q['id'])
        alt=line+' '+q['tag']
        text='<br>'.join(map(escape,q.get('lines',[])))
        bounds=(f"{q['start']:.3f} 〜 {q['end']:.3f} 秒" if text else '')
        listen=''
        if text:
            at=q['start']-line_starts[q['id']]
            listen=f'<button type="button" data-voice="{line}" data-when="{at:.6f}" aria-label="{line}を行頭から聞く">▶ 行を聞く</button>'
        return f"""<article class="card"><a target="_blank" rel="noopener" href="{path}">
          <img src="{path}" alt="{alt}" width="480" height="270" loading="lazy">
          <div class="meta"><b>{alt}</b><span>{t:.2f} 秒</span></div>
          <div class="caption">{text}</div></a><div class="timing"><small>{bounds}</small>{listen}</div></article>"""
    nav=[];sections=[]
    for i,s in enumerate(TL['scenes']):
        key=s['id']
        title=escape(s['title'])
        nav.append(f'<a href="#{key}"><span>{i+1:02}</span> {title}</a>')
        shots={k:[r for r in rows if r['scene']==key] for k,rows in data.items()}
        rows=[e for e in events if e['scene']==key]
        sounds=''.join(f"<tr><td>{e['t']:.2f}</td><td>{e['kind']}</td><td>{escape(e['label'])}</td></tr>" for e in rows)
        parts=['<header><small>'+key+f"　 {s['start']:.3f} 〜 {s['end']:.3f} 秒</small><h2>{i+1:02}　{title}</h2></header>"]
        for k,name in [('details','ショットの頭・中・終'),('pages','字幕ページ'),('scenes','場面の頭・中・終')]:
            if not shots[k]:continue
            parts.append(f'<h3>{name}</h3><div class="grid">')
            parts.extend(map(card,shots[k]))
            parts.append('</div>')
        parts.append(f'<details><summary>効果音用の出来事　{len(rows)}件</summary><table><thead><tr><th>秒</th><th>種類</th><th>内容</th></tr></thead><tbody>{sounds}</tbody></table></details>')
        sections.append(f'<section id="{key}" hidden>'+''.join(parts)+'</section>')
    videos=[]
    for (a,b),name in zip(RANGES,['冒頭','前半の西側','後半の西側・県境','順位の発表','最後のカード']):
        path=f'parts/range_{a:07.2f}_{b:07.2f}.mp4'
        assert (DEST/path).is_file()
        videos.append(f'<a class="watch" target="_blank" rel="noopener" href="{path}">{name}</a>')
    style="""
    *{box-sizing:border-box}body{margin:0;background:#f5f6f7;color:#132639;font:16px/1.6 'Noto Sans JP',sans-serif}
    nav{background:#0c1f31;color:#fff;position:fixed;inset:0 auto 0 0;overflow:auto;width:290px;padding:23px 12px}
    h1{font-size:21px;line-height:1.3;margin:0 10px 17px}h2{margin:0;line-height:1.45;font-size:27px}
    h3{font-size:18px;margin:26px 0 11px}a{text-decoration:none;color:inherit}
    nav a{display:block;font-size:14px;padding:7px 9px;border-radius:6px}nav span{color:#7accca;margin-right:6px}
    nav a:hover,nav .here{background:#21415a;color:#ffdc90}
    main{margin-left:290px;padding:24px clamp(14px,2.3vw,44px) 66px;max-width:1750px}
    small,.meta span{color:#4c6878;font-variant-numeric:tabular-nums}
    header{margin:25px 0 21px;border-left:6px solid #168451;padding-left:15px}
    .grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
    .card{background:white;display:block;border:1px solid #d3dce1;border-radius:8px;overflow:hidden;padding-bottom:9px}
    .card:hover{border-color:#168451;box-shadow:0 2px 8px #15273215}
    img{display:block;width:100%;height:auto}.meta{display:flex;justify-content:space-between;padding:10px 14px 2px;font-size:14px}
    .caption,.card small{padding:0 14px;display:block}.card small{margin-top:3px;font-size:13px}
    .card{display:flex;flex-direction:column}.card>a{display:block;flex:auto}
    .timing{display:flex;flex-wrap:wrap;gap:4px;align-items:baseline;justify-content:space-between;padding-right:12px}
    .timing:has(button){padding-top:9px}
    button{cursor:pointer;border:0;border-radius:5px;font:inherit;font-weight:600;font-size:14px;line-height:1.7;padding:3px 11px;color:#07563e;background:#e2f3eb}
    button:hover{color:#fff;background:#156a51}button:disabled{opacity:.42;cursor:default}
    .changes{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:10px 0}
    dialog{width:min(1200px,94vw,calc((95vh - 160px) * 1.78));border:none;border-radius:12px;padding:0;color:white;background:#0c1f31}
    dialog::backdrop{background:#02101ed9}dialog img{object-fit:contain;aspect-ratio:16/9;background:#030c12}
    dialog .bar{display:flex;align-items:center;gap:12px;padding:9px 14px;flex-wrap:wrap}dialog button{color:white;background:#254660}
    dialog small{color:#a8dbe0}#listenTitle{margin-right:auto}dialog audio{height:40px;flex:1;min-width:120px}
    #listenState{margin:0 14px 9px;color:#ffe09a;font-size:13px}
    @media(max-height:470px),(max-width:750px){dialog{width:95vw}dialog .bar{gap:5px;padding:7px}dialog img{max-height:55vh}}
    .watch{display:inline-block;padding:4px 13px;color:#135b47;margin:4px 6px;border:1px solid #96bdb4;border-radius:17px}
    .watch:hover{background:#e1f4ed}details{margin-top:30px}summary{cursor:pointer;font-weight:bold}
    table{width:100%;text-align:left;background:#fff;border-collapse:collapse;margin:12px 0}
    th,td{padding:6px 15px;border-bottom:1px solid #d1dde6}
    @media(max-width:1180px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
    @media(max-width:850px){nav{position:relative;height:155px;width:auto}main{margin:0}.grid{grid-template-columns:1fr}}
    """
    js="""
    const menu=[...document.querySelectorAll('nav a')],sections=[...document.querySelectorAll('section')];
    const modal=document.getElementById('listen'),player=modal.querySelector('audio'),photo=modal.querySelector('img');
    const title=document.getElementById('listenTitle'),note=document.getElementById('listenState');
    const prevVoice=document.getElementById('prevVoice'),nextVoice=document.getElementById('nextVoice');
    const voices=new Map();
    document.querySelectorAll('[data-voice]').forEach(button=>{
      const id=button.dataset.voice,card=button.closest('article');
      if(!voices.has(id))voices.set(id,[]);
      voices.get(id).push({at:Number(button.dataset.when),img:card.querySelector('img'),text:card.querySelector('.caption').textContent});
      button.onclick=()=>listen(id);
    });
    const ids=[...voices.keys()];
    let activeVoice=0,frames=[],current=-1,anim=0;
    function syncVoice(){
      if(!modal.open||!frames.length)return;
      const i=Math.max(0,frames.findLastIndex(f=>f.at<=player.currentTime));
      if(i===current)return;
      current=i;
      photo.src=frames[i].img.src;
      photo.alt=frames[i].text;
      title.textContent=ids[activeVoice]+'　字幕 '+(i+1)+' / '+frames.length;
    }
    function tickVoice(){
      cancelAnimationFrame(anim);
      syncVoice();
      if(modal.open&&!player.paused)anim=requestAnimationFrame(tickVoice);
    }
    function listen(id){
      if(!voices.has(id))return;
      player.pause();
      activeVoice=ids.indexOf(id);
      prevVoice.disabled=!activeVoice;nextVoice.disabled=activeVoice===ids.length-1;
      frames=voices.get(id);current=-1;
      if(!modal.open)modal.showModal();
      note.textContent='各字幕の代表静止画です。動きの確認には試写をご利用ください。';
      for(const f of frames)f.img.loading='eager';
      player.src='../voice/'+encodeURIComponent(id)+'.wav';
      player.load();
      syncVoice();
      player.play().catch(e=>{
        if(modal.open&&e.name!=='AbortError')note.textContent='再生ボタンを押してください。音が出ない場合は out/voice 内の WAV をご確認ください。';
      });
    }
    document.querySelectorAll('[data-correction]').forEach(b=>b.onclick=()=>listen(b.dataset.correction));
    prevVoice.onclick=()=>listen(ids[activeVoice-1]);nextVoice.onclick=()=>listen(ids[activeVoice+1]);
    document.getElementById('closeVoice').onclick=()=>modal.close();
    modal.onclose=()=>{player.pause();cancelAnimationFrame(anim);};
    player.onplay=tickVoice;player.onseeked=syncVoice;player.ontimeupdate=syncVoice;
    function select(){
      if(modal.open)modal.close();
      const i=Math.max(0,menu.findIndex(a=>a.hash===location.hash));
      menu.forEach((a,k)=>a.classList.toggle('here',k===i));
      sections.forEach((s,k)=>s.hidden=k!==i);
      if(i)menu[i].scrollIntoView({block:'nearest'});else document.querySelector('nav').scrollTop=0;window.scrollTo(0,0);
    }
    addEventListener('hashchange',select);select();
    addEventListener('keydown',e=>{
      if(modal.open)return;
      const offset=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0;
      const next=menu[menu.findIndex(a=>a.classList.contains('here'))+offset];
      if(offset&&next&&!e.altKey&&!e.metaKey&&!e.ctrlKey){e.preventDefault();location.hash=next.hash;}
    });
    """
    title='東海道線　第4版　静止画と試写'
    corrections=''.join(f'<button type="button" data-correction="{key}">▶ {key}</button>' for key in ['W1-2','M2-4','O2-4','W2-5','R-3b'])
    page=f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{title}</title><style>{style}</style><nav><h1>{title}</h1>{''.join(nav)}</nav>
    <main><div><a href="scenes.jpg">37場面</a>　<a href="geography.jpg">地形と沿線</a>　<a href="maps_mid.jpg">地図の代表画</a>　<a href="cities.jpg">21駅の街</a>　<a href="before_after.jpg">西の11駅の比較</a>　<a href="west.jpg">西の各カット</a>　<a href="distant.jpg">街の遠景</a>　<a href="seams.jpg">地形の接続</a>　<a href="seams/whole.png">広域全体</a>　<a href="seams/fuji.png">富士山</a>　<a href="all_street.jpg">街中</a>　<a href="roofs.jpg">屋根</a>　<a href="motion.jpg">動き</a>　<a href="peaks.jpg">変化の大きなコマの前後</a>　<b>試写</b>　{''.join(videos)}</div>
    <small>左右キーで場面を移動できます。画像を開くと原寸で表示します。画像右下は撮影時刻、字幕の下は表示区間です。試写の音声は既存のミックスです。効果音の更新用に新しい時刻を各場面の末尾に載せています。</small>
    <div class="changes"><b>街の切り替えを試聴</b> {corrections}</div>
    {''.join(sections)}</main>
    <dialog id="listen" aria-labelledby="listenTitle">
      <div class="bar"><b id="listenTitle"></b><small>読み上げと静止画</small><button id="closeVoice">閉じる</button></div>
      <img alt="">
      <div class="bar"><button id="prevVoice">前の行</button><audio controls preload="none"></audio><button id="nextVoice">次の行</button></div>
      <p id="listenState"></p>
    </dialog><script>{js}</script></html>"""
    (DEST/'index.html').write_text(page,encoding='utf8')
    print('一覧',len(sections),'場面',len(times),'枚',len(events),'件')

def audit():
    """ナビゲーション、出力済みの効果音用時刻、字幕切替と重なる境界の確認。"""
    import base64
    from collections import Counter
    data=read('stills.json')
    events=json.loads((OUT/'visual_events.json').read_text(encoding='utf8'))
    expected={s['id']:s for s in TL['scenes']}
    with browser() as c:
        assert c.eval("""(async()=>{
          const {visualEvents}=await import('./src/visual-events.js');
          return visualEvents(reviewFrame.cities);
        })()""")==events
        # 239.989 秒で KW-5 の字幕が出始める。境界前後で字幕を除いた範囲も比較。
        imgs=[cv2.imdecode(np.frombuffer(c.shot(240+j/fps,'png'),np.uint8),cv2.IMREAD_COLOR) for j in range(-3,3)]
        upper=[round(float(cv2.absdiff(a[:850],b[:850]).mean()),5) for a,b in zip(imgs,imgs[1:])]
        # 1位の開示1コマ前と発表時、字幕を含む左面と順位表の双方を検査。
        winner=read('text.json')['revealWinner']
        before,now=c.eval("""(async()=>{
          const {titles}=await import('./src/titles.js');
          const {overlay}=await import('./src/type.js');
          const {probe,mockStage,readPanel}=await import('./src/visual-events.js');
          const {direct,cities}=reviewFrame;
          return %s.map(t=>{
            const d=direct(t),g=probe(),p=probe(true);
            titles(g,d,cities.real(d.target));const title=g.found.map(q=>q.text);
            g.found=[];overlay(g,d);readPanel(mockStage(p),d);
            return {title,subtitle:g.found.map(q=>q.text),board:p.found.map(q=>q.text)};
          });
        })()"""%json.dumps([winner-1/fps,winner]))
        for key in ('title','subtitle','board'):
            assert '辻堂' not in ''.join(before[key]) and '辻堂' in ''.join(now[key]),key
        assert c.eval("document.fonts.check('900 64px \"Noto Sans JP\"')")
        assert c.eval("performance.getEntriesByType('resource').every(e=>e.name.startsWith(location.origin+'/')||e.name.startsWith('data:')||e.name.startsWith('blob:'))")
        data_status=c.eval("""(()=>{
           const get=(n,i)=>DATA.series[n][i];
           const errors=[],rounding=[];
           DATA.years.forEach((y,i)=>{
             for(const k of ['all','teiki','other']){
               const v=DATA.stations.map(n=>get(n,i)[k]);
               if(y<DATA.split_from&&k!=='all'){
                 if(v.some(x=>x!==null)||DATA.total[i][k]!==null)errors.push([y,k]);
               }else if(v.reduce((a,b)=>a+b,0)!==DATA.total[i][k])errors.push([y,k]);
             }
             if(y>=DATA.split_from){
               const q=DATA.total[i];rounding.push([y,q.all-q.teiki-q.other]);
             }
           });
           return {errors,rounding};
        })()""")
        assert not data_status['errors']
        c.call('Page.navigate',url=(DEST/'index.html').as_uri())
        for i in range(150):
            time.sleep(.05)
            try:
                if c.eval('document.querySelectorAll("nav a").length===37'):break
            except RuntimeError:pass
        sections=c.eval("""(async()=>{
          const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
          const keys=['opening','p1_tsujido','p2_atami','ranking','credits','opening'];
          const results=[];
          for(const key of keys){
            location.hash=key;await sleep(120);
            const active=document.querySelector('section:not([hidden])');
            if(!active)throw Error('場面の表示エラー');
            const image=active.querySelector('img');
            await image.decode();
            results.push([active.id,image.naturalWidth,image.naturalHeight]);
          }
          return {samples:results,scenes:document.querySelectorAll('section').length,
             cards:document.querySelectorAll('.card').length,events:document.querySelectorAll('tbody tr').length};
        })()""")
        assert sections['scenes']==len(expected) and sections['events']==len(events)
        assert sections['cards']==sum(map(len,data.values()))
        assert sections['samples']==[[s,1920,1080] for s in ('opening','p1_tsujido','p2_atami','ranking','credits','opening')]
        c.eval("new Promise(r=>setTimeout(r,250))")
        png=base64.b64decode(c.call('Page.captureScreenshot',format='png')['data'])
        (DEST/'index.png').write_bytes(png)
    result=dict(upper240=upper,upperRatio=upper[2]/float(np.median(upper[:2]+upper[3:])),
                reveal=winner,confirmed=['title','subtitle','board'],events=Counter(x['kind'] for x in events),
                totals=data_status,review=sections)
    save('audit.json',result)
    print('一覧・音・1位・境界',json.dumps(result,ensure_ascii=False))

def positions():
    """動く駅札と屋根の投影点をフレーム刻みで調べる。GPU 書き出しは行わない。"""
    count=int(np.ceil(TL['duration']*fps))
    with browser() as c:
        c.eval("""(async()=>{
            const {map,cities,direct}=reviewFrame;
            const {setView}=await import('./src/city.js');
            const {annotations}=await import('./src/landmarks.js');
            const {titles,credits}=await import('./src/titles.js');
            const {probe}=await import('./src/visual-events.js');
            const g=probe(),hits={},totals={tags:0,anchors:0,stops:0,frames:0};
            let d;
            const fail=msg=>{
              const key=d.line+' '+msg;
              hits[key]??={first:d.t,count:0};
              hits[key].count++;
            };
            g.inspectTags=cards=>{
              for(const q of cards){
                if(q.clipped||q.k*g.globalAlpha<=.3)continue;
                totals.anchors++;
                if(d.station){
                  const inset=d.line==='TJ-0'||d.line==='KW-0'&&!d.after(2);
                  const x=inset?(d.line==='TJ-0'?500:465):d.target==='藤沢'?710:42,y=inset?663:190;
                  if(q.x>x-8&&q.x<x+(inset?1068-x:346)&&q.y>y-8&&q.y<y+(inset?179:80))fail(q.text+' の点に小地図');
                }
                for(const b of g.found){
                  if(b.opacity<.28||Math.abs(q.y-b.y)>b.size*.5+10)continue;
                  if(q.x>b.x-10&&q.x<b.x+b.w+10)fail(q.text+' の点に '+b.text);
                }
                if(q.x<0||q.x>1090||q.y<0||q.y>852)fail(q.text+' の指示点が表示範囲外');
              }
            };
            g.inspectMap=tags=>{
              if(g.globalAlpha<=.3)return;
              for(const p of tags){
                totals.stops++;
                if(p.base[0]<0||p.base[0]>1920||p.base[1]<0||p.base[1]>850)
                  fail(p.name+' の柱の起点が表示範囲外');
              }
            };
            window.projections={hits,totals,draw:(a,b)=>{
              for(let i=a;i<b;i++){
                d=direct(i/TIMELINE.fps);
                totals.frames++;g.found=[];
                if(d.s.kind==='credits')continue;
                if(d.city<1)map.frame(d,g,true);
                if(d.city>0)for(const target of [d.target,d.pair].filter(Boolean)){
                  const data=cities.district(target);
                  setView(data,d);annotations(data,g,d);
                }
                titles(g,d,cities.real(d.target));
                const visible=g.found.filter(f=>f.opacity>.24);
                for(let j=0;j<visible.length;j++){
                  const p=visible[j];totals.tags++;
                  if(p.x<0||p.x+p.w>1920||p.y<0||p.y>850)fail('表示範囲外 '+p.text);
                  for(let k=0;k<j;k++){
                    const q=visible[k];
                    if(Math.abs(p.y-q.y)>(p.size+q.size)*.505-2.5)continue;
                    const overlap=Math.min(p.x+p.w,q.x+q.w)-Math.max(p.x,q.x);
                    if(overlap>2)fail(p.text+' × '+q.text);
                  }
                }
              }
              return totals.frames;
            }};
        })()""")
        for begin in range(0,count,2000):
            end=min(begin+2000,count)
            assert c.eval(f'projections.draw({begin},{end})')==end
        result=c.eval('({hits:projections.hits,totals:projections.totals})')
        save('positions.json',result)
        print(json.dumps(result,ensure_ascii=False)[:2500],flush=True)

if __name__=='__main__':
    for name in sys.argv[1:]:
        if name.startswith('motion='):
            motion(int(name[7:]))
            continue
        if name.startswith('ranges='):
            ranges({int(i)-1 for i in name[7:].split(',')})
            continue
        {'overview':overview,'text':text,'stills':stills,'sheets':lambda:stills(False),'sweep':sweep,'seek':seek,'cuts':cuts,'ranges':ranges,'motion':motion,'index':index,'audit':audit,'positions':positions}[name]()
