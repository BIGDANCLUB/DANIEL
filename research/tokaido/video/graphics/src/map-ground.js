import * as T from 'three';
import {geography,stops,elevation,heights} from './map-data.js';

// z11 の地形に、駅付近で z14 と道路・建物外形を合成。3km 四方を単位に
// 分割し、ズームの途中でジオメトリやテクスチャを切り替えない。
const vertexShader=`
 varying vec2 here;
 varying float relief;
 void main(){
   here=position.xz;
   relief=position.y;
   gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
 }`;
// 街の外周も、同じ二枚の地図と同じ座標変換を使う。
export const charts={};
export const atlasGLSL=`
 uniform sampler2D atlas,outerMap;
 float insetWeight(vec2 p){
   vec2 border=min(p+vec2(45.,38.),vec2(43.,38.)-p);
   return smoothstep(0.,5.,min(border.x,border.y));
 }
 float coverage(vec2 p){
   vec2 q=abs((p-vec2(17.,7.5))/vec2(109.,85.));
   // 矩形よりも内側に収まる曲線で、半島・島と富士山を残す。
   float radius=pow(dot(q*q,q),.333333);
   return 1.-smoothstep(.645,1.,radius);
 }
 vec2 innerUV(vec2 p){return (.5+p*vec2(1.,-1.)/96.)*(4096./4097.)+.5/4097.;}
 vec2 outerUV(vec2 p){return (vec2(p.x+93.,93.-p.y)*(64./3.)+.5)/vec2(4865.,3649.);}
 vec3 chartAt(vec2 p){
   vec3 inside=texture2D(atlas,innerUV(p)).rgb;
   vec3 outside=texture2D(outerMap,outerUV(p)).rgb;
   return mix(outside,inside,insetWeight(p));
 }
`;
const fragmentShader=atlasGLSL+`
 #define SOFT_K .8
 #define URBAN_LIFT .75
 #define SOFT_LOD 2.6
 varying vec2 here;
 varying float relief;
 uniform sampler2D local;
 uniform vec3 detail;
 void main(){
   vec3 col=chartAt(here);
   // 広域図の1画素が画面の数画素に広がる近さでは、屋根の白黒の粒が砂嵐に見える。
   // 近いほど、ならした色に寄せる（遠景は変えない）。
   float px=length(dFdx(here));
   float closeUp=(1.-smoothstep(.009,.034,px))*SOFT_K;
   vec3 soft=mix(textureLod(outerMap,outerUV(here),SOFT_LOD-1.).rgb,
                 textureLod(atlas,innerUV(here),SOFT_LOD).rgb,insetWeight(here));
   col=mix(col,soft,closeUp);
   if(detail.z>0.){
     vec2 p=(here-detail.xy)/2.6;
     vec3 nearColor=texture2D(local,vec2(.5+p.x,.5-p.y)).rgb;
     col=mix(col,nearColor,1.-smoothstep(.32,.49,length(p)));
   }
   float sea=smoothstep(.065,.30,col.b-col.r);
   float y=dot(col,vec3(.2126,.7152,.0722));
   float hills=smoothstep(.042,.29,(col.g-col.r)/max(.139,y));
   // 画素内に収まる屋根や谷が増えるにつれ、縮小時に失う明暗差を戻す。
   float wide=smoothstep(.025,.121,length(dFdx(here)));
   float diffuse=smoothstep(.205+.08*wide,.90,y);
   float sun=.58*smoothstep(.703-.064*wide,.936-.09*wide,y);
   vec3 c=(.006+.19*diffuse+sun-.029*(1.-smoothstep(.445,.605,y))*diffuse)*col/max(.04,y);
   // 山腹の反射光は空に寄せ、日向は林冠の黄緑を残す。
   vec3 rock=mix(vec3(.031,.046,.062),vec3(.057,.106,.074),smoothstep(.010+.065*wide,.179+.149*wide,y));
   rock=mix(rock,vec3(.130,.235,.097),smoothstep(.225,.59,y));
   rock+=vec3(.154,.192,.080)*smoothstep(.487-.025*wide,.651-.05*wide,y);
   // ならした市街地は暗い灰色に沈むので、遠景の街と同じ明るさまで持ち上げる（道路は暗いまま）。
   c*=1.+URBAN_LIFT*closeUp*smoothstep(.12,.36,y);
   c=mix(c,rock,hills);
   float beach=smoothstep(.38,.69,col.g);
   c=mix(c,vec3(.038,.136,.252)+vec3(.017,.255,.160)*beach,sea);
   // 海面と山の雪を区別。斜面の明暗は標高図に焼いた陰影を使う。
   float ice=smoothstep(4.65,6.47,relief);
   vec3 normal=normalize(cross(dFdx(vec3(here.x,relief,here.y)),dFdy(vec3(here.x,relief,here.y))));
   float lit=clamp(dot(normalize(vec3(-.65,.62,.50)),normal),0.,1.);
   float ridge=smoothstep(.11,.92,y);
   vec3 snow=vec3(.101,.164,.238)+vec3(.34,.36,.38)*lit+vec3(.18,.17,.16)*ridge;
   c=mix(c,vec3(.046,.076,.104)+.05*lit,smoothstep(3.45,5.64,relief)*.84);
   c=mix(c,snow,ice);
   float air=.10*smoothstep(47.,94.,length(here));
   c=mix(c,vec3(.18,.31,.51),air);
   // 外周の明暗を先に均し、遠い海と山の両方を空色に寄せる。
   float weight=coverage(here);
   gl_FragColor=vec4(mix(vec3(.089,.182,.305),c,weight*weight*(2.-weight)),1.);
 }`;
