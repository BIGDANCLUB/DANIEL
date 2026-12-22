"""MAP 版の代表画、露出、イベント、シークの検査。render.py は既存のまま利用する。"""
import json
import sys
import time
import contextlib
import subprocess
import cv2
import numpy as np
from render import Chrome, serve, OUT, ROOT

sys.stdout.reconfigure(encoding="utf-8")
REVIEW = OUT / "review1"
REVIEW.mkdir(exist_ok=True)
TL = json.loads((OUT / "timeline.json").read_text("utf-8"))
SCENES = TL["scenes"]
FPS = TL["fps"]
CLOSE = [200, 200.3, 200.6, 201, 201.2, 201.8, 202.4, 203, 203.6, 204.4, 205, 205.6,
         206.2, 206.8, 207.4, 208, 208.6, 209.2, 209.8, 211.5, 212, 212.3, 212.6, 223+59/60]
OFFSETS = [0, .5, 1, 1.8, 4, 9.5]


def save(name, obj):
    (REVIEW / name).write_text(json.dumps(obj, ensure_ascii=False, indent=1), "utf-8")


@contextlib.contextmanager
def browser(query=""):
    c = Chrome(TL["width"], TL["height"])
    try:
        c.open(serve()+"?review=1"+query)
        yield c
    finally:
        c.close()


def sheet(name, times, cols, w=512):
    h = w*9//16
    tiles = []
    for t in times:
        src = OUT / "stills" / f"t_{t:07.2f}.png"
        img = cv2.imread(str(src))
        assert img is not None and img.shape[:2] == (1080, 1920), src
        tile = np.full((h+25, w+4, 3), (31, 25, 18), np.uint8)
        tile[:h, :w] = cv2.resize(img, (w,h), interpolation=cv2.INTER_AREA)
        cv2.putText(tile, f"{t:.2f} s", (7, h+18), cv2.FONT_HERSHEY_DUPLEX, .53, (232,234,244), 1, cv2.LINE_AA)
        tiles.append(tile)
    tiles.extend([np.zeros_like(tiles[0])]*(-len(tiles)%cols))
    grid = np.vstack([np.hstack(tiles[i:i+cols]) for i in range(0,len(tiles),cols)])
    cv2.imwrite(str(REVIEW / (name+".jpg")), grid, [cv2.IMWRITE_JPEG_QUALITY, 94])


def capture():
    times = [s["start"]+u for s in SCENES[:-1] for u in OFFSETS]+CLOSE
    subprocess.run([sys.executable, str(ROOT / "tools/render.py"), "--still", *map(str, times)], check=True)
    contacts()


def contacts():
    for i in range(0,20,2):
        sheet(f"stations_{i+1:02d}_{i+2:02d}",
              [s["start"]+u for s in SCENES[i:i+2] for u in OFFSETS], 3, 560)
    for i in (0,12):
        sheet(f"summary_{1+i//12}", CLOSE[i:i+12], 3, 560)


def exposure():
    # review_v5 と同じ輝度の2,50,98百分位、HSVの平均彩度。全画面を文字合成前に読む。
    raw, curves = {}, {}
    with browser("&plate=1") as c:
        c.eval("""(async()=>{
          for(const k of Object.keys((await import('./src/exposure.js')).exposure))
            delete (await import('./src/exposure.js')).exposure[k];
          const gl=reviewFrame.renderer.getContext(), pix=new Uint8Array(1920*1080*4);
          window.stats=async t=>{
            await renderAt(t);
            gl.readPixels(0,0,1920,1080,gl.RGBA,gl.UNSIGNED_BYTE,pix);
            const hist=Array(256).fill(0);
            let sat=0;
            for(let i=0;i<pix.length;i+=4){
              const r=pix[i],g=pix[i+1],b=pix[i+2],m=Math.max(r,g,b);
              hist[Math.round(.2126*r+.7152*g+.0722*b)]++;
              if(m)sat+=255*(m-Math.min(r,g,b))/m;
            }
            if(gl.getError()||window.__error)throw Error("GPU "+t);
            const sum=hist.reduce((a,b)=>a+b,0);
            let n=0;
            const cumulative=hist.map(a=>(n+=a));
            return [...[.02,.5,.98].map(p=>cumulative.findIndex(v=>v>=p*sum)),+(sat/sum).toFixed(2)];
          };
        })()""")
        for s in SCENES:
            k = s["id"]
            start, end = s["start"]+(1 if s["kind"]=="station" else .61), s["end"]-.02
            vals = [c.eval(f"stats({t:.5f})") for t in np.linspace(start,end,7)]
            raw[k]=vals
            black,mid,white,sat = np.array(vals).T
            shadow,hi=max(16,max(black)+2), min(243,min(white)-3)
            if hi-shadow<72:
                raise ValueError(k+" 視界の遮蔽を確認 "+str(vals))
            center=np.clip(np.median(mid),max(65,shadow+34),min(184,hi-28))
            target=np.clip(center,113,130)
            if min(mid)<97: target=max(121,target)
            if max(mid)>144: target=min(124,target)
            color=min(2.35,max(1,59/min(sat)))
            curves[k]=[round(float(v),3) for v in (shadow,center,hi,target,color)]
            print(k,s.get("station"),curves[k],mid,flush=True)
            save("rawLight.json",raw)
    save("curves.json",curves)
    text=json.dumps(curves,separators=(',',':')).replace('],','],\n')
    (ROOT/"graphics/src/exposure.js").write_text(
        "// tools/map_review.py exposure で測った黒点・中間・白点・仕上げの中間・彩度。\nexport const exposure="+text+";\n", "utf-8")


