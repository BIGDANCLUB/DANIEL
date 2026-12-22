// 本番の投影行列・屋根・フォントと同じ座標系で、描画直前の札を検査する。
(async()=>{
  const {TIMELINE:tl,reviewFrame:{direct,cities,base,previous}}=window;
  const {annotations,tagOpacity,setView}=await import('./src/city.js');
  const {landmarks}=await import('./src/landmarks.js');
  const {overlay,face}=await import('./src/type.js');
  const {titles}=await import('./src/titles.js');
  const {at}=await import('./src/cues.js');
  const g=document.createElement('canvas').getContext('2d'),cache=new Map();
  for(const fn of ['strokeText','stroke','fill','fillRect'])g[fn]=()=>{};
  const bounds=(text,x,y,font,align,limit=1920)=>{
    const key=font+text;
    if(!cache.has(key)){
      g.font=font;
      g.textBaseline='middle';
      cache.set(key,g.measureText(text));
    }
    const m=cache.get(key),size=parseFloat(font.split(' ')[1]),w=Math.min(limit,m.width);
    const pad=size===64?11:Math.ceil(size*.13);
    const left=x-w*({center:.5,right:1}[align]||0);
    return [left-pad,y-m.actualBoundingBoxAscent-pad,left+w+pad,y+m.actualBoundingBoxDescent+pad+size*.06];
  };
  let cards,blockers;
  g.inspectTags=a=>{cards=a;};
  let read=false;
  g.fillText=(text,x,y,w)=>{
    if(!read||g.globalAlpha===0)return;
    const p=g.getTransform().transformPoint({x,y});
    const box=bounds(text,p.x,p.y,g.font,g.textAlign,w);
    blockers.push({text,box});
  };
  function touch([a,b,c,d],[x,y,r,s]){
    return a<r&&c>x&&b<s&&d>y;
  }
  function cross([a,b],[c,d]){
    const side=(a,b,p)=>(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]);
    return side(a,b,c)*side(a,b,d)<0&&side(c,d,a)*side(c,d,b)<0;
  }
  function cuts(line,[l,t,r,b]){
    const q=[[l-4,t-4],[r+4,t-4],[r+4,b+4],[l-4,b+4]];
    return line.some(([x,y])=>x>=l-4&&x<=r+4&&y>=t-4&&y<=b+4)||
      q.some((p,i)=>cross(line,[p,q[(i+1)%4]]));
  }
  const result={},issues={};
  const expected=[
    ['OS-5','2007年','ThinkPark Tower'],['OS-5b',null,'ソニーシティ大崎'],
    ['AK-4',null,'ヨドバシAkiba'],['AK-4','翌年3月','秋葉原UDX'],
    ['SG-3','品川グランドコモンズ','品川グランドコモンズ'],
    ['TK-2b',null,'丸の内駅舎'],['OT-2','駅ビル','アトレヴィ大塚'],['OT-2','ホテル','星野リゾート OMO5']
  ];
  const mentions=expected.map(([id,w,n])=>[at(id,w),n]);
  let total=0,checked=0;
  function measure(t,mention){
    const d=direct(t),cut=d.insert;
    if(!d.target||d.city<=0)return;
    const data=cities.district(d.target),key=cut?.id||d.s.id;
    const pins=landmarks(data.s,cut),names=pins.map(q=>q.text);
    const stats=result[key]??={names,frames:0,visible:0,two:0,full:0,max:0,from:t,to:t,firstFull:null,lastFull:null,labels:0};
    const fail=(kind,...args)=>{
      const msg=[key,kind,...args].join(' ');
      const r=issues[msg]??={n:0,first:t,last:t};
      r.last=t;r.n++;
      if(!r.coords)r.coords=cards.map(c=>[c.text,...[c.x,c.y,...(c.leader?.[0]||[])].map(Math.round)]);
    };
    if(!mention){stats.frames++;stats.to=t;total++;}
    const alpha=tagOpacity(d.city,d.approach);
    if(alpha<=0)return;
    const u=setView(data,t,d.approach,cut,[2.5/16,-6.5/16]);
    cards=[];blockers=[];g.reset();read=false;
    annotations(data,u,g,alpha,cut,t);
    const active=cards.filter(c=>names.includes(c.text));
    if(mention){
      if(!active.some(c=>c.text===mention&&c.k*alpha>.98))fail('語頭',mention);
      checked++;
      return;
    }
    if(active.length){
      (stats.samples??=[]).push([t,...data.camera.position.toArray(),active.length]);
      stats.roofs??=Object.fromEntries(pins.map(q=>[q.text,q.point.toArray()]));
    }
    stats.visible++;
    stats.max=Math.max(stats.max,active.length);
    stats.labels+=active.length;
    if(active.length>=2)stats.two++;
    if(active.length>4)fail('同時数');
    if(active.length===pins.length){
      stats.full++; stats.firstFull??=t;stats.lastFull=t;
    }else if(t>=pins.at(-1).start+.25)fail('途中で消失');
    d.before=previous;read=true;
    if(d.s.id==='opening')titles(g,d);
    else if(d.enter>0)blockers.push({text:'右パネル',box:[1070,0,1920,861]});
    overlay(g,d,cities.real(d.target),base);
    if(d.s.kind==='station'||cut&&d.s.kind==='overview'&&d.s.id!=='opening'){
      if(d.city>.46&&d.focus)blockers.push({text:'小地図',box:[35,605,271,850]});
    }
    if(d.line==='R-5'&&t>=cut.reason)blockers.push({text:'内訳',box:[48,559,713,853]});
    for(const c of cards){
      c.box=bounds(c.text,c.x,c.y,face(c.size),'center');
      c.segments=c.leader?[[c.leader[0],c.leader[1]],[c.leader[1],c.leader[2]]]:[];
      if(names.includes(c.text)){
        if(c.size<34||!c.leader)fail('根元・サイズ',c.text);
        const [x,y]=c.leader?.[0]??[-1,-1];
        if(x<8||y<8||x>1062||y>850)fail('画面外',c.text);
        if(touch([x-8,y-8,x+8,y+8],c.box))fail('自分の札の下',c.text);
        for(const o of cards)if(o.text.startsWith('JR ')&&o.text.endsWith('駅')&&o.leader){
          const [sx,sy]=o.leader[0];
          if(Math.hypot(sx-x,sy-y)<38||touch([sx-30,sy-30,sx+30,sy+30],c.box))fail('駅の印',c.text);
        }
        if(t>=pins.at(-1).start+.25){
          const spot=[c.x,c.y];
          const pos=(stats.positions??={})[c.text]??=spot;
          if(pos[0]!==c.x||pos[1]!==c.y)fail('移動',c.text);
        }
      }
    }
    for(const [i,c] of cards.entries()){
      for(const o of [...cards,...blockers]){
        if(c===o)continue;
        if((!o.segments||cards.indexOf(o)>i)&&touch(c.box,o.box))fail('文字',c.text,o.text);
        if(c.segments.some(seg=>cuts(seg,o.box)))fail('線と文字',c.text,o.text);
        if(o.segments&&cards.indexOf(o)>i&&c.segments.some(seg=>o.segments.some(l=>cross(seg,l))))fail('交差',c.text,o.text);
      }
    }
  }
  for(let i=0;i<Math.round(tl.duration*tl.fps);i++)measure(i/tl.fps);
  for(const m of mentions)measure(...m);
  if(checked!==mentions.length)throw Error('名札の語頭を確認できません');
  return {issues,total,mentions,result};
})()
