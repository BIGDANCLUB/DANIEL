import {blendOut} from './city-horizon.js';
import * as T from 'three';

// Lat-long radiance, in linear light. The brightest sky lies behind the
// key light. three.js filters this for different material roughnesses.
export function skyMap(direction=new T.Vector3(-.72,1.23,.69).normalize()) {
  const W=512,H=256;
  const data=new Uint16Array(W*H*4);
  const top=new T.Color(0x2275cb);
  const sky=new T.Color(0xc3e2fb);
  const haze=new T.Color(0xfff9eb);
  const floor=new T.Color(0x595754);
  const sun=new T.Color(24,22,19);
  const c=new T.Color();
  for(let j=0;j<H;j++) for(let i=0;i<W;i++){
    const off=(j*W+i)*4;
    const phi=((j+.5)/H-.5)*Math.PI,az=((i+.5)/W-.5)*Math.PI*2;
    const y=Math.sin(phi),light=Math.cos(az)*direction.x+Math.sin(az)*direction.z;
    const clouds=.019*Math.cos(az*9+phi*37)+.013*Math.sin(az*17-phi*13);
    c.copy(sky).lerp(top,1-Math.exp(-2.5*Math.max(0,y+clouds)));
    const facing=Math.max(0,light/Math.hypot(direction.x,direction.z));
    const patch=.45*Math.sin(az*7+phi*16)+.34*Math.cos(az*14-phi*38)+.14*Math.sin(az*35+phi*53)+.08*Math.cos(az*73-phi*127);
    const cover=T.MathUtils.smoothstep(patch,.32,.69)*T.MathUtils.smoothstep(y,.02,.14)*(1-T.MathUtils.smoothstep(y,.21,.5));
    c.lerp(haze,.83*cover);
    c.lerp(haze,Math.exp(-3.2*Math.abs(y-.074-clouds))*(.15+.85*facing**2));
    c.lerp(floor,1-T.MathUtils.smoothstep(y,-.56,.11));
    const k=Math.exp(-2600*(y-direction.y)**2)*facing**950; c.r+=k*sun.r; c.g+=k*sun.g; c.b+=k*sun.b;
    data[off]=T.DataUtils.toHalfFloat(c.r);
    data[off+1]=T.DataUtils.toHalfFloat(c.g);
    data[off+2]=T.DataUtils.toHalfFloat(c.b);
    data[off+3]=0x3c00;
  }
  const env=new T.DataTexture(data,W,H,T.RGBAFormat,T.HalfFloatType);
  env.mapping=T.EquirectangularReflectionMapping;
  env.colorSpace=T.LinearSRGBColorSpace;
  env.magFilter=env.minFilter=T.LinearFilter;
  env.needsUpdate=true;
  return env;
}

