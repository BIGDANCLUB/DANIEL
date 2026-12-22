import * as T from 'three';
import {Kit,seedFor} from './city-model.js';

// 広い屋上の付帯物は実際にその棟の平坦部が連続する範囲に置く。
// 駐車区画・設備・色は外観を読み分けるための表現で、施設の現況調査値ではない。
export function details(data){
  const {station,meta,scene}=data;
  const kit=new Kit(scene),r=seedFor('屋上'+station);
  const glass=new T.MeshPhongMaterial({specular:0xd4f0ff,shininess:24});
  // 辻堂の小さな室外機はつや消し塗装。上面のグリルと同じ拡散反射へまとめ、
  // 微小な面で法線の画面微分に依存する鏡面反射を避ける。
  const mall=station==='辻堂',plaza=station==='川崎',flat=station==='平塚';
  if(mall||plaza||flat){
    const {x:X,y:Y,h}=meta.landmarks[0],Z=-Y;
    const floor=(x,z)=>flat||Math.abs(data.roofAt(x,z)-h)<.18;
    const clear=(x,z,w,l)=>[[0,0],[-1,-1],[1,-1],[-1,1],[1,1]].every(([a,b])=>floor(x+w*a,z+l*b));
    const details=mall?[-157,-40,-296,-75]:plaza?[-203,16,-254,-83]:[418,604,-1040,-971];
    const [west,east,north,south]=details;
    for(let z=north;z<south;z+=22){
      for(let x=west;x<east;x+=14){
        if(!clear(x,z,7,8)||Math.hypot(X-x,Z-z)<12)continue;
        if(plaza||flat){
          for(let j=-2;j<3;j++){
            const px=x+j*2.8;
            for(const side of [-1,1]){
              const pz=z+side*5;
              kit.put(px-1.38,h+.05,pz,.17,.07,5.6,0xd6d7c8);
              kit.put(px,h+.05,pz+side*2.72,2.84,.07,.15,0xd6d7c8);
              if(r()<.64)continue;
              const paint=[0x35465a,0xbabfc4,0xe5e2db,0x121922,0x903328,0x496481][Math.floor(r()*6)];
              kit.put(px,h+.51,pz,1.73,.95,4.05,paint);
              kit.put(px,h+1.18,pz,1.63,.6,2.79,0x152538);
              kit.put(px,h+1.49,pz,1.57,.1,2.03,paint);
            }
          }
          if(r()<.36){
            kit.put(x,h+2.3,z,.16,4.6,.16,0x9a9b9f);
            kit.put(x,h+4.6,z,1.69,.15,.49,0xd0d3d2);
          }
        }else if(r()<.16){
          kit.put(x,h+.62,z,8,1.15,7.5,0x8a8079);
          kit.put(x,h+1.31,z,8.3,.24,7.9,0xe2dfd1);
        }else if(x< -123&&z< -138){
          kit.put(x,h+.6,z,12.4,.91,15.7,0x61686b);
          for(let j=-2;j<=2;j++)for(let k=-1;k<=1;k++)
            kit.put(x+k*3.91,h+1.21,z+j*3.08,3.82,.34,2.8,0x273f5b,0,glass);
        }else if(x> -82||z> -100){
          kit.put(x,h+.53,z,9.6,.9,12.7,0x747c80);
          for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++){
            const x0=x+a*2.91,z0=z+b*3.85;
            kit.put(x0,h+1.39,z0,2.54,1.08,3.45,0xaeb4b3);
            kit.put(x0,h+1.96,z0,1.98,.17,2.7,0x38424a);
            for(let i=-2;i<=2;i++)kit.put(x0,h+2.1,z0+i*.52,2.09,.11,.1,0xb3bbb9);
          }
        }else{
          kit.put(x,h+.35,z,4.3,.66,18,0x5d6264);
          kit.put(x,h+1.06,z,3.9,.91,17.5,0x74b5c6,0,glass);
          for(let j=-4;j<=4;j++)kit.put(x,h+1.62,z+2*j,4,.18,.19,0xeaebe4);
        }
      }
    }
  }
  if(station==='熱海'||station==='早川'){
    // 係留艇は海面にある小物。四隅も DEM の海域に入るものだけを残す。
    for(const [xx,zz,angle,rows] of station==='早川'?[[182,-74,-.67,11],[153,-91,-.66,11],[207,-148,-.65,9],[105,401,-.67,8],[201,-49,.92,7]]:[[158,944,.61,7],[256,1004,.55,5],[385,1051,-1.31,8],[279,884,-.66,4]]){
      for(let j=0;j<rows;j++){
        if(r()>.83)continue;
        const a=angle+r()*.07,s=Math.sin(a),c=Math.cos(a);
        const x=xx+j*6.2*c,z=zz-j*6.2*s;
        if([[-7,-7],[7,-7],[-7,7],[7,7],[0,0]].some(([dx,dz])=>data.alt(x+dx,z+dz)>(data.ground.sea??-77)+.18))continue;
        const k=.82+r()*.46,h=data.alt(x,z);
        kit.put(x,h+.26,z,3.24*k,1.22,8.4*k,0xe7e4d8,a);
        kit.put(x,h+1,z,2.12*k,.59,6.8*k,r()<.48?0x1c5c93:0x38475d,a);
        kit.put(x+s*k,h+1.81,z+c*k,2.19*k,1.4,2.97*k,0xf8f8f3,a);
        kit.put(x,h+3.86,z,.14,6.1,.14,0xc5c4ca);
        for(const side of [-1,1])kit.put(x+c*1.46*side*k,h+1.09,z-s*1.46*side*k,.41*k,.52,8.23*k,0xcfcaca,a);
      }
    }
  }
  if(station==='小田原'){
    // 天守閣の元外形の中に白壁と階層ごとの軒。高さは OSM 外形からの推定範囲内。
    const {x,y,h}=meta.landmarks[0];
    for(let i=0;i<3;i++){
      const w=24-i*.34,d=32-i*.41,H=h-7.1+i*3.55;
      kit.put(x,H,-y,w,.53,d,0x293544,-.08);
      kit.put(x,H-.39,-y,w-.6,.26,d-.5,0xe4dfcf,-.08);
    }
    // 棟と寄棟の瓦。外周の最高部に沿って収める。
    for(let i=0;i<13;i++)kit.put(x,h+.13+i*.19,-y,24-i*1.84,.22,32-i*1.76,0x35434f,-.08);
  }
  kit.finish();
}
