import * as THREE from 'three';

// Working frame: across the arena, up, along the trusses. Bake the change
// of coordinates into each batch so that the returned group is site-local.
const angle = 0.28, cos = Math.cos(angle), sin = Math.sin(angle);
const P = (u, v, h = 0) => new THREE.Vector3(u, h, v);
const survey = (x, z) => P(cos*x - sin*z + 1.7, sin*x + cos*z);
const height = (p, h) => P(p.x, p.z, h);
const up = P(0, 0, 1), down = P(0, 0, -1);
const diff = (a, b) => a.clone().sub(b);
const mix = (a, b, t) => a.clone().lerp(b, t);
const lerp = (a, b, t) => a + t*(b-a);
const range = (n, a = 0, b = 1) => Array.from({length:n+1}, (_,i) => lerp(a,b,i/n));
const metal = new THREE.Color(0xc3cbd1);
const trim = new THREE.Color(0xd4dadd);
const zinc = new THREE.Color(0x929faa);
const sill = new THREE.Color(0x667582);
const shadow = new THREE.Color(0x364351);
const glass = new THREE.Color(0x415563);
const cement = new THREE.Color(0xc7c5bc);
const stone = new THREE.Color(0xadaea9);
const shade = (c, k) => c.clone().multiplyScalar(k);
const tone = (c, i, j, strength = .03) =>
  shade(c, 1 + strength*Math.sin(i*76.89 + j*39.24 + 2.4));

// Small non-indexed batches allow both crisp folds and smooth skins,
// including colour breaks without normal breaks at sheet boundaries.
class Batch {
  positions = [];
  normals = [];
  colors = [];

  tri(a,b,c, color, out, na,nb,nc) {
    const n = diff(b,a).cross(diff(c,a));
    if (n.lengthSq() < 1e-16) return;
    n.normalize();
    if (n.dot(out) < 0) {
      n.negate();
      [b,c] = [c,b];
      [nb,nc] = [nc,nb];
    }
    for (const p of [a,b,c]) this.positions.push(p.x,p.y,p.z);
    for (const v of [na || n,nb || n,nc || n]) {
      this.normals.push(v.x,v.y,v.z);
      this.colors.push(color.r,color.g,color.b);
    }
  }

  quad(a,b,c,d, color, out) {
    this.tri(a,b,c,color,out);
    this.tri(a,c,d,color,out);
  }

  // Closed rectangular section, with its width along lateral.
  beam(a,b,w,h,color,lateral) {
    const axis = diff(b,a).normalize();
    const side = lateral ? lateral.clone() : up.clone().cross(axis);
    if (side.lengthSq() < 1e-8) side.set(1,0,0);
    side.addScaledVector(axis,-axis.dot(side)).normalize();
    const top = axis.clone().cross(side).normalize();
    const ring = p => [[1,1],[-1,1],[-1,-1],[1,-1]].map(([s,t]) =>
      p.clone().addScaledVector(side,s*w/2).addScaledVector(top,t*h/2));
    const A = ring(a), B = ring(b);
    this.quad(...A,color,axis.clone().negate());
    this.quad(...B,color,axis);
    for (let i=0; i<4; ++i) {
      const j = (i+1)%4;
      this.quad(A[i],A[j],B[j],B[i],color,diff(mix(A[i],A[j],.5),a));
    }
  }

  polygon(points, h, color, out = up) {
    const contour = points.map(p => new THREE.Vector2(p.x,p.z));
    const cap = points.map(p => height(p,h));
    for (const [a,b,c] of THREE.ShapeUtils.triangulateShape(contour,[]))
      this.tri(cap[a],cap[b],cap[c],color,out);
  }

  finish(group, name, material) {
    const geo = new THREE.BufferGeometry();
    for (const [key,list] of [['position',this.positions],['normal',this.normals],['color',this.colors]])
      geo.setAttribute(key,new THREE.Float32BufferAttribute(list,3));
    geo.translate(-1.7,0,0).rotateY(angle);
    const mesh = new THREE.Mesh(geo,material);
    mesh.name = name;
    mesh.castShadow = mesh.receiveShadow = true;
    group.add(mesh);
  }
}

