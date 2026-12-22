import * as THREE from 'three';

// Samples are already in the linear working space when read from the sRGB
// target. Avoid attenuating lettering or bright rails along the bevel.
export function glassFace(texture) {
  return new THREE.ShaderMaterial({
    uniforms:{ image:{value:texture}, opacity:{value:1} },
    transparent:true, depthWrite:false, depthTest:false, toneMapped:false,
    vertexShader:`
      varying vec2 v;
      void main() {
        v=uv;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`
      varying vec2 v;
      uniform sampler2D image;
      uniform float opacity;
      void main() {
        vec4 s = texture2D(image,v);
        gl_FragColor=vec4(s.rgb,s.a*opacity);
        #include <colorspace_fragment>
      }`
  });
}

// Under the front pane are two layers of tinted glass and a very thin, lit
// interlayer. Use the same softbox reflection on all three layers.
export function bevel(lit) {
  return new THREE.ShaderMaterial({
    uniforms:{ lit:{value:Number(lit)} }, toneMapped:false,
    vertexShader:`
      varying vec3 n;
      varying vec3 p;
      void main(){
        n=normalMatrix*normal;
        p=position;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`
      varying vec3 n;
      varying vec3 p;
      uniform float lit;
      void main(){
        vec3 N=normalize(n);
        float strip=sin(.009*p.x+.012*p.y+N.y*1.8)*.5+.5;
        float ridge=pow(1.-abs(N.z),2.);
        float light=dot(N,normalize(vec3(-.49,.61,.62)))*.5+.5;
        vec3 edge=vec3(.10,.32,.51)*(.08+ridge*.45+pow(light,4.));
        edge+=vec3(.62,.98,1.)*pow(max(strip,0.),6.)*(.2+ridge*.3);
        vec3 core=mix(vec3(.045,.21,.28),vec3(.58,1.,.95),strip);
        gl_FragColor=vec4(mix(edge,core,lit),1.);
      }`
  });
}

// 0 bead/tube, 1 extruded ribbon, 2 glass column, 3 event light.
// Analytic softbox and edge glints stay continuous as the pane turns. Local
// coordinates keep the two segments of a stacked column flush at their join.
export function inkMaterial() {
  return new THREE.ShaderMaterial({
    uniforms:{
      pigment:{value:new THREE.Color()}, kind:{value:0}, alpha:{value:1}
    },
    transparent:true,toneMapped:false,
    vertexShader:`
      varying vec3 n;
      varying vec3 p;
      void main() {
        p=position;
        n=normalMatrix*normal;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`
      varying vec3 n;
      varying vec3 p;
      uniform vec3 pigment;
      uniform float kind;
      uniform float alpha;
      void main() {
        vec3 N=normalize(n);
        vec3 R=reflect(vec3(0.,0.,-1.),N);
        float light=dot(N,normalize(vec3(-.47,.73,.51)))*.5+.5;
        float rim=pow(max(0.,1.-N.z),2.);
        float gleam=pow(max(0.,dot(R,normalize(vec3(-.65,.72,.31)))),9.);
        vec3 sky=vec3(.84,.97,1.);
        float u=p.x+.5, v=p.y+.5;
        vec3 c;
        if (kind<.5) {
          c=pigment*(.24+1.06*light*light)+sky*(.14*rim+gleam*.79);
          c+=pigment*.19*smoothstep(.1,.8,-R.y);
        } else if(kind<1.5) {
          float stripe=smoothstep(.18,.91,u);
          c=pigment*(.33+light*.36+stripe*.5);
          c+=sky*(gleam*.47+.12*pow(u,4.)+.05*rim);
        } else if(kind<2.5) {
          float across=smoothstep(.06,.3,u)-smoothstep(.32,.91,u);
          float edge=1.-smoothstep(.0,.055,min(u,1.-u));
          float band=smoothstep(.53,.97,v+.27*u)*(1.-smoothstep(.97,.986,v+.27*u));
          float outline=1.-smoothstep(0.,.013,1.-v);
          float face=smoothstep(.66,.92,N.z);
          c=pigment*(.23+.39*light+.38*v+.20*across);
          c+=sky*(.062*band+.15*edge+.24*outline)*face;
          c=mix(pigment*(.13+light*.54)+sky*.1,c,face);
          c=mix(c,pigment*.9+sky*.38,smoothstep(.7,.97,N.y));
        } else {
          c=pigment*(.74+.28*v)+sky*(.28*gleam+.16*pow(max(N.z,0.),8.));
        }
        gl_FragColor=vec4(c,alpha);
      }`
  });
}
