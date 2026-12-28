import * as THREE from 'three';

// Periodic value noise. Use a duplicate boundary sample on both axes, including
// for derivatives. Tile dimensions and relief are expressed in metres.
const clamp = (x,a=0,b=1) => Math.min(b,Math.max(a,x));
function hash(x,y) {
  let h = Math.imul(x+317,374761393) + Math.imul(y+93,668265263);
  h = Math.imul(h ^ (h >>> 13),1274126177);
  return ((h ^ (h >>> 16)) >>> 0)/4294967296;
}
function noise(u,v,n,m=n) {
  const x = (u-Math.floor(u))*n, y = (v-Math.floor(v))*m;
  const i = Math.floor(x), j = Math.floor(y), k = (i+1)%n, l = (j+1)%m;
  const a=x-i,b=y-j,s=a*a*(3-2*a),t=b*b*(3-2*b);
  return ((1-s)*hash(i,j)+s*hash(k,j))*(1-t)+((1-s)*hash(i,l)+s*hash(k,l))*t;
}
const maps = new Map();
function surface(name,w,h,width,height,minByte,sample) {
  if (maps.has(name)) return maps.get(name);
  const albedo = new Uint8Array(w*h*4), gloss = new Uint8Array(w*h*4);
  const normals = new Uint8Array(w*h*4), relief = new Float32Array(w*h);
  for (let y=0;y<h;y++) for (let x=0;x<w;x++) {
    const i=y*w+x;
    const [r,g,b,rough,z] = sample(x/(w-1),y/(h-1),hash(x%(w-1),y%(h-1)));
    albedo.set([r,g,b].map(val=>Math.round(clamp(val,minByte,231))).concat(255),4*i);
    gloss.set([0,Math.round(255*clamp(rough)),0,255],4*i);
    relief[i]=z;
  }
  for (let y=0;y<h;y++) for (let x=0;x<w;x++) {
    const dx=(relief[y*w+(x+w-2)%(w-1)]-relief[y*w+(x+1)%(w-1)])*(w-1)/(2*width);
    const dy=(relief[((y+h-2)%(h-1))*w+x]-relief[((y+1)%(h-1))*w+x])*(h-1)/(2*height);
    const k=127.5/Math.hypot(dx,dy,1);
    normals.set([dx,dy,1].map(v=>Math.round(127.5+k*v)).concat(255),4*(y*w+x));
  }
  function texture(data,srgb=false) {
    const tex=new THREE.DataTexture(data,w,h);
    tex.colorSpace=srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    tex.wrapS=tex.wrapT=THREE.RepeatWrapping;
    tex.generateMipmaps=true;
    tex.minFilter=THREE.LinearMipmapLinearFilter;
    tex.magFilter=THREE.LinearFilter;
    tex.anisotropy=8;
    tex.needsUpdate=true;
    return tex;
  }
  const result={width,height,minByte,map:texture(albedo,true),
    roughnessMap:texture(gloss),normalMap:texture(normals)};
  maps.set(name,result);
  return result;
}

// Batch by surface finish. Vertex tints are linear, allowing enough headroom
// for modulation by the darkest texel, even under trilinear filtering.
const tint = (kind,hex) => ({kind,hex});
function batches(group,styles,classify,cab) {
  // Shift the weathering along each car, keeping brake dust at sill height.
  const phase=cab==='front' ? 0 : cab==='rear' ? .346 : .727;
  const parts = new Map(), palette = new Map();
  function tri(a,b,c,color,na,nb,nc) {
    const kind=color.kind ?? classify(color);
    const [roughness,metalness,maps,options] = styles[kind];
    if (!parts.has(kind)) {
      const material = new THREE.MeshStandardMaterial({roughness,metalness,vertexColors:true,...options});
      if (maps) {
        material.map=maps.map;
        material.normalMap=maps.normalMap;
        material.roughnessMap=maps.roughnessMap;
      }
      material.name=kind;
      parts.set(kind,{material,position:[],normal:[],uv:[],color:[]});
    }
    const part=parts.get(kind);
    const hex=color.hex ?? color;
    const key=kind+hex;
    if (!palette.has(key)) {
      const low=maps ? .03001/(((maps.minByte/255+.055)/1.055)**2.4) : .03001;
      const gain=maps ? 1.24 : 1;
      palette.set(key,new THREE.Color(hex).toArray().map(v=>clamp(v*gain,low,.7999)));
    }
    const rgb=palette.get(key);
    const n=new THREE.Vector3().subVectors(b,a).cross(new THREE.Vector3().subVectors(c,a));
    if (n.lengthSq()<1e-18) return;
    n.normalize();
    const top=Math.abs(n.y)>.67, side=Math.abs(n.x)>Math.abs(n.z);
    const w=maps?.width ?? 1, h=maps?.height ?? 1;
    function put(p,smooth) {
      part.position.push(p.x,p.y,p.z);
      part.color.push(...rgb);
      const normal=smooth || n;
      part.normal.push(normal.x,normal.y,normal.z);
      if (top) part.uv.push(p.x/w+phase,-p.z/h);
      else part.uv.push((side ? -p.z : p.x)/w+phase+(side && n.x<0 ? .51 : 0),p.y/h);
    }
    put(a,na); put(b,nb); put(c,nc);
  }
  function finish() {
    for (const [name,part] of parts) {
      const g=new THREE.BufferGeometry();
      for (const key of ['position','color','normal','uv'])
        g.setAttribute(key,new THREE.Float32BufferAttribute(part[key],key==='uv'?2:3));
      if (cab==='rear') g.rotateY(Math.PI);
      const mesh=new THREE.Mesh(g,part.material);
      mesh.name=name;
      mesh.castShadow=!part.material.transparent;
      mesh.receiveShadow=true;
      group.add(mesh);
    }
  }
  return {tri,finish};
}

