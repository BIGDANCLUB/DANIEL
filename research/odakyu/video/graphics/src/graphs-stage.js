import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {glassFace,bevel,inkMaterial} from './graphs-surface.js';

// Coordinates on the glass are in logical pixels, measured from the upper left.
export const W = 700, H = 770;
import {C} from './type.js';
export const palette={white:C.light,light:C.pale,mint:C.mint,gold:'#ffdf93',
  up:C.up,down:C.down,teiki:C.pass,other:C.other};
const normal = new THREE.Vector3(0, 1, 0);
const direction = new THREE.Vector3();

function chassis(width, height, depth, radius, bevel) {
  const x = width / 2 - bevel, y = height / 2 - bevel;
  const a = x - radius, b = y - radius;
  const path = new THREE.Shape();
  path.moveTo(-a, -y);
  path.lineTo(a, -y);
  path.quadraticCurveTo(x, -y, x, -b);
  path.lineTo(x, b);
  path.quadraticCurveTo(x, y, a, y);
  path.lineTo(-a, y);
  path.quadraticCurveTo(-x, y, -x, b);
  path.lineTo(-x, -b);
  path.quadraticCurveTo(-x, -y, -a, -y);
  return new THREE.ExtrudeGeometry(path, {
    depth, bevelEnabled: true, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 3, curveSegments: 8
  });
}

