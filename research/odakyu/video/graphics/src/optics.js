import * as T from 'three';

const { width, height } = window.TIMELINE;
const vertexShader = `varying vec2 v;
void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }`;

// Precompute the same ACES fit and matrices as three.js r187. The driver
// can recompile a full-screen shader with fused multiply-add instructions
// between frames. Sampling the same transfer volume avoids those variations.
// The nonlinear grid devotes more samples to shadow detail.
function acesVolume(exposure, type) {
  const dim=128;
  const full=type===T.FloatType;
  const values=full ? new Float32Array(dim**3*4) : new Uint16Array(dim**3*4);
  const scale=Array.from({length:dim},(_,i)=>{
    const p=(i/dim)**2;
    return .32*p/(1-p)*exposure/.6;
  });
  const fit=x=>(x*(x+.0245786)-.000090537)/(x*(.983729*x+.432951)+.238081);
  // Bake the display transfer into the volume too, so no per-fragment pow
  // can land on opposite sides of an 8-bit rounding boundary after warmup.
  const store=x=>{
    x=Math.min(1,Math.max(0,x));
    const v=x<.0031308?12.92*x:1.055*x**(1/2.4)-.055;
    // 昼の色調と中間調の補正もここで固定。GPUで乗算と加算が融合しても
    // 8bit出力で最後の1階調が揺れないよう、出力値はテーブルから直接読む。
    // 黒点は 0。青い日陰の低い階調を残し、白い壁だけ肩で圧縮する。
    const shoulder=Math.max(0,Math.min(1,(v-.64)/.24));
    const middle=.017*Math.exp(-(((v-.34)/.138)**2))*(1-Math.exp(-12*v));
    const day=1.067*v+middle+.095*shoulder*shoulder*(3-2*shoulder)+.079*(1-Math.exp(-24*v))*Math.exp(-6*v);
    const daylight=day<.937?day:.937+.047*(1-Math.exp(-21.277*(day-.937)));
    return full ? daylight : T.DataUtils.toHalfFloat(daylight);
  };
  let n=0;
  for(const b of scale)for(const g of scale)for(const r of scale){
    const x=fit(.59719*r+.35458*g+.04823*b);
    const y=fit(.076*r+.90834*g+.01566*b);
    const z=fit(.0284*r+.13383*g+.83777*b);
    values[n++]=store(1.60475*x-.53108*y-.07367*z);
    values[n++]=store(-.10208*x+1.10813*y-.00605*z);
    values[n++]=store(-.00327*x-.07276*y+1.07602*z);
    values[n++]=full ? 1 : 0x3c00;
  }
  const tex=new T.Data3DTexture(values,dim,dim,dim);
  tex.minFilter=tex.magFilter=T.LinearFilter;
  tex.type=type;
  tex.needsUpdate=true;
  return tex;
}