// Rasterize the actual upper envelope into a two-metre height field. Its
// filtered levels give shadows at the feet and echoes of neighbouring roofs
// in reflective glass without screen-space noise or a history buffer.
const N=768;
export function heightField(data,glb,kit) {
  const h=new Uint8Array(N*N), level=new Float32Array(N*N),base=new Float32Array(N*N);
  data.floorAt=(x,z)=>base[Math.round(x*.5)+N/2+(Math.round(z*.5)+N/2)*N]??0;
  const parapet=new T.MeshLambertMaterial();
  const trim=new T.MeshLambertMaterial();
  glb.scene.traverse(o=>{
    if(!o.isMesh) return;
    const {geometry:g}=o, pos=g.attributes.position, normal=g.attributes.normal;
    const ix=g.index?.array;
    // Animated towers have no static imprint in the frame before they rise.
    const id=glb.parser.associations.get(o);
    const name=glb.parser.json.meshes[id?.meshes]?.name;
    if(data.meta?.landmarks?.some(l=>l.mesh===name&&l.year&&!l.name.includes('駅舎'))) return;
    const count=ix?ix.length:pos.count;
    for(let i=0;i<count;i+=3){
      const a=ix?ix[i]:i;
      const b=ix?ix[i+1]:i+1, c=ix?ix[i+2]:i+2;
      // 最上階の壁の上辺だけを拾う。屋根の三角分割線を笠木にしない。
      if(Math.abs(normal.getY(a))<.01){
        const roof=g.attributes._bldg.getX(a);
        if(roof<10||Math.abs(pos.getX(a))+Math.abs(pos.getZ(a))>440)continue;
        const top=[a,b,c].filter(j=>Math.abs(pos.getY(j)-roof)<.07);
        if(top.length!==2)continue;
        const [p,q]=top, x=pos.getX(p),z=pos.getZ(p);
        const dx=pos.getX(q)-x,dz=pos.getZ(q)-z,d=Math.hypot(dx,dz);
        if(d<2.3)continue;
        const u=g.attributes._bldg.getY(a);
        kit.put(x+dx*.5,roof+.18,z+dz*.5,.31,.43,d+.07,u>.53?0xc2c1b5:0x9aa7aa,
          Math.atan2(dx,dz),parapet);
        // 頂部の壁面の端点・法線から実寸のバルコニーを作る。
        // 途中階で下屋に切り替わる面、窓のない短辺、駅上屋には付けない。
        const depth=Math.min(pos.getY(a),pos.getY(b),pos.getY(c));
        const nx=normal.getX(a),nz=normal.getZ(a);
        if(roof<41&&d>6&&d<30&&depth<2&&Math.hypot(x,z)<328&&Math.abs(x)>34&&u>.37&&u<.74){
          const az=Math.atan2(dx,dz),w=d*.89;
          const X=x+dx*.5,Z=z+dz*.5;
          const floor=3.1+(u*19.019%1)*.52;
          for(let y=floor;y<roof-2.7;y+=floor){
            kit.put(X+nx*.49,y,Z+nz*.49,1.11,.21,w,0xb9b4aa,az,trim);
            kit.put(X+nx*.98,y+.57,Z+nz*.98,.127,.98,w,u>.54?0x73868f:0xa19686,az,trim);
            kit.put(X+nx*.98,y+1.08,Z+nz*.98,.16,.10,w,0xe1ded7,az,trim);
          }
        }
        continue;
      }
      if(normal.getY(a)<.1) continue;
      const X=.5*pos.getX(a)+N/2,Z=.5*pos.getZ(a)+N/2;
      const u=.5*pos.getX(b)+N/2-X, v=.5*pos.getZ(b)+N/2-Z;
      const r=.5*pos.getX(c)+N/2-X, s=.5*pos.getZ(c)+N/2-Z;
      const area=u*s-v*r;
      if(Math.abs(area)<.012)continue;
      const x0=Math.max(0,Math.ceil(X+Math.min(0,u,r)));
      const x1=Math.min(N-1,Math.floor(X+Math.max(0,u,r)));
      const z0=Math.max(0,Math.ceil(Z+Math.min(0,v,s)));
      const z1=Math.min(N-1,Math.floor(Z+Math.max(0,v,s)));
      const y=pos.getY(a), dy=pos.getY(b)-y, ey=pos.getY(c)-y;
      for(let z=z0;z<=z1;z++)for(let x=x0;x<=x1;x++){
        const t=((x-X)*s-(z-Z)*r)/area;
        const k=((z-Z)*u-(x-X)*v)/area;
        if(Math.min(t,k,1-t-k)<-.0001)continue;
        const index=x+N*z;
        if(y+t*dy+k*ey>level[index]){
          level[index]=y+t*dy+k*ey;
          if(data.alt)base[index]=g.attributes.groundY.getX(a);
        }
        h[index]=Math.round(level[index]);
      }
    }
  });

  // Locate flat patches broad enough for a small rooftop mechanical unit.
  // Leave the station sheds, roof ridges and the brick station unobstructed.
  const fans=new T.CylinderGeometry(.5,.5,1,12);
  const steel=new T.MeshStandardMaterial({metalness:.39,roughness:.47});
  // 屋上機器の金属度・粗さは共通。シェーダーの最適化前後で係数を固定する。
  steel.onBeforeCompile=shader=>{
    shader.fragmentShader=shader.fragmentShader.replace('#include <metalnessmap_fragment>',
      `float metalnessFactor = ${steel.metalness};`)
      .replace('#include <roughnessmap_fragment>',`float roughnessFactor = ${steel.roughness};`);
  };
  for(let j=125;j<N-125;j+=4)for(let i=125;i<N-125;i+=4){
    const p=i+j*N, a=level[p],x=(i-N/2)*2,z=(j-N/2)*2;
    if(a<8||Math.abs(x)+Math.abs(z)>540)continue;
    if(data.station==='東京'&&x<15&&x>-130&&Math.abs(z)<165)continue;
    const seed=((i*37831)^(j*16547))>>>0;
    if(data.station==='川崎'&&z< -42&&z> -275&&x<38&&x> -221&&Math.abs(a-data.meta.landmarks[0].h)<.1)continue;
    if(data.station==='辻堂'&&z< -50&&z> -315&&x< -18&&x> -170&&Math.abs(a-data.meta.landmarks[0].h)<.1)continue;
    if(seed%100>(a>38?69:39))continue;
    if([p+1,p-1,p+N,p-N,p+N+1,p-N+1,p+N-1,p-N-1].some(q=>Math.abs(level[q]-a)>.12))continue;
    const rot=.24+Math.floor(x/60)*.029;
    if(a<21&&Math.abs(x)<81&&Math.abs(z)<325)continue;
    if(seed%7<2 && a>10){
      const H=seed%3===1?3.8:2.4;
      kit.put(x,a+H*.5,z,3.67,H,3.08,seed%2?0xb5aca0:0x899999,rot);
      kit.put(x,a+H,z,3.91,.23,3.32,0xe5e4db,rot);
      kit.put(x+1.83*Math.cos(rot),a+.94,z-1.83*Math.sin(rot),.12,1.86,1,0x53616b,rot);
      if(seed%2)kit.put(x,a+H+.73,z,1.59,1.42,1.59,0xa5adae,0,steel,fans);
      continue;
    }
    if(seed%5===0){
      kit.put(x,a+.6,z,3.04,1.2,2.61,0x68727b,rot);
      for(let i=0;i<6;i++)kit.put(x,a+.21+i*.17,z,3.23,.084,2.78,0xcaced0,rot);
      continue;
    }
    kit.put(x,a+.22,z,3.15,1.58,1.9,0x718090,rot,steel);
    kit.put(x,a+1.06,z,3.27,.19,2.03,0xb6bdba,rot,steel);
    for(const sign of [-1,1]) {
      const X=x+sign*.78*Math.cos(rot),Z=z-sign*.78*Math.sin(rot);
      kit.put(X,a+1.19,Z,1.18,.18,1.18,0x223849,0,steel,fans);
      kit.put(X,a+1.29,Z,.47,.14,.47,0x838987,0,steel,fans);
    }
  }
  const map=new T.DataTexture(h,N,N,T.RedFormat);
  map.generateMipmaps=true;
  map.minFilter=T.LinearMipmapLinearFilter;
  map.magFilter=T.LinearFilter;
  map.needsUpdate=true;
  data.heightMap=map;
  data.roofAt=(x,z)=>level[Math.round(x*.5)+N/2+(Math.round(z*.5)+N/2)*N]??0;
  data.dispose.push(()=>map.dispose());
}