const load=async name=>{
  const a=await new T.TextureLoader().loadAsync(new URL('../geo/'+name,import.meta.url).href);
  a.anisotropy=4;
  return a;
};
export async function makeGround(world){
  const [atlas,outerMap]=await Promise.all([load('coast.jpg'),load('wide.jpg'),geography()]);
  Object.assign(charts,{atlas:{value:atlas},outerMap:{value:outerMap}});
  const options=await fetch(new URL('../geo/near.json',import.meta.url)).then(r=>r.json());
  const local=await Promise.all(stops.map(s=>options[s.slug]?load(s.slug+'_near.jpg'):null));
  const mats=new Map();
  function material(i){
    if(!mats.has(i)){
      const pos=stops[i]?.point;
      mats.set(i,new T.ShaderMaterial({vertexShader,fragmentShader,uniforms:{
        ...charts,local:{value:local[i]??atlas},detail:{value:new T.Vector3(pos?.x??0,pos?.z??0,local[i]?1:0)}
      }}));
    }
    return mats.get(i);
  }
  const regions=new Map();
  for(let iz=-10;iz<47;iz++)for(let ix=-15;ix<61;ix++){
    const X=ix*3-48,Z=iz*3-48;
    const near=stops.map(({point},i)=>[i,Math.hypot(point.x-X-1.5,point.z-Z-1.5)]).sort((a,b)=>a[1]-b[1]);
    const key=near[0][1]<3.45&&local[near[0][0]]?near[0][0]:-1;
    // 同じ解像度の格子を隣り合わせ、端の高さを共有する。
    const group=key===-1?'area'+(iz>>2)+'/'+(ix>>2):key;
    if(!regions.has(group))regions.set(group,{key,v:[],f:[]});
    const {v,f}=regions.get(group);
    // 詳細域と境界では頂点を共有。外周も3 kmあたり16分割で統一。
    const n=near[0][1]<3.6?48:16;
    for(let j=0;j<=n;j++)for(let i=0;i<=n;i++){
      const u=X+3*i/n,w=Z+3*j/n,k=v.length/3;
      let y=elevation(u,w);
      if(n>16&&(j===0||j===n||i===0||i===n)){
        const a=j===0||j===n?1:0,b=1-a,t=(a*i+b*j)%3;
        y=T.MathUtils.lerp(elevation(u-t*a/16,w-t*b/16),elevation(u+(3-t)*a/16,w+(3-t)*b/16),t/3);
      }
      v.push(u,y,w);
      if(i&&j)f.push(k-n-2,k-1,k,k-n-2,k,k-n-1);
    }
  }
  for(const {key,v,f} of regions.values()){
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setIndex(f);
    world.add(new T.Mesh(g,material(key)));
  }
  world.add(new T.HemisphereLight(0xdceaff,0xbcb39d,1.0));
  const sun=new T.DirectionalLight(0xfff2df,4.4);
  sun.position.set(4,6,2);world.add(sun);
}
// 都県境は地形の上に投影し、県名を置く位置も実線との交点から決める。
export function boundary(g,camera,d){
  if(d.s.kind==='credits'||d.s.kind==='scale'||d.approach>.22)return;
  g.save();g.globalAlpha*=d.s.id==='p2_yugawara'?1:.64;
  const p=new T.Vector3(),path=new Path2D();
  for(const line of heights.lines){
    let begin=true;
    for(const [x,z] of line){
      p.set(x,elevation(x,z)+.018,z).project(camera);
      const a=960*(1+p.x),b=540*(1-p.y);
      if(begin)path.moveTo(a,b);else path.lineTo(a,b);
      begin=false;
    }
  }
  const river=d.s.id==='p2_yugawara';
  if(river){
    g.strokeStyle='#10304f';g.lineWidth=17;g.stroke(path);
    g.strokeStyle='#40dceb';g.lineWidth=12;g.stroke(path);
  }
  g.setLineDash(river?[17,9]:[13,8]);
  for(const [width,color] of [[river?10:8,'#141c35'],[river?6:3.6,'#ffebb3']]){
    g.lineWidth=width;g.strokeStyle=color;g.stroke(path);
  }
  g.restore();
}