// Two independent HDR views allow a dissolve during the aerial approach.
export function createOptics(renderer, overlay) {
  const precision=['EXT_color_buffer_float','EXT_float_blend','OES_texture_float_linear']
    .every(name=>renderer.extensions.has(name)&&renderer.extensions.get(name))?T.FloatType:T.HalfFloatType;
  const surface = type => new T.WebGLRenderTarget(width,height,{
    type, colorSpace:T.LinearSRGBColorSpace, samples:0
  });
  const map=surface(T.HalfFloatType), city=surface(precision);
  const exposed=new T.WebGLRenderTarget(width,height,{type:precision,depthBuffer:false});
  const camera=new T.Camera();
  const quad=new T.Mesh(new T.PlaneGeometry(2,2));
  quad.frustumCulled=false;
  const scene=new T.Scene();
  scene.add(quad);
  function pass(fragmentShader,uniforms,toneMapped=false){
    return new T.ShaderMaterial({vertexShader,fragmentShader,uniforms,toneMapped,
      depthTest:false,depthWrite:false});
  }
  const u={
    saturation:{value:1},transfer:{value:new T.Vector4(0,0,0,1)},depthGrade:{value:0},correct:{value:new T.Vector3(1,0,0)},aces:{value:acesVolume(renderer.toneMappingExposure,precision)}, a:{value:map.texture}, b:{value:city.texture}, blend:{value:0}, frame:{value:exposed.texture}, weight:{value:1},

  };
  const integrate=pass(`varying vec2 v;
    uniform sampler2D a,b;
    uniform float blend;
    vec3 source(vec2 p){
      if(blend<=0.) return texture2D(a,p).rgb;
      if(blend>=1.) return texture2D(b,p).rgb;
      return mix(texture2D(a,p).rgb,texture2D(b,p).rgb,blend);
    }
    uniform float weight;
    void main(){ gl_FragColor=vec4(weight*source(v),1.); }`,u);
  integrate.transparent=true;
  integrate.blending=T.AdditiveBlending;
  // 地図と駅前は同一の露出で合成。白い縁や窓をにじませない。
  const grade=pass(`varying vec2 v;
    uniform sampler2D frame;
    uniform highp sampler3D aces;
    uniform float blend;
    uniform vec3 correct;
    uniform float depthGrade;
    uniform vec4 transfer;
    uniform float saturation;
    // 各カットの試し撮りで決めた露出。近い暗部と白い屋根を別々に調整。
    // 隣り合う区間の傾きの調和平均でつなぎ、白とびや階調の逆転を防ぐ。
    float joinSlope(float a,float b){return 2.*a*b/(a+b);}
    float curve(float x,float a,float b,float p,float q,float u,float v){
      float t=clamp((x-a)/(b-a),0.,1.);
      return mix(p,q,t*t*(3.-2.*t))+(b-a)*t*(1.-t)*mix(u,-v,t);
    }
    vec3 printLight(vec3 c){
      if(transfer.y<=0.)return c;
      float l=dot(c,vec3(.2126,.7152,.0722));
      float a=transfer.x,b=transfer.y,d=transfer.z,y=transfer.w;
      float dark=16./255.,white=243./255.;
      float r=dark/a,s=(y-dark)/(b-a),t=(white-y)/(d-b),u=(1.-white)/(1.-d);
      float m=joinSlope(r,s),n=joinSlope(s,t),o=joinSlope(t,u);
      float g=l<a?curve(l,0.,a,0.,dark,r,m):
              l<b?curve(l,a,b,dark,y,m,n):
              l<d?curve(l,b,d,y,white,n,o):curve(l,d,1.,white,1.,o,u);
      vec3 color=(c-l)*saturation*clamp(g/max(.003,l),.42,1.32);
      // 白い壁の色味は、輝度が下がらない範囲に収める。
      float cap=max(.001,max(color.r,max(color.g,color.b)));
      return vec3(g)+color*mix(1.,clamp((1.-g)/cap,0.,1.),smoothstep(.81,.95,g));
    }
    void main(){
      vec3 c=max(texture2D(frame,v).rgb,vec3(0.));
      // 露出の異なる二面を重ねる間も影を薄めず、明るい面の色は残す。
      float k=4.*blend*(1.-blend);
      float y=dot(c,vec3(.2126,.7152,.0722));
      c=max(vec3(0.),mix(vec3(y),c,1.125+.36*k));
      c*=1.+k*(.16*smoothstep(.22,.53,y)-.635*(1.-smoothstep(.043,.122,y)));
      vec3 rgb=texture(aces,sqrt(c/(c+.32))+.5/128.).rgb;
      vec3 adjusted=rgb+(rgb-vec3(dot(rgb,vec3(.2126,.7152,.0722))))*correct.y;
      adjusted=adjusted*correct.x+correct.z*vec3(smoothstep(.59,.96,y+.26));
      adjusted-=blend*.024*(1.-smoothstep(.03,.47,dot(rgb,vec3(.2126,.7152,.0722))));
      // 水面・平地・山陰を小さい地図でも分離。白飛びを避けながら日なたの肩を上げる。
      float lum=dot(adjusted,vec3(.2126,.7152,.0722));
      adjusted*=1.-depthGrade*(1.-smoothstep(.06,.32,lum));
      adjusted+=depthGrade*.084*smoothstep(.73,.9,lum)*(1.-smoothstep(.90,.965,lum));
      if(blend>=1.){
        gl_FragColor=vec4(clamp(printLight(adjusted),vec3(.012,.016,.022),vec3(1.)),1.);
        return;
      }
      vec3 chart=rgb*(.237+.763*smoothstep(.333,.422,lum));
      float leaf=smoothstep(.035,.123,rgb.g-max(rgb.r,rgb.b));
      vec3 highlight=mix(vec3(.974),vec3(.938,.996,.811),leaf);
      chart=mix(chart,highlight,.824*smoothstep(.586,.721,lum));
      float gray=dot(chart,vec3(.2126,.7152,.0722));
      float chroma=max(max(chart.g,chart.b),chart.r)-min(min(chart.g,chart.b),chart.r);
      chart+=(chart-gray)*.225*(1.-smoothstep(.21,.61,chroma));
      chart*=1.-.041*smoothstep(.36,.53,gray)*(1.-smoothstep(.64,.79,gray));
      adjusted=mix(chart,adjusted,blend);
      // 二重写しで暗部が持ち上がる短い区間に限り、シャドウの黒点を戻す。
      float transition=dot(adjusted,vec3(.2126,.7152,.0722));
      adjusted+=k*.42*(adjusted-transition);
      adjusted*=1.-k*(.86-.80*smoothstep(.086,.32,transition))*(1.-smoothstep(.62,.88,transition));
      gl_FragColor=vec4(clamp(printLight(adjusted),vec3(.012,.016,.022),vec3(1.)),1.);
    }`,u);

  const lettering=new T.CanvasTexture(overlay);
  lettering.colorSpace=T.SRGBColorSpace;
  lettering.generateMipmaps=false;
  lettering.minFilter=T.LinearFilter;
  const captions=new T.MeshBasicMaterial({map:lettering,transparent:true,
    toneMapped:false, depthTest:false,depthWrite:false});
  function draw(material,dest) {
    quad.material=material;
    renderer.setRenderTarget(dest);
    renderer.render(scene,camera);
  }
  return {
    view(target){
      renderer.autoClear=true;
      renderer.setRenderTarget(target==='map'?map:city);
      renderer.setClearColor(0x071525,1);
      renderer.clear();
    },
    accumulate(state,i,n){
      u.blend.value=state.city;
      u.weight.value=1/n;
      renderer.setRenderTarget(exposed);
      if(!i){
        renderer.setClearColor(0x000000,0);
        renderer.clear();
      }
      renderer.autoClear=false;
      draw(integrate,exposed);
    },
    combine(state){
      u.blend.value=state.city;
      renderer.autoClear=true;
      const [gain,sat]=({平塚:[.81,.58],川崎:[.83,.38],戸塚:[.82,.54],藤沢:[.81,.75],横浜:[.90,.33],新橋:[.93,.24],辻堂:[.9,.24],大船:[.88,.15],小田原:[.86,.31],熱海:[.93,.04]})[state.target]??[1,0];
      u.depthGrade.value=({熱海:.37,平塚:.34,横浜:.25,小田原:.19})[state.target]??0;
      u.correct.value.set(1+(gain-1)*state.city,sat*state.city,(1-gain)*state.city);
      const curve=state.shot.light;
      if(curve){
        u.transfer.value.fromArray(curve).multiplyScalar(1/255);
        u.saturation.value=curve[4];
      }else u.transfer.value.set(0,0,0,0);
      draw(grade,null);
      renderer.autoClear=false;
      renderer.clearDepth();
    },
    finish(){
      lettering.needsUpdate=true;
      // BasicMaterial uses projectionMatrix: an identity camera maps the quad to NDC.
      draw(captions,null);
    }
  };
}
