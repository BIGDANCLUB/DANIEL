// Multisample the scene, then use the actual depth at each pixel for a
// shallow focus pass. Keep the typography outside the color transform.
import {T} from './model.js'
export function lens(renderer,w,h,camera){
 const width=Math.round(w*1.25),height=Math.round(h*1.25)
 const rt=new T.WebGLRenderTarget(width,height,{samples:4,depthTexture:new T.DepthTexture(width,height)})
 const scene=new T.Scene(),orth=new T.OrthographicCamera(-1,1,1,-1,0,1)
 const uniforms={rgb:{value:rt.texture},depth:{value:rt.depthTexture},focus:{value:0},amount:{value:0},pixel:{value:new T.Vector2(1/w,1/h)},limits:{value:new T.Vector2(camera.near,camera.far)}}
 scene.add(new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
  uniforms,depthTest:false,depthWrite:false,
  vertexShader:`varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,0.,1.);}`,
  fragmentShader:`
   varying vec2 p;
   uniform vec2 pixel,limits;
   uniform float focus,amount;
   uniform sampler2D rgb,depth;
   float distanceAt(vec2 q){
    return limits.x*limits.y/(limits.y-texture2D(depth,q).x*(limits.y-limits.x));
   }
   void main(){
    float d=distanceAt(p);
    float radius=amount*smoothstep(.14,.9,abs(1.-focus/d));
    vec3 c=texture2D(rgb,p).rgb;
    if(radius>.25){
     float weight=1.;
     for(int i=0;i<20;i++){
      float a=float(i)*2.4;
      vec2 q=p+vec2(cos(a),sin(a))*sqrt((float(i)+.5)*.05)*pixel*radius;
      float k=smoothstep(.35,.85,distanceAt(q)/d);
      c+=k*texture2D(rgb,q).rgb;weight+=k;
     }
     c/=weight;
    }
    float light=dot(c,vec3(.23,.64,.13));
    c=mix(vec3(light),c,1.08);
    c*=mix(vec3(.88,.978,1.115),vec3(1.14,1.06,.99),smoothstep(.01,.62,light));
    c*=1.09-.44*dot(p-.5,p-.5);
    c+=vec3(.003,.004,.011)*(1.-smoothstep(0.,.09,light));
    gl_FragColor=vec4(max(c,vec3(0.)),1.);
    #include <colorspace_fragment>
   }`
 })))
 return (world,focus,amount)=>{
  uniforms.focus.value=focus;uniforms.amount.value=amount
  renderer.setRenderTarget(rt);renderer.render(world,camera)
  renderer.setRenderTarget(null);renderer.render(scene,orth)
 }
}
