import * as T from 'three';
import {elevation,pos,origin} from './map-data.js';
import {charts,atlasGLSL} from './map-ground.js';

// 駅の街路のメートル座標から、全線の地図の東・南 km へ直接対応させる。
const landscape=atlasGLSL+`
 uniform vec4 districtFrame;
 uniform float radius,hasFringe;
 uniform sampler2D fringe;
 vec3 beyond(vec2 local){
   vec2 p=districtFrame.xy+local*districtFrame.zw;
   vec3 col=chartAt(p);
   vec3 medium=texture2D(fringe,vec2(.5)+local*vec2(1.,-1.)/8192.).rgb;
   float extent=max(abs(local.x),abs(local.y));
   col=mix(col,medium,hasFringe*(1.-smoothstep(2580.,3990.,extent)));
   float wood=smoothstep(.018,.137,col.g-col.r);
   float sea=smoothstep(.07,.27,col.b-col.r);
   vec3 sky=vec3(.61,.77,.93);
   // 都市の遠景は地図用の白黒強調を掛けずに、細かい建物や木々を平均化。
   // 線路・幹線道路の帯が遠景で黒いしみに見えないよう、暗部に下限を置く。
   vec3 city=max(col*col*.74,vec3(.150,.150,.146)+.25*col*col);
   vec3 hill=col*col*vec3(.80,.79,.77)+vec3(.010,.021,.017);
   vec3 c=mix(city,hill,wood);
   c=mix(c,mix(vec3(.01,.075,.246),vec3(.012,.41,.48),smoothstep(.38,.70,col.g)),sea);
   float d=length(local)*.001;
   float haze=.18*smoothstep(.78,4.3,d)+.13*smoothstep(4.,17.,d)+.39*smoothstep(19.,87.,d);
   haze*=1.-sea*.57*(1.-smoothstep(4.,11.,d));
   c=mix(c,vec3(.23,.405,.69),haze);
   float k=coverage(p)*(1.-smoothstep(63.,112.,d));
   return mix(sky,c,k);
 }
`;

// 最後の帯で標高と色をそろえる。縁を二重に描かず、前景の影を保つ。
export function blendOut(shader,data){
  Object.assign(shader.uniforms,data.horizon);
  shader.fragmentShader=landscape+shader.fragmentShader.replace('#include <fog_fragment>',`
    // 境界からの距離は 1/256 m 単位。半径は最大 2048 m なので
    // 0.197 × 半径 × 256 × 32768 は 32 bit 符号なしに収まる。
    uint r=uint(radius);
    uint lo=(r*1024u+2u)/5u, hi=(r*255232u+500u)/1000u;
    uint extent=uint(round(max(abs(street.x),abs(street.z))*256.));
    vec3 outside=beyond(street.xz);
    // ANGLE が一部の積和だけを融合しても、合成と16回の加算の結果を
    // 変えない。境界の2色を各14bit、係数を12bitの固定小数点にする。
    if(extent>lo){
      // smoothstep の中間値も整数で計算。浮動小数での積和の丸めが
      // 異なると、量子化の直前で重みが反対側に入ることがある。
      uint t=((min(extent,hi)-lo)*32768u+(hi-lo)/2u)/(hi-lo);
      uint t2=(t*t+16384u)/32768u;
      uint k=min(4096u,(t2*(98304u-2u*t)+131072u)/262144u);
      uvec3 a=uvec3(round(clamp(gl_FragColor.rgb,0.,8.)*16384.));
      uvec3 b=uvec3(round(clamp(outside,0.,8.)*16384.));
      gl_FragColor.rgb=vec3((a*(4096u-k)+b*k+2048u)/4096u)*(1./16384.);
    }
  `);
}

export function horizon(data,radius,geo){
  const station=STATIONS.find(s=>s.name===data.station);
  const center=pos(station.name);
  const kx=.001*Math.cos(origin[1]*Math.PI/180)/Math.cos(station.lat*Math.PI/180);
  const frame=new T.Vector4(center.x,center.z,kx,.001);
  const datum=data.ground.sea??-1000*center.y/2.18;
  const level=(x,z)=>{
    const distance=Math.max(Math.abs(x),Math.abs(z));
    const exaggeration=T.MathUtils.lerp(data.station==='小田原'?.57:1,2.18,T.MathUtils.smoothstep(distance,2100,8700));
    const y=elevation(center.x+x*kx,center.z+z*.001)*1000/2.18*exaggeration+datum;
    return data.alt?y:y*T.MathUtils.smoothstep(distance,radius,radius+630);
  };
  const broad=['川崎','横浜','東京','熱海','品川'].includes(data.station);
  const n=broad?256:128, step=2*radius/n;
  if(data.alt){
    const a=geo.attributes.position;
    for(let i=0;i<a.count;i++){
      const x=a.getX(i),z=-a.getY(i),u=Math.max(Math.abs(x),Math.abs(z));
      if(u<=radius*.80)continue;
      // 8 m の格子を外周で 16 または 32 m の折れ線に揃える。
      const fixed=Math.abs(x)>=Math.abs(z);
      const v=fixed?z:x,base=Math.floor(v/step)*step;
      const alt=t=>fixed?level(x,t):level(t,z);
      const y=T.MathUtils.lerp(alt(base),alt(base+step),(v-base)/step);
      a.setZ(i,T.MathUtils.lerp(a.getZ(i),y,T.MathUtils.smoothstep(u,radius*.80,radius)));
    }
    geo.computeVertexNormals();
  }
  const fringe=data.meta.fringe;
  if(fringe)data.dispose.push(()=>fringe.dispose());
  data.horizon={...charts,fringe:{value:fringe??charts.atlas.value},hasFringe:{value:+!!fringe},districtFrame:{value:frame},radius:{value:radius}};
  const material=new T.ShaderMaterial({
    uniforms:data.horizon,
    vertexShader:`varying vec2 site;
      void main(){
        site=position.xz;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:landscape+`
      varying vec2 site;
      void main(){gl_FragColor=vec4(beyond(site),1.);}
    `
  });
  // 同じ個数の頂点で囲んだ同心の帯。駅から遠ざかるほど粗くし、
  // 四方を分けてカメラの外の山を描画対象から外す。
  for(let side=0;side<4;side++){
    const vertices=[],faces=[];
    for(let r=radius;r<128000;r*=broad?1.011:1.032){
      for(let i=0;i<=n;i++){
        const a=(2*i/n-1)*r;
        const x=[a,r,-a,-r][side],z=[-r,a,r,-a][side];
        const k=vertices.length/3;
        vertices.push(x,level(x,z),z);
        if(i&&k>n)faces.push(k-n-2,k,k-1,k-n-2,k-n-1,k);
      }
    }
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
    g.setIndex(faces);
    const m=new T.Mesh(g,material);
    m.renderOrder=5;
    data.scene.add(m);
  }
}
