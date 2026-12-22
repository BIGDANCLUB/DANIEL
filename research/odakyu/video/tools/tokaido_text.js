(async()=>{
  const {direct,cities,map,renderer}=reviewFrame;
  const {at,cueTimes,lines}=await import('./src/cues.js');
  const {pages,overlay,subtitles}=await import('./src/type.js');
  const {titles,credits}=await import('./src/titles.js');
  const {diagram}=await import('./src/boards.js');
  const {setView}=await import('./src/city.js');
  const {annotations}=await import('./src/landmarks.js');
  const {full,rank,rate,value,share,first,last,middle,base,start,count,reveals,top,revealWinner}=await import('./src/direction.js');
  const {probe,readPanel,visualEvents,mockStage}=await import('./src/visual-events.js');
  const events=visualEvents(cities);
  const g=probe(),p=probe(true),st=mockStage(p);
  const errors=new Set(),layout={},questions=new Set(),stills=[],scenes=[],records={},numbers=new Set();
  const assert=(ok,msg)=>{if(!ok)errors.add(msg);};
  const snap=(line,t,tag)=>({id:line,scene:direct(t).s.id,t:Math.round(t*100)/100,tag});
  const placement=(g,t,W,H,area)=>{
    const found=g.found.filter(q=>q.opacity>.24);
    for(const [i,f] of found.entries()){
      const fail=msg=>{const k=direct(t).line+' '+area+' '+msg;layout[k]??=+t.toFixed(4);};
      if(f.x<-.01||f.x+f.w>W+.01||f.y<0||f.y>H)fail('範囲外 '+f.text);
      if(area!=='字幕'&&f.y<850&&f.y>835)fail('下端 '+f.text);
      for(const q of found.slice(i+1)){
        const dx=Math.min(f.x+f.w,q.x+q.w)-Math.max(f.x,q.x);
        const dy=(f.size+q.size)*.505-Math.abs(f.y-q.y);
        if(dx>2&&dy>2.5)fail(f.text+' × '+q.text);
      }
    }
  };
  for(const [id,key] of [['不明'],['R-6','大崎'],['1-1',999]]){
    let failed=false;
    try{at(id,key);}catch{failed=true;}
    assert(failed,'未登録語頭 '+id);
  }
  // 参照側は DATA の行を年度キーで読んで計算。比較駅と分母を個別に確認。
  const get=(n,y,k='all')=>(n?DATA.series[n]:DATA.total).find(r=>r.year===y)[k];
  const pct=(n,a,b,k)=>(get(n,b,k)/get(n,a,k)-1)*100;
  const allowed=new Set();
  const allow=v=>allowed.add(String(v));
  for(const n of [...DATA.stations,null]){
    for(const y of DATA.years){
      allow(y);
      for(const k of ['all','other','teiki']){
        const a=get(n,y,k);
        if(a==null)continue;
        allow(a);allow((a*100/get(n,y)).toFixed(1));
        for(const z of DATA.years.filter(z=>z>y)){
          const b=get(n,z,k);
          allow(Math.abs(b-a));allow((b-a));allow('+'+(b-a));
          const v=100*(b-a)/a;
          allow((v<0?'-':'+')+Math.abs(v).toFixed(1));allow((100+v).toFixed(1));
        }
      }
      if(n)for(const m of DATA.stations)allow(Math.abs(get(n,y)-get(m,y)));
    }
  }
  for(const [n,y,m] of [['東京',2012,40],['横浜',2007,40],['藤沢',2007,10],['川崎',2014,20],['平塚',2007,6]]){
    assert(get(n,y)>m*10000&&DATA.years.every(q=>q>=y||get(n,q)<=m*10000),'初めて超えた年 '+n);
    allow(m*10000);
  }
  const five=DATA.stations.slice(0,5).reduce((s,n)=>s+get(n,last),0);
  [five,Math.round(100*five/get(null,last)),FACTS.ninomiya_pop.y2000,FACTS.ninomiya_pop.y2020,
    FACTS.ninomiya_pop.y2020-FACTS.ninomiya_pop.y2000].forEach(allow);
  const ratio=(get('川崎',middle)-get('川崎',first))/(get('辻堂',middle)-get('辻堂',first));
  allow(ratio.toFixed(2));
  allow(Math.round(['藤沢','辻堂','茅ケ崎','平塚'].reduce((a,n)=>a+100*get(n,base+1)/get(n,base),0)/4));
  for(const v of Object.values(FACTS))for(const n of v.label.match(/\d+/g)||[])allow(n);
  for(let i=0;i<=last-start;i++)allow(i);
  for(const [a,b] of [[first,middle],[middle,last],[first,last]]){
    const expected=DATA.stations.slice().sort((x,y)=>pct(y,a,b)-pct(x,a,b));
    rank(a,b).forEach(({name,p,a:x,b:y,place},i)=>{
      assert(expected[i]===name&&i+1===place&&x===get(name,a)&&y===get(name,b)&&Math.abs(p-pct(name,a,b))<1e-9,'順位 '+a+name);
    });
  }
  for(const s of TIMELINE.scenes){
    if(s.kind==='station'){
      const n=s.stations[0],v=pct(n,s.from,s.to);
      assert(s.title===n+' '+(v<0?'−':'+')+Number(Math.abs(v).toFixed(1))+'%',s.id+' の題');
    }
    const add=(t,tag)=>scenes.push(snap(direct(t).line,t,tag));
    add(s.start+.08,'頭');add((s.start+s.end)/2,'中');add(s.end-.09,'終');
  }
  const times=new Set([0,TIMELINE.duration]);
  let onsets=0;
  for(const l of lines.values()){
    const sections=pages.get(l.id);
    assert(sections.flatMap(p=>p.lines).join('')===l.text,'字幕 '+l.id);
    for(const [i,q] of sections.entries()){
      const t=(q.start+q.end)*.5;
      assert(q.start===(i?sections[i-1].end:l.start)&&q.lines.length<3&&q.width<=1790,l.id+' の行送り');
      assert(i+1<sections.length||q.end===l.end,'字幕終了 '+l.id);
      g.found=[];subtitles(g,direct(t));
      assert(g.found.filter(q=>q.size===64).map(f=>f.text).join('')===q.lines.join(''),'表示字幕 '+l.id);
      stills.push({...snap(l.id,t,'字幕'+(i+1)),start:q.start,end:q.end,lines:q.lines});times.add(t);
    }
    const beats=cueTimes(l);onsets+=beats.length-2;
    for(const q of beats)for(const b of [-.017,.017,.28])times.add(Math.max(0,q+b));
  }
  for(const q of events)times.add(q.t+.065);
  const shown=new Map(),sorted=[...times].sort((a,b)=>a-b);
  for(const t of sorted){
    const d=direct(t),{line,s,cue}=d;
    g.found=[];
    if(d.city<1)map.frame(d,g,true);
    if(d.city>0)for(const target of [d.target,d.pair].filter(Boolean)){
      const data=cities.district(target);
      setView(data,d);annotations(data,g,d);
    }
    if(s.kind==='credits')credits(g,d);else titles(g,d,cities.real(d.target));
    diagram(g,d);
    placement(g,t,1920,1080,'左');
    readPanel(st,d);
    placement(p,t,s.kind==='scale'?1760:700,s.kind==='scale'?671:770,'右');
    const written=[...g.found,...p.found].map(q=>q.text);
    const set=shown.get(line)??new Set();
    for(const txt of written){
      set.add(txt);
      assert(!/(undefined|NaN|Infinity|null|山手線|東京都統計年鑑)/.test(txt),line+' '+txt);
      if(/[？?]/.test(txt))questions.add(line);
      for(const m of txt.replaceAll(',','').replaceAll('−','-').matchAll(/[+-]?\d+(?:\.\d+)?/g)){
        const v=m[0];numbers.add(v);
        assert(allowed.has(v),'数字未照合 '+line+' '+txt+' '+v);
      }
    }
    shown.set(line,set);
    const estimates=ESTIMATE_LINES.includes(line)&&t>=cue.start&&t<cue.end;
    g.found=[];overlay(g,d);
    assert(g.found.some(q=>q.text==='※理由は推定です')===estimates,'推定 '+line);
    assert(g.found.some(q=>q.text==='出典：JR東日本「各駅の乗車人員」／1日平均の乗車人員'),'出典 '+line);
    placement(g,t,1920,1080,'字幕');
    if(d.s.kind==='ranking'&&t<revealWinner)assert(!written.some(txt=>txt.includes(top[0].name)),'第1位が早い '+t);
  }
  for(const [id,set] of shown)records[id]=[...set];
  for(const e of Object.values(EVENTS).flat())for(const id of e.lines){
    assert(records[id].some(s=>s.includes(e.label)),'出来事の表示 '+id+' '+e.label);
  }
  for(const [i,t] of reveals.entries()){
    for(const dt of [-.001,.001]){
      readPanel(st,direct(t+dt));assert(p.found.some(q=>q.text===full[i].name)===(dt>0),'開示 '+(i+1));
    }
  }
  assert(questions.size===1&&questions.has('Z-8'),'問いの行');
  const frames=Math.ceil(TIMELINE.duration*60);
  let cityFrames=0,blank=null,shownPanels=0;
  const bare=[],register=end=>{
    if(blank===null)return;
    bare.push({...blank,duration:(end-blank.i)/60});
    blank=null;
  };
  for(let i=0;i<frames;i++){
    const t=i/60,d=direct(t);
    assert(d.s.start<=t&&t<d.s.end,'時刻の空白 '+t);
    const q=pages.get(d.line).filter(q=>q.start<=t&&t<q.end);
    assert(q.length===+(d.cue.start<=t&&t<d.cue.end),'字幕の割付 '+i);
    if(d.city>0)cityFrames++;
    readPanel(st,d);
    if(p.found.length&&d.enter>.05){
      shownPanels++;
      if(!p.found.some(q=>q.y>=100&&q.opacity>.10)){
        blank??={i,t,line:d.line,title:p.found[0].text};
        continue;
      }
    }
    register(i);
  }

  register(frames);
  for(const q of bare)assert(q.duration<.5,'題だけのパネル '+q.t+' '+q.title+' '+q.duration);
  readPanel(st,direct(at('Z-2')));
  for(const q of top)assert(p.found.some(p=>p.text===q.name&&p.opacity>.5),'Z-2 冒頭 '+q.name);
  // 数の集合だけでなく行ごとの駅、区間、分母、単位も別に指定して照合する。
  const checks={};
  let checked=0;
  const clean=x=>String(x).replaceAll(',','').replace(/\s/g,'');
  const need=(ids,...pieces)=>{
    for(const id of ids.split(' '))for(const text of pieces){
      (checks[id]??=[]).push(text);checked++;
      assert(records[id]?.some(s=>clean(s).includes(clean(text))),'指定の表示 '+id+' '+text);
    }
  };
  const format=v=>(v<0?'−':'+')+Math.abs(v).toFixed(1)+'%';
  const delta=(n,a,b,k)=>get(n,b,k)-get(n,a,k);
  const people=v=>(v<0?'−':'+')+Math.abs(v);
  const percent=(n,a,b,k)=>format(delta(n,a,b,k)*100/get(n,a,k));
  const ratioTo=(n,a,b)=>((get(n,b)/get(n,a))*100).toFixed(1)+'%';
  const pos=(a,b,k)=>DATA.stations.filter(n=>delta(n,a,b,k)>0);
  const maxAt=n=>DATA.years.reduce((u,y)=>get(n,u)<get(n,y)?y:u);
  const rateAt=(ids,names,a=2001,b=2012,k='all')=>{
    for(const n of names.split(' '))need(ids,percent(n==='全体'?null:n,a,b,k));
  };
  const pairAt=(id,n,a=2001,b=2012)=>need(id,get(n,a)+'→'+get(n,b)+'人');
  const vs=(id,n,m,y)=>{
    const x=get(n,y),v=get(m,y);
    need(id,x+'人',v+'人',y+'年度',(x>v?n:m)+'が'+Math.abs(x-v)+'人多い');
  };
  const yoy=(id,n,ys)=>ys.forEach(y=>need(id,y+'年度前年比'+percent(n,y-1,y)));
  const consecutive=(id,n,a,b)=>{
    for(let y=a;y<=b;y++)assert(get(n,y)<get(n,y-1),n+' 連続減 '+y);
    need(id,(b-a+1)+'年連続で減少');
  };
  const allLabels=STATIONS.map(x=>x.name);
  const upper=pos(2001,2012),later=pos(2012,2024),total=pos(2001,2024);
  need('0-1',DATA.stations.filter(n=>maxAt(n)===2024).length+'駅',count+'駅のうち');
  need('0-2','熱海',get('熱海',2024)+'人','2024年度が最多');
  need('0-3','辻堂',percent('辻堂',2001,2024),'20駅で1位');
  need('0-4 P1-1 P2-1 Z-6',...allLabels,'掲載なし');
  need('1-1','JRに乗った人の1日平均','降りた人は含まない');
  need('1-2','私鉄・地下鉄','数える','数えない','JR同士の乗り換え','横浜');
  need('1-3','JR東日本の全路線の合計','東海道線だけではない');
  need('1-4','根府川','掲載なし',count+'駅で比較');need('1-5','※増減の理由は推定です');
  need('SC-1','2024年度','1日平均の乗車人員');
  need('SC-2',get('東京',2024)+'人',get('早川',2024)+'人');
  need('SC-3',five+'人',Math.round(100*five/get(null,2024))+'%');
  need('SC-4','増減率（％）','増えた人数（人）');
  need('P1-2',get(null,2001),get(null,2012),percent(null,2001,2012));
  need('P1-3','増加'+upper.length+'駅','減少'+(count-upper.length)+'駅');
  for(const n of DATA.stations){
    need('P1-4',n,percent(n,2001,2012));
    need('P1-4b',n,people(delta(n,2001,2012)));
  }
  need('S1-1','東海道新幹線','京急線');pairAt('S1-2','品川');yoy('S1-3','品川',[2003,2004]);
  need('S1-4','品川グランドコモンズ');rateAt('S1-5','品川',2002,2004);
  need('TJ-0','藤沢','辻堂','茅ケ崎');pairAt('TJ-1','辻堂');rateAt('TJ-2','辻堂',2001,2010);
  yoy('TJ-3','辻堂',[2011,2012]);need('TJ-4 TJ-4b TJ-5','テラスモール湘南');
  need('TJ-5',FACTS.terrace_mall_shops.label.split(' ').at(-1),'デッキ');
  need('TJ-6 R-6b',people(delta('辻堂',2010,2012))+'人');
  rateAt('TJ-6b TJ-6c','藤沢 辻堂 茅ケ崎',2010,2012);vs('TJ-7','辻堂','茅ケ崎',2013);
  need('KW-0','東京','横浜','南武線');pairAt('KW-1','川崎');
  need('KW-2',people(delta('川崎',2001,2012))+'人',people(delta('辻堂',2001,2012))+'人',ratio.toFixed(2)+'倍');
  yoy('KW-3','川崎',[2006,2007]);need('KW-4 KW-5','ラゾーナ川崎プラザ');rateAt('KW-6','川崎',2005,2007);
  rateAt('T1-1','東京');pairAt('T1-2','東京');need('T1-2','2012年度400000人超');
  yoy('T1-3','東京',[2012]);need('T1-4','地下鉄','ゆりかもめ');rateAt('T1-4','新橋');
  need('T1-5','カレッタ汐留');
  need('Y1-1','東急','京急','相鉄','地下鉄','20駅で1位',get('横浜',2001)+'人');pairAt('Y1-2','横浜');
  need('Y1-3','2007年度400000人超');consecutive('Y1-3','横浜',2008,2011);
  rateAt('Y1-4','横浜 全体');need('SN-1','横須賀線','根岸線','湘南モノレール');
  pairAt('SN-1b','大船');need('SN-2','小田急線','江ノ電','2007年度100000人超');rateAt('SN-2','藤沢');
  need('SN-2b','横浜市営地下鉄');rateAt('SN-2b','戸塚');need('SN-2c','トツカーナ');
  rateAt('SN-3 SN-4 SN-5','戸塚 大船 藤沢');need('SN-3','新宿方面');
  rateAt('MD-1 MD-2 MD-3','茅ケ崎 平塚 大磯');need('MD-1','相模線');need('MD-2','2007年度に60000人超');
  need('OD-1','小田急線','箱根登山電車','東海道新幹線');yoy('OD-2','小田原',[2003]);
  need('OD-3','新しい駅舎');need('OD-4','鴨宮','試験線の基地');rateAt('OD-4','鴨宮');
  rateAt('W1-1','二宮 国府津 早川 真鶴 湯河原 熱海');need('W1-1b',maxAt('二宮')+'年が最多',get('二宮',2000)+'人');
  need('W1-1c','御殿場線');rateAt('W1-1c','国府津');rateAt('W1-2','真鶴 早川 湯河原');
  consecutive('W1-2b','湯河原',2001,2011);pairAt('W1-3','熱海');
  need('W1-4 AT-6b','2011年度'+get('熱海',2011)+'人');
  need('P2-1',upper.length+'駅→'+later.length+'駅');need('P2-1b',...later);
  for(const [y,id] of [[2018,'P2-2'],[2020,'P2-3'],[2024,'P2-4']]){
    need(id,y+'年度'+get(null,y)+'人');
    if(y>=2020)need(id,ratioTo(null,2019,y));
  }
  need('AT-0','伊東線','東海道新幹線','JR東日本ここまで');rateAt('AT-1','熱海');
  pairAt('AT-2','熱海',2012,2024);
  for(const k of ['other','teiki']){
    rateAt('AT-3','熱海',2012,2024,k);rateAt('TO-4 TO-5','東京',2019,2024,k);
    rateAt('TE-2 TE-4','全体',2019,2024,k);need('TE-3',pos(2019,2024,k).length+'駅');
  }
  need('AT-6b','コロナ前（2000〜2019年度）の最少');
  need('AT-4','熱海','20駅で最高');yoy('AT-5','熱海',[2017]);need('AT-6','2011年度を底に増加と報道');
  yoy('AT-6c','熱海',[2020]);need('AT-6d',people(delta('熱海',2019,2023))+'人');
  rateAt('AT-7 AT-8','熱海',2019,2024);need('AT-7','超えたのは熱海だけ');
  for(const y of [2001,2024])vs('AT-9','熱海','二宮',y);
  need('TO-1','1位東京',people(delta('東京',2012,2024))+'人');
  need('TO-2','上野東京ライン','宇都宮線','高崎線');rateAt('TO-2b','東京 新橋 品川',2014,2015);
  rateAt('TO-2c','全体',2014,2015);rateAt('TO-3','東京',2012,2019);
  for(const [id,y] of [['YK-1',2001],['YK-2',2012],['YK-3',2020],['YK-3',2021],['YK-4',2024]]){
    vs(id,'東京','横浜',y);
  }
  rateAt('YK-5','横浜',2012,2024);rateAt('YK-5','横浜',2019,2024,'teiki');
  need('YK-6','相鉄線とJR');need('YK-6b','相鉄線と東急線');need('YK-7','相鉄線','横浜','都心');
  rateAt('KT-1','川崎 辻堂',2012,2024);rateAt('KT-2','川崎',2012,2019);need('KT-2','2014年度200000人超');
  rateAt('KT-2b','川崎',2012,2019,'teiki');need('KT-2c','北口','アトレ川崎');
  for(const y of [2018,2019])need('KT-3',y+'年度が最多'+DATA.stations.filter(n=>maxAt(n)===y).length+'駅');
  rateAt('KT-4','辻堂',2012,2019,'teiki');need('KT-4b','減っていないのは熱海・辻堂');
  rateAt('KT-5','辻堂',2012,2024,'teiki');rateAt('SG-1','品川',2012,2024);
  pairAt('SG-2','品川',2018,2024);rateAt('SG-3','品川',2019,2024,'teiki');
  pairAt('SG-4','新橋',2018,2024);rateAt('SG-4 SG-4b SG-5','新橋',2019,2024,'teiki');
  rateAt('S2-1','戸塚 大船 藤沢');rateAt('S2-1 S2-2','戸塚 大船 藤沢',2012,2024);rateAt('S2-3','戸塚 大船 藤沢',2012,2019);
  rateAt('S2-4 S2-5','藤沢',2012,2024,'other');rateAt('S2-5','藤沢',2019,2024,'other');
  need('S2-5','江ノ電','小田急線','江の島方面');
  rateAt('M2-1','平塚',2012,2024);need('M2-1','乗り換えのない駅で最多');need('M2-2',FACTS.lalaport_walk.label);
  yoy('M2-3','平塚',[2016]);rateAt('M2-3','平塚',2016,2018);rateAt('M2-4','茅ケ崎',2012,2024);
  rateAt('O2-1','小田原',2012,2024);rateAt('O2-2','小田原',2019,2024,'other');
  need('O2-3','ミナカ小田原');rateAt('O2-4','鴨宮 早川',2012,2024);
  need('RC-1','2019年度との比較');need('RC-2','6割未満','東京・品川');need('RC-3','約75%');
  need('RC-4','東京','平塚');need('RC-5','定期で乗る人の割合');need('RC-6','鴨宮','二宮');need('RC-7','熱海');
  rateAt('W2-1 W2-2','真鶴 国府津 二宮 湯河原',2012,2024);
  consecutive('W2-2b','真鶴',2004,2019);need('W2-2b','2004→2019年度');need('W2-3','過疎地域');
  const pop=FACTS.ninomiya_pop;
  need('W2-3b',pop.y2000+'人',pop.y2020+'人');rateAt('W2-4','二宮',2012,2024);
  for(const [id,texts] of Object.entries(records))if(id!=='W2-3b')
    for(const v of [pop.y2000,pop.y2020])assert(!texts.some(q=>clean(q).includes(v)),'人口の別行表示 '+id);
  rateAt('W2-5','湯河原 熱海',2012,2024);need('W2-5','静岡県','神奈川県');rateAt('W2-6','湯河原 熱海',2012,2024,'other');
  need('TE-1','定期','定期外','20駅合計');
  need('R-1','増減率');need('R-2','増加'+total.length+'駅','減少'+(count-total.length)+'駅');
  for(const [id,names] of Object.entries({'R-3':'真鶴','R-3b':'湯河原 国府津 二宮','R-3c':'横浜 平塚 茅ケ崎',
    'R-3d':'小田原','R-3e':'戸塚 新橋','R-3f':'大磯','R-4':'藤沢 品川','R-4b':'熱海','R-5':'東京',
    'R-5b':'川崎','R-6':'辻堂','Z-2':'辻堂 川崎','Z-3':'品川 東京','Z-4':'熱海'})){
    rateAt(id,names,2001,2024);
  }
  need('R-3d',-delta('小田原',2001,2024)+'人減');
  need('R-3e',-delta('新橋',2018,2024)+'人減');need('R-3f','大磯と熱海');
  need('Z-1','増減率から人数へ');
  for(const [id,names] of [['Z-1b',['東京','川崎','品川']],['Z-1c',['辻堂']],['Z-1d',['横浜']]]){
    const sorted=DATA.stations.slice().sort((x,y)=>delta(y,2001,2024)-delta(x,2001,2024));
    for(const n of names)need(id,(sorted.indexOf(n)+1)+'位'+n,people(delta(n,2001,2024))+'人');
  }
  rateAt('Z-5',DATA.stations.filter(n=>maxAt(n)===2000).join(' '),2000,2024);
  need('Z-8','あなたが使う駅は、増えた？　減った？','Project PLATEAU','国土地理院 標高タイル・ベクトルタイル','OpenStreetMap','VOICEVOX:青山龍星');
  for(const id of lines.keys())assert(checks[id]?.length>0,'個別検査なし '+id);
  // 一覧では駅名に続く同じ行の値を読む。順位表、最多年度表、内訳と終わりのカード。
  let cells=0;
  for(const [id,expected] of Object.entries({
    'AT-4':n=>(get(n,2024,'other')*100/get(n,2024)).toFixed(1)+'%',
    'AT-7':n=>ratioTo(n,2019,2024),'KT-3':n=>maxAt(n)+'年度',
    'KT-4b':n=>percent(n,2012,2024,'teiki'),'SG-3':n=>percent(n,2019,2024,'teiki'),
    'RC-1':n=>ratioTo(n,2019,2020),'RC-2':n=>ratioTo(n,2019,2020),'RC-3':n=>ratioTo(n,2019,2020),
    ...Object.fromEntries([4,5,6,7].map(i=>['RC-'+i,n=>{
      const y=i<6?2019:2024;return (get(n,y,'teiki')*100/get(n,y)).toFixed(1)+'%';
    }])),
    'P1-4':n=>percent(n,2001,2012),'P1-4b':n=>people(delta(n,2001,2012)),
    'R-6b':n=>percent(n,2001,2024),'Z-8':n=>percent(n,2001,2024)
  })){
    const d=direct(lines.get(id).end-.35);
    let written;
    if(id==='Z-8'){g.found=[];credits(g,d);written=g.found;}
    else{readPanel(st,d);written=p.found;}
    const ordered=DATA.stations.slice().sort((x,y)=>id==='P1-4b'?delta(y,2001,2012)-delta(x,2001,2012):
      pct(y,2001,id==='P1-4'?2012:2024)-pct(x,2001,id==='P1-4'?2012:2024));
    for(const n of DATA.stations){
      const j=written.findIndex(q=>q.text===n);
      assert(j>=0&&clean(written[j+1]?.text)===clean(expected(n))&&Math.abs(written[j+1]?.y-written[j]?.y)<2,id+' 駅と値 '+n);
      if(['P1-4','P1-4b','R-6b'].includes(id))assert(+written[j-1]?.text===ordered.indexOf(n)+1,id+' 順位 '+n);
      if(id==='Z-8')assert(written.filter(q=>DATA.stations.includes(q.text))[DATA.stations.indexOf(n)]?.text===n,id+' 駅順 '+n);
      cells++;
    }
  }
  for(const [id,key,n] of [['0-2','熱海','熱海'],['0-3',2,'辻堂'],['TO-1',1,'東京'],['R-6',1,'辻堂']]){
    const time=at(id,key);
    for(const dt of [-.001,.001]){
      const d=direct(time+dt);g.found=[];
      titles(g,d,cities.real(d.target));readPanel(st,d);
      assert([...g.found,...p.found].some(q=>q.text===n)===(dt>0),id+' 語頭 '+n);
    }
  }
  assert(Object.keys(layout).length===0,'文字配置 '+JSON.stringify(layout));
  return {shownPanels,bare,checkedLines:Object.keys(checks).length,checked,cells,frames,cityFrames,onsets,lines:lines.size,pages:stills.length,samples:times.size,numbers:numbers.size,
    questions:[...questions],errors:[...errors],layout,records,stills,scenes,events:events.length,revealWinner};
})()
