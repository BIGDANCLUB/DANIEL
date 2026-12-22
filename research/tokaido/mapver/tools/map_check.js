// 実際のCanvas命令を抜き取り、表示の切り替わるコマの前後を検査する。
(async()=>{
  const {cities,direct}=reviewFrame;
  const {overlay}=await import('./src/overlay.js');
  const {setView}=await import('./src/city.js');
  const {reserved}=await import('./src/route.js');
  const {pose}=await import('./src/flight.js');
  const {records,fmt,signed,visits}=await import('./src/direction.js');
  const canvas=document.createElement('canvas'), g=canvas.getContext('2d');
  canvas.width=1920;canvas.height=1080;
  const words=[],dots=[];
  const check=(ok,msg)=>{if(!ok)throw Error(msg);};
  g.fillText=function(text,x,y){
    const p=this.getTransform().transformPoint({x,y});
    words.push({text,x:p.x,y:p.y,fill:this.fillStyle});
  };
  g.arc=function(x,y,r){
    if(y===554||y===704)dots.push({x,y,r,fill:this.fillStyle});
  };
  g.strokeText=g.stroke=g.fill=g.drawImage=()=>{};
  let frames=0,proofs=0,labels=0;
  const sky=[Infinity,-Infinity], rail=[Infinity,-Infinity];
  for(let f=0;f<=TIMELINE.duration*60;f++){
    const t=f/60,d=direct(t),v=pose(d);
    check([v.yaw,v.range,v.cy,v.fov,v.pitch,d.city,...d.curve].every(Number.isFinite),'camera '+t);
    frames++;
    if(d.summary)continue;
    if(d.dt>=1){
      const data=cities.district(d.target);
      setView(data,d);
      const p=data.mainPoint.clone().project(data.camera);
      const x=960*(1+p.x),y=540*(1-p.y);
      sky[0]=Math.min(sky[0],x);sky[1]=Math.max(sky[1],x);
      rail[0]=Math.min(rail[0],y);rail[1]=Math.max(rail[1],y);
      check(x>600&&x<1320&&y>360&&y<740,'center '+t);
      for(const q of data.labels){
        if(d.dt<q.start||d.dt>=q.end)continue;
        const u=q.point.clone().project(data.camera);
        const x=960*(1+u.x),y=540*(1-u.y);
        const l=Math.min(x-10,q.cx-q.width/2-6),r=Math.max(x+10,q.cx+q.width/2+6);
        const top=Math.min(y-10,q.cy-24),bottom=Math.max(y+10,q.cy+24);
        check(!reserved.some(([a,b,c,e])=>l<c&&r>a&&top<e&&bottom>b),'label '+t+' '+q.text);
        labels++;
      }
    }
    if(![0,17,18,29,30,60,107,108,155,156,215,216,240,599].includes(f%600))continue;
    g.resetTransform();words.length=0;dots.length=0;
    overlay(g,d,cities,null);
    const texts=words.map(w=>w.text),row=d.record;
    const has=s=>texts.includes(s);
    check(has('1日平均乗車人員｜JR東海道線')&&MAPV.bands.every(has),'legend '+t);
    check(has(row.name+'駅')===(d.dt>=.3),'name '+t);
    check(has('乗車')===(d.dt>=.5),'start '+t);
    check(has('2001年度から '+signed(row.pct))===(d.dt>=2.6),'pct '+t);
    check(has(row.note)===(d.dt>=3.6),'note '+t);
    const fixed=d.dt>=1.8;
    if(fixed){
      const result=words.filter(w=>w.x>=300&&w.x<=850&&w.y>=215&&w.y<315).map(w=>w.text).join('');
      check(result===fmt(row.value)+'人','value '+t+' '+result);
    }
    const emphasized=words.filter(w=>MAPV.bands.includes(w.text)&&w.fill==='#ffec22');
    check(emphasized.length===+fixed&&(!fixed||emphasized[0].text===MAPV.bands[row.band]),'active '+t);
    const byPosition=new Map(dots.map(q=>[q.x+','+q.y,q]));
    const stops=Array.from(byPosition.values());
    check(stops.length===21&&stops[17].fill==='#9ca3ad','route '+t);
    const done=stops.filter(q=>q.fill!=='#ffffff'&&q.fill!=='#9ca3ad');
    check(done.length===d.index+Number(fixed),'count '+t);
    if(d.dt<.3)check(words.every(w=>!(w.y<408&&w.x<850||w.y>909)),'previous '+t);
    proofs++;
  }
  return {frames,proofs,labels,rangeX:sky.map(Math.round),rangeY:rail.map(Math.round),
    stations:records.length,scenes:visits.length};
})()