// この街では影の強さは常に 1。ANGLE/D3D11 では mix(1, shadow, 1) が
// 同じシークでも浮動小数の最下位で揺れるため、5点PCFの結果を直接使う。
// 既存の建物・地表のシェーダー拡張とキーを保ち、共有材質は一度だけ処理する。
const shadowCode=T.ShaderChunk.shadowmap_pars_fragment.replace(
  'return mix( 1.0, shadow, shadowIntensity );','return shadow;');
const fixed=new WeakSet();
export function fixedShadows(scene){
  scene.traverse(o=>{
    const mat=o.material;
    if(!o.receiveShadow||!mat||fixed.has(mat))return;
    fixed.add(mat);
    const compile=mat.onBeforeCompile,key=mat.customProgramCacheKey();
    mat.customProgramCacheKey=()=>key+'-full-shadow';
    mat.onBeforeCompile=function(shader,renderer){
      compile.call(this,shader,renderer);
      shader.fragmentShader=shader.fragmentShader.replace('#include <shadowmap_pars_fragment>',shadowCode);
    };
  });
}

export function contactShadows(data){
  if(!data.heightMap)return;
  for(const mesh of data.paving??[]){
    mesh.material.onBeforeCompile=shader=>{
      shader.uniforms.heights={value:data.heightMap};
      shader.uniforms.seaLevel={value:(data.ground.sea??-77.1)+.18};
      shader.vertexShader='varying vec3 street;\n'+shader.vertexShader.replace('#include <project_vertex>',`
        street=(modelMatrix*vec4(transformed,1.)).xyz;
        #include <project_vertex>`);
      shader.fragmentShader='varying vec3 street; uniform sampler2D heights; uniform float seaLevel;\n'+shader.fragmentShader
        .replace('#include <opaque_fragment>',`
          vec2 coord=street.xz/1536.+.50065104;
          float edge=smoothstep(0.,.035,textureLod(heights,coord,.9).r);
          float block=smoothstep(.001,.089,textureLod(heights,coord,2.9).r);
          // 高さ地図の外では端の建物の影を引き伸ばさない。
          float exist=1.-smoothstep(732.,766.,max(abs(street.x),abs(street.z)));
          outgoingLight*=1.-exist*(.42*edge+.25*block);
          // 海面に固定した長短のうねり。遠景では小さい波を平均色に戻す。
          vec2 p=street.xz;
          float atten=1.-smoothstep(.55,2.6,length(fwidth(p)));
          if(street.y<seaLevel){
            float d=sin(p.x*.043)+cos(p.y*.081)+cos(dot(p,vec2(.18,.091)));
            float s=sin(dot(p,vec2(.39,.78))+d)+.72*cos(dot(p,vec2(-.56,.52))+d*1.52);
            float a=sin(p.y*1.7+p.x*.62+2.6*s+d)+.63*cos(p.x*.87+p.y*.91+1.3*s);
            outgoingLight*=1.+(.034+.024*atten)*s;
            outgoingLight+=vec3(.53,.59,.59)*smoothstep(2.3,3.25,s+a)*atten;
          }
          #include <opaque_fragment>`);
      blendOut(shader,data);
    };
  }
}
