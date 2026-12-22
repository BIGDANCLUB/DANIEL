(async()=>{
  const {TIMELINE:tl,reviewFrame:{renderer,direct,previous,cities,base}}=window;
  const {cueTimes}=await import('./src/cues.js');
  const {pages,overlay,face}=await import('./src/type.js');
  const {titles,credits}=await import('./src/titles.js');
  const {rankTimes,full,top,panelOpen}=await import('./src/direction.js');
  const {graphStage}=await import('./src/graphs-stage.js');
  const {createGraphs}=await import('./src/graphs.js');
  const {createBoards}=await import('./src/boards.js');
  const {visualEvents}=await import('./src/visual-events.js');
  const events=visualEvents(cities);
  const {annotations,setView,tagOpacity}=await import('./src/city.js');
  const {at}=await import('./src/cues.js');
  const {definitions}=await import('./src/boards.js');
  const questions={},definitionText=new Set(),subtitles={};
  const allowed=new Set(['0-3','AK-1c','P2-1','D2-1','RC-6','Z-1','Z-8']);
  const sources=[...new Set([...cities.sources,...base.sources])];
  const errors=[],summary=[],printed=new Set();
  const assert=(ok,msg)=>{if(!ok&&errors.length<50)errors.push(msg);};
  for(const args of [['不明'],['0-3','存在しない語句'],['1-5','未知']]){
    let threw=false;
    try{at(...args);}catch{threw=true;}
    assert(threw,'時刻の例外 '+args);
  }
  for(const events of Object.values(window.EVENTS))for(const e of events)for(const id of e.lines)at(id);
  const canvas=document.createElement('canvas');
  canvas.width=1920;canvas.height=1080;
  const sheet=canvas.getContext('2d',{willReadFrequently:true});
  let stat,t,found,back;
  const transfer=x=>x<=.04045?x/12.92:Math.pow((x+.055)/1.055,2.4);
  const luma=c=>c.reduce((s,x,i)=>s+transfer(x/255)*[.2126,.7152,.0722][i],.05);
  function instrument(c){
    const stroke=c.strokeText,fill=c.fillText;
    c.strokeText=function(str,x,y,max){
      if(c.panel||stat.scene==='credits'&&t>=tl.scenes.at(-1).lines[0].start){
        const w=Math.min(max,c.measureText(str).width);
        const mid=x+w*({left:.5,center:0,right:-.5})[c.textAlign];
        const p=c.getTransform().transformPoint({x:mid,y});
        back=[...c.getImageData(Math.floor(p.x),Math.floor(p.y),1,1).data];
      }
      return stroke.call(c,str,x,y,max);
    };
    c.fillText=function(str,x,y,max){
      const size=+c.font.match(/([.\d]+)px/)[1];
      assert(c.font.startsWith('900 '),'weight '+t);
      if(c.panel||stat.scene==='credits'&&y<865&&t>=tl.scenes.at(-1).lines[0].start){
        const alpha=c.globalAlpha;
        if(back[3]>251){
          const ink=c.fillStyle.match(/[0-9a-f]{2}/gi).map(u=>parseInt(u,16));
          const on=ink.map((v,i)=>back[i]+alpha*(v-back[i]));
          const ratio=luma(on)/luma(back.slice(0,3));
          if(!stat.ratio||ratio<stat.ratio)Object.assign(stat,{ratio,at:t,word:String(str),ink:c.fillStyle,background:back.slice(0,3).join('/'),alpha});
          stat.strings++;
        }
      }
      if(stat.scene==='defs'&&c.globalAlpha>0)definitionText.add(String(str));
      if(!c.panel){
        if(size===64)stat.sub=true;
        if(stat.scene==='credits')printed.add(String(str));
      }
      found.add(String(str));
      return fill.call(c,str,x,y,max);
    };
  }
  instrument(sheet);
  // 元のパネルテクスチャを同じ解像度で描き、GPU への転送だけを省く。
  function factory(...args){
    const stage=graphStage(...args);
    instrument(stage.c);
    stage.show=()=>stage.c.restore();
    return stage;
  }
  const boards=createBoards(renderer,factory),graphs=createGraphs(renderer,factory);
  let frames=0;
  const font=document.fonts.check('900 64px '+face(64).split('px ')[1],'山手線');
  for(let i=0;i<Math.round(tl.duration*tl.fps);i++){
    const d=direct(i/tl.fps);
    if(d.city>0)assert(cities.real(d.target),'geo '+d.t);
    assert([d.city,d.enter,d.year,d.approach].every(Number.isFinite),'time '+d.t);
    if(d.t>=d.cue.start&&d.t<d.cue.end)
      assert(pages.get(d.line).some(p=>p.start<=d.t&&d.t<p.end),'caption '+d.t);
    frames++;
  }
  for(const s of tl.scenes){
    const subs=s.lines.flatMap(l=>pages.get(l.id));
    stat={scene:s.id,count:0,strings:0,sub:false,pages:subs.length,width:Math.max(...subs.map(p=>p.width))};
    const times=[s.start,s.end-.0001,panelOpen(s),...cueTimes(s),...s.lines.map(l=>(l.start+l.end)*.5),
      ...subs.map(p=>(p.start+p.end)*.5),...events.filter(e=>e.scene===s.id).map(e=>e.t)];
    for(t of [...new Set(times.flatMap(v=>[v-.0001,v+.0001]))].filter(q=>q>=s.start&&q<s.end)){
      const d=direct(t);d.before=previous;
      found=new Set();
      sheet.reset();
      if(d.city>0){
        const data=cities.district(d.target);
        const time=setView(data,t,d.approach,d.insert,[2.5/16,-6.5/16]);
        annotations(data,time,sheet,tagOpacity(d.city,d.approach),d.insert,t);
      }
      if(s.id==='opening')titles(sheet,d);
      else if(s.kind==='credits')credits(sheet,d,sources);
      overlay(sheet,d,cities.real(d.target),base);
      if(s.id!=='opening'&&s.kind!=='credits'){
        if(boards.handles(d))boards.frame(d);
        else graphs.frame(d);
      }
      for(const text of found)if(/[？?]/.test(text)){
        assert(allowed.has(d.line),'問い '+t+' '+text);
        (questions[d.line]??=new Set()).add(text);
      }
      if(s.id==='defs'){
        assert(![...found].some(x=>x.includes('？')),'定義に疑問符 '+t);
        for(const [i,[start]] of definitions.entries()){
          const token=['JRに乗った人','降りた人は含まない','私鉄・地下鉄 → JR の乗り換え','JR 同士の乗り換え','※ 増減の理由は推定です'][i];
          assert(found.has(token)===(t>=start),'数え方 '+t+' '+token);
        }
      }
      if(s.kind==='scale'&&d.line==='L-1')assert(!d.enter&&!d.focus&&!d.names.length,'通期導入 '+t);
      assert([...found].some(x=>x.startsWith('出典：東京都統計年鑑（元データ JR東日本）')),'source '+t);
      if(s.kind==='ranking'&&t>=rankTimes[1]&&t<rankTimes[0])assert(![...found].some(q=>q.includes(top[0].name)),'rank '+t);
      stat.count++;
    }
    assert(stat.sub,'subtitle '+s.id);
    if(stat.ratio)stat.ratio=+stat.ratio.toFixed(4);
    summary.push(stat);
    for(const l of s.lines)assert(pages.get(l.id).flatMap(x=>x.lines).join('')===l.text,'text '+l.id);
  }
  for(const s of ['東京都統計年鑑','JR東日本','PLATEAU','を加工して作成','© OpenStreetMap contributors','音声：VOICEVOX:青山龍星'])
    assert([...printed].some(q=>q.includes(s)),'credit '+s);
  for(const [id,p] of pages)subtitles[id]=p;
  return {errors,summary,frames,definitionText:[...definitionText],questions:Object.fromEntries(Object.entries(questions).map(([k,v])=>[k,[...v]])),subtitles,font,stations:full.length,pages:[...pages.values()].flat().length,lines:pages.size,sources};
})()
