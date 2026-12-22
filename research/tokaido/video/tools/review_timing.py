"""v4 の時計と字幕を同じ Chrome に読み込み、書き出しコマごとに比較する。"""
import json
from review_v5 import chrome, ROOT, DEST

def check(c):
    v4={m:(ROOT/'v4'/'src'/(m+'.js')).read_text(encoding='utf8') for m in ['cues','direction','type']}
    return c.eval("""(async source=>{
      const {reviewFrame:{direct,cities,base,previous},TIMELINE:tl}=window;
      const urls={'map-data':new URL('./src/map-data.js',location.href).href};
      for(const key of ['cues','direction','type']){
        let code=source[key];
        for(const [id,url] of Object.entries(urls))code=code.replaceAll('./'+id+'.js',url);
        urls[key]=URL.createObjectURL(new Blob([code],{type:'text/javascript'}));
      }
      const old=await import(urls.direction),type4=await import(urls.type);
      const type5=await import('./src/type.js');
      const {full,rankTimes}=await import('./src/direction.js');
      const {at}=await import('./src/cues.js');
      type4.preparePages();
      const result={errors:[],frames:0,yearMax:0,lines:0,pages:0,notes:[],r6:rankTimes[0]};
      const require=(ok,why)=>{if(!ok&&result.errors.length<12)result.errors.push(why);};
      const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
      const state=d=>[d.s.id,d.cue.id,d.insert?.id,d.target,d.focus,d.names,d.metric,d.field,d.from,
        d.compareFrom,d.compareTo,d.city,d.approach,d.enter,d.zoom,d.gateway,d.pull,d.alpha,d.frac];
      for(let f=0;f<Math.round(tl.duration*tl.fps);f++){
        const t=f/tl.fps,a=old.direct(t),b=direct(t);
        require(same(state(a),state(b)),'direction '+t);
        result.yearMax=Math.max(result.yearMax,Math.abs(a.year-b.year));
        result.frames++;
      }
      require(result.yearMax<1e-10,'year');
      require(same(old.full,full)&&full.length===29&&!full.some(r=>r.name===old.gate),'ranking');
      require(same(old.rankTimes,rankTimes)&&rankTimes[0]===at('R-6','大崎'),'R-6');
      const ctx=document.createElement('canvas').getContext('2d');
      ctx.canvas.width=1920;ctx.canvas.height=1080;
      let labels=[];
      for(const k of ['strokeText','stroke','fill','fillRect','drawImage'])ctx[k]=()=>{};
      ctx.fillText=(v,x,y,w)=>labels.push([String(v),ctx.font,x,y,w,ctx.fillStyle,ctx.globalAlpha]);
      function sample(type,d){
        ctx.reset();labels=[];
        d.before=previous;
        type.overlay(ctx,d,cities.real(d.target),base);
        return labels;
      }
      for(const [id,pp] of type5.pages){
        require(same(pp,type4.pages.get(id)),id+' pages');
        result.lines++;
        for(const p of pp){
          result.pages++;
          const t=(p.start+p.end)/2;
          const a=sample(type4,old.direct(t)),b=sample(type5,direct(t));
          require(same(a,b),id+' overlay '+t);
          require(b.some(([s])=>s.startsWith('出典：東京都統計年鑑')),id+' source');
          if(b.some(([s])=>s==='※理由は推定です')&&!result.notes.includes(id))result.notes.push(id);
        }
      }
      require(result.pages===233&&result.lines===141,'coverage');
      return result;
    })("""+json.dumps(v4,ensure_ascii=False)+")")

if __name__=='__main__':
    with chrome() as c:
        report=check(c)
        print(report)
        (DEST/'timing.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
        assert not report['errors']