// Monotone cubic interpolation through measured eave stations.
function curve(points, x) {
  const slope = i => (points[i+1][1]-points[i][1])/(points[i+1][0]-points[i][0]);
  function tangent(i) {
    if (!i || i === points.length-1) return slope(i ? i-1 : 0);
    const a = slope(i-1), b = slope(i);
    return a*b <= 0 ? 0 : 2*a*b/(a+b);
  }
  let i=0;
  while (i+2<points.length && x>points[i+1][0]) ++i;
  const [x0,y0] = points[i], [x1,y1] = points[i+1], dx = x1-x0;
  const t = THREE.MathUtils.clamp((x-x0)/dx,0,1);
  return lerp(y0,y1,t*t*(3-2*t)) + dx*t*(1-t)*((1-t)*tangent(i)-t*tangent(i+1));
}

// Continuous shading by differentiating the sampled skin in both directions.
function skin(batch, rows, color) {
  const n = rows.length-1, m = rows[0].length-1;
  const normals = rows.map((row,i) => row.map((_,j) => {
    const along = diff(rows[Math.min(i+1,n)][j],rows[Math.max(i-1,0)][j]);
    const across = diff(row[Math.min(j+1,m)],row[Math.max(j-1,0)]);
    const d = along.cross(across).normalize();
    return d.y < 0 ? d.negate() : d;
  }));
  for (let i=0; i<n; ++i) for (let j=0; j<m; ++j) {
    const a = rows[i], b = rows[i+1], f = normals[i], g = normals[i+1];
    const col = color(i,j);
    batch.tri(a[j],a[j+1],b[j+1],col,up,f[j],f[j+1],g[j+1]);
    batch.tri(a[j],b[j+1],b[j],col,up,f[j],g[j+1],g[j]);
  }
}

// Folded standing seam. Each section has a darker return and bright lip.
function seam(batch,path,width,rise) {
  let prev;
  path.forEach((p,i) => {
    const tangent = diff(path[Math.min(i+1,path.length-1)],path[Math.max(0,i-1)]);
    const side = up.clone().cross(tangent).normalize();
    const base = height(p,p.y+.048);
    const a = base.clone().addScaledVector(side,-width*.5);
    const b = base.clone().addScaledVector(side,width*.5);
    const c = height(p,p.y+rise);
    if (prev) {
      batch.quad(prev[0],a,c,prev[2],sill,up);
      batch.quad(prev[2],c,b,prev[1],trim,up);
      // Return the two edges into the cladding beneath the bead.
      for (const k of [0,1]) {
        const start = prev[k], end = k ? b : a;
        batch.quad(start,end,height(end,end.y-.14),height(start,start.y-.14),
          k ? zinc : sill, k ? side : side.clone().negate());
      }
    }
    prev = [a,b,c];
  });
}

const west = [[-42,17.9],[-36,23.9],[-29,29.0],[-22,32.9],[-14,35.8],
  [-5,37.15],[1,37.5],[9,36.95],[16,35.3],[23,32.5],[29,29.3],[34,24.9],[38.5,18.0]];
const east = [[-42,17.9],[-37,23.8],[-31,28.9],[-25,32.1],[-16,35.5],
  [-10,36.6],[-1,37.35],[8,36.6],[15,35.15],[23,31.9],[31,26.6],[35,22.9],[38.5,18.0]];
const rail = v => 16.73 + 1.1*(1-((v+2)/44)**2);
const shoulder = v => rail(v)-1.14;
const edgeProfile = [[-42,7.2],[-39.3,9.35],[-29.3,14.15],[-22,15.72],
  [-10.5,16.77],[.3,17.12],[10.3,16.58],[22.6,14.54],[37.5,7.75],[38.5,7.18]];
const edgeH = v => curve(edgeProfile,v);
const eaveH = 6.15;
const joints = [-42,-36.5,-29.6,-22.7,-16.2,-9.6,-3.1,3.5,10.1,16.6,22.9,28.5,33.8,38.5];
const stations = joints.slice(1).flatMap((v,i) => range(4,joints[i],v).slice(0,-1)).concat(38.5);

