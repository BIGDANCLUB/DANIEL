import * as THREE from 'three';

// Dimensions are in metres. Build facing +Z, turning the finished geometry
// through half a turn for the opposite driving end.
export function buildCar({ cab }) {
  if (!['front', 'rear', 'none'].includes(cab)) {
    throw new RangeError("cab must be 'front', 'rear' or 'none'");
  }

  const green = 0x126044, shadowGreen = 0x094332, edgeGreen = 0x247053;
  const cream = 0xffedbd, stripe = 0xe9c779;
  const rubber = 0x141f22, black = 0x10191d, steel = 0x859291;
  const silver = 0xc2c9be, iron = 0x475154, dark = 0x2c3539;
  const roof = 0xa7b1ae, porcelain = 0xe4dfc9;
  const sides = [-1, 1], W = 1.19, L = 5.93, R = 0.26;
  const eave = 3.42, bottom = 0.87;
  const group = new THREE.Group();
  group.name = 'Tram ' + cab;
  const positions = [], colors = [], palette = new Map();
  const material = new THREE.MeshLambertMaterial({ vertexColors: true });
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
  function vertex(p, color) {
    if (!palette.has(color)) palette.set(color, new THREE.Color(color));
    const c = palette.get(color);
    positions.push(p.x, p.y, p.z);
    colors.push(c.r, c.g, c.b);
  }
  function tri(a, b, c, color) {
    vertex(a, color); vertex(b, color); vertex(c, color);
  }
  function quad(a, b, c, d, color) {
    tri(a, b, c, color); tri(a, c, d, color);
  }
  function finish(name) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
    g.computeVertexNormals();
    if (cab === 'rear') g.rotateY(Math.PI);
    const mesh = new THREE.Mesh(g, material);
    mesh.name = name;
    group.add(mesh);
    positions.length = colors.length = 0;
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
  function box(x, y, z, w, h, d, color) {
    const a = rect(x,y,z-d/2,w,h), b = rect(x,y,z+d/2,w,h);
    join(a,b,color); cap(a,color,true); cap(b,color);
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
  }
  function paint(l, r, b, t, d) {
    let y = b;
    for (const [limit, color] of [[0.98,shadowGreen],[1.475,green],
        [1.515,stripe],[2.105,cream],[Infinity,green]]) {
      const top = Math.min(t,limit);
      if (top > y) panel(l,r,y,top,d,color);
      y = Math.max(y,top);
    }
  }
  function windowTile(x,y,w,h,d,margin,radius,kind) {
    const wind = kind === 'wind', sash = kind === 'sash';
    const n = wind ? 4 : 2;
    const loop = (inset, depth) => round(x,y,w-2*inset,h-2*inset,
      radius-inset+margin,n,(u,v) => pt(u,v,depth));
    const rim = loop(margin,d);
    const corners = rect(x,y,d,w,h);
    for (let i = 0; i < 4; i++) {
      const j = i*(n+1), corner = corners[(i+2)%4];
      for (let k = j; k < j+n; k++) tri(corner,rim[k+1],rim[k],green);
      quad(corner,corners[(i+3)%4],rim[(j+n+1)%rim.length],rim[j+n],green);
    }
    const bead = loop(margin+0.024,d+0.012);
    const glass = loop(margin+0.054,d-0.055);
    join(rim,bead,wind ? rubber : silver);
    join(bead,glass,wind ? dark : rubber);
    for (let i = 2; i < glass.length; i++) {
      for (const p of [glass[0],glass[i-1],glass[i]]) {
        vertex(p,p.y > y ? (wind ? 0x345761 : 0x446873) : 0x0d202d);
      }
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
  for (const [y,c] of [[0.98,shadowGreen],[1.475,green],[1.515,stripe],
                        [2.105,cream],[eave,green]]) {
    const next = body(y);
    for (let i = 0; i < last.length; i++) {
      if (i%5 !== 4) quad(last[i],last[i+1],next[i+1],next[i],c);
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
    for (const s of sides) {
      windowTile(s*width/2,2.562,width,1.208,L,0.04,0.136,'wind');
      const pivot = pt(s*0.719,1.978,5.97);
      turned((u,v,z) => pt(s*0.719+u,1.978+v,z),
        [[5.91,0.044],[6.024,0.044,rubber]],8,iron);
      bar(pivot,pt(s*0.423,2.396,5.97),0.036,black);
      bar(pt(s*0.275,2.164,6.003),pt(s*0.576,2.646,6.003),0.032,rubber);
      turned((u,v,z) => pt(s*0.726+u,1.734+v,z),
        [[5.915,0.164],[5.982,0.164,shadowGreen],[6.016,0.13,silver],
         [6.016,0.107,iron],[6.054,0.092,porcelain]],16,0xfff2c2);
      turned((u,v,z) => pt(s*0.752+u,1.305+v,z),
        [[5.914,0.088],[5.98,0.088,dark],[6.012,0.063,silver]],12,0xc42f22);
      // Brake lines loop down from the end beam.
      const hose = [[0.49,0.752,6.007],[0.445,0.404,6.084],
        [0.612,0.284,6.079],[0.774,0.452,5.934],[0.774,0.74,5.794]];
      const path = hose.map(([x,y,z]) => pt(s*x,y,z));
      for (let i=1; i<path.length; i++) bar(path[i-1],path[i],0.054,rubber);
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
  finish('Coachwork and glazing');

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
  cap(base,silver);
  for (const s of sides) {
    const z = ac+s*1.025;
    turned((u,v,y) => pt(u,y,z-v),
      [[4.139,0.532],[4.223,0.532,steel],[4.223,0.465,porcelain],
       [4.185,0.465,iron]],20,dark);
    for (let j=-3; j<=3; j++) {
      const dz = j*0.111;
      box(0,4.231,z+dz,2*Math.sqrt(0.465**2-dz**2),0.067,0.033,steel);
    }
    turned((u,v,y) => pt(u,y,z-v),[[4.164,0.145],[4.303,0.145,iron]],12,steel);
    facing = s;
    for (const k of sides) {
      const x = -s*ac+k*0.905;
      box(x,3.965,0.811,1.44,0.192,0.059,iron);
      for (let i=-1; i<=1; i++) box(x,3.965+i*0.052,0.846,1.365,0.021,0.054,steel);
    }
    facing = 0;
    box(s*0.889,3.719,0,0.069,0.078,9.69,steel);
    for (const z0 of [-4.47,-2.05,2.05,4.47]) box(s*0.889,3.679,z0,0.134,0.098,0.143,iron);
  }
  box(0,4.177,ac,1.224,0.079,0.618,roof);
  for (const s of sides) {
    box(0,3.772,4.381+s*0.32,1.085,0.15,0.415,steel);
    for (let k=-1; k<=1; k++) box(0,3.853,4.381+s*0.32+k*0.107,0.954,0.067,0.053,silver);
  }
  if (cab === 'front') {
    const z = -3.408;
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
        bar(pt(t*0.421,4.076,z+s*0.278),elbow,0.062,dark,0.083);
        bar(elbow,pt(t*0.204,5.171,z+s*0.071),0.054,iron,0.061);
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
  finish('Roof and electrical equipment');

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
    box(0,0.579,center,1.617,0.287,1.012,dark);
    for (const k of sides) {
      const z = center+k*0.769;
      box(0,0.358,z,1.36,0.128,0.128,iron);
      for (const s of sides) {
        facing = s;
        const u = -s*z;
        const wheel = (a,b,d) => pt(u+a,0.36+b,d);
        turned(wheel,[[0.462,0.36],[0.623,0.36,steel],[0.623,0.31,iron],
          [0.586,0.265,dark],[0.586,0.144,black],[0.724,0.144,iron]],16,dark,dark);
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
        for (let i=0;i<3;i++) box(x,0.361+0.078*i,0.938,0.247,0.041,0.22,steel);
      }
    }
    facing = 0;
  }
  finish('Running gear');
  return group;
}
