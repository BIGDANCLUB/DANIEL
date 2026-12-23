import * as THREE from 'three';

// Horizontal coordinates throughout are [east, south]. The host owns the datum.
const railXZ = [
  [-52.6,-6.7], [-44.9,-6.2], [-37.2,-5.6], [-29.5,-4.4], [-21.9,-3.3],
  [-14.2,-2.1], [-6.5,-0.9], [1.1,0.2], [8.8,1.4], [16.5,2.5],
  [24.1,3.6], [31.8,4.6], [39.5,5.7], [47.1,6.8], [54.8,7.9]
];
const theta = Math.atan(0.15);
const C = Math.cos(theta), S = Math.sin(theta);
const deckCenter = [1.58, 0.36];
const halfLength = 3.9, halfWidth = 1.8;
function deckPoint(u, v) {
  return [deckCenter[0] + C*u - S*v, deckCenter[1] + S*u + C*v];
}

export const CROSSING_INFO = {
  // length along rail, width across rail, angle from +x towards +z
  deck: {
    center: deckCenter.slice(), length: 2*halfLength, width: 2*halfWidth, angleRad: theta,
    corners: [
      deckPoint(-halfLength,-halfWidth), deckPoint(halfLength,-halfWidth),
      deckPoint(halfLength,halfWidth), deckPoint(-halfLength,halfWidth)
    ]
  },
  parkOutline: [
    [-30.7,-12.8], [-30.3,-21.6], [-29.3,-25.8], [-16.2,-24.8],
    [-10.8,-24.2], [-4.5,-23.6], [-3.9,-11.2], [-15.2,-10.7], [-25.1,-12.2]
  ]
};

const V = (x,y,z) => new THREE.Vector3(x,y,z);
const up = V(0,1,0), east = V(1,0,0);
const move = (p,axis,d) => p.clone().addScaledVector(axis,d);
const mix = (p,q,t) => p.clone().lerp(q,t);
const sides = [-1,1];
const ink = 0x222329, yellow = 0xffbd19, white = 0xf9f6e9, iron = 0x555458;
const cement = 0xa6a29a, zinc = 0xb8bdbc, cable = 0x343437;

// Offset adjacent sections to their common mitre, including at survey vertices.
function route(points, step) {
  const dirs = points.slice(1).map(([x,z],i) => {
    const dx = x-points[i][0], dz = z-points[i][1], len = Math.hypot(dx,dz);
    return { x: dx/len, z: dz/len, len };
  });
  const stations = [];
  points.forEach(([x,z],i) => {
    const a = dirs[i-1] || dirs[0], b = dirs[i] || a;
    const d = 1 + a.x*b.x + a.z*b.z;
    stations.push({ x, z, nx: -(a.z+b.z)/d, nz: (a.x+b.x)/d });
    if (!dirs[i]) return;
    const n = Math.ceil(b.len/step);
    for (let j=1; j<n; j++) {
      const s = b.len*j/n;
      stations.push({ x: x+b.x*s, z: z+b.z*s, nx: -b.z, nz: b.x });
    }
  });
  return stations;
}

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
function batches(group,styles,classify) {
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
      if (kind==='Crossing') {
        const x=p.x-deckCenter[0],z=p.z-deckCenter[1];
        part.uv.push(.5+(x*C+z*S)/w,.5+(x*S-z*C)/h);
      } else if (kind==='Timber' && top) {
        const v=p.z*C-p.x*S;
        part.uv.push((p.x*C+p.z*S)/w,-v/h);
      } else if (top) part.uv.push(p.x/w,-p.z/h);
      else part.uv.push((side ? -p.z : p.x)/w,p.y/h);
    }
    put(a,na); put(b,nb); put(c,nc);
  }
  function finish() {
    for (const [name,part] of parts) {
      const g=new THREE.BufferGeometry();
      for (const key of ['position','color','normal','uv'])
        g.setAttribute(key,new THREE.Float32BufferAttribute(part[key],key==='uv'?2:3));
      const mesh=new THREE.Mesh(g,part.material);
      mesh.name=name;
      mesh.castShadow=!part.material.transparent;
      mesh.receiveShadow=true;
      group.add(mesh);
    }
  }
  return {tri,finish};
}