function shell(side, v, f) {
  const w = curve(side<0 ? west : east,v);
  const inner = rail(v)+.91;
  const t = .14+f*1.04;
  const u = lerp(inner,w,(Math.sin(t)-Math.sin(.14))/(Math.sin(1.18)-Math.sin(.14)));
  const k = (Math.cos(t)-Math.cos(1.18))/(Math.cos(.14)-Math.cos(1.18));
  return P(side*u,v,eaveH + k*(edgeH(v)-.65-eaveH));
}

function mainShells(roof) {
  for (const s of [-1,1]) {
    const rows = stations.map(v => range(22).map(f => shell(s,v,f)));
    skin(roof,rows,(i,j) => tone(metal,Math.floor(i/4),Math.floor(j/3),.026));
    for (let i=4; i<rows.length-1; i+=4) seam(roof,rows[i],.15,.11);
    for (let i=1; i<rows.length; i++) {
      const a = rows[i-1][0], b = rows[i][0];
      roof.quad(a,b,height(b,b.y-1.55),height(a,a.y-1.55),sill,P(-s,0));
    }
    for (const i of [0,rows.length-1]) {
      const row = rows[i];
      for (let j=1; j<row.length; j++) {
        const a = row[j-1], b = row[j];
        roof.quad(a,b,height(b,eaveH-.13),height(a,eaveH-.13),zinc,P(0,i?1:-1));
      }
    }
  }
}

function spine(roof) {
  // Hip folds are deliberately planar. Centre and shoulder change
  // pitch at different stations, particularly at the north opening.
  const center = [[-39.3,12.25],[-22,18.05],[-10.5,18.8],[.3,18.95],
    [10.3,18.43],[22.6,16.7],[35.3,11.75],[37.5,10.25]].map(([v,h]) => P(0,v,h));
  for (const s of [-1,1]) {
    const e = [-39.3,-29.3,-22,-10.5,.3,10.3,22.6,37.5].map(v => P(s*shoulder(v),v,edgeH(v)));
    const c = center;
    roof.tri(e[0],e[1],c[0],zinc,up);
    roof.tri(c[0],e[1],c[1],shade(metal,1.06),up);
    roof.tri(e[1],e[2],c[1],metal,up);
    for (let i=1; i<5; i++) {
      roof.quad(c[i],e[i+1],e[i+2],c[i+1],tone(metal,i,0,.024),up);
    }
    roof.tri(c[5],e[6],c[6],metal,up);
    roof.tri(e[6],e[7],c[6],shade(metal,1.055),up);
    roof.tri(c[6],e[7],c[7],metal,up);
    seam(roof,[e[6],c[6]],.16,.115);
    seam(roof,[c[3],e[4]],.19,.12);
    for (let i=1; i<e.length; ++i) {
      const a=e[i-1], b=e[i];
      roof.quad(a,b,height(b,b.y-2.3),height(a,a.y-2.3),shadow,P(s,0));
    }
    for (const i of [0,7]) {
      const out = P(0,i?1:-1), low = i ? eaveH : 6.95;
      const A = c[i], B = e[i];
      roof.quad(A,B,height(B,low),height(A,low),i ? sill : shadow,out);
      roof.beam(mix(A,B,.002),B,.24,.22,trim);
      if (i===0) for (let j=0; j<8; ++j) {
        const a = mix(A,B,j/8), b = mix(A,B,(j+1)/8);
        const pane = (p,h) => P(p.x,p.z-.08,h);
        roof.quad(pane(a,7.32),pane(b,7.32),pane(b,b.y-.36),pane(a,a.y-.36),tone(glass,j,1,.1),out);
        roof.beam(height(b,7),height(b,b.y-.037),.16,.32,zinc);
      }
    }
  }
  seam(roof,center,.38,.2);
}

