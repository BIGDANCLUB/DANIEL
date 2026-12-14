// Linear light through the lens, then a single display transform. Uses the GLB's
// depth and normals implicit in the depth buffer. No picture overlays.
import * as T from 'three'
const common = `
  varying vec2 st;
  uniform sampler2D pic;
  uniform sampler2D zmap;
  uniform vec2 nearFar;
  uniform vec2 size;
  uniform vec2 slope;
  uniform float focus;
  uniform float pupil;
  float dist(vec2 tc){
    float z=texture2D(zmap,tc).r;
    return nearFar.x*nearFar.y/(nearFar.x+(nearFar.y-nearFar.x)*(1.-z));
  }
  vec3 positionAt(vec2 uv){
    return vec3((uv*2.-1.)*slope,-1.)*dist(uv);
  }
  float noise(vec2 p){
    return fract(52.982*(fract(dot(p,vec2(.06711,.00584)))));
  }
  mat2 spin=mat2(-.73736888,.67549029,-.67549029,-.73736888);
`
const shade =
  common +
  `
  void main(){
    vec3 p=positionAt(st);
    vec3 c=clamp(texture2D(pic,st).rgb,0.,9.);
    vec3 n=normalize(cross(dFdx(p),dFdy(p)));
    float r=clamp(-p.z*.064,.032,.45);
    float strength=0.;
    float depth=-p.z;
    if(depth<55. && length(n)>.1){
      float start=6.28318*noise(gl_FragCoord.xy);
      vec2 t=vec2(cos(start),sin(start));
      float px=clamp(r*size.y/(depth*slope.y*2.),5.,size.y*.081);
      for(int i=0;i<22;i++){
        float k=(float(i)+.5)/22.;
        vec2 uv=st+(t/size)*(1.+px*k*k);
        vec3 u=positionAt(uv)-p;
        float len=length(u)+1.e-5;
        float cosA=max(0.,dot(n,u)/len-.088);
        strength+=cosA*(1.-smoothstep(.02,1.,len/r));
        t=spin*t;
      }
    }
    float ao=max(.48,1.-.116*strength);
    gl_FragColor=vec4(c,clamp(ao,.41,1.));
  }
`
const finish =
  common +
  `
  float blur(float z){
    return min(28.,pupil*abs(1.-focus/z));
  }
  void main(){
    vec4 source=texture2D(pic,st);
    float d=dist(st);
    float coc=blur(d);
    float ao=source.a*2.;
    for(int k=0;k<8;k++){
      float t=float(k)*.785398;
      ao+=texture2D(pic,st+vec2(sin(t),cos(t))*1.35/size).a;
    }
    vec3 col=source.rgb;
    float weight=1.;
    if(coc>.51){
      float a=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.324213,.043128))))*6.283185;
      vec2 dir=vec2(sin(a),cos(a));
      for(int i=0;i<SAMPLES;i++){
        float len=sqrt((float(i)+.5)/float(SAMPLES))*coc;
        vec2 at=st+dir*len/size;
        float z=dist(at);
        float coverage=smoothstep(len-.7,len+.7,blur(z));
        float w=(z<d*.98?coverage:1.);
        vec4 sampleC=texture2D(pic,at);
        col+=sampleC.rgb*mix(1.,sampleC.a,smoothstep(1.,3.,coc))*w;
        weight+=w;
        dir=spin*dir;
      }
    }
    col/=weight;
    col*=mix(ao*.10,1.,smoothstep(1.,3.,coc));
    vec2 off=st-.5;
    col*=1.-.205*dot(off,off);
    gl_FragColor=vec4(col,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`
export function lens(renderer, final) {
  const target = new T.WebGLRenderTarget(8, 8, {
    type: T.HalfFloatType,
    samples: 4,
    depthBuffer: true,
    depthTexture: new T.DepthTexture(8, 8, T.UnsignedIntType),
  })
  const mid = new T.WebGLRenderTarget(8, 8, {
    type: T.HalfFloatType,
    depthBuffer: false,
  })
  const u = Object.fromEntries(
    ['pic', 'zmap', 'nearFar', 'size', 'slope', 'focus', 'pupil'].map((k) => [
      k,
      { value: null },
    ])
  )
  const vs =
    'varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}'
  const pass = (frag) =>
    new T.ShaderMaterial({
      uniforms: u,
      defines: { SAMPLES: final ? 72 : 32 },
      vertexShader: vs,
      fragmentShader: frag,
      depthTest: false,
      depthWrite: false,
    })
  const m1 = pass(shade),
    m2 = pass(finish)
  const quad = new T.Mesh(new T.PlaneGeometry(2, 2), m1)
  quad.frustumCulled = false
  const cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1)
  return (world, camera, v, w, h) => {
    const sy = Math.tan((camera.fov * Math.PI) / 360)
    const focus =
      v.focus || camera.position.distanceTo(new T.Vector3(...v.target))
    u.size.value = new T.Vector2(w, h)
    u.nearFar.value = new T.Vector2(camera.near, camera.far)
    u.slope.value = new T.Vector2((sy * w) / h, sy)
    u.focus.value = focus
    u.pupil.value = (h * (v.aperture || 0.005)) / (2 * sy * focus)
    target.setSize(w, h)
    mid.setSize(w, h)
    renderer.setRenderTarget(target)
    renderer.render(world, camera)
    quad.material = m1
    u.pic.value = target.texture
    u.zmap.value = target.depthTexture
    renderer.setRenderTarget(mid)
    renderer.render(quad, cam)
    quad.material = m2
    u.pic.value = mid.texture
    renderer.setRenderTarget(null)
    renderer.render(quad, cam)
  }
}