export function graphStage(renderer,W=700,H=770,yCenter=108,xCenter=null) {
  const scene = new THREE.Scene();
  const dx=Math.ceil(W/2)+34, dy=Math.ceil(H/2)+30;
  const camera = new THREE.OrthographicCamera(-dx,dx,dy,-dy,1,2400);
  camera.position.z = 1100;
  // Resolve the solids together before changing their opacity. In particular,
  // a fading graph must not expose the backs of the spheres or overlap the HUD.
  // Resolve a regular 2×2 grid in linear light. A multisample framebuffer
  // on ANGLE can round differently when balls and ribbons cut the same
  // subpixel, especially while other scenes evict the shader cache.
  const precision=['EXT_color_buffer_float','EXT_float_blend','OES_texture_float_linear']
    .every(name=>renderer.extensions.has(name)&&renderer.extensions.get(name))
    ? THREE.FloatType : THREE.HalfFloatType;
  const resolve = new THREE.WebGLRenderTarget(4*dx,4*dy,{
    samples:0, type:precision, colorSpace:THREE.LinearSRGBColorSpace
  });
  const overlay = new THREE.Scene();
  const ortho = new THREE.OrthographicCamera(-960,960,540,-540,1,2400);
  ortho.position.z=1100;
  const sheet = new THREE.Mesh(new THREE.PlaneGeometry(2*dx,2*dy),
    glassFace(resolve.texture));
  overlay.add(sheet);
  const group = new THREE.Group();
  scene.add(group);
  const glass=bevel(false), trim=bevel(true);
  for (const [depth, z, material, bevel] of [[21,-54,glass,3],[2,-28,trim,1],[15,-23,glass,3]]) {
    const slab = new THREE.Mesh(chassis(W + 5,H + 5,depth,19,bevel),material);
    slab.position.z = z;
    group.add(slab);
  }
  const canvas = document.createElement('canvas');
  canvas.width = W * 2;
  canvas.height = H * 2;
  const c = canvas.getContext('2d',{willReadFrequently:true});
  c.panel=true;
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.generateMipmaps=false;
  tex.minFilter=THREE.LinearFilter;
  const face = new THREE.Mesh(new THREE.PlaneGeometry(W,H),
    new THREE.MeshBasicMaterial({ map:tex, alphaTest:0.5, toneMapped:false }));
  group.add(face);

  // Share all primitives across frames. Their transforms and colors are overwritten
  // every time, so visiting a different chapter first cannot affect a frame.
  const ball = new THREE.SphereGeometry(1,28,20);
  const tube = new THREE.CylinderGeometry(1,1,1,20);
  const box = new THREE.BoxGeometry(1,1,1);
  const ribbonShape = new RoundedBoxGeometry(1,1,1,2,.115);
  const parts = [];
  let n = 0;
  function part(geometry,color,kind=0) {
    if(n===parts.length) {
      const mesh=new THREE.Mesh(geometry,inkMaterial());
      group.add(mesh);
      parts.push(mesh);
    }
    const mesh=parts[n++];
    mesh.visible=c.globalAlpha>.00001;
    mesh.geometry=geometry;
    const u=mesh.material.uniforms;
    u.pigment.value.set(color);
    u.kind.value=kind;
    u.alpha.value=c.globalAlpha;
    mesh.quaternion.identity();
    return mesh;
  }
  function dot(x,y,r,color,z=16) {
    const p=part(ball,color);
    p.position.set(x-W/2,H/2-y,z);
    p.scale.setScalar(r);
  }
  function segment(geometry,kind,x1,y1,x2,y2,r,color,z) {
    const length=Math.hypot(x1-x2,y1-y2);
    if(length<.005||r<.001) return;
    const p=part(geometry,color,kind);
    p.position.set((x1+x2-W)/2,(H-y1-y2)/2,z);
    if(kind===1) p.scale.set(2*r,length+Math.min(1,length*.1),r*1.64);
    else p.scale.set(r,length,r);
    p.quaternion.setFromUnitVectors(normal,direction.set(x2-x1,y1-y2,0).normalize());
  }
  function rod(x1,y1,x2,y2,r,color,z=12) {
    segment(tube,0,x1,y1,x2,y2,r,color,z);
  }
  function ribbon(x1,y1,x2,y2,r,color) {
    segment(ribbonShape,1,x1,y1,x2,y2,r,color,10);
  }
  function beam(x,y,bottom,r,color) {
    segment(tube,3,x,y,x,bottom,r,color,3);
  }
  function bar(x,y,width,height,color,depth=32) {
    if(height<.01 || width<.01) return;
    const p=part(box,color,2);
    p.position.set(x-W/2,H/2-y+height/2,depth/2+2);
    p.scale.set(width,height,depth);
    const fill=c.createLinearGradient(x-width/2-15,0,x+width/2,0);
    fill.addColorStop(0,'#00000000');
    fill.addColorStop(.24,'#010a16ab');
    fill.addColorStop(1,'#010a1600');
    c.fillStyle=fill;
    c.fillRect(x-width/2-15,y-height-3,width+16,height+3);
  }

  function begin() {
    n=0;
    c.reset();
    c.setTransform(2,0,0,2,0,0);
    c.clearRect(0,0,W,H);
    c.save();
    c.beginPath();
    c.roundRect(0,0,W,H,18);
    c.clip();
    const bg = c.createLinearGradient(0,0,W*.69,H);
    bg.addColorStop(0,'#0a192b');
    bg.addColorStop(1,'#040d1b');
    c.fillStyle=bg;
    c.fillRect(0,0,W,H);
    const rim = c.createLinearGradient(0,0,W,H);
    rim.addColorStop(0,'#b4ffe9');
    rim.addColorStop(.32,'#72adb588');
    rim.addColorStop(.67,'#62a7b83d');
    rim.addColorStop(1,'#95c4e3');
    c.lineWidth=4;
    c.strokeStyle=rim;
    c.stroke();
    const glint=c.createLinearGradient(0,0,264,0);
    glint.addColorStop(0,'#90fadb00');
    glint.addColorStop(.36,'#e1fff7f0');
    glint.addColorStop(1,'#90fadb00');
    c.fillStyle=glint;
    c.fillRect(0,0,264,3.6);
  }
  function show(t,enter,reuse=false) {
    if(!reuse){
      for(let i=n;i<parts.length;i++) parts[i].visible=false;
      c.restore();
      tex.needsUpdate = true;
    }
    const away = 1-enter;
    const table=W>700;
    // Anchor the table beside the map as its columns expand to the right.
    sheet.position.set(xCenter??(table?525:536),yCenter,0);
    sheet.scale.set(table?1:1.116,table?.955:1.047,1);
    sheet.material.uniforms.opacity.value=enter;
    group.position.set(0,Math.sin(t*.22)*(table?.8:2.5)-away*5,0);
    group.rotation.set((table?.03:.056)+.006*Math.cos(t*.15),
      .075+.012*Math.sin(t*.13)+.04*away,0,'YXZ');
    // Align each datum to its tick in the orthographic projection. The
    // front plane of the columns is the measuring edge, including at zero.
    const sx=Math.tan(group.rotation.y)/Math.cos(group.rotation.x);
    const sy=Math.tan(group.rotation.x);
    for(let i=0;i<n;i++) {
      const m=parts[i];
      const z=m.position.z+(m.geometry===box?m.scale.z*.5:0);
      if(!reuse)m.userData.xy=[m.position.x,m.position.y];
      m.position.x=m.userData.xy[0]-sx*z;
      m.position.y=m.userData.xy[1]+sy*z;
    }
    const previous=renderer.getRenderTarget();
    const clear=renderer.getClearColor(new THREE.Color()), alpha=renderer.getClearAlpha();
    renderer.setRenderTarget(resolve);
    renderer.setClearColor(0,0);
    renderer.clear();
    renderer.render(scene,camera);
    renderer.setClearColor(clear,alpha);
    renderer.setRenderTarget(previous);
    renderer.render(overlay,ortho);
  }
  return { c,begin,show,dot,rod,bar,ribbon,beam };
}