function trusses(frame) {
  for (const s of [-1,1]) {
    // A raised triangular space truss. Leave the webs open over the
    // shadowed gutter between the two independent roof skins.
    let prev;
    const bays = [-45.477,-44,...range(28,-42,38.5),40.1,40.97];
    for (let i=0; i<bays.length; i++) {
      const v = bays[i], u = s*rail(v);
      const end = Math.max(0,(-42-v)/3.477,(v-38.5)/2.47);
      const h = 20.23 - .00632*(v+1.5)**2 - 2.56*end;
      const depth = Math.min(2.42,h-edgeH(v)+.28);
      const foot = h-lerp(depth,1.16,end);
      const a = P(u-s*(.91-.51*end),v,foot);
      const b = P(u+s*(.91-.51*end),v,foot);
      const c = P(u,v,h);
      frame.beam(height(a,foot-.135),height(b,foot-.135),.21,.18,zinc);
      if (i%2===0) {
        frame.beam(mix(a,c,.04),P(u-s*.074,v,h-.065),.15,.12,trim);
        frame.beam(mix(b,c,.04),P(u+s*.074,v,h-.065),.15,.12,trim);
      }
      if (prev) {
        const [A,B,C] = prev;
        frame.beam(A,a,.28,.33,zinc);
        frame.beam(B,b,.28,.33,metal);
        frame.beam(C,c,.38,.35,trim);
        for (const [p,q] of [[A,a],[B,b]])
          frame.beam(i%2 ? p : C, i%2 ? c : q,.165,.175,metal);
      }
      if (!i || i===bays.length-1) {
        const base = P(u,v,0);
        frame.beam(height(base,0),height(base,h-.17),1.08,1.05,stone);
        frame.beam(height(base,h-.68),height(base,h+.23),1.21,1.18,zinc);
      }
      prev = [a,b,c];
    }

    let last;
    for (const v of stations) {
      const u = rail(v), h = Math.max(6.19,edgeH(v)-1.36);
      const a = P(s*(u-1.15),v,h), b = P(s*(u+.91),v,h);
      if (last) frame.quad(...last,b,a,shadow,up);
      if (v===-42 || v===38.5)
        frame.quad(a,b,height(b,5.84),height(a,5.84),sill,P(0,v));
      last = [a,b];
    }
  }
}

function ventilators(roof) {
  // Matched banks of low sheet-metal cowls on the central slopes.
  for (const [v,h,x] of [[-11.5,18.04,5.13],[.24,18.33,5.52],[13.3,17.29,5.12]]) {
    for (const s of [-1,1]) {
      const u = x*s;
      const ring = (w,l,y) => [[-1,-1],[1,-1],[1,1],[-1,1]].map(([i,j]) =>
        P(u+i*w/2,v+j*l/2,h+y));
      const rings = [ring(2.68,2.73,-.68),ring(2.24,2.33,.51),ring(1.88,1.7,.56),
        ring(1.88,1.7,.99),ring(2.25,2.04,1.02),ring(1.96,1.77,1.27)];
      const cols = [trim,zinc,shadow,sill,metal];
      for (let j=1; j<rings.length; j++) for (let i=0; i<4; i++) {
        const a=rings[j-1], b=rings[j], k=(i+1)%4;
        roof.quad(a[i],a[k],b[k],b[i],cols[j-1],up.clone().cross(diff(a[k],a[i])));
      }
      roof.quad(...rings[5],trim,up);
    }
  }
}

// The perimeter loops below run clockwise on the plan (south is down).
function band(batch, lower, upper, color) {
  for (let i=0; i<lower.length; i++) {
    const k=(i+1)%lower.length;
    const out=up.clone().cross(diff(lower[k],lower[i]));
    batch.quad(lower[i],lower[k],upper[k],upper[i],color,out);
  }
}

function inset(loop, origin, scale, h) {
  return loop.map(p=>height(mix(origin,p,scale),h));
}

function facade(batch, loop, origin, h, start) {
  const levels = [[0,1,cement],[.48,1,stone],[start,1,cement],
    [start+.18,.989,sill],[h-.61,.989,glass],[h-.42,1,sill],[h,1,stone]];
  let prev;
  for (const [y,k,col] of levels) {
    const layer = inset(loop,origin,k,y);
    if (prev) band(batch,prev,layer,col);
    prev=layer;
  }
  batch.polygon(loop,0,stone,down);

  // Glazing mullions, with deeper piers every third light.
  let count = 0;
  for (let i=0; i<loop.length; ++i) {
    const a=loop[i], b=loop[(i+1)%loop.length], length=a.distanceTo(b);
    count+=length;
    const n = length>4.2 ? Math.ceil(length/2.7) : count>2.21 ? 1 : 0;
    if (!n) continue;
    count=0;
    for (let k=0; k<n; ++k) {
      const p=mix(origin,mix(a,b,(k+.5)/n),.991);
      const width = (k+i)%3 === 0 ? .23 : .105;
      batch.beam(height(p,start+.06),height(p,h-.46),width,.24,
        width>.2 ? stone : zinc,diff(b,a));
    }
  }
}

