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
  letter(g,text,x,y,size,{fill,align,width,...style});
}
export const number=label;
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