def events(c):
    items = c.eval("reviewFrame.events")
    (OUT/"visual_events.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), "utf-8")
    cards = c.eval("""TIMELINE.scenes.slice(0,-1).map(s=>{
      const a=reviewFrame.cities.district(s.station), p=a.mainRail.track.getTangentAt(a.mainRail.u);
      return {station:s.station, point:a.mainPoint.toArray(),angle:Math.atan2(p.x,p.z)*180/Math.PI,
        labels:a.labels.map(({text,cx,cy,start,end})=>({text,cx,cy,start,end}))};
    })""")
    save("labels.json", cards)
    print(len(items),[(r['station'],round(r['angle']),[q['text'] for q in r['labels']]) for r in cards])


def pixels(png):
    return cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR)


def seek():
    # 順送り・逆送り、および別ブラウザーのコールドスタートで同じ時刻を比較する。
    edges = [60,120,180]
    probe = sorted(set([0,.5,.8,1.8,4,7.5,8.25,10,10.25,10.5,10.75,11.8,17,38.75,49.3,58.25,
                        95,99.5,100.4,104,110.75,128.4,149,165.3,189.9,195,199.99,200,200.3,
                        201.2,210,212.6,223+59/FPS,224]+edges+[x+.75 for x in edges]))
    result = {"seek":[],"fresh":[],"boundaries":{}}
    reference = {}

    def check(c,t,group):
        img=c.shot(t,"png")
        delta=cv2.absdiff(pixels(img),pixels(reference[t]))
        row=dict(t=t, different=int(np.count_nonzero(delta.max(axis=2))),
                 max_change=int(delta.max()),mean=float(delta.mean()))
        result[group].append(row)
        if row["different"]: print("DIFF",group,row,flush=True)

    with browser() as c:
        events(c)
        checks=c.eval((ROOT/"tools/map_check.js").read_text("utf-8"))
        save("checks.json",checks)
        print(checks,flush=True)
        for t in probe:
            reference[t]=c.shot(t,"png")
        for t in reversed(probe):
            check(c,t,"seek")
        assert not c.eval("window.__error||null")
        print("seek",len(probe),flush=True)
        save("seek.json",result)
    with browser() as c:
        for t in edges:
            check(c,t,"fresh")
            seq=[pixels(c.shot(t+i/FPS,"png")) for i in range(-4,5)]
            grid = np.vstack([np.hstack([cv2.resize(im, (480,270), interpolation=cv2.INTER_AREA)
                                          for im in seq[i:i+3]]) for i in (0,3,6)])
            cv2.imwrite(str(REVIEW / f"boundary_{t}.jpg"), grid)
            delta=[round(float(cv2.absdiff(a,b).mean()),5) for a,b in zip(seq,seq[1:])]
            result["boundaries"][str(t)] = delta
            print(t,delta,flush=True)
        for t in (212.6,195,128.4,95,10.75,4,0): check(c,t,"fresh")
        assert not c.eval("window.__error||null")
    save("seek.json",result)
    diffs=[r for group in ("fresh","seek") for r in result[group] if r["different"]]
    print("differences",len(diffs))

if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="angles":
        # 旋回の途中と名札の表示中も全駅同じカメラで撮り直す。
        offsets=[3,5.5,7.5,8.5]
        turns=[i*10+u for i in range(20) for u in offsets]
        arrivals=[.7,.8,1.25,1.95,6,7,8,10.15,10.8,95,188,195,197,197.5,198.5,200.1,200.25,200.4,202,211,222]
        cards=json.loads((REVIEW/"labels.json").read_text("utf-8"))
        labels=[i*10+(q["start"]+q["end"])/2 for i,row in enumerate(cards) for q in row["labels"]]
        times=sorted(set(turns+arrivals+labels))
        subprocess.run([sys.executable,str(ROOT/"tools/render.py"),"--still",*map(str,times)],check=True)
        for j in range(4):
            sheet(f"arc_{j}",turns[j*20:j*20+20],4,420)
        sheet("labels",labels,3,540)
        sheet("poses",[0.5,1.25,4,6,7.5,8.5,9.5,95,99.5,179.5,188,189.5,195,197.5,198.5,199.5,200.1,200.25,200.4,200.6],4,430)
    elif mode=="exposure": exposure()
    elif mode=="seek": seek()
    elif mode=="capture": capture()
    elif mode=="contacts": contacts()
    elif mode=="bench":
        with browser() as c:
            events(c)
            for start in [0,3,10,11,95,113,198,213]:
                c.shot(start, "jpeg")
                tic=time.monotonic()
                for f in range(1,22):
                    c.shot(start+f/60,"jpeg")
                print(start, (time.monotonic()-tic)/21,flush=True)
    elif mode=="events":
        with browser() as c:
            events(c)