function arenaBase(base) {
  const north = range(24,-1,1).map(t=>P(t*17.9,-42-5.9*(1-t*t)));
  const right = stations.map(v=>P(curve(east,v),v));
  const left = stations.map(v=>P(-curve(west,v),v)).reverse();
  const outline = [...north.slice(0,-1),...right,P(15.6,37.5),P(-15.6,37.5),...left.slice(0,-1)];
  const origin = P(0,-2);
  const wall = inset(outline,origin,.976,0);
  facade(base,wall,origin,5.39,2.47);
  const rim = (y,k=1) => inset(outline,origin,k,y);
  base.polygon(rim(0,.986),5.34,sill,down);
  band(base,rim(5.34,.986),rim(5.74),sill);
  band(base,rim(5.74),rim(eaveH),metal);
  base.polygon(outline,5.96,shadow);

  // Exposed crescent-shaped deck behind the north lip.
  const lip = [...north,P(15.5,-39.25),P(-15.5,-39.25)];
  base.polygon(lip,7.03,sill);
  band(base,inset(lip,origin,1,eaveH),inset(lip,origin,1,7.03),shadow);
  let prev;
  for (const p of north) {
    const inner = P(p.x*.949,p.z+.52,7.32), outer=height(p,7.32);
    if (prev) {
      const [a,b]=prev;
      base.quad(a,b,outer,inner,zinc,up);
      base.quad(height(a,7.02),a,inner,height(inner,7.02),shadow,P(0,1));
      base.quad(height(b,7.03),b,outer,height(outer,7.03),sill,P(0,-1));
    }
    prev=[inner,outer];
  }
}

// Low, stepped blocks with folded metal parapet flashings.
function block(batch, loop, bottom, top, roofColor, wallColor) {
  const at = y => loop.map(p => height(p,y));
  band(batch,at(bottom),at(top-.32),wallColor);
  band(batch,at(top-.32),at(top),zinc);
  batch.polygon(loop,top,roofColor);
  // Mitre the corners to keep adjacent horizontal faces disjoint.
  const inward = loop.map((p,i) => diff(loop[(i+1)%loop.length],p).cross(up).normalize());
  const inner = loop.map((p,i) => {
    const a=inward[(i+loop.length-1)%loop.length], b=inward[i];
    return p.clone().addScaledVector(a.clone().add(b),.21/(1+a.dot(b)));
  });
  const lip = at(top+.19);
  band(batch,at(top),lip,trim);
  for (let i=0; i<loop.length; ++i) {
    const j=(i+1)%loop.length;
    const a=height(inner[i],top+.19), b=height(inner[j],top+.19);
    batch.quad(lip[i],lip[j],b,a,trim,up);
    batch.quad(a,b,height(b,top),height(a,top),zinc,inward[i]);
  }
}

const subNW = survey(-7.6,81.4), subNE = survey(41.9,51.9);
const subSW = survey(3.6,99.7), subSE = survey(52.6,69.7);
const junction = (u, overlap=1.14) => {
  const p=mix(subNW,subNE,(u-subNW.x)/(subNE.x-subNW.x));
  return P(u,p.z+overlap);
};

