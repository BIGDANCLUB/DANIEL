import {at,cuts,breaks} from './cues.js';
import {ramp} from './direction.js';

export const C={light:'#f5f5f5', mint:'#a4f192', pale:'#d8e4ef', dim:'#bfcede',
  up:'#ffab54',down:'#76caff',ink:'#050d1b', pass:'#c4a5ff',other:'#51e4cf',
  red:'#cf171c', orange:'#d64a00', blue:'#0058be', green:'#206610'};
export const hue=p=>p>=0?C.up:C.down;
export const family='"Noto Sans JP",sans-serif';
export const face=size=>'900 '+size+'px '+family;
const black='#03060c';
export const emphasis={outline:'#f5f5f5',border:.083,outer:black,rim:.043};
export const noteStyle={outline:'#f5f5f5',border:.104,shadow:'#0008'};

// border と rim は塗りから外に出る幅（em）。影は一番外の輪郭に一度だけ付ける。
// 横幅の制約はすべての層で共有。縁の内側に最後に元のグリフを戻す。
export function letter(g,text,x,y,size,{
  fill=C.light,align='left',width=1900,outline=black,border=.085,
  outer=null,rim=0,shadow='#030509bd',drop=.06
}={}){
  g.font=face(size);
  g.textAlign=align;
  g.textBaseline='middle';
  g.lineJoin=g.lineCap='round';
  g.shadowColor=shadow;
  g.shadowBlur=0;
  g.shadowOffsetX=0;
  g.shadowOffsetY=drop*size*g.getTransform().d;
  if(outer){
    g.strokeStyle=outer;
    g.lineWidth=2*size*(border+rim);
    g.strokeText(text,x,y,width);
    g.shadowOffsetY=0;
    g.shadowColor='transparent';
  }
  g.strokeStyle=outline;
  g.lineWidth=2*size*border;
  g.strokeText(text,x,y,width);
  g.shadowOffsetY=0;
  g.shadowColor='transparent';
  g.fillStyle=fill;
  g.fillText(text,x,y,width);
}
export function label(g,text,x,y,size,fill=C.light,align='left',width=1900,style) {
  if(g.panel) {
    size=Math.max(size,31);
    style={border:.052,drop:.039,...style};
  }
  letter(g,text,x,y,size,{fill,align,width,...style});
}
export const number=label;
function strong(g,text,x,y,size,fill=C.red,align='left',width){
  label(g,text,x,y,size,fill,align,width,emphasis);
}
export function rule(g,x,y,x2,y2,color,w=1) {
  g.beginPath(); g.moveTo(x,y); g.lineTo(x2,y2);
  g.lineWidth=w; g.strokeStyle=color; g.stroke();
}
export function rect(g,x,y,w,h,r,color) {
  g.fillStyle=color;
  g.beginPath(); g.roundRect(x,y,w,h,r); g.fill();
}
export function circle(g,x,y,r,color) {
  g.fillStyle=color;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill();
}
export function shade(g,x,y,w,h,stops,vertical=false) {
  const grad=g.createLinearGradient(x,y,vertical?x:x+w,vertical?y+h:y);
  for (const [at,rgba] of stops) grad.addColorStop(at,rgba);
  g.fillStyle=grad;
  g.fillRect(x,y,w,h);
}

const uncertain=new Set(ESTIMATE_LINES);
export const pages=new Map();
export function preparePages(){
  const meter=document.createElement('canvas').getContext('2d');
  meter.font=face(64);
  const measure=s=>meter.measureText(s).width;
  for(const s of TIMELINE.scenes)for(const cue of s.lines){
    const {id,text}=cue;
    const ends=[[0,cue.start],...(breaks[id]??[]).map(k=>[cuts(id)[k-1][0],at(id,k)]),[text.length,cue.end]];
    pages.set(id,ends.slice(1).map(([stop,end],i)=>{
      const [begin,start]=ends[i],piece=text.slice(begin,stop);
      const lines=[piece];
      if(measure(piece)>1720){
        const span=k=>Math.max(measure(piece.slice(0,k)),measure(piece.slice(k)));
        const cut=id==='R-6b'?piece.indexOf('2011'):
          Array.from(piece.matchAll(/[、。]/g),m=>m.index+1).filter(k=>k<piece.length).sort((a,b)=>span(a)-span(b))[0];
        if(!cut)throw Error('字幕の改行 '+id+' '+piece);
        lines.splice(0,1,piece.slice(0,cut),piece.slice(cut));
      }
      const width=Math.max(...lines.map(measure));
      if(width>1790||!piece||end-start<.6)throw Error('字幕の区切り '+id+' '+width+' '+piece);
      return {start,end,lines,width};
    }));
  }
}
export function subtitles(g,{cue,t,line}) {
  if(!cue||t<cue.start||t>=cue.end)return;
  const seg=pages.get(line).find(d=>d.start<=t&&d.end>t);
  if(!seg)return;
  g.save();
  if(uncertain.has(line))
    label(g,'※理由は推定です',43,1055,30,C.ink,'left',520,noteStyle);
  const easeIn=ramp(t,seg.start,seg.start+.30),easeOut=ramp(t,seg.end,seg.end-.30);
  g.globalAlpha=(.46+.54*easeIn)*easeOut;
  seg.lines.forEach((text,i)=>{
    // 数字の桁区切りにはベースラインより下の余白も必要。
    const y=948+(i-(seg.lines.length-1)*.5)*88-(i===0&&seg.lines.length===2&&text.includes(',')?5:0);
    label(g,text,960,y,64,C.light,'center',1800,{border:10/64,drop:.067});
  });
  g.restore();
}


export function overlay(g,d){
  subtitles(g,d);
  label(g,'出典：JR東日本「各駅の乗車人員」／1日平均の乗車人員',1880,1054,24,C.ink,'right',900,noteStyle);
}
