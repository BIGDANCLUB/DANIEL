import * as T from 'three';import D from './data.json';
window.shot=async(era,blds,pos,tgt)=>{document.body.innerHTML='';
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(1280,720);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;document.body.append(r.domElement);
const s=new T.Scene();s.background=new T.Color('#bcd9ee');s.fog=new T.Fog('#bcd9ee',2200,5200);
const c=new T.PerspectiveCamera(38,16/9,5,9000);c.position.set(...pos);c.lookAt(...tgt);
s.add(new T.HemisphereLight('#ffffff','#8a9a88',1.6));const l=new T.DirectionalLight('#fff1d6',2.6);l.position.set(-900,1400,700);l.castShadow=true;l.shadow.mapSize.set(4096,4096);Object.assign(l.shadow.camera,{left:-1500,right:1500,top:1500,bottom:-1500,far:4000});s.add(l);
const t=await new T.TextureLoader().loadAsync('hi_'+era+'.jpg');t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;
const g=new T.Mesh(new T.PlaneGeometry(D.w,D.d),new T.MeshLambertMaterial({map:t}));g.rotation.x=-Math.PI/2;g.receiveShadow=true;s.add(g);
if(blds){const roof=new T.MeshLambertMaterial({map:t}),wall=new T.MeshLambertMaterial({color:'#efe6d8'});
for(const b of D.b){const x0=b.r[0][0];if(Math.abs(x0[0])>D.w/2||Math.abs(x0[1])>D.d/2)continue;
const sh=new T.Shape(b.r[0].map(q=>new T.Vector2(q[0],-q[1])));b.r.slice(1).forEach(k=>sh.holes.push(new T.Path(k.map(q=>new T.Vector2(q[0],-q[1])))));
const a=Math.abs(T.ShapeUtils.area(sh.getPoints()));const e=new T.ExtrudeGeometry(sh,{depth:b.h||Math.min(18,5+Math.sqrt(a)/8),bevelEnabled:false});
const P=e.attributes.position,u=e.attributes.uv;for(let i=0;i<P.count;i++)u.setXY(i,P.getX(i)/D.w+.5,P.getY(i)/D.d+.5);
const m=new T.Mesh(e,[roof,wall]);m.rotation.x=-Math.PI/2;m.castShadow=m.receiveShadow=true;s.add(m)}}
const t0=performance.now();r.render(s,c);const px=new Uint8Array(4);r.getContext().readPixels(0,0,1,1,6408,5121,px);r.render(s,c);r.getContext().readPixels(0,0,1,1,6408,5121,px);return performance.now()-t0}
