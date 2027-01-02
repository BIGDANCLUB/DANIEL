import * as T from 'three'

// Sum periodic wave slopes, keeping the two horizontal components and height.
// Integer lattice vectors give identical derivatives across the tile boundary.
function wind() {
  const n = 256,
    f = new Float32Array(n * n * 3),
    data = new Uint8Array(n * n * 4)
  for (let k = 0; k < 56; k++) {
    const a = Math.sin(k * 17.72) * 1.03 + 0.45
    const l = 3 * Math.pow(1.059, k)
    const u = Math.round(Math.cos(a) * l),
      v = Math.round(Math.sin(a) * l)
    for (let j = 0; j < n; j++)
      for (let i = 0; i < n; i++) {
        const b = (j * n + i) * 3,
          t = ((u * i + v * j) * Math.PI * 2) / n + k * 128.18
        f[b] += (Math.cos(t) * u) / l
        f[b + 1] += (Math.cos(t) * v) / l
        f[b + 2] += Math.sin(t)
      }
  }
  for (let i = 0; i < n * n; i++) {
    for (let j = 0; j < 3; j++) data[i * 4 + j] = T.MathUtils.clamp(128 + f[i * 3 + j] * 11, 0, 255)
    data[i * 4 + 3] = 255
  }
  const map = new T.DataTexture(data, n, n)
  map.wrapS = map.wrapT = T.RepeatWrapping
  map.magFilter = T.LinearFilter
  map.generateMipmaps = true
  map.minFilter = T.LinearMipmapLinearFilter
  map.needsUpdate = true
  return map
}
const vertexShader = `
varying vec3 pos;
void main(){
  pos=(modelMatrix*vec4(position,1.)).xyz;
  gl_Position=projectionMatrix*viewMatrix*vec4(pos,1.);
}`
const common = `
varying vec3 pos;
uniform vec3 sun;
uniform sampler2D wind;
uniform float t, evening;
`
const output = `
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`
const water =
  common +
  `
uniform vec3 shore;
uniform vec3 stern;
void main(){
  vec2 p=pos.xz;
  vec3 view=normalize(cameraPosition-pos);
  vec3 a=texture2D(wind,p*vec2(.016,.029)+t*vec2(.014,-.009)).xyz-.5;
  vec3 b=texture2D(wind,p.yx*vec2(.058,.081)-t*vec2(.019,.024)).yxz-.5;
  vec3 n=normalize(vec3(.235*a.x+.114*b.x,1.,.344*a.y+.145*b.y));
  float d=shore.z>0.?length(p-shore.xy)-shore.z:p.y-shore.y;
  float edge=1.-smoothstep(0.,23.,d+a.z*4.);
  float sky=1.-max(dot(view,n),0.);
  float reflectance=sky*sky*sky;
  vec3 base=mix(vec3(.012,.119,.222),vec3(.024,.39,.404),edge);
  base*=.89+.53*a.z+.39*b.z+.84*n.z;
  vec3 c=mix(base,vec3(.67,.91,1.23),reflectance*.85);
  vec3 dusk=mix(base*vec3(1.45,.49,.48),vec3(1.8,.54,.196),reflectance*.75);
  vec3 h=normalize(view+sun);
  float glint=pow(max(0.,dot(n,h)),235.);
  float streak=max(0.,dot(normalize(view.xz),-normalize(sun.xz)));
  dusk+=vec3(2.,.73,.176)*(pow(streak,55.)*(.33+.95*a.z)+.29*pow(streak,8.))*(1.-view.y);
  c=mix(c,dusk,evening)+glint*mix(vec3(5.7),vec3(10.,5.,1.35),evening);
  if(stern.z>0.){
    vec2 q=p-stern.xy;
    float z=max(-q.y,0.);
    float wave=abs(q.x)+2.93*b.z+3.18*a.z;
    float width=7.+z*.145;
    float foam=1.-smoothstep(.0,width+2.,wave);
    foam+=1.-smoothstep(.0,1.4+.032*z,abs(wave-width));
    foam*=smoothstep(-1.,2.,-q.y)*(1.-smoothstep(min(22.,stern.z*.55),stern.z,z));
    c=mix(c,vec3(1.27,1.52,1.54),clamp(foam*(.91+1.5*b.z+.83*a.z),0.,1.));
  }
  float farFade=1.-smoothstep(.004,.063,view.y);
  gl_FragColor=vec4(mix(c,mix(vec3(.67,.88,1.1),vec3(1.56,.48,.16),evening),farFade),1.);
` +
  output
const sky =
  common +
  `
void main(){
 vec3 d=normalize(pos-cameraPosition);
 float r=distance(d,sun);
 float h=clamp(d.y,0.,1.);
 vec3 c=mix(vec3(2.05,.49,.126),vec3(.136,.184,.455),smoothstep(.0,.58,h));
 c+=vec3(1.,.55,.118)*(.068/(r+.008)+13.*(1.-smoothstep(.027,.029,r)));
 float v=texture2D(wind,d.xz/(h+.071)*vec2(.075,.027)+t*.001).z;
 c+=vec3(.64,.312,.231)*smoothstep(.53,.78,v)*smoothstep(.018,.1,h);
 gl_FragColor=vec4(c,1.);
` +
  output
export function createSea({
  evening = false,
  level = -2.35,
  shore = [0, 0, 0],
  wake = 0,
  stern = [0, 0],
  sun = [-0.47, 0.154, 0.88],
} = {}) {
  const surface = new T.Group(),
    map = wind()
  const uniforms = {
    t: { value: 0 },
    wind: { value: map },
    evening: { value: +evening },
    sun: { value: new T.Vector3(...sun).normalize() },
    shore: { value: new T.Vector3(...shore) },
    stern: { value: new T.Vector3(...stern, wake) },
  }
  const plane = new T.Mesh(
    new T.PlaneGeometry(4000, 4000),
    new T.ShaderMaterial({ uniforms, vertexShader, fragmentShader: water }),
  )
  plane.rotation.x = -Math.PI / 2
  plane.position.y = level
  plane.renderOrder = 20
  surface.add(plane)
  const dome = new T.Mesh(
    new T.SphereGeometry(1, 32, 16),
    new T.ShaderMaterial({
      uniforms,
      vertexShader,
      fragmentShader: sky,
      side: T.BackSide,
      depthWrite: false,
    }),
  )
  dome.onBeforeRender = (_, scene, camera) => {
    camera.getWorldPosition(dome.position)
    dome.scale.setScalar(camera.far * 0.97)
    dome.updateMatrixWorld()
  }
  dome.frustumCulled = false
  dome.renderOrder = 21
  dome.visible = evening
  surface.add(dome)
  return Object.assign(surface, {
    uniforms,
    update(seconds, x = stern[0], z = stern[1], length = wake) {
      uniforms.t.value = seconds
      uniforms.stern.value.set(x, z, length)
    },
    sunset(flag = true) {
      uniforms.evening.value = +flag
      dome.visible = flag
    },
    dispose() {
      map.dispose()
      for (const o of [plane, dome]) {
        o.geometry.dispose()
        o.material.dispose()
      }
      surface.removeFromParent()
    },
  })
}