// The two closest jittered sites give each fragment a fracture edge. The
// site hash controls both the mineral colour and the tilt of the fracture.
function ballast(u,v,g) {
  const count=58;
  const x=u*count+.53*noise(u,v,29)+.19*noise(u,v,88);
  const y=v*count+.55*noise(u,v,27)+.21*noise(u,v,79);
  let near=9,second=9,id,dx,dy;
  for (let j=Math.floor(y)-1;j<=Math.floor(y)+1;j++)
    for (let i=Math.floor(x)-1;i<=Math.floor(x)+1;i++) {
      const a=(i+count)%count,b=(j+count)%count;
      const p=x-i-.12-.76*hash(a,b),q=y-j-.12-.76*hash(b+75,a);
      const d=p*p+q*q;
      if (d<near) {
        second=near; near=d; id=hash(a+97,b); dx=p; dy=q;
      } else if (d<second) second=d;
    }
  const edge=clamp((Math.sqrt(second)-Math.sqrt(near))*4.7);
  const vein=noise(u,v,183);
  const base=122+71*id+25*g+20*vein-33*(1-edge);
  const rise=.013*edge+.009*id+.008*(dx*(id-.5)-dy*(vein-.5))+.0016*g;
  return [base+9,base,base-10+15*id,.79+.21*g,rise];
}
function trackSurfaces() {
  const gravel=surface('gravel',768,768,3.8,3.8,100,ballast);
  const ties=surface('ties',512,512,2.6,2.6,118,(u,v,g)=>{
    const fibre=noise(u,v,186,7),split=clamp((fibre-.73)*5);
    const patina=noise(u,v,24,5);
    const a=136+44*patina+44*fibre-53*split+25*(g-.5);
    return [a+9,a,a-8,.74+.18*g,.002*fibre-.003*split+.001*g];
  });
  const concrete=surface('cement',512,512,4.6,4.6,126,(u,v,g)=>{
    const pores=noise(u,v,162), stain=noise(u,v,6);
    const a=205+36*(stain-.5)+23*(g-.5)-44*noise(u,v,75,4)**4-49*clamp((pores-.71)*4);
    return [a+3,a+1,a-3,.71+.28*g,.0022*pores+.001*g];
  });
  const weather=surface('metal',256,256,2.4,2.4,151,(u,v,g)=>{
    const corrosion=noise(u,v,14)*noise(u,v,75,6);
    const a=226-68*corrosion+14*(g-.5);
    return [a+7*corrosion,a,a-13*corrosion,.76+.22*corrosion,.00044*g+.001*corrosion];
  });
  const markings=surface('markings',512,512,4,4,92,(u,v,g)=>{
    const wear=noise(u,v,7)*.54+noise(u,v,62)*.32+.14*g;
    const a=223-98*clamp((wear-.59)*4)-26*(1-g)-20*wear;
    return [a,a,a,.78+.2*g,.0013*g];
  });
  const deck=surface('deck',1024,512,8,4,59,(u,v,g)=>{
    const grit=noise(u,v,178,86);
    const stain=noise(u,v,21,12)*.4+.35*noise(u,v,9,4)+.25*grit;
    const rut=Math.pow(.5+.5*Math.cos((u-.085)*Math.PI*8),5);
    const chip=clamp(10*(stain+.13*g+.14*rut-.774));
    const a=224-44*stain-28*rut+26*(g-.5);
    const steel=102+39*grit+12*g;
    const worn=c=>c*(1-chip)+steel*chip;
    return [worn(a*.96),worn(a*.62+6*grit),worn(a*.27+12*grit),.67+.24*g,.0018*g-.002*chip+.002*grit];
  });
  return {
    Ballast:[1,0,gravel], Timber:[1,0,ties], Concrete:[1,0,concrete],
    Enamel:[.52,.06,weather], Iron:[.78,.45,weather], Galvanized:[.51,.64,weather],
    Running:[.235,.91], Road:[1,0,markings], Crossing:[1,0,deck],
    Stone:[.88,0], Insulator:[.24,0], Cable:[.79,.02],
    Lens:[.13,0,null,{emissive:0x520508,emissiveIntensity:.24}]
  };
}