function coachSurfaces(cab) {
  const paint=surface('enamel',1024,320,12.8,4,158,(u,v,grain)=>{
    const height=4*v;
    const fleck=noise(u,v,245,56);
    const mist=noise(u,v,26,7);
    const streak=Math.pow(noise(u,v,385,8),5)*(.04+mist*mist);
    const wash=noise(u,v,83,7)*noise(u,v,9,4);
    const spray=clamp(1-Math.abs(12.8*Math.min(u,1-u)-3.9)/2.7);
    const dust=clamp((1.54-height)*1.8)*clamp(height*3)*(.4+.28*mist+.32*spray);
    const val=229-10*streak+3*(grain-.5)-4*mist-15*wash;
    return [val-23*dust,val-44*dust,val-60*dust,.33+.054*streak+.24*dust+.04*fleck,
      .00043*mist+.00016*fleck+.00004*grain];
  });
  const oxide=surface('alloy',512,512,3.7,3.7,139,(u,v,g)=>{
    const stain=noise(u,v,6)*.56+noise(u,v,23)*.27+noise(u,v,68)*.17;
    const dust=stain**2*80+16*noise(u,v,117,4);
    const a=231-dust+16*(g-.5);
    return [a,a-.1*dust,a-.28*dust,.69+.3*stain,.00061*g+.0012*stain];
  });
  return {
    Enamel:[1,.06,paint], Roof:[.78,.21,oxide], Stainless:[.3,.84],
    Rubber:[.84,.01], Chassis:[.84,.36,oxide], Upholstery:[.82,0],
    Cabin:[.54,.05,null,{emissive:0x38291a,emissiveIntensity:.45}],
    Windows:[.05,0,null,{transparent:true,opacity:.62,depthWrite:false}],
    Glazing:[.07,.25],
    Headlamp:[.12,.18,null,{emissive:0xffe5b8,emissiveIntensity:cab==='front' ? 1.65 : 0}],
    Marker:[.16,.1,null,{emissive:0xdc2314,emissiveIntensity:cab==='rear' ? .8 : 0}]
  };
}