function link(batch) {
  const plan = [survey(-2.2,39.3),P(-11.31,35.7),P(15.52,35.7),
    survey(24,33.4),survey(26.8,33.5),survey(29,29.5),survey(33.3,44.5),
    survey(27.9,46.2),survey(28.7,49.3),survey(29.6,49.2),survey(30.9,53.8),
    survey(29.9,54.1),survey(31.3,58.4),junction(15.59,1.92),junction(-11.09,1.92),survey(7.4,72.2)];
  block(batch,plan,0,5.23,stone,cement);
  const spine = [P(1.12,36.84),P(11.48,36.84),P(11.48,53.2),
    P(10.04,53.2),junction(10.04),junction(1.12)];
  block(batch,spine,5.12,6.72,zinc,sill);
  const hall = [P(-11.05,36.92),P(1.67,36.92),junction(1.67,1.52),junction(-10.86,1.52)];
  block(batch,hall,5.15,9.08,shade(metal,1.045),sill);
  for (const u of [2.54,3.15,9.21])
    batch.beam(P(u,37.65,6.83),height(junction(u,.49),6.83),.12,.16,metal);
  for (const v of [45.4,54.2,63]) {
    batch.beam(P(-10.71,v,9.115),P(1.35,v,9.115),.085,.16,zinc);
  }
  // Long ribbon facing the lawn.
  const a = plan[0], b = plan[plan.length-1];
  const offset=diff(b,a).normalize().cross(up).multiplyScalar(.061);
  const p=mix(a,b,.061).add(offset), q=mix(a,b,.97).add(offset);
  batch.quad(height(p,1.63),height(q,1.63),height(q,4.18),height(p,4.18),glass,offset);
  for (const t of range(14)) {
    const x=mix(p,q,t);
    batch.beam(height(x,1.53),height(x,4.32),.15,.23,stone,diff(q,p));
  }
}

function subArena(batch) {
  const outline = [subNW,subNE,subSE,subSW];
  const center=mix(mix(subNW,subSE,.5),mix(subNE,subSW,.5),.5);
  const loop=(k,y)=>inset(outline,center,k,y);
  facade(batch,loop(.972,0),center,4.98,2.18);
  band(batch,loop(.972,4.98),loop(1,5.28),sill);
  band(batch,loop(1,5.28),loop(1,5.7),metal);

  // Elliptic barrel, with the crown rolled down into the two gables.
  const profile = [[0,3.2],[.05,6.05],[.13,8.05],[.26,8.88],[.61,9.1],
    [.76,8.74],[.87,7.52],[.95,5.14],[1,2.45]];
  function vault(t,f) {
    const a=mix(subNW,subNE,t), b=mix(subSW,subSE,t), phi=1.38*(2*f-1);
    const k=.5+.5*Math.sin(phi)/Math.sin(1.38);
    const h=5.7+curve(profile,t)*(Math.cos(phi)-Math.cos(1.38))/(1-Math.cos(1.38));
    return height(mix(a,b,k),h);
  }
  const rows = range(48).map(t => range(28).map(f=>vault(t,f)));
  skin(batch,rows,(i,j)=>tone(metal,Math.floor(i/4),Math.floor(j/4),.031));
  for (let i=4; i<48; i+=4) seam(batch,rows[i],.125,.105);
  seam(batch,rows.map(row=>row[14]),.26,.16);
  for (const i of [0,48]) {
    const row=rows[i], out=diff(row[14],center);
    out.y=0;
    for (let j=1; j<row.length; j++) {
      const a=row[j-1], b=row[j];
      batch.quad(a,b,height(b,5.7),height(a,5.7),tone(zinc,j,2),out);
    }
  }
  const entry = [survey(20.2,89.5),survey(30.9,83),survey(32.5,85.6),survey(21.9,92.2)];
  const spur = [survey(-2.8,89.2),survey(-.8,92.5),survey(-5.4,93)];
  for (const annex of [entry,spur]) {
    // Continue the surveyed sides just inside the inset glazed wall.
    const run = annex.length;
    const a = mix(annex[0],annex[run-1],-.33), b = mix(annex[1],annex[2],-.33);
    annex[0]=a;
    annex[1]=b;
    block(batch,annex,0,4.87,metal,cement);
  }
}

export function buildGym() {
  const group = new THREE.Group();
  group.name = 'Akibadai Cultural Gymnasium';
  const material = new THREE.MeshLambertMaterial({vertexColors:true});
  const bowl=new Batch(), roof=new Batch(), steel=new Batch(), south=new Batch();
  arenaBase(bowl);
  mainShells(roof);
  spine(roof);
  ventilators(roof);
  trusses(steel);
  link(south);
  subArena(south);
  bowl.finish(group,'Main arena • podium and north recess',material);
  roof.finish(group,'Main arena • stainless roof',material);
  steel.finish(group,'Main arena • arch trusses',material);
  south.finish(group,'Link and sub-arena',material);
  return group;
}