// closed: booms lowered across the road and the red lamps lit (a train is near)
export function buildCrossing(groundAt = () => 0, closed = false) {
  const group = new THREE.Group();
  group.name = 'Kamakura-Koko-Mae level crossing';
  const {tri,finish}=batches(group,trackSurfaces(),c=>{
    if ([ink,yellow,0xeaa714,0xe85332].includes(c)) return 'Enamel';
    if ([iron,0x403b38].includes(c)) return 'Iron';
    if (c===cable) return 'Cable';
    if (c===0xc8d0c4) return 'Insulator';
    if ([cement,0x989794,0x93908a,0xbcb9ae,0xc4c0b2,0x938e85,0x96938c,0xcac6b9].includes(c))
      return 'Concrete';
    return 'Galvanized';
  });
  function quad(a,b,c,d,color) {
    tri(a,b,c,color); tri(a,c,d,color);
  }
  const at = (x,z,h=0) => V(x,groundAt(x,z)+h,z);
  function offset({x,z,nx,nz},w,h) {
    return at(x+nx*w,z+nz*w,h);
  }

  // Rings wind toward the end of a sweep. Only the two free ends get caps.
  function skin(a,b,color) {
    for (let j=0; j<a.length; j++) {
      const k = (j+1)%a.length;
      quad(a[j],a[k],b[k],b[j],Array.isArray(color) ? color[j] : color);
    }
  }
  function cap(ring,color,reverse) {
    for (let k=2; k<ring.length; k++) {
      if (reverse) tri(ring[0],ring[k],ring[k-1],color);
      else tri(ring[0],ring[k-1],ring[k],color);
    }
  }
  function solid(rings,color) {
    cap(rings[0],color,true);
    for (let i=1; i<rings.length; i++) skin(rings[i-1],rings[i],color);
    cap(rings[rings.length-1],color,false);
  }
  function strip(path,w1,w2,h1,h2,color) {
    solid(path.map(p => [offset(p,w1,h1),offset(p,w1,h2),
                         offset(p,w2,h2),offset(p,w2,h1)]),color);
  }

  // For concave profiles, triangulate the two identical end sections once.
  function profiled(path,section,colors,endColor) {
    const rings = path.map(p => section.map(([w,h])=>offset(p,w,h)));
    for (let i=1;i<rings.length;i++) skin(rings[i-1],rings[i],colors);
    const contour = section.map(([w,h])=>new THREE.Vector2(h,w));
    const first = rings[0], last = rings.at(-1);
    for (const [a,b,c] of THREE.ShapeUtils.triangulateShape(contour,[])) {
      tri(first[c],first[b],first[a],endColor);
      tri(last[a],last[b],last[c],endColor);
    }
  }

  function rod(a,b,r,color,n=8,tip=r) {
    const axis=b.clone().sub(a).normalize();
    const u=axis.clone().cross(Math.abs(axis.y)>.95 ? east : up).normalize();
    const v=axis.clone().cross(u);
    const radial=Array.from({length:n},(_,j)=>{
      const t=j*2*Math.PI/n;
      return u.clone().multiplyScalar(Math.cos(t)).addScaledVector(v,Math.sin(t));
    });
    const normal=radial.map(p=>move(p,axis,(r-tip)/a.distanceTo(b)).normalize());
    const ring=t=>radial.map(p=>move(mix(a,b,t),p,r+(tip-r)*t));
    const bands=Array.isArray(color)?color:[color];
    let prev=ring(0);
    cap(prev,bands[0],true);
    bands.forEach((col,i)=>{
      const next=ring((i+1)/bands.length);
      for (let j=0;j<n;j++) {
        const k=(j+1)%n;
        tri(prev[j],prev[k],next[k],col,normal[j],normal[k],normal[k]);
        tri(prev[j],next[k],next[j],col,normal[j],normal[k],normal[j]);
      }
      prev=next;
    });
    cap(prev,bands.at(-1),false);
  }
  function beam(a,b,width,depth,color,normal=up) {
    const axis=b.clone().sub(a).normalize();
    const u=normal.clone().cross(axis).normalize(),v=axis.clone().cross(u);
    const e=Math.min(.024,width*.16,depth*.16,a.distanceTo(b)*.16);
    function ring(p,inset=0) {
      const w=width/2-inset,h=depth/2-inset,r=e*1.75-inset;
      return [[-w+r,-h],[w-r,-h],[w,-h+r],[w,h-r],[w-r,h],[-w+r,h],
        [-w,h-r],[-w,-h+r]].map(([x,y])=>move(p,u,x).addScaledVector(v,y));
    }
    const bands=Array.isArray(color)?color:[color];
    const start=ring(a,e),end=ring(b,e);
    let prev=ring(move(a,axis,e));
    cap(start,bands[0],true); skin(start,prev,bands[0]);
    bands.forEach((col,i)=>{
      const next=ring(i===bands.length-1 ? move(b,axis,-e) : mix(a,b,(i+1)/bands.length));
      skin(prev,next,col);
      prev=next;
    });
    skin(prev,end,bands.at(-1)); cap(end,bands.at(-1),false);
  }
  const stripes = n => Array.from({length:n},(_,i) => i%2 ? ink : yellow);

  function railZ(x) {
    const i = railXZ.findIndex(p => p[0]>=x);
    const [x0,z0] = railXZ[i-1], [x1,z1] = railXZ[i];
    return z0+(z1-z0)*(x-x0)/(x1-x0);
  }
  const track = [[-50,railZ(-50)], ...railXZ.slice(1,-1), [50,railZ(50)]];
  const railPath = route(track,1.1);
  const deckU = (x,z) => (x-deckCenter[0])*C + (z-deckCenter[1])*S;
  const headOffset = (1.067 + .07)/2; // gauge is between the inside faces

  // Graded shoulders and a mottled stone crown. Deterministic even if
  // several copies of the model are built in the same process.
  const rock = [0x756b62,0x877b72,0x776f6c,0x6c635e,0x83796f,0x7f736b].map(c=>tint('Ballast',c));
  let seed = 381;
  function random() {
    seed = (Math.imul(seed,1664525)+1013904223)>>>0;
    return seed/4294967296;
  }
  let previous;
  const bed = route(track,.39);
  bed.forEach((p,i) => {
    const row = [-1.66,-1.22,-.85,-.42,0,.42,.85,1.22,1.66].map((w,k) => {
      const edge = k===0 || k===8;
      const shift = i===0 || i===bed.length-1 ? 0 : (random()-.5)*.215;
      const stone = { ...p, x:p.x+p.nz*shift, z:p.z-p.nx*shift };
      const spread=edge && i!==0 && i!==bed.length-1 ? .257 : .16;
      return offset(stone,w+(random()-.5)*spread,edge ? -.04 : .077+random()*.022);
    });
    row.push(at(row[8].x,row[8].z,-.155),at(row[0].x,row[0].z,-.155));
    if (previous) {
      const stone = () => rock[Math.floor(random()*rock.length)];
      for (let j=0; j<8; j++) {
        tri(previous[j],previous[j+1],row[j+1],stone());
        tri(previous[j],row[j+1],row[j],stone());
      }
      for (let j=8;j<row.length;j++) {
        const k = (j+1)%row.length;
        quad(previous[j],previous[k],row[k],row[j],rock[3]);
      }
    }
    if (i===0 || i===bed.length-1) {
      const contour = row.map(v => new THREE.Vector2(v.y,(v.x-p.x)*p.nx+(v.z-p.z)*p.nz));
      for (const [a,b,c] of THREE.ShapeUtils.triangulateShape(contour,[])) {
        if (i===0) tri(row[c],row[b],row[a],rock[3]);
        else tri(row[a],row[b],row[c],rock[3]);
      }
    }
    previous = row;
  });

  // Coarse chips around the approaches. Thin the scatter with distance.
  // Each stone is closed, with tilted upper facets and a buried vertex.
  const minerals=[0x74675b,0x645d59,0x948678,0x7b7770,0x565451,0x968c84,0x87746b];
  for (let i=0;i<9820;i++) {
    const side=random()<.5?-1:1;
    const x=1.58+side*(4.01+Math.pow(random(),1.65)*19);
    const z=railZ(x),w=(random()-.5)*3.52;
    if (Math.abs(Math.abs(w)-headOffset)<.09) continue;
    const dx=x+49.74;
    if (Math.abs(w)<1.08 && Math.abs(dx-.617*Math.round(dx/.617))<.123) continue;
    const p=at(x-S*w,z+C*w,Math.max(.004,.085-.28*Math.max(0,Math.abs(w)-1.22)));
    const r=.02+.037*random(),angle=random()*Math.PI;
    const stone=tint('Stone',minerals[Math.floor(random()*minerals.length)]);
    const rim=Array.from({length:5},(_,j)=>{
      const t=angle+(j+random()*.45)*Math.PI*.4;
      return p.clone().add(V(r*Math.cos(t),r*(random()-.36)*.44,r*Math.sin(t)*.86));
    });
    const top=p.clone().add(V(r*(random()-.5),r*(.38+.45*random()),r*(random()-.5)));
    const base=move(p,up,-r*.77);
    for (let j=0;j<5;j++) {
      const q=rim[(j+1)%5];
      tri(rim[j],top,q,stone); tri(rim[j],q,base,stone);
    }
  }

  const timber = [0x51433b,0x625147,0x675346,0x574940];
  for (let x=-49.74; x<49.9; x+=.617) {
    const z = railZ(x);
    if (Math.abs(deckU(x,z)) < halfLength+.15) continue;
    const tie = route([[x-.115,railZ(x-.115)],[x+.115,railZ(x+.115)]],1);
    const timberColor=tint('Timber',timber[Math.floor(random()*4)]);
    const color=random()<.19 ? tint('Concrete',0x979085) : timberColor;
    const sleeper=tie.map((p,j)=>{
      const edge=j?1:-1;
      const inner={...p,x:p.x-edge*.013*p.nz,z:p.z+edge*.013*p.nx};
      const row=(q,h)=>[offset(q,-1.075,.045),offset(q,-1.075,h-.014),
        offset(q,-1.058,h),offset(q,1.058,h),offset(q,1.075,h-.014),offset(q,1.075,.045)];
      return j ? [row(inner,.145),row(p,.132)] : [row(p,.132),row(inner,.145)];
    });
    solid(sleeper.flat(),color);
    const plate = route([[x-.079,railZ(x-.079)],[x+.079,railZ(x+.079)]],1);
    for (const side of sides) {
      const w = side*headOffset;
      strip(plate,w-.145,w+.145,.111,.18,0x403b38);
      for (const k of sides) {
        const q={x,z,nx:tie[0].nx,nz:tie[0].nz};
        rod(offset(q,w+k*.103,.157),offset(q,w+k*.103,.224),.031,iron,6);
      }
    }
  }
  // Rolled steel section, rusty flanks and a polished running surface.
  const profile = [
    [-.069,.165],[-.069,.196],[-.013,.21],[-.013,.267],[-.028,.274],[-.035,.282],[-.035,.313],
    [.035,.313],[.035,.282],[.028,.274],[.013,.267],[.013,.21],[.069,.196],[.069,.165]
  ];
  const railColors = [0x594039,0x825741,0x644537,0x48362e,0x977766,0x977260,0xd2d1c9,0x977260,
                      0x977766,0x48362e,0x644537,0x825741,0x594039,0x48362e].map((c,i)=>
    tint(i===6 ? 'Running' : 'Iron',c));
  for (const side of sides) {
    const section = profile.map(([w,h]) => [side*headOffset+w,h]);
    profiled(railPath,section,railColors,iron);
  }

  // Solve for the track in deck coordinates. The centreline changes heading
  // slightly inside the rectangle, so the flange gaps follow that bend too.
  function trackV(u) {
    let v = 0;
    for (let i=0;i<4;i++) {
      const [x,z] = deckPoint(u,v);
      v += (railZ(x)-z)*C;
    }
    return v;
  }
  const dp = (u,v,h) => at(...deckPoint(u,v),h);
  // Independent panels, with bevels at the wheel paths and open joints.
  const panelColors=[0xd0ccc0,0xc7c4be,0xc3c0bc,0xcecdc6,0xbfbbb4];
  const stations=Array.from({length:13},(_,i)=>halfLength*(i/6-1));
  solid(stations.map(s=>[dp(s*.986,-1.23,.04),dp(s*.986,-1.23,.17),
    dp(s*.986,1.23,.17),dp(s*.986,1.23,.04)]),tint('Iron',0x453c33));
  for (const band of [-1,0,1]) for (let i=1;i<stations.length;i++) {
    const l=stations[i-1]+(i===1?0:.009),r=stations[i]-(i===12?0:.009);
    const panel=tint('Crossing',panelColors[Math.floor(random()*5)]);
    const edge=tint('Crossing',0xd1ceca),dark=tint('Iron',0x746250);
    function row(u,drop) {
      const v=trackV(u);
      const a=band<0 ? -halfWidth : v+(band===0 ? -.446 : .635);
      const b=band>0 ? halfWidth : v+(band===0 ? .446 : -.635);
      const h=.303-drop;
      const section=band===0 ? [[a,.12],[a,.283],[a+.019,h],[b-.019,h],[b,.283],[b,.12]] :
        band<0 ? [[a,.005],[a+.01,.045],[a+.7,h],[b-.019,h],[b,.283],[b,.12],[a+.7,.12]] :
                 [[a,.12],[a,.283],[a+.019,h],[b-.7,h],[b-.01,.045],[b,.005],[b-.7,.12]];
      return section.map(([w,y])=>dp(u,w,y));
    }
    const rings=[row(l,.014),row(l+.016,0),row(r-.016,0),row(r,.014)];
    const colors=band===0 ? [dark,edge,panel,edge,dark,dark] :
      band<0 ? [dark,edge,panel,edge,dark,dark,dark] : [dark,edge,panel,edge,dark,dark,dark];
    for (let j=1;j<4;j++) skin(rings[j-1],rings[j],colors);
    for (const k of [0,3]) {
      const ring=rings[k],shape=ring.map(p=>new THREE.Vector2(p.y,-S*p.x+C*p.z));
      for (const [a,b,c] of THREE.ShapeUtils.triangulateShape(shape,[]))
        tri(ring[a],ring[k?b:c],ring[k?c:b],dark);
    }
    for (const u of [l+.087,r-.087]) for (const side of (band?[band]:sides)) {
      const w=trackV(u)+side*(band ? .792 : .33);
      rod(dp(u,w,.277),dp(u,w,.31),.027,iron,6,.018);
    }
  }

  // Each signal faces its own approach. The hinges sit outboard of the
  // crossing, with the raised booms tipped slightly towards the roadway.
  const along = V(C,0,S), across = V(-S,0,C);
  for (const face of sides) {
    const front = across.clone().multiplyScalar(face);
    for (const side of sides) {
      const u = side<0 ? (face<0 ? -5.42 : -5.53) : 4.42;
      const base = dp(u,face*2.19-.10,0);
      const p = (w,h,d=0) => move(base,along,w).addScaledVector(up,h).addScaledVector(front,d);
      const box = (w,h,d,len,height,depth,col) =>
        beam(p(w-len/2,h,d),p(w+len/2,h,d),height,depth,col,front);
      // As on the real crossing: one signal per approach, on the driver's left, with its two lamps one above the other.
      if (side === -face) {
      box(0,.098,0,.49,.424,.5,cement);
      rod(p(0,.27),p(0,3.95),.092,stripes(13),8);
      rod(p(0,.32),p(0,.6),.137,ink);
      rod(p(0,3.91),p(0,4.09),.134,iron);
      // Crossbuck, with dark bands on the four tips and a centre boss.
      for (const diag of sides) {
        const d = .135 + diag*.041;
        beam(p(-.59,3.57-diag*.47,d),p(.59,3.57+diag*.47,d),
             .17,.061,[yellow,ink,yellow,yellow,yellow,ink,yellow],front);
      }
      rod(p(0,3.57,.2),p(0,3.57,.255),.095,ink);
      for (const k of sides) for (const j of sides) {
        const w=.475*k,h=3.57+j*.375;
        const depth=.135+j*k*.041;
        rod(p(w,h,depth),p(w,h,depth+.066),.017,zinc,6);
      }
      box(0,2.60,.085,.1,1.0,.116,iron);
      box(0,1.86,.13,.66,.27,.1,ink);
      for (const lamp of sides) {
        const LY = 2.60+lamp*.285, q = d => p(0,LY,d);
        const lens=tint('Lens',closed ? 0xc8322c : 0x5c1f1e);
        rod(q(-.035),q(.18),.154,ink,16,.201);
        rod(q(.155),q(.227),.243,ink,24);
        rod(q(.214),q(.264),.162,iron,20,.152);
        // Curved ruby lens behind the bezel and the fastening ears.
        rod(q(.249),q(.293),.139,lens,24,.127);
        rod(q(.277),q(.323),.129,lens,24,.081);
        rod(q(.318),q(.336),.086,lens,24,.047);
        for (let j=0;j<4;j++) {
          const t=(j+.5)*Math.PI/2;
          const x=.217*Math.cos(t),y=LY+.217*Math.sin(t);
          rod(p(x,y,.19),p(x,y,.262),.015,zinc,6);
        }
        // Pressed sheet visor with an open lower sector and rolled front rim.
        let prev;
        for (let j=0;j<=16;j++) {
          const t=Math.PI*(j/16*1.17-.085);
          const rim=(r,d)=>p(r*Math.cos(t),LY+r*Math.sin(t),d);
          const lip=.356+.145*Math.sin(t);
          const next=[rim(.196,.214),rim(.196,lip),rim(.183,lip+.008),rim(.183,.214)];
          if (face>0) next.reverse();
          if (!prev) cap(next,ink,true);
          else skin(prev,next,ink);
          prev=next;
        }
        cap(prev,ink,false);
        wire([p(0,LY,-.027),p(.06,LY-.1,-.083),p(.05,LY-.19,-.115),p(0,LY-.24,-.064)],.015);
      }
      // Bell, terminal enclosure and flexible conduit down the mast.
      rod(p(0,3.04,-.043),p(0,3.04,-.19),.077,iron,10);
      rod(p(0,3.04,-.174),p(0,3.04,-.274),.153,zinc,16,.096);
      rod(p(0,3.04,-.237),p(0,3.04,-.313),.042,iron);
      box(0,1.42,-.138,.243,.312,.174,iron);
      rod(p(0,.273,-.107),p(0,2.526,-.107),.019,cable);
      for (const h of [.63,1.105,1.94,2.49,2.86,3.44])
        rod(p(0,h-.027),p(0,h+.027),.103,iron,12);
      for (const dx of sides) for (const dz of sides)
        rod(p(dx*.173,.277,dz*.174),p(dx*.173,.352,dz*.174),.03,iron,6);
      }
      // Gate gearbox, counterweight and pivot. The two half barriers
      // on each approach would meet near the middle when lowered.
      const hinge = dp(u-side*.48,face*2.98-.1,0);
      const q = (w,h,d=0) => move(hinge,along,w).addScaledVector(up,h).addScaledVector(front,d);
      beam(q(-.32,.13),q(.32,.13),.37,.58,cement,front);
      beam(q(-.233,.68),q(.233,.68),.88,.414,0xeaa714,front);
      beam(q(-.273,1.129),q(.273,1.129),.115,.49,ink,front);
      rod(q(0,1.04,-.286),q(0,1.04,.35),.195,iron,10);
      rod(q(0,1.04,.304),q(0,1.04,.4),.097,yellow);
      for (let j=0;j<6;j++) {
        const a=Math.PI*j/3;
        const w=.142*Math.cos(a),y=1.04+.142*Math.sin(a);
        rod(q(w,y,.321),q(w,y,.388),.02,zinc,6);
      }
      for (let j=0;j<4;j++)
        beam(q(-.123,.406+j*.067,.215),q(.123,.406+j*.067,.215),.03,.066,iron,front);
      const boom = t => closed ? q(-side*.94*t,1.04+.012*t,.261) : q(-side*.16*t,1.04+.926*t,.261);
      beam(boom(-.49),boom(-.09),.196,.11,iron,front);
      rod(boom(-.12),boom(4.56),.048,stripes(15),10,.031);
      rod(boom(4.53),boom(4.68),.039,0xe85332);
      for (const s of sides) {
        beam(q(s*.211,.365),q(s*.211,.979),.468,.065,ink,along);
        for (const h of [.398,.917])
          rod(q(s*.162,h,-.157),q(s*.162,h,-.252),.022,zinc,6);
      }
      beam(q(-.184,.668,-.204),q(.184,.668,-.204),.469,.076,0xd89d35,front);
      beam(q(-.127,.654,-.251),q(-.127,.738,-.251),.041,.056,iron,along);
      for (const d of [.219,.305])
        rod(q(0,1.04,d-.025),q(0,1.04,d+.025),.146,ink,16);
      wire([q(0,.326,-.064),q(side*.376,.148,-.121),
            p(0,.153,.307),p(0,.39,.082)],.023);
      for (const t of [.21,.323,1.856,3.14])
        rod(boom(t-.034),boom(t+.034),.056,iron,10);
      wire([q(side*.118,.843,.054),q(side*.281,.617,.139),
          q(side*.335,.854,.227),q(side*.192,1.114,.252),boom(.251)],.017);
      if (side===face) {
        // Relay cabinet on an independent concrete plinth beside the signal.
        const cx=side*.827;
        box(cx,.095,.331,.861,.41,.636,cement);
        box(cx,.951,.331,.764,1.383,.518,0xacafa5);
        box(cx,1.664,.331,.829,.091,.594,0xc5c6b9);
        box(cx,.978,.59,.684,1.207,.081,0xc3c2b5);
        for (let k=0;k<6;k++) box(cx,.504+.053*k,.641,.464,.025,.059,iron);
        for (const h of [.61,1.394]) box(cx-.34,h,.596,.047,.112,.09,zinc);
        rod(p(cx+.229,.951,.609),p(cx+.229,.951,.684),.037,iron);
        for (const dx of [-.19,.19]) rod(p(cx+dx,.102,.016),p(cx+dx,.766,.016),.032,cable);
      }

    }
  }

  // Surveyed kerb lines. Leave the level crossing, driveways and junction
  // mouths open. No asphalt or other host terrain is included.
  const coast = [[-35,13.1],[-20.8,15.7],[35,23.2]];
  const west = [[-35,-2.1],[-34.6,-2.1],[-4.4,1.8]];
  const park = [[-35,-13.2],[-25.1,-12.2],[-15.2,-10.7],[-3.9,-11.2],[-4.9,-35]];
  const island = [[7.4,-22.7],[17.2,-25.8],[17.7,-26.4],[17.5,-26.9],
                  [14.4,-28.4],[8.9,-32.3],[8,-32.6],[6.7,-32.5],
                  [6,-32],[5.1,-30.6],[5.5,-24],[5.8,-23.4]];
  const junction = [[35,-17.2],[25.2,-18.3],[20.6,-17.7],[12.5,-15.1],
                    [10.1,-14.1],[7.7,-12.2],[5.6,-7.8],[6.1,-2.2],[5.65,-1.91]];
  const kerb = points => strip(route(points,1.25),-.105,.105,-.109,.156,0xbcb9ae);
  kerb(park);
  kerb(junction);
  kerb([[19.2,-35],[20,-34.5],[25.6,-31.8],[31.2,-30.2],[35,-29.7]]);
  // Repeat the neighbouring points to give the closed island a mitred seam.
  const loop = route([island.at(-1),...island,island[0],island[1]],1.25);
  const start = loop.findIndex(p => p.x===island[0][0] && p.z===island[0][1]);
  const end = loop.findLastIndex(p => p.x===island[0][0] && p.z===island[0][1]);
  const rim = loop.slice(start,end+1).map(p => [offset(p,-.112,-.06),offset(p,-.112,.174),
                                         offset(p,.112,.174),offset(p,.112,-.06)]);
  for (let i=1;i<rim.length;i++) skin(rim[i-1],rim[i],0xc4c0b2);

  // Pale pipe fences mounted on low upstands along the reservation.
  function fence(points,verticals) {
    const line = route(points,1.98);
    strip(line,-.115,.115,-.055,.216,0x938e85);
    for (const h of [.48,1.04]) strip(line,-.035,.035,h-.034,h+.034,0xb8bab1);
    line.forEach((p,i) => {
      const post = (s,h) => offset(s,0,h);
      rod(post(p,.173),post(p,1.115),.061,0x848983,10);
      rod(post(p,.194),post(p,.261),.099,iron,8);
      for (const h of [.48,1.04]) {
        rod(offset(p,-.084,h),offset(p,.084,h),.021,zinc,6);
      }
      if (!verticals || i===0) return;
      const a = line[i-1];
      for (let j=1;j<5;j++) {
        const q = {x:a.x+(p.x-a.x)*j/5,z:a.z+(p.z-a.z)*j/5,nx:0,nz:0};
        rod(post(q,.49),post(q,1.026),.025,0x979f99,6);
      }
    });
  }
  fence(west,true);
  fence([[5.92,3.409],[35,7.4]],true);
  fence([[-35,-7.6],[-26,-6.7],[-10.7,-4.5],[-10.5,-5.8],[-4.3,-5.02]],false);
  fence([[6.38,-1.74],[15,-.52],[26,1.05],[35,2.34]],false);

  // Solid sea wall with a lighter coping and a road-facing crash barrier.
  const waterEdge = route(coast,1.7);
  strip(waterEdge,-.13,.15,-.1,.147,cement);
  strip(waterEdge,1.03,1.46,-.12,.687,0x96938c);
  const coping = waterEdge.map((p,i) => {
    if (i!==0 && i!==waterEdge.length-1) return p;
    const overhang = i===0 ? -.052 : .052;
    return {...p, x:p.x+overhang*p.nz, z:p.z-overhang*p.nx};
  });
  strip(coping,.985,1.505,.656,.811,0xcac6b9);
  function guard(points,side) {
    const rows = route(points,1.95);
    for (const p of rows) {
      beam(offset(p,0,-.046),offset(p,0,.814),.115,.105,0x898f90,east);
    }
    // Shallow corrugations catch the sun on the upper and lower folds.
    const section = [[.025,.45],[.122,.5],[.122,.56],[.059,.62],[.122,.68],
                     [.122,.747],[.025,.796],[-.017,.755],[-.017,.49]];
    const oriented = section.map(([w,h]) => [w*side,h]);
    if (side>0) oriented.reverse();
    profiled(rows,oriented,0xe1dfd6,0xd2d1c9);
    for (const p of [rows[0],rows.at(-1)]) {
      beam(offset(p,side*.057,.403),offset(p,side*.057,.854),.25,.19,0xd2d1c9,V(p.nz,0,-p.nx));
    }
  }
  guard([[-35,13.42],[-20.8,16.02],[35,23.52]],-1);
  guard([[-10.15,1.44],[-5.03,2.1],[-4.83,2.57]],1);
  guard([[5.82,3.77],[8.27,4.1],[15.6,5.12]],1);

  // Thin paint follows the ground independently at each edge.
  function paint(points,width,color=white) {
    const path = route(points,1);
    for (let i=1;i<path.length;i++) {
      const a=path[i-1], b=path[i], w=width/2;
      quad(offset(a,-w,.038),offset(a,w,.038),offset(b,w,.038),offset(b,-w,.038),tint('Road',color));
    }
  }
  const stop = (u1,u2,v,w) => paint([deckPoint(u1,v),deckPoint(u2,v)],w);
  stop(-.86,3.55,-2.53,.46);
  stop(-4.23,-.8,2.68,.46);
  paint([[-1.12,-6.38],[2.1,-6.25]],.44);
  paint([[2.38,-14.66],[5.95,-14.7]],.46);
  for (let j=0;j<7;j++) {
    const x = -.72+.954*j;
    paint([[x,-12.59],[x-.015,-9.79]],.51);
  }
  paint([[.64,-30.89],[.97,-27.91]],.16);
  paint([[-4.38,-34.91],[-4.12,-30.71]],.14);
  // Shoulder lines curve into the coastal junction in the aerial.
  paint([[-35,3.27],[-25,4.6],[-13.1,5.99],[-9.3,6.46],[-8.22,6.47],
         [-7.47,6.21],[-6.18,5.14],[-4.42,3.15]],.23);
  paint([[5.06,3.76],[5.26,6.58],[5.76,8],[6.45,8.82],[7.46,9.35],
         [8.65,9.57],[22.4,11.5],[35,13.08]],.23);
  paint([[-2.34,10.17],[1.54,10.7]],.44);
  paint([[4.67,12.06],[35,16.38]],.17);
  // Tapered hatched separator west of the junction and beach crosswalk.
  const lane = (x,d) => [x,12.91+.154*x+d];
  for (let x=-34.1; x<3.6; x+=1.52) {
    if (x>-22.3 && x<-16.3) continue;
    const k = Math.min(1,(4.3-x)/6);
    paint([lane(x-.79*k,.95*k),lane(x+.79*k,-.95*k)],.43);
  }
  for (let j=0;j<10;j++) {
    const z=5.93+j*.93, x=-18.41-.17*(z-5.66);
    paint([[x-1.49,z-.2],[x+1.49,z+.2]],.47);
  }

  // Sweep a pentagonal cable through sampled points without internal caps.
  function wire(pts,r,col=cable) {
    const rings = pts.map((p,i) => {
      const dir = pts[Math.min(i+1,pts.length-1)].clone().sub(pts[Math.max(0,i-1)]).normalize();
      const a = dir.clone().cross(up).normalize(), b = dir.clone().cross(a);
      return Array.from({length:5},(_,j) => {
        const t = j*2*Math.PI/5;
        return move(p,a,Math.cos(t)*r).addScaledVector(b,Math.sin(t)*r);
      });
    });
    solid(rings,col);
  }

  const poles = [-36,-6,11,41];
  const stagger = i => i%2===0 ? -.123 : .123;
  const contact = 5.46, messenger = 6.84;
  const porcelain = 0xc8d0c4;
  poles.forEach((x,i) => {
    const z = railZ(x);
    // The cantilevers reach in from the narrow south verge.
    const root = at(x,z+2.045);
    const arm = (d,h) => at(x,z+d,h);
    rod(root,move(root,up,.49),.248,cement,8);
    rod(move(root,up,.42),move(root,up,7.72),.165,0x989794,10,.115);
    for (const h of [4.94,6.95,7.45]) {
      rod(move(root,up,h-.062),move(root,up,h+.062),.157,iron,8);
    }
    const d = stagger(i);
    beam(arm(2.08,7.02),arm(-.53,7.02),.15,.119,zinc);
    rod(arm(2.04,7.45),arm(-.39,7.08),.032,iron,6);
    rod(arm(2.04,4.94),arm(.415,7.01),.048,iron,6);
    rod(arm(1.74,5.32),arm(1.52,5.60),.094,porcelain);
    rod(arm(d,7.02),arm(d,messenger-.044),.046,iron,6);
    rod(arm(d,6.954),arm(d,6.877),.112,porcelain,8);
    rod(arm(1.31,5.87),arm(d,contact),.033,iron,6);
    rod(arm(1.17,5.831),arm(.94,5.762),.061,porcelain,6);
  });
  // Continue the spans to the crop boundaries. Anchor the dropper ends
  // directly to samples of both curves, including on a changing grade.
  const spans = [poles[0]-30,...poles,poles.at(-1)+30];
  const low = [], high = [];
  for (let i=1;i<spans.length;i++) {
    const start = Math.max(-50,spans[i-1]), end = Math.min(50,spans[i]);
    const length = spans[i]-spans[i-1];
    const n = 4*Math.ceil((end-start)/5);
    for (let j=i===1 ? 0 : 1;j<=n;j++) {
      const x = start+(end-start)*j/n;
      const t = (x-spans[i-1])/length;
      const d = stagger(i-2)*(1-2*t);
      const sag = .57*(length/30)**2*4*t*(1-t);
      const z = railZ(x)+d;
      const a = at(x,z,contact), b = at(x,z,messenger-sag);
      low.push(a);
      high.push(b);
      if (j%4===0 && x<50) rod(a,b,.015,iron,4);
    }
  }
  wire(low,.025,0x513e32);
  wire(high,.023);

  const utility = [[-3.88,-5.93],[-4.47,-16.34],[-5.08,-33.66]];
  const runs = [[-.87,10.17,.027],[0,10.17,.027],[.87,10.17,.027],
                [.27,8.2,.029],[-.22,7.36,.037],[-.325,7.355,.019],[.35,8.21,.015],[.27,8.291,.013]];
  for (const [i,[x,z]] of utility.entries()) {
    const foot = at(x,z);
    const q = (w,h,d=0) => V(x+w,foot.y+h,z+d);
    rod(q(0,-.166),q(0,10.53),.187,0x93908a,10,.113);
    rod(q(0,.21),q(0,1.37),.197,[ink,yellow,ink,yellow,ink],8);
    beam(q(-1.12,9.87),q(1.12,9.87),.134,.1,iron);
    for (const side of sides) rod(q(0,9.15),q(side*.91,9.85),.032,iron,5);
    for (const [w,h] of runs.slice(0,5)) {
      if (h===8.2 || h===7.36) beam(q(-.4,h-.11),q(.43,h-.11),.09,.08,iron);
      rod(q(w,h>9 ? 9.88 : h-.112),q(w,h+.044),.039,iron,6);
      rod(q(w,h-.074),q(w,h-.017),.086,porcelain);
    }
    for (const y of [1.48,4.81,6.74,7.26,7.98,8.54,9.16,9.79,10.34]) {
      const r=.211-y*.007;
      rod(q(0,y-.041),q(0,y+.041),r,zinc,14);
      rod(q(.098,y),q(r+.047,y),.027,iron,6);
    }
    rod(q(.192,.185),q(.146,7.255),.026,cable);
    for (const [w,h] of runs.slice(0,3)) {
      for (let j=0;j<3;j++)
        rod(q(w,h-.19+.045*j),q(w,h-.164+.045*j),.072,porcelain,10,.053);
    }
    for (const side of sides) {
      wire([q(side*.208,7.36),q(side*.43,7.067),q(side*.386,6.693),
            q(side*.237,6.63),q(side*.142,6.81),q(side*.14,7.133)],.021);
    }
    if (i!==2) {
      const side=i===0?1:-1;
      const x0=side*.57;
      beam(q(side*.98,8.63),q(-side*.15,8.63),.36,.12,iron);
      rod(q(x0,8.68),q(x0,9.46),.297,0x737e81,20);
      rod(q(x0,9.42),q(x0,9.517),.334,0xa1aba8,20);
      for (const y of [8.749,9.006,9.336]) rod(q(x0,y),q(x0,y+.037),.312,zinc,20);
      for (const d of [-.137,.137]) {
        rod(q(x0,9.51,d),q(x0,9.73,d),.044,porcelain);
        for (const h of [9.553,9.629]) rod(q(x0,h,d),q(x0,h+.04,d),.073,porcelain,10);
        wire([q(x0,9.709,d),q(x0,9.852,d*2.1),q(side*.84,10.04,d*2.7),
          q(side*.87,10.17,d*2.5)],.016);
      }
      wire([q(x0,8.692),q(x0,8.399),q(.27,8.2)],.028);
    }
  }
  for (const [w,h,r] of runs) {
    const pts = [];
    for (let i=1;i<utility.length;i++) {
      const [x0,z0] = utility[i-1], [x1,z1] = utility[i];
      const n = Math.ceil((z0-z1)/1.4);
      for (let j=i===1 ? 0 : 1;j<=n;j++) {
        const t = j/n, x = x0+(x1-x0)*t, z = z0+(z1-z0)*t;
        const sag = (.022+2*r*r)*(z0-z1)*4*t*(1-t);
        pts.push(V(x+w,groundAt(x0,z0)*(1-t)+groundAt(x1,z1)*t+h-sag,z));
      }
    }
    wire(pts,r);
  }
  finish();
  return group;
}