// Dimensions are in metres. Build facing +Z, turning the finished geometry
// through half a turn for the opposite driving end.
// wide: the newer front with one broad windscreen carried round the corners and low square lamps (default: the older front with two windows)
export function buildCar({ cab, wide = false }) {
  if (!['front', 'rear', 'none'].includes(cab)) {
    throw new RangeError("cab must be 'front', 'rear' or 'none'");
  }

  const green = 0x206b51, shadowGreen = 0x094332, edgeGreen = 0x247053;
  const cream = 0xf4dba7, stripe = 0xe9c779;
  const rubber = 0x141f22, black = 0x10191d, steel = 0x859291;
  const silver = 0xc2c9be, iron = 0x475154, dark = 0x2c3539;
  const roof = 0xa7b1ae, porcelain = 0xe4dfc9;
  const sides = [-1, 1], W = 1.19, L = 5.93, R = 0.26;
  const eave = 3.42, bottom = 0.87;
  const group = new THREE.Group();
  group.name = 'Tram ' + cab;
  const vec = (x, y, z) => new THREE.Vector3(x, y, z);

  // Each wall uses local horizontal, height, and outward coordinates.
  let facing = 0;
  function pt(u, y, d) {
    switch (facing) {
      case 1: return vec(d, y, -u);
      case -1: return vec(-d, y, u);
      case 2: return vec(-u, y, -d);
      default: return vec(u, y, d);
    }
  }
  const cabin=tint('Cabin',0xc7a982);
  const {tri,finish}=batches(group,coachSurfaces(cab),c=>{
    if ([green,shadowGreen,edgeGreen,cream,stripe].includes(c)) return 'Enamel';
    if ([steel,silver].includes(c)) return 'Stainless';
    if ([rubber,black].includes(c)) return 'Rubber';
    if ([roof,porcelain].includes(c)) return 'Roof';
    return 'Chassis';
  },cab);
  function quad(a,b,c,d,color) {
    tri(a,b,c,color);
    tri(a,c,d,color);
  }

  // Join two counterclockwise sections along the positive section normal.
  function join(a, b, color) {
    for (let i = 0; i < a.length; i++) {
      const j = (i + 1) % a.length;
      quad(a[i], a[j], b[j], b[i], color);
    }
  }
  function cap(loop, color, reverse = false) {
    for (let i = 2; i < loop.length; i++) {
      if (reverse) tri(loop[0], loop[i], loop[i - 1], color);
      else tri(loop[0], loop[i - 1], loop[i], color);
    }
  }
  function rect(x, y, z, w, h) {
    return [pt(x-w/2,y-h/2,z), pt(x+w/2,y-h/2,z),
            pt(x+w/2,y+h/2,z), pt(x-w/2,y+h/2,z)];
  }
  function box(x,y,z,w,h,d,color) {
    const e = Math.min(.021,.19*Math.min(w,h,d));
    const loop=(t,r) => round(x,y,w-r*2,h-r*2,2*e-r,1,(u,v)=>pt(u,v,t));
    const a=loop(z-d/2,e), b=loop(z-d/2+e,0);
    const c=loop(z+d/2-e,0), f=loop(z+d/2,e);
    cap(a,color,true);
    join(a,b,color); join(b,c,color); join(c,f,color);
    cap(f,color);
  }
  // Transport the cross section along brake hoses, springs and roof conduits.
  function tube(path,r,color,n=8) {
    let last, normals, axis;
    const closed=path[0].distanceToSquared(path.at(-1))<1e-12;
    for (let i=0;i<path.length;i++) {
      const p=path[i], next=path[i+1] || (closed?path[1]:p);
      const prev=path[i-1] || (closed?path.at(-2):p);
      const dir=next.clone().sub(prev).normalize();
      if (!axis) axis=Math.abs(dir.y)<.93 ? vec(0,1,0) : vec(1,0,0);
      const v=dir.clone().cross(axis).normalize();
      axis=v.clone().cross(dir);
      const ns=Array.from({length:n},(_,j)=>{
        const a=j*2*Math.PI/n;
        return axis.clone().multiplyScalar(Math.cos(a)).addScaledVector(v,Math.sin(a));
      });
      const ring=ns.map(a=>p.clone().addScaledVector(a,r));
      if (!last) { if (!closed) cap(ring,color,true); }
      else for (let j=0;j<n;j++) {
        const k=(j+1)%n;
        tri(last[j],last[k],ring[k],color,normals[j],normals[k],ns[k]);
        tri(last[j],ring[k],ring[j],color,normals[j],ns[k],ns[j]);
      }
      normals=ns; last=ring;
    }
    if (!closed) cap(last,color);
  }
  function bar(a, b, width, color, thickness = width) {
    const axis = b.clone().sub(a).normalize();
    const ref = Math.abs(axis.y) < 0.98 ? vec(0,1,0) : vec(0,0,1);
    const u = axis.clone().cross(ref).normalize().multiplyScalar(width/2);
    const v = axis.clone().cross(u).normalize().multiplyScalar(thickness/2);
    const ends = p => [[-1,-1],[1,-1],[1,1],[-1,1]].map(([i,j]) =>
      p.clone().addScaledVector(u,i).addScaledVector(v,j));
    const first = ends(a), last = ends(b);
    join(first,last,color); cap(first,color,true); cap(last,color);
  }

  // A sequence of [axial position, radius, colour of preceding strip].
  function turned(point, profile, n, face, back) {
    let prev;
    for (const [d,r,color] of profile) {
      const ring = Array.from({length:n}, (_,i) => {
        const t = i * 2 * Math.PI / n;
        return point(r*Math.cos(t), r*Math.sin(t), d);
      });
      if (prev) join(prev,ring,color);
      else if (back !== undefined) cap(ring,back,true);
      prev = ring;
    }
    cap(prev,face);
  }
  function round(x, y, w, h, r, n, point) {
    const loop = [];
    for (let i = 0; i < 4; i++) {
      const cx = x + (i === 0 || i === 3 ? 1 : -1) * (w/2-r);
      const cy = y + (i < 2 ? 1 : -1) * (h/2-r);
      for (let k = 0; k <= n; k++) {
        const t = (i+k/n)*Math.PI/2;
        loop.push(point(cx+r*Math.cos(t),cy+r*Math.sin(t)));
      }
    }
    return loop;
  }

  // Wall panels share edges. Each window replaces a rectangular patch of
  // wall, with a radiused opening, metal frame and a sloping rubber reveal.
  function panel(l, r, b, t, d, color) {
    quad(pt(l,b,d),pt(r,b,d),pt(r,t,d),pt(l,t,d),color);
    const back=d-.034;
    quad(pt(l,t,back),pt(r,t,back),pt(r,b,back),pt(l,b,back),cabin);
  }
  function paint(l, r, b, t, d) {
    let y = b;
    for (const [limit, color] of [[0.98,shadowGreen],[1.93,green],
        [1.97,stripe],[3.24,cream],[Infinity,green]]) {
      const top = Math.min(t,limit);
      if (top > y) panel(l,r,y,top,d,color);
      y = Math.max(y,top);
    }
  }
  function windowTile(x,y,w,h,d,margin,radius,kind) {
    const wind = kind === 'wind', sash = kind === 'sash';
    const n = wind ? 6 : 4;
    const loop = (inset, depth) => round(x,y,w-2*inset,h-2*inset,
      radius-inset+margin,n,(u,v) => pt(u,v,depth));
    const rim = loop(margin,d);
    const corners = rect(x,y,d,w,h);
    for (let i = 0; i < 4; i++) {
      const j = i*(n+1), corner = corners[(i+2)%4];
      for (let k = j; k < j+n; k++) tri(corner,rim[k+1],rim[k],wind ? green : cream);
      quad(corner,corners[(i+3)%4],rim[(j+n+1)%rim.length],rim[j+n],wind ? green : cream);
    }
    const bead = loop(margin+0.024,d+0.012);
    const seal=loop(margin+.04,d-.002);
    const glass = loop(margin+0.054,d-0.055);
    join(rim,bead,wind ? rubber : silver);
    join(bead,seal,wind ? steel : dark);
    join(seal,glass,rubber);
    cap(glass,tint('Windows',wind ? 0x344446 : 0x303e40));
    const inside = loop(margin+.048,d-.087);
    join(glass,inside,rubber);
    const inner=rect(x,y,d-.087,w,h);
    for (let i=0;i<4;i++) {
      const j=i*(n+1),corner=inner[(i+2)%4];
      for (let k=j;k<j+n;k++) tri(corner,inside[k],inside[k+1],cabin);
      quad(corner,inside[j+n],inside[(j+n+1)%inside.length],inner[(i+3)%4],cabin);
    }
    if (sash) {
      box(x,y+h*0.196,d-0.015,w-2*margin-0.07,0.036,0.033,steel);
    }
  }
  function door(x, half) {
    const a = x-half, b = x+half, d = W-0.046;
    paint(a,b,bottom,1.035,W); paint(a,b,3.255,eave,W);
    join(rect(x,2.145,W,2*half,2.22),rect(x,2.145,d,2*half-0.08,2.14),rubber);
    panel(x-0.018,x+0.018,1.075,3.215,d,rubber);
    for (const s of sides) {
      const w = half-0.058, u = x+s*(0.018+w/2);
      paint(u-w/2,u+w/2,1.075,2.105,d);
      windowTile(u,2.66,w,1.11,d,0.074,0.104,'door');
    }
    box(x,1.035,W-0.01,2*half+0.035,0.048,0.086,silver);
    box(x,0.825,1.086,2*half+0.055,0.078,0.238,iron);
    box(x,3.281,W+0.012,2*half+0.075,0.042,0.043,edgeGreen);
  }
  function sideBay(l,r,driver) {
    const x = (l+r)/2;
    paint(l,r,bottom,2.105,W);
    windowTile(x,2.669,r-l,1.128,W,driver ? 0.125 : 0.069,
      0.101,driver ? 'driver' : 'sash');
    paint(l,r,3.233,eave,W);
    if (driver) {
      for (const u of [l+0.048,r-0.048]) {
        box(u,2.141,W+0.011,0.022,2.207,0.042,shadowGreen);
      }
      box(l+0.123,1.848,W+0.012,0.034,0.22,0.044,silver);
    }
  }

  for (const s of sides) {
    facing = s;
    for (let i = 0; i < 5; i++) sideBay(-3.2+i*1.28,-3.2+(i+1)*1.28,false);
    for (const end of sides) {
      door(end*3.91,0.71);
      const a = end*4.62, b = end*(L-R);
      sideBay(Math.min(a,b),Math.max(a,b),cab !== 'none' && end === -s);
    }
  }
  facing = 0;
  const section = (y,w,l,r) => round(0,0,2*w,2*l,r,4,(x,z) => pt(x,y,-z));
  const body = y => section(y,W,L,R);
  let last = body(bottom);
  // The long flat portions of these rings are supplied by the detailed walls.
  for (const [y,c] of [[0.98,shadowGreen],[1.93,green],[1.97,stripe],
                        [3.24,cream],[eave,green]]) {
    const next = body(y);
    for (let i = 0; i < last.length; i++) {
      if (i%5===4) continue;
      const normal=p=>vec(p.x-Math.sign(p.x)*(W-R),0,p.z-Math.sign(p.z)*(L-R)).normalize();
      const a=normal(last[i]),b=normal(last[i+1]);
      const k=wide && cab!=='none' && c===cream && last[i].z>0 ? tint('Glazing',0x18232a) : c;
      tri(last[i],last[i+1],next[i+1],k,a,b,b);
      tri(last[i],next[i+1],next[i],k,a,b,a);
    }
    last = next;
  }
  cap(body(bottom),dark,true);

  function gangway() {
    const width = W-R;
    paint(-width,width,bottom,1.15,L);
    paint(-width,width,3.15,eave,L);
    for (const s of sides) {
      const x = s*(width+0.57)/2;
      paint(x-0.18,x+0.18,1.15,2.105,L);
      windowTile(x,2.6275,0.36,1.045,L,0.044,0.084,'end');
    }
    panel(-0.57,0.57,1.15,3.15,L,shadowGreen);
    let prev;
    for (const [z,w,c] of [[L,1.06],[5.98,1.2,dark],[6.025,1.065,rubber],
        [6.07,1.2,iron],[6.115,1.065,rubber],[6.16,1.2,dark],
        [6.20,1.17,rubber],[6.20,0.9,dark],[6.04,0.86,black]]) {
      const next = round(0,2.135,w,w+0.99,0.121,2,(x,y) => pt(x,y,z));
      if (prev) join(prev,next,c);
      prev = next;
    }
    cap(prev,black);
    box(0,1.015,6.027,1.29,0.086,0.274,iron);
    box(0,0.722,5.895,0.5,0.26,0.55,dark);
  }

  function drivingEnd() {
    const width = W-R;
    paint(-width,width,bottom,1.958,L);
    paint(-width,width,3.166,eave,L);
    if (wide) {
      windowTile(0,2.562,2*width,1.208,L,0.03,0.09,'wind');
      box(0,2.562,5.905,.03,1.12,.03,rubber);
      box(0,1.945,5.95,2*width,.05,.05,stripe);
    }
    for (const s of sides) {
      if (!wide) windowTile(s*width/2,2.562,width,1.208,L,0.04,0.136,'wind');
      const pivot = pt(s*0.719,1.978,5.97);
      turned((u,v,z) => pt(s*0.719+u,1.978+v,z),
        [[5.91,0.044],[6.024,0.044,rubber]],8,iron);
      bar(pivot,pt(s*0.423,2.396,5.97),0.036,black);
      bar(pt(s*0.275,2.164,6.003),pt(s*0.576,2.646,6.003),0.032,rubber);
      if (wide) {
        box(s*.69,1.36,5.955,.47,.25,.075,silver);
        box(s*.60,1.36,5.985,.2,.17,.06,tint('Headlamp',0xfff2c2));
        box(s*.80,1.36,5.985,.14,.17,.06,tint('Marker',0xc42f22));
      }
      if (!wide) turned((u,v,z) => pt(s*0.726+u,1.734+v,z),
        [[5.915,0.164],[5.982,0.164,shadowGreen],[6.016,0.13,silver],
         [6.016,0.107,iron],[6.054,0.092,porcelain]],24,tint('Headlamp',0xfff2c2));
      if (!wide) turned((u,v,z) => pt(s*0.752+u,1.305+v,z),
        [[5.914,0.088],[5.98,0.088,dark],[6.012,0.063,silver]],16,tint('Marker',0xc42f22));
      // Grab irons and short steps below the cab windows.
      tube([pt(s*.867,1.477,5.921),pt(s*.871,1.428,6.037),pt(s*.871,1.204,6.037),
            pt(s*.866,1.157,5.921)],.016,silver);
      box(s*.485,1.091,5.982,.484,.047,.141,steel);
      for (const dx of [-.066,.066]) {
        turned((a,b,d)=>pt(s*.485+dx+a,1.092+b,d),[[6.03,.015],[6.089,.015,iron]],6,silver);
      }
      box(s*.455,3.119,5.803,.715,.123,.056,tint('Cabin',0x967b54));
      // Brake lines loop down from the end beam.
      const hose = [[0.49,0.752,6.007],[0.445,0.404,6.084],
        [0.612,0.284,6.079],[0.774,0.452,5.934],[0.774,0.74,5.794]];
      const path = hose.map(([x,y,z]) => pt(s*x,y,z));
      tube(new THREE.CatmullRomCurve3(path).getPoints(20),.026,rubber);
      box(s*0.49,0.678,6.025,0.104,0.114,0.126,steel);
    }
    // Unlettered route indicator and the drip lip above it.
    box(0,3.285,5.946,0.87,0.188,0.067,shadowGreen);
    box(0,3.285,5.987,0.767,0.118,0.064,black);
    box(0,3.402,5.972,1.014,0.042,0.145,green);
    box(0,0.846,5.898,1.796,0.382,0.246,shadowGreen);
    for (let i=0; i<3; i++) box(0,0.774+i*0.093,6.041,1.866,0.041,0.182,iron);
    box(0,0.607,5.732,0.512,0.368,0.256,dark);
    box(0,0.545,5.811,0.253,0.165,0.496,dark);
    const shank = rect(0,0.545,6.014,0.404,0.235);
    const jaw = rect(0,0.545,6.20,0.404,0.235);
    const mouth = rect(-0.047,0.545,6.20,0.177,0.116);
    const socket = rect(-0.047,0.545,6.102,0.154,0.101);
    cap(shank,dark,true);
    join(shank,jaw,dark); join(jaw,mouth,steel);
    join(mouth,socket,rubber); cap(socket,black);
  }
  if (cab === 'none') gangway();
  else drivingEnd();
  facing = 2;
  gangway();
  facing = 0;
  // Longitudinal benches, rounded seat pads, handrails and cab partition.
  const fabric=tint('Upholstery',0x814e43), lining=tint('Cabin',0xe5d6b7);
  box(0,1.006,0,2.25,.132,11.61,tint('Upholstery',0x806f5c));
  box(0,3.334,0,2.258,.104,11.62,lining);
  for (const s of sides) {
    facing=s;
    tube([pt(-5.55,3.123,.661),pt(5.55,3.123,.661)],.021,silver);
    for (const u of [-2.94,-1.48,0,1.48,2.94]) {
      tube([pt(u,1.227,.62),pt(u,2.84,.62),pt(u,3.12,.661),pt(u,3.29,.71)],.018,silver);
      tube([pt(u,2.92,.62),pt(u,2.92,1.15)],.015,steel);
    }
    for (let j=-6;j<=6;j++) {
      const u=j*.458;
      box(u,1.474,.875,.447,.136,.492,fabric);
      box(u,1.811,1.037,.447,.524,.123,fabric);
      if (j%2===0) {
        const x=u+.08;
        tube([pt(x,3.13,.661),pt(x,2.966,.661)],.017,rubber,6);
        tube(Array.from({length:13},(_,k)=>pt(x+.071*Math.sin(k*Math.PI/6),
          2.9+.071*Math.cos(k*Math.PI/6),.661)),.012,lining,6);
      }
    }
    box(0,1.253,.926,5.93,.319,.38,cabin);
    for (const u of [-3.91,3.91]) {
      for (const k of sides) {
        const mid=u+k*.343;
        // Raised rim and recessed kick panel on each sliding leaf.
        for (const [y,h,c] of [[1.795,.25,green],[1.242,.203,green]]) {
          const frame=(inset,z)=>round(mid,y,.503-2*inset,h-2*inset,.064-inset,3,
                                         (x,v)=>pt(x,v,z));
          const lip=frame(.015,1.192);
          join(frame(0,1.133),lip,c);
          join(lip,frame(.042,1.144),c);
        }
        for (const y of [1.101,2.068,3.169])
          turned((a,b,d)=>pt(mid+k*.242+a,y+b,d),[[1.129,.015],[1.178,.015,iron]],6,silver);
        tube([pt(u+k*.081,1.61,1.145),pt(u+k*.081,1.64,1.203),
              pt(u+k*.081,1.91,1.203),pt(u+k*.081,1.94,1.145)],.014,silver);
      }
    }
    for (let j=-2;j<=2;j++) {
      const u=j*1.28;
      box(u,2.096,1.191,1.257,.035,.066,silver);
    }
    for (const u of [-1.92,-.64,.64,1.92]) {
      // Seamed sheet joints, with a formed lip between adjacent panels.
      box(u,1.218,1.194,.014,.51,.061,green);
      box(u,1.70,1.194,.014,.44,.061,green);
      box(u,2.60,1.194,.014,1.22,.061,cream);
    }
    box(0,3.392,1.189,11.305,.045,.071,shadowGreen);
    box(0,.929,1.184,11.298,.038,.077,edgeGreen);
  }
  facing=0;
  if (cab!=='none') {
    box(0,1.544,5.484,2.115,.72,.539,dark);
    box(0,1.936,5.49,2.087,.074,.545,rubber);
    for (const x of [-.74,-.46,.33,.56]) {
      box(x,2.036,5.586,.199,.178,.258,dark);
      tube([pt(x,2.031,5.433),pt(x,2.134,5.312)],.023,iron);
    }
    tube([pt(-.84,2.03,5.378),pt(-.84,2.233,5.275)],.02,steel);
    box(-.841,2.233,5.275,.192,.061,.073,rubber);
    box(0,1.574,4.684,2.31,1.015,.065,cabin);
    for (const x of [-.968,0,.968]) box(x,2.681,4.684,.161,1.21,.064,cabin);
    box(.574,1.918,4.892,.441,.664,.095,tint('Upholstery',0x595550));
  }


  // Continuous cambered roof, rolled over at both ends.
  let course = body(eave);
  for (const [y,w,l,r,c] of [
    [3.42,1.225,5.968,0.296,shadowGreen],[3.486,1.225,5.968,0.296,green],
    [3.505,1.171,5.916,0.26,steel],[3.586,1.098,5.867,0.242,steel],
    [3.659,0.928,5.789,0.201,roof],[3.712,0.683,5.7,0.16,roof],
    [3.742,0.375,5.587,0.115,roof],[3.75,0.124,5.486,0.075,roof]]) {
    const next = section(y,w,l,r);
    join(course,next,c);
    course = next;
  }
  cap(course,roof);

  // Packaged cooler with two fan wells, louvred side intakes and a service hatch.
  const ac = cab === 'front' ? 0.54 : 0;
  const casing = (y,w,l) => round(0,-ac,w,l,0.116,2,(x,z) => pt(x,y,-z));
  let base = casing(3.645,1.448,3.65);
  for (const [y,w,l,c] of [[3.815,1.448,3.65,iron],[3.861,1.612,3.823,steel],
                            [4.074,1.612,3.823,silver],[4.153,1.47,3.68,porcelain]]) {
    const next = casing(y,w,l);
    join(base,next,c);
    base = next;
  }
  cap(base,tint('Roof',0xc5c5bb));
  for (const s of sides) {
    const z = ac+s*1.025;
    // Riveted fan guards, outlet duct seams and transverse support ribs.
    for (let i=0;i<12;i++) {
      const a=i*Math.PI/6;
      const x=.496*Math.cos(a),dz=.496*Math.sin(a);
      tube([pt(x,4.194,z+dz),pt(x,4.256,z+dz)],.016,iron,6);
    }
    for (const sign of sides) {
      const x=.674*sign;
      box(x,4.158,z,.056,.066,1.548,tint('Roof',0x93978e));
      for (const dz of [-.714,0,.714])
        box(x,4.199,z+dz,.089,.036,.077,steel);
    }
    for (const dx of [-.31,-.157,.157,.31]) {
      const len=Math.sqrt(.467**2-dx**2);
      tube([pt(dx,4.265,z-len),pt(dx,4.265,z+len)],.012,iron,6);
    }
    box(0,4.158,ac+s*1.672,1.316,.069,.048,tint('Roof',0x93978e));
    turned((u,v,y) => pt(u,y,z-v),
      [[4.139,0.532],[4.223,0.532,steel],[4.223,0.465,porcelain],
       [4.185,0.465,iron]],20,dark);
    for (let j=-8; j<=8; j++) {
      const dz = j*.051;
      box(0,4.231,z+dz,2*Math.sqrt(0.465**2-dz**2),0.029,0.013,steel);
    }
    turned((u,v,y) => pt(u,y,z-v),[[4.164,0.145],[4.303,0.145,iron]],12,steel);
    facing = s;
    for (const k of sides) {
      const x = -s*ac+k*0.905;
      box(x,3.965,0.811,1.44,0.192,0.059,iron);
      for (let i=-2;i<=2;i++) box(x,3.965+i*.037,.858,1.365,.014,.06,silver);
      for (const dx of [-.71,0,.71]) box(x+dx,3.965,.891,.019,.196,.034,steel);
    }
    facing = 0;
    for (const w of [.867,.933]) {
      tube([pt(s*.56,3.717,-5.23),pt(s*w,3.746,-4.94),
        pt(s*w,3.746,4.93),pt(s*.56,3.717,5.29)],.024,w>.9 ? iron : steel);
    }
    for (const z0 of [-4.47,-2.05,2.05,4.47]) box(s*0.889,3.679,z0,0.134,0.098,0.143,iron);
  }
  box(0,4.177,ac,1.224,0.079,0.618,roof);
  for (const s of sides) {
    box(0,3.772,4.381+s*0.32,1.085,0.15,0.415,steel);
    for (let k=-1; k<=1; k++) box(0,3.853,4.381+s*0.32+k*0.107,0.954,0.067,0.053,silver);
  }
  // Battery junctions, conduit elbows and straps outboard of the cooling unit.
  for (const sign of sides) {
    for (let j=-4;j<=4;j++) {
      const z=j*1.018;
      box(sign*.902,3.731,z,.16,.113,.051,tint('Roof',0x888c86));
    }
    const x=sign*.652;
    box(x,3.77,3.127,.264,.193,.474,tint('Roof',0x999a8e));
    box(x,3.877,3.127,.287,.058,.49,tint('Roof',0xb7b5a9));
    tube([pt(x,3.79,3.11),pt(x,3.799,2.744),pt(x*.52,3.791,2.622),
          pt(x*.52,3.791,1.78)],.026,iron);
    tube([pt(x,3.79,3.257),pt(x,3.794,3.574),pt(x*.54,3.79,3.916)],.017,rubber);
    for (const y of [3.91,3.996,4.07]) {
      for (const dz of [-1.778,-.03,1.778])
        box(sign*.805,y,ac+dz,.081,.042,.081,steel);
    }
  }
  for (const z of [-5.224,-2.58,2.643,5.21]) {
    tube([pt(-.841,3.685,z),pt(-.668,3.729,z),pt(-.36,3.756,z),
      pt(0,3.767,z),pt(.36,3.756,z),pt(.668,3.729,z),pt(.841,3.685,z)],.014,steel);
  }
  if (cab === 'front') {
    const z = -3.408;
    tube([pt(.421,3.95,z-.584),pt(.653,3.94,z-.73),pt(.745,3.862,z-.47),
          pt(.74,3.81,-1.35)],.025,rubber);
    for (const s of sides) {
      for (const t of sides) {
        turned((u,v,y) => pt(s*0.421+u,y,z+t*0.584-v),
          [[3.704,0.12],[3.828,0.12,iron],[3.864,0.082,porcelain],
           [3.917,0.117,porcelain],[3.963,0.075,porcelain]],8,steel);
      }
      box(s*0.421,3.993,z,0.103,0.109,1.505,dark);
      box(0,4.074,z+s*0.278,1.062,0.102,0.107,iron);
      box(0,4.597,z+s*1.079,0.805,0.077,0.093,iron);
      for (const t of sides) {
        const elbow = pt(t*0.355,4.597,z+s*1.079);
        tube([pt(t*.421,4.076,z+s*.278),elbow],.032,dark);
        tube([pt(t*.32,4.076,z+s*.278),pt(t*.259,4.48,z+s*.87)],.015,steel);
        tube([elbow.clone().add(vec(-.064,0,0)),elbow.clone().add(vec(.064,0,0))],.062,steel,12);
        tube([elbow,pt(t*.204,5.171,z+s*.071)],.024,iron);
      }
      box(s*0.204,5.156,z,0.072,0.074,0.485,dark);
      // Contact strip with turned-down horns, swept across the car.
      let prev;
      for (const [x,y] of [[-1.018,5.038],[-0.774,5.217],[0.774,5.217],[1.018,5.038]]) {
        const strip = [[1,-1],[-1,-1],[-1,1],[1,1]].map(([i,j]) =>
          pt(x,y+j*0.03,z+s*0.165+i*0.04));
        if (prev) join(prev,strip,iron);
        else cap(strip,iron,true);
        prev = strip;
      }
      cap(prev,iron);
    }
  }


  // Chassis and transverse equipment cases.
  box(0,0.819,0,1.895,0.254,11.61,dark);
  box(0,0.627,0,0.981,0.284,5.108,black);
  for (const s of sides) {
    facing = s;
    for (const [u,w,h,c] of [[-1.77,1.444,0.49,iron],[-0.235,1.383,0.55,dark],
                              [1.363,1.445,0.47,iron]]) {
      box(u,0.727-h/2,0.744,w,h,0.588,c);
      if (u === -0.235) {
        for (let i=0;i<5;i++) box(u,0.291+i*0.081,1.047,w-0.145,0.036,0.063,iron);
      } else {
        for (const k of sides) box(u+k*w*0.338,0.727-h/2,1.047,0.061,h-0.064,0.068,steel);
      }
    }
  }
  facing = 0;
  for (const center of [-3.893,3.893]) {
    for (const s of sides) {
      facing=s;
      const offset=-s*center;
      for (const k of sides) {
        const x=offset+k*.769;
        for (let j=0;j<5;j++) {
          const a=2*Math.PI*j/5;
          const u=x+.067*Math.cos(a),v=.36+.067*Math.sin(a);
          tube([pt(u,v,1.001),pt(u,v,1.059)],.015,steel,6);
        }
        tube([pt(x,.48,.94),pt(x+k*.374,.526,.93),pt(x+k*.446,.68,.854)],.023,rubber);
      }
      tube([pt(offset-.58,.68,.988),pt(offset+.58,.68,.988)],.032,dark);
    }
    facing=0;
    box(0,0.579,center,1.617,0.287,1.012,dark);
    for (const k of sides) {
      const z = center+k*0.769;
      box(0,0.358,z,1.36,0.128,0.128,iron);
      for (const s of sides) {
        facing = s;
        const u = -s*z;
        const wheel = (a,b,d) => pt(u+a,0.36+b,d);
        turned(wheel,[[0.462,0.36],[0.623,0.36,steel],[0.623,0.31,iron],
          [0.586,0.265,dark],[0.586,0.144,black],[0.724,0.144,iron]],32,dark,dark);
        box(u,0.386,0.807,0.361,0.334,0.291,dark);
        turned(wheel,[[0.882,0.113],[0.991,0.113,iron],[1.024,0.081,steel]],10,iron);
        facing = 0;
      }
    }
    for (const s of sides) {
      facing = s;
      const u = -s*center;
      box(u,0.444,0.796,1.58,0.118,0.185,iron);
      box(u,0.618,0.827,1.116,0.137,0.263,iron);
      box(u,0.3,0.886,0.905,0.094,0.253,dark);
      for (const k of sides) {
        const x = u+k*0.286;
        box(x,0.46,0.894,0.174,0.307,0.069,black);
        const coil=Array.from({length:65},(_,i)=>pt(x+.094*Math.cos(i*Math.PI/8),
          .344+.225*i/64,.993+.094*Math.sin(i*Math.PI/8)));
        tube(coil,.019,tint('Chassis',0x86837b),6);
        tube([pt(x,.303,.993),pt(x,.357,.993)],.13,iron,12);
        tube([pt(x,.557,.993),pt(x,.608,.993)],.13,iron,12);
      }
    }
    facing = 0;
  }
  finish();
  return group;
}
