// Cache the stationary geometry including its depth buffer. The animated
// geometry uses this same Z test (not a transparent actor pasted over a car).
import * as T from 'three'
export function lens(r, w, h) {
  const depth = new T.DepthTexture(w, h)
  const tmp = new T.WebGLRenderTarget(w, h, { samples: 4, type: T.HalfFloatType, depthTexture: depth })
  const plate = new T.WebGLRenderTarget(w, h, { depthBuffer: false })
  const quad = new T.Mesh(new T.PlaneGeometry(2, 2)),
    cam = new T.Camera()
  quad.frustumCulled = false
  const vertexShader = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}'
  const uniforms = {
    img: { value: tmp.texture },
    zMap: { value: depth },
    bg: { value: plate.texture },
    unit: { value: new T.Vector2(1 / w, 1 / h) },
    focus: { value: 0 },
    near: { value: 0 },
    toneMappingExposure: { value: 1 },
  }
  const grade = new T.ShaderMaterial({
    uniforms,
    vertexShader,
    depthTest: false,
    depthWrite: false,
    fragmentShader: `
 varying vec2 v;uniform sampler2D img,zMap;uniform vec2 unit;uniform float focus,near;
 ${T.ShaderChunk.tonemapping_pars_fragment}
 void main(){
 vec3 c=texture2D(img,v).rgb;
 if(focus>0.){
 float dist=near/(1.-texture2D(zMap,v).r+near/190.);
 float b=clamp(abs(focus/dist-1.)-.12,0.,1.)*0.0075;
 vec2 s=vec2(1.,0.);
 for(int i=0;i<24;i++){
 s=mat2(-.7374,.6755,-.6755,-.7374)*s;
 c+=texture2D(img,v+s*b*vec2(1.,unit.y/unit.x)*sqrt((float(i)+1.)/24.)).rgb;
 }
 c/=25.;
 }
 gl_FragColor=sRGBTransferOETF(vec4(ACESFilmicToneMapping(c),1.));
 }`,
  })
  const copy = new T.ShaderMaterial({
    uniforms,
    vertexShader,
    depthFunc: T.AlwaysDepth,
    fragmentShader: `
 varying vec2 v;uniform sampler2D bg,zMap;
 void main(){gl_FragDepth=texture2D(zMap,v).r;gl_FragColor=texture2D(bg,v);}
 `,
  })
  return {
    bake(scene, camera, focus) {
      r.setRenderTarget(tmp)
      r.clear()
      r.render(scene, camera)
      uniforms.focus.value = focus
      uniforms.near.value = camera.near
      uniforms.toneMappingExposure.value = r.toneMappingExposure
      r.setRenderTarget(plate)
      quad.material = grade
      r.render(quad, cam)
      r.setRenderTarget(null)
    },
    draw(scene, camera) {
      quad.material = copy
      r.render(quad, cam)
      r.render(scene, camera)
    },
  }
}
