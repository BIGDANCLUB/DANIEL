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

export function buildCrossing(groundAt = () => 0) {
  const group = new THREE.Group();
  group.name = 'Kamakura-Koko-Mae level crossing';
  const material = new THREE.MeshLambertMaterial({ vertexColors: true });
  const palette = new Map();
  let vertices = [], colors = [];

  function tri(a,b,c,color) {
    if (!palette.has(color)) palette.set(color,new THREE.Color(color));
    const {r,g,b:blue} = palette.get(color);
    vertices.push(a.x,a.y,a.z, b.x,b.y,b.z, c.x,c.y,c.z);
    colors.push(r,g,blue, r,g,blue, r,g,blue);
  }
  function quad(a,b,c,d,color) {
    tri(a,b,c,color);
    tri(a,c,d,color);
  }
  function finish(name) {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position',new THREE.Float32BufferAttribute(vertices,3));
    geometry.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    geometry.computeVertexNormals();
    const mesh = new THREE.Mesh(geometry,material);
    mesh.name = name;
    mesh.castShadow = mesh.receiveShadow = true;
    group.add(mesh);
    vertices = [];
    colors = [];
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

  // A single skin carries stripes without internal faces between bands.
  function banded(color,section) {
    const bands = Array.isArray(color) ? color : [color];
    let prev = section(0);
    cap(prev,bands[0],true);
    bands.forEach((col,i) => {
      const next = section((i+1)/bands.length);
      skin(prev,next,col);
      prev = next;
    });
    cap(prev,bands.at(-1),false);
  }
  function rod(a,b,r,color,n=8,tip=r) {
    const axis = b.clone().sub(a).normalize();
    const u = axis.clone().cross(Math.abs(axis.y)>.95 ? east : up).normalize();
    const v = axis.clone().cross(u);
    const ring = (p,radius) => Array.from({length:n},(_,j) => {
      const t = j*2*Math.PI/n;
      return move(p,u,radius*Math.cos(t)).addScaledVector(v,radius*Math.sin(t));
    });
    banded(color,t => ring(mix(a,b,t),r+(tip-r)*t));
  }
  function beam(a,b,width,depth,color,normal=up) {
    const axis = b.clone().sub(a).normalize();
    const u = normal.clone().cross(axis).normalize();
    const v = axis.clone().cross(u);
    function ring(p) {
      const pt = (i,j) => move(p,u,i*width/2).addScaledVector(v,j*depth/2);
      return [pt(-1,-1),pt(1,-1),pt(1,1),pt(-1,1)];
    }
    banded(color,t => ring(mix(a,b,t)));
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
  const rock = [0x756b62,0x877b72,0x776f6c,0x6c635e,0x83796f,0x7f736b];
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
      return offset(stone,w+(random()-.5)*.16,edge ? -.04 : .077+random()*.022);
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

  const timber = [0x51433b,0x625147,0x675346,0x574940];
  for (let x=-49.74; x<49.9; x+=.617) {
    const z = railZ(x);
    if (Math.abs(deckU(x,z)) < halfLength+.15) continue;
    const tie = route([[x-.115,railZ(x-.115)],[x+.115,railZ(x+.115)]],1);
    strip(tie,-1.075,1.075,.045,.145,timber[Math.floor(random()*4)]);
    const plate = route([[x-.079,railZ(x-.079)],[x+.079,railZ(x+.079)]],1);
    for (const side of sides) {
      const w = side*headOffset;
      strip(plate,w-.145,w+.145,.111,.18,0x403b38);
    }
  }
  // Rolled steel section, rusty flanks and a polished running surface.
  const profile = [
    [-.069,.165],[-.069,.196],[-.013,.21],[-.013,.267],[-.035,.274],[-.035,.313],
    [.035,.313],[.035,.274],[.013,.267],[.013,.21],[.069,.196],[.069,.165]
  ];
  const railColors = [0x594039,0x825741,0x644537,0x48362e,0x977766,0xd2d1c9,
                      0x977766,0x48362e,0x644537,0x825741,0x594039,0x48362e];
  for (const side of sides) {
    const section = profile.map(([w,h]) => [side*headOffset+w,h]);
    profiled(railPath,section,railColors,iron);
  }
  finish('Permanent way');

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
  const panelColors = [0xe3b754,0xe6bd63,0xdcae4e,0xe6b553];
  const stations = Array.from({length:13},(_,i)=>halfLength*(i/6-1));
  const floor = stations.map(s => {
    const u = s*.986;
    return [
      dp(u,-1.23,.04),dp(u,-1.23,.17),dp(u,1.23,.17),dp(u,1.23,.04)
    ];
  });
  solid(floor,0x453c33);
  for (const band of [-1,0,1]) {
    const rings = stations.map(u => {
      const v = trackV(u);
      const a = band<0 ? -halfWidth : v+(band===0 ? -.446 : .635);
      const b = band>0 ?  halfWidth : v+(band===0 ?  .446 : -.635);
      const base = .12;
      // A short bevel blends the approaches down to the asphalt.
      if (band===0) return [dp(u,a,base),dp(u,a,.303),dp(u,b,.303),dp(u,b,base)];
      if (band<0) return [dp(u,a,.005),dp(u,a+.01,.045),dp(u,a+.7,.303),
                          dp(u,b,.303),dp(u,b,base),dp(u,a+.7,base)];
      return [dp(u,a,base),dp(u,a,.303),dp(u,b-.7,.303),
              dp(u,b-.01,.045),dp(u,b,.005),dp(u,b-.7,base)];
    });
    // End profiles are concave at the underside of the bevel.
    function panelCap(row,start) {
      const indices = band===0 ? [[0,1,2],[0,2,3]] :
        [[0,1,2],[0,2,5],[5,2,3],[5,3,4]];
      for (const [i,j,k] of indices)
        tri(row[i],row[start?k:j],row[start?j:k],0xa47430);
    }
    panelCap(rings[0],true);
    for (let i=1;i<rings.length;i++) {
      const top = panelColors[(i+band+1)%4];
      const edge = i%2 ? 0xf2ca64 : 0xecc465;
      const dark = 0x8d6638;
      skin(rings[i-1],rings[i],band===0 ? [dark,top,dark,dark] :
        band<0 ? [dark,edge,top,dark,dark,dark] : [dark,top,edge,dark,dark,dark]);
    }
    panelCap(rings[rings.length-1],false);
  }
  finish('Ochre crossing panels and flangeways');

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
      box(0,2.67,.085,1.02,.095,.116,iron);
      for (const lamp of sides) {
        const q = d => p(lamp*.292,2.67,d);
        rod(q(-.035),q(.18),.175,ink,10,.21);
        rod(q(.155),q(.227),.243,0x17191d,12);
        rod(q(.21),q(.265),.168,0x71191b,12);
        rod(q(.246),q(.307),.142,0xe51c21,12,.121);
        // Short projecting sun visor above the lens.
        box(lamp*.292,2.872,.316,.326,.045,.25,ink);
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
      const boom = t => q(-side*.17*t,1.04+.985*t,.261);
      beam(boom(-.49),boom(-.09),.196,.11,iron,front);
      rod(boom(-.12),boom(4.56),.081,stripes(15),8,.052);
      rod(boom(4.53),boom(4.68),.067,0xe85332);
    }
  }
  finish('Warning posts and raised barriers');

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
      rod(post(p,.173),post(p,1.115),.061,0x848983,6);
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
  finish('Kerbs, fences and coastal guard rails');

  // Thin paint follows the ground independently at each edge.
  function paint(points,width,color=white) {
    const path = route(points,1);
    for (let i=1;i<path.length;i++) {
      const a=path[i-1], b=path[i], w=width/2;
      quad(offset(a,-w,.038),offset(a,w,.038),offset(b,w,.038),offset(b,-w,.038),color);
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
  finish('Road markings');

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
  finish('Contact wire and supports');

  const utility = [[-3.88,-5.93],[-4.47,-16.34],[-5.08,-33.66]];
  const runs = [[-.87,10.17,.027],[0,10.17,.027],[.87,10.17,.027],
                [.27,8.2,.036],[-.22,7.36,.051]];
  for (const [i,[x,z]] of utility.entries()) {
    const foot = at(x,z);
    const q = (w,h,d=0) => V(x+w,foot.y+h,z+d);
    rod(q(0,-.166),q(0,10.53),.187,0x93908a,10,.113);
    rod(q(0,.21),q(0,1.37),.197,[ink,yellow,ink,yellow,ink],8);
    beam(q(-1.12,9.87),q(1.12,9.87),.134,.1,iron);
    for (const side of sides) rod(q(0,9.15),q(side*.91,9.85),.032,iron,5);
    for (const [w,h] of runs) {
      if (h<9) beam(q(-.4,h-.11),q(.43,h-.11),.09,.08,iron);
      rod(q(w,h>9 ? 9.88 : h-.112),q(w,h+.044),.039,iron,6);
      rod(q(w,h-.074),q(w,h-.017),.086,porcelain);
    }
    if (i===1) {
      beam(q(-.94,8.63),q(.15,8.63),.36,.12,iron);
      rod(q(-.57,8.68),q(-.57,9.46),.297,0x737e81,10);
      rod(q(-.57,9.42),q(-.57,9.517),.334,0xa1aba8,10);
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
        pts.push(V(x+w,groundAt(x,z)+h-sag,z));
      }
    }
    wire(pts,r);
  }
  finish('Utility poles and distribution lines');
  return group;
}
