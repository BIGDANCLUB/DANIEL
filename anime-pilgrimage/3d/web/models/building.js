import * as THREE from 'three';

export const SLOTS = Object.freeze(['plaster','siding','wallTile','concrete','kawara','slate',
  'metalRoof','flatRoof','glass','frame','metal','wood','dark']);

const {abs, min, max, hypot, sqrt, round, floor, cos, sin} = Math;
const clamp = (x,a,b) => min(b,max(a,x));
const EPS = 1e-7;
function random(seed) {
  let s = seed | 0;
  return () => {
    s = (s + 0x6d2b79f5) | 0;
    let n = Math.imul(s ^ s>>>15, 1 | s);
    n ^= n + Math.imul(n ^ n>>>7, 61 | n);
    return ((n ^ n>>>14)>>>0) / 4294967296;
  };
}
const pick = (rng,arr) => arr[floor(rng()*arr.length)];
const tint = (c,f) => c.map(v=>clamp(v*f,.031,.798));
const walls = [[.71,.68,.60],[.69,.70,.69],[.58,.54,.46],[.63,.56,.44],
  [.52,.52,.50],[.76,.74,.68],[.55,.48,.39],[.42,.37,.32],[.23,.15,.105],[.07,.10,.14],[.105,.105,.105]];
const tiles = [[.09,.098,.11],[.075,.076,.079],[.13,.146,.16],[.105,.081,.068],
  [.11,.155,.185],[.16,.13,.105],[.24,.113,.07]];
const steel = [.37,.39,.40], pale = [.62,.615,.57], cement = [.39,.38,.36],
  bronze = [.11,.093,.08], coal = [.056,.061,.065], timber = [.24,.13,.072],
  blue = [.091,.15,.195], porcelain = [.70,.685,.63];

// Separate buffers for each material. Scratch space is reused even for individual
// corners of boxes. Only polygon operations on plans allocate point arrays.
class Batch {
  constructor() {
    this.n = this.k = 0;
    this.data = new Float32Array(11*512);
    this.index = new Uint32Array(768);
  }
  face(b,slotColor,q,count) {
    const ax=q[5]-q[0], ay=q[6]-q[1], az=q[7]-q[2];
    const bx=q[10]-q[0], by=q[11]-q[1], bz=q[12]-q[2];
    const x=ay*bz-az*by, y=az*bx-ax*bz, z=ax*by-ay*bx;
    const len=sqrt(x*x+y*y+z*z);
    if (len<1e-9) return;
    const nx=(b.c*x-b.s*z)/len, ny=y/len, nz=(b.s*x+b.c*z)/len;
    const start=this.n;
    this.n+=count;
    if(this.n*11>this.data.length) {
      const d=new Float32Array(this.data.length*2), i=new Uint32Array(this.index.length*2);
      d.set(this.data); i.set(this.index);
      this.data=d; this.index=i;
    }
    const d=this.data, ix=this.index;
    let j=start*11;
    for(let k=0;k<count*5;k+=5) {
      d[j++]=b.x+b.c*q[k]-b.s*q[k+2]; d[j++]=q[k+1]; d[j++]=b.z+b.s*q[k]+b.c*q[k+2];
      d[j++]=nx; d[j++]=ny; d[j++]=nz; d[j++]=q[k+3]; d[j++]=q[k+4];
      d[j++]=slotColor[0]; d[j++]=slotColor[1]; d[j++]=slotColor[2];
    }
    ix[this.k++]=start; ix[this.k++]=start+1; ix[this.k++]=start+2;
    if(count===4) {ix[this.k++]=start; ix[this.k++]=start+2; ix[this.k++]=start+3;}
    b.tris+=count===4?2:1;
  }
  geometry() {
    const g=new THREE.BufferGeometry();
    const attr=new THREE.InterleavedBuffer(this.data.subarray(0,11*this.n),11);
    for(const [name,size,offset] of [['position',3,0],['normal',3,3],['uv',2,6],['color',3,8]])
      g.setAttribute(name,new THREE.InterleavedBufferAttribute(attr,size,offset));
    g.setIndex(new THREE.BufferAttribute(this.index.subarray(0,this.k),1));
    return g;
  }
}
function put(q,i,x,y,z,u,v) {
  q[i]=x; q[i+1]=y; q[i+2]=z; q[i+3]=u; q[i+4]=v;
}
// Coordinates of a facade as seen from outside: right, up, out.
// A tilted basis also serves for roof fittings.
class Basis {
  constructor(b,x,z,dx,dz,y=0,rise=0) {
    this.b=b; this.x=x; this.z=z; this.y=y;
    this.dx=dx; this.dz=dz;
    this.h=1/hypot(1,rise); this.t=rise*this.h;
  }
  point(i,u,v,w,a=u,d=v) {
    const out=w*this.h-v*this.t;
    put(this.b.q,i,this.x+u*this.dx-out*this.dz,this.y+v*this.h+w*this.t,
      this.z+u*this.dz+out*this.dx,a,d);
  }
  pane(s,c,l,r,a,h,d) {
    if(r-l<EPS||h-a<EPS) return;
    this.point(0,l,a,d); this.point(5,r,a,d);
    this.point(10,r,h,d); this.point(15,l,h,d);
    this.b.batch[s].face(this.b,c,this.b.q,4);
  }
  // Bit mask in front, back, right, left, top, bottom order.
  box(s,c,x,y,z,w,h,d,mask=63) {
    const l=x-w/2,r=x+w/2,a=y-h/2,t=y+h/2,f=z+d/2,k=z-d/2;
    if(mask&1) this.pane(s,c,l,r,a,t,f);
    const b=this.b, dest=b.batch[s];
    if(mask&2) {
      this.point(0,r,a,k,-r,a); this.point(5,l,a,k,-l,a);
      this.point(10,l,t,k,-l,t); this.point(15,r,t,k,-r,t);
      dest.face(b,c,b.q,4);
    }
    for(let side=1;side>=-1;side-=2) {
      if(mask&(side>0?4:8)) {
        const X=side>0?r:l,F=side>0?f:k,K=side>0?k:f;
        this.point(0,X,a,F,0,a); this.point(5,X,a,K,d,a);
        this.point(10,X,t,K,d,t); this.point(15,X,t,F,0,t);
        dest.face(b,c,b.q,4);
      }
      if(mask&(side>0?16:32)) {
        const Y=side>0?t:a,F=side>0?f:k,K=side>0?k:f;
        this.point(0,l,Y,F,l,0); this.point(5,r,Y,F,r,0);
        this.point(10,r,Y,K,r,d); this.point(15,l,Y,K,l,d);
        dest.face(b,c,b.q,4);
      }
    }
  }
}

const dist=(a,b)=>hypot(a[0]-b[0],a[1]-b[1]);
const cross=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
const lerp=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];
const next=(p,i)=>p[(i+1)%p.length];
const prev=(p,i)=>p[(i+p.length-1)%p.length];
function area(p) {
  let sum=0;
  for(let i=1;i<p.length-1;i++) sum+=cross(p[0],p[i],p[i+1]);
  return sum*.5;
}
function simple(p) {
  if(area(p)<.01) return false;
  for(let i=0;i<p.length;i++) {
    const a=p[i],b=next(p,i);
    if(dist(a,b)<.02) return false;
    for(let j=i+2;j<p.length;j++) {
      if(!i&&j===p.length-1) continue;
      const c=p[j],d=next(p,j);
      if(max(a[0],b[0])<min(c[0],d[0])||max(c[0],d[0])<min(a[0],b[0])||
         max(a[1],b[1])<min(c[1],d[1])||max(c[1],d[1])<min(a[1],b[1])) continue;
      if(cross(a,b,c)*cross(a,b,d)<=0&&cross(c,d,a)*cross(c,d,b)<=0) return false;
    }
  }
  return true;
}
function simplify(p,n,tol) {
  p=p.slice();
  while(p.length>3) {
    let best=Infinity,idx=0;
    for(let i=0;i<p.length;i++) {
      const a=prev(p,i),b=p[i],c=next(p,i);
      const err=min(dist(a,b),dist(b,c),abs(cross(a,b,c))/max(EPS,dist(a,c)));
      if(err<best) {best=err; idx=i;}
    }
    if(best>tol&&p.length<=n) break;
    p.splice(idx,1);
  }
  return p;
}
function bounds(p) {
  let l=Infinity,r=-Infinity,a=Infinity,t=-Infinity;
  for(const [x,z] of p) {l=min(l,x);r=max(r,x);a=min(a,z);t=max(t,z);}
  return [l,r,a,t];
}
const rect=([l,r,a,t])=>[[l,a],[r,a],[r,t],[l,t]];
function regularize(p) {
  if(p.length%2) return null;
  const q=p.map(a=>a.slice());
  let last=-1;
  for(let i=0;i<p.length;i++) {
    const a=p[i],b=next(p,i),k=abs(a[0]-b[0])<abs(a[1]-b[1])?0:1;
    if(k===last||abs(a[k]-b[k])>min(.82,.22*dist(a,b)+.09)) return null;
    q[i][k]=next(q,i)[k]=(a[k]+b[k])/2; last=k;
  }
  // Remove survey discrepancies between two continuations of the same
  // grid line, especially the shoulders of a T.
  for(const k of [0,1]) {
    const levels=[...new Set(q.map(a=>a[k]))].sort((a,b)=>a-b);
    for(let j=1;j<levels.length;j++) if(levels[j]-levels[j-1]<.045) {
      const mean=.5*(levels[j]+levels[j-1]);
      for(const v of q) if(v[k]===levels[j]||v[k]===levels[j-1]) v[k]=mean;
    }
  }
  return simple(q)?q:null;
}
function plan(b,ring) {
  let p=ring.filter((a,i)=>dist(a,prev(ring,i))>.015);
  if(p.length<3) return null;
  if(area(p)<0) p.reverse();
  p=simplify(p,80,.055);
  let sx=0,sy=0;
  b.x=b.z=0;
  for(let i=0;i<p.length;i++) {
    const a=p[i],d=next(p,i),theta=4*Math.atan2(d[1]-a[1],d[0]-a[0]),w=dist(a,d)**2;
    sx+=cos(theta)*w; sy+=sin(theta)*w;
    b.x+=a[0]/p.length; b.z+=a[1]/p.length;
  }
  const ang=.25*Math.atan2(sy,sx);
  b.c=cos(ang); b.s=sin(ang);
  p=p.map(([u,v])=>[(u-b.x)*b.c+(v-b.z)*b.s,(v-b.z)*b.c-(u-b.x)*b.s]);
  const aligned=regularize(p);
  if(aligned) p=aligned;
  if(!simple(p)) p=rect(bounds(p));
  return area(p)>.03?p:null;
}
function offset(p,distance) {
  for(let d=distance;abs(d)>.035;d*=.55) {
    const q=[];
    for(let i=0;i<p.length;i++) {
      const a=prev(p,i),b=p[i],c=next(p,i),u=dist(a,b),v=dist(b,c);
      const x=(b[1]-a[1])/u,z=(a[0]-b[0])/u,X=(c[1]-b[1])/v,Z=(b[0]-c[0])/v;
      const k=1+x*X+z*Z;
      if(k<.33) break;
      q.push([b[0]+d*(x+X)/k,b[1]+d*(z+Z)/k]);
    }
    if(q.length===p.length&&simple(q)&&q.every((a,i)=>{
      const m=next(q,i),n=next(p,i);
      return (m[0]-a[0])*(n[0]-p[i][0])+(m[1]-a[1])*(n[1]-p[i][1])>0;
    })) return q;
  }
  return p;
}
function triangulate(p) {
  if(p.length===4&&p.every((v,i)=>cross(prev(p,i),v,next(p,i))>0)) return [[0,1,2],[0,2,3]];
  return THREE.ShapeUtils.triangulateShape(p.map(([x,z])=>new THREE.Vector2(x,z)),[]);
}
function inside(p,x,z) {
  let hit=false;
  for(let i=0;i<p.length;i++) {
    const a=p[i],c=next(p,i);
    if((a[1]>z)!==(c[1]>z)&&x<a[0]+(z-a[1])*(c[0]-a[0])/(c[1]-a[1])) hit=!hit;
  }
  return hit;
}

// A rectilinear roof is the upper envelope of equal-pitch hips on all
// maximal rectangles in its plan. This preserves re-entrant valleys even
// when the two wings have different widths.
function rectangles(p) {
  if(p.length>18||p.some(([x,z],i)=>x!==next(p,i)[0]&&z!==next(p,i)[1])) return [];
  if(p.length===4) return [bounds(p)];
  const coords=k=>[...new Set(p.map(v=>v[k]))].sort((a,b)=>a-b);
  const X=coords(0),Z=coords(1),result=[];
  const rows=Z.slice(1).map((z,j)=>X.slice(1).map((x,i)=>inside(p,(x+X[i])/2,(z+Z[j])/2)));
  for(let a=0;a<rows.length;a++) {
    const mask=rows[a].slice();
    for(let t=a;t<rows.length;t++) {
      for(let i=0;i<mask.length;i++) mask[i]&&=rows[t][i];
      for(let l=0;l<mask.length;l++) if(mask[l]) {
        let r=l+1;
        while(mask[r]) r++;
        const full=row=>row&&row.slice(l,r).every(Boolean);
        if(!full(rows[a-1])&&!full(rows[t+1])) result.push([X[l],X[r],Z[a],Z[t+1]]);
        l=r-1;
      }
    }
  }
  return result;
}
const value=(f,p)=>f[0]*p[0]+f[1]*p[1]+f[2];
const diff=(f,g)=>[f[0]-g[0],f[1]-g[1],f[2]-g[2]];
function clip(p,f,side=1) {
  const out=[];
  for(let i=0;i<p.length;i++) {
    const a=p[i],b=next(p,i),v=value(f,a)*side,w=value(f,b)*side;
    if(v>=-EPS) out.push(a);
    if((v>EPS&&w<-EPS)||(v<-EPS&&w>EPS)) out.push(lerp(a,b,v/(v-w)));
  }
  return out;
}
function subtract(p,planes,face,prior) {
  const cuts=[];
  for(const g of planes) {
    const f=diff(g,face);
    if(!f[0]&&!f[1]) {
      if(f[2]<-EPS||(!prior&&abs(f[2])<EPS)) return [p];
    } else cuts.push(f);
  }
  const pieces=[];
  for(const f of cuts) {
    const outside=clip(p,f,-1);
    if(area(outside)>EPS) pieces.push(outside);
    p=clip(p,f);
    if(area(p)<EPS) return pieces;
  }
  return pieces;
}
function hips(parts) {
  const planes=parts.map(([l,r,a,t])=>[[1,0,-l],[-1,0,r],[0,1,-a],[0,-1,t]]);
  const out=[];
  for(let i=0;i<parts.length;i++) for(const f of planes[i]) {
    let p=rect(parts[i]);
    for(const g of planes[i]) if(g!==f) p=clip(p,diff(g,f));
    if(area(p)<EPS) continue;
    let polys=[p];
    for(let j=0;j<parts.length;j++) if(j!==i) {
      polys=polys.flatMap(q=>subtract(q,planes[j],f,j<i));
    }
    for(const q of polys) out.push({p:q,f});
  }
  return out;
}
function gables(p,k,m) {
  const F=k?[0,1,-m]:[1,0,-m],out=[];
  const cells=p.length===4&&p.every((v,i)=>cross(prev(p,i),v,next(p,i))>0)?
    [p]:triangulate(p).map(t=>t.map(i=>p[i]));
  for(const cell of cells) for(const sign of [1,-1]) {
    const q=clip(cell,F,sign);
    if(area(q)>EPS) out.push({p:q,f:[-sign*F[0],-sign*F[1],sign*m]});
  }
  return out;
}
// Split T-junctions before conversion to float32. Otherwise a long edge
// and its two independently rounded neighbors can leave a hairline crack.
function conform(faces) {
  const vertices=faces.flatMap(o=>o.p);
  for(const cell of faces) {
    const p=cell.p,q=[];
    for(let i=0;i<p.length;i++) {
      const a=p[i],d=next(p,i),l=dist(a,d);
      const extra=vertices.filter(m=>abs(cross(a,d,m))<EPS*l&&
        max(dist(a,m),dist(d,m))<l-EPS).sort((u,v)=>dist(u,a)-dist(v,a));
      q.push(a);
      for(const m of extra) if(dist(q[q.length-1],m)>EPS) q.push(m);
    }
    if(q.length>p.length) {
      cell.center=p.reduce((s,v)=>[s[0]+v[0]/p.length,s[1]+v[1]/p.length],[0,0]);
      cell.p=q;
    }
  }
}
function roofPlan(b,p) {
  const outer=b.lod===2?p:offset(p,b.over);
  const parts=rectangles(outer);
  let faces=[];
  if(parts.length&&parts.length<=8&&(parts.length>1||!b.gable)) faces=hips(parts);
  let k=-1,m=0;
  if(!faces.length||abs(faces.reduce((s,o)=>s+area(o.p),0)-area(outer))>.00001) {
    const [l,r,a,t]=bounds(outer);
    k=((r-l>=t-a)!==!!b.across)?1:0;
    m=k?(a+t)/2:(l+r)/2;
    faces=gables(outer,k,m);
  }
  if(k<0&&parts.length>1) conform(faces);
  let low=Infinity,high=-Infinity;
  for(const cell of faces) for(const a of cell.p) {
    const h=value(cell.f,a);
    low=min(low,h); high=max(high,h);
  }
  const pitch=(b.ridge-b.eave)/max(EPS,high-low);
  return {faces,k,m,low,pitch,outer};
}
function surface(b,s,c,p,f,base,slope,down=false) {
  const L=hypot(1,slope),dx=f[0],dz=f[1];
  for(let i=1;i<p.length-1;i++) {
    for(let j=0;j<3;j++) {
      const v=p[j===0?0:(down?i+j-1:i+2-j)];
      put(b.q,j*5,v[0],base+slope*value(f,v),v[1],-dz*v[0]+dx*v[1],(dx*v[0]+dz*v[1])*L);
    }
    b.batch[s].face(b,c,b.q,3);
  }
}
// Span a tilted rectangular section along a 3D segment.
function beam(b,s,c,a,d,y,Y,w,h) {
  const len=dist(a,d);
  if(len<.055) return;
  const dx=(d[0]-a[0])/len,dz=(d[1]-a[1])/len;
  const v=new Basis(b,a[0],a[1],-dz,dx,y);
  // Local up is the long axis. For descending spans, reverse the ends.
  if(Y<y) return beam(b,s,c,d,a,Y,y,w,h);
  v.t=len/hypot(len,Y-y); v.h=(Y-y)/hypot(len,Y-y);
  const length=hypot(len,Y-y);
  if(b.detail||h<.08) {
    v.box(s,c,0,length/2,0,w,length,h);
    return;
  }
  // Rolled ridge with a flared foot and closed ends.
  const profile=[[.56,-.73],[.56,-.29],[.36,.38],[0,.58],[-.36,.38],[-.56,-.29],[-.56,-.73]];
  for(let i=0;i<profile.length;i++) {
    const [X,Z]=profile[i],[U,V]=next(profile,i);
    const a=X*w,d=Z*h,e=U*w,f=V*h,D=hypot(a-e,d-f);
    v.point(0,a,0,d,0,0); v.point(5,a,length,d,length,0);
    v.point(10,e,length,f,length,D); v.point(15,e,0,f,0,D);
    b.batch[s].face(b,c,b.q,4);
    for(const end of [0,length]) {
      v.point(0,0,end,0,0,0);
      v.point(end?10:5,a,end,d,a,d); v.point(end?5:10,e,end,f,e,f);
      b.batch[s].face(b,c,b.q,3);
    }
  }
}
function lineBasis(b,a,c) {
  const l=dist(a,c);
  return new Basis(b,c[0],c[1],(a[0]-c[0])/l,(a[1]-c[1])/l);
}
function skirt(b,p,roof,thick) {
  const {k,m,pitch,low}=roof;
  for(let i=0;i<p.length;i++) {
    const a=p[i],c=next(p,i),L=dist(a,c),v=lineBasis(b,a,c);
    const t=k<0?-1:(m-c[k])/(a[k]-c[k]);
    const ts=t>EPS&&t<1-EPS?[0,t,1]:[0,1];
    const H=u=>b.eave+(k<0?0:(-abs(lerp(c,a,u)[k]-m)-low)*pitch);
    for(let j=1;j<ts.length;j++) {
      const x=ts[j-1],z=ts[j],l=x*L,r=z*L,y=H(x),h=H(z);
      if(thick) {
        v.point(0,l,y-b.thick,0); v.point(5,r,h-b.thick,0);
        v.point(10,r,h,0); v.point(15,l,y,0);
        b.batch.metal.face(b,b.trim,b.q,4);
        if(b.detail<2&&abs(y-h)<.01&&L>.55) {
          v.box('metal',b.gutter,(l+r)/2,y-.127,.079,r-l-.03,.116,.15, b.detail===0?63:53);
          if(!b.detail) {
            v.box('metal',b.gutter,(l+r)/2,y-.057,.165,r-l-.108,.048,.055,53);
            v.pane('metal',b.cap,l,r,y-.043,y+.017,.033);
          }
        }
      } else {
        const bottom=b.eave-b.thick;
        if(max(y,h)<b.eave+EPS) continue;
        v.point(0,l,bottom,0); v.point(5,r,bottom,0);
        let n=2;
        if(h>b.eave+EPS) v.point(n++*5,r,h-b.thick,0);
        if(y>b.eave+EPS) v.point(n++*5,l,y-b.thick,0);
        b.batch[b.wall].face(b,b.paint,b.q,n);
      }
    }
  }
}
// Pair collinear intervals of adjoining polygons. One long edge can abut
// multiple shorter ones after clipping. Omit internal seams on a single plane.
function caps(b,roof,base) {
  const {faces,pitch}=roof;
  const edges=[];
  for(const {p,f} of faces) for(let i=0;i<p.length;i++) {
    const a=p[i],c=next(p,i),l=dist(a,c);
    if(l<.16) continue;
    const dx=(c[0]-a[0])/l,dz=(c[1]-a[1])/l;
    for(const e of edges) {
      if(e.f[0]===f[0]&&e.f[1]===f[1]) continue;
      if(abs(cross(a,c,e.a))>EPS*l||abs(cross(a,c,e.c))>EPS*l) continue;
      const start=max(0,(e.c[0]-a[0])*dx+(e.c[1]-a[1])*dz);
      const end=min(l,(e.a[0]-a[0])*dx+(e.a[1]-a[1])*dz);
      if(end-start<.16) continue;
      const A=lerp(a,c,start/l),C=lerp(a,c,end/l);
      const valley=dz*f[0]-dx*f[1]<0;
      const y=base+pitch*value(f,A),h=base+pitch*value(f,C);
      if(valley&&b.detail>0) continue;
      const main=abs(y-h)<.01;
      if(main&&roof.k>=0) {
        // Project beyond the bargeboards, keeping their ends distinct.
        if(abs(value(f,A)-roof.low)>EPS) {
          const atEdge=P=>roof.outer.some((v,i)=>abs(cross(v,next(roof.outer,i),P))<EPS);
          if(atEdge(A)) {A[0]-=dx*.047; A[1]-=dz*.047;}
          if(atEdge(C)) {C[0]+=dx*.047; C[1]+=dz*.047;}
        }
      }
      const lift=valley?.052:main?.07:.045;
      beam(b,'metal',valley?b.gutter:b.cap,A,C,y+lift,h+lift,valley?.135:main?.24:.17,valley?.048:main?.155:.122);
    }
    edges.push({a,c,f});
  }
}
function roofExtras(b,roof,base) {
  const {faces,pitch}=roof;
  let best=0,target;
  for(const {p,f} of faces) {
    const south=-(f[0]*b.s+f[1]*b.c),score=area(p)*(south+.4);
    if(score>best) {best=score;target={p,f};}
  }
  if(!target) return;
  const {p,f}=target;
  const q=p.map(([x,z])=>[-x*f[1]+z*f[0],x*f[0]+z*f[1]]);
  const [l,r,a,t]=bounds(q),L=hypot(1,pitch);
  const basis=new Basis(b,0,0,-f[1],f[0],base+pitch*f[2],1/max(EPS,pitch));
  const rng=random(b.seed+255),type=rng();
  if(type<.26) {
    const cols=min(7,floor((r-l-.7)/1.55)),rows=min(4,floor(((t-a)*L-.7)/1.02));
    let placed=0;
    for(let j=0;j<rows;j++) for(let i=0;i<cols;i++) {
      const u=(l+r)/2+(i-(cols-1)/2)*1.55,v=a*L+.89+j*1.02;
      if(![-.79,.79].every(x=>[-.52,.52].every(y=>inside(q,u+x,(v+y)/L)))) continue;
      placed++;
      basis.box('frame',steel,u,v,.067,1.534,1,.16,29);
      basis.pane('glass',[.033,.055,.095],u-.73,u+.73,v-.461,v+.461,.18);
      if(!b.detail) {
        basis.pane('frame',steel,u-.009,u+.009,v-.46,v+.46,.212);
        basis.pane('frame',steel,u-.73,u+.73,v-.009,v+.009,.245);
      }
    }
    if(placed) return;
  }
  if(type>.53||b.detail) return;
  const x=p.reduce((s,v)=>s+v[0],0)/p.length,z=p.reduce((s,v)=>s+v[1],0)/p.length;
  const y=base+pitch*value(f,[x,z]);
  const mast=new Basis(b,x,z,.8,.6);
  mast.box('metal',steel,0,y+.92,0,.054,2.05,.054);
  mast.box('metal',b.cap,0,y+.07,0,.26,.26,.26);
  mast.box('metal',steel,0,y+1.86,0,1.42,.042,.042);
  for(let i=0;i<8;i++) mast.box('metal',pale,.65-i*.18,y+1.907,0,.029,.029,.45+i*.055);
}
function pitched(b,p) {
  const roof=roofPlan(b,p),{outer,k,faces,pitch,low}=roof;
  b.roofShape=roof;
  const base=b.eave-low*pitch;
  for(const {p:cell,f,center} of faces) {
    if(center) {
      for(let j=0;j<cell.length;j++) surface(b,b.roof,b.tile,[center,cell[j],next(cell,j)],f,base,pitch);
    } else surface(b,b.roof,b.tile,cell,f,base,pitch);
    if(b.lod!==2&&k>=0) surface(b,'plaster',b.soffit,cell,f,base-b.thick,pitch,true);
  }
  if(k>=0) skirt(b,p,roof,false);
  if(b.lod===2) return;
  if(k<0) for(const tri of triangulate(outer))
    surface(b,'plaster',b.soffit,tri.map(i=>outer[i]),[0,1,0],b.eave-b.thick,0,true);
  skirt(b,outer,roof,true);
  if(b.detail<2) caps(b,roof,base);
  if(b.detail<2&&b.kind==='house') roofExtras(b,roof,base);
}

function fan(v,x,y,d,r) {
  const b=v.b;
  for(let i=0;i<10;i++) {
    const a=Math.PI*i/5,t=a+Math.PI/5;
    v.point(0,x,y,d);
    v.point(5,x+r*cos(a),y+r*sin(a),d);
    v.point(10,x+r*cos(t),y+r*sin(t),d);
    b.batch.dark.face(b,coal,b.q,3);
  }
  for(let i=-2;i<=2;i++) v.pane('metal',steel,x-r*.82,x+r*.82,y+i*r*.3-.011,y+i*r*.3+.011,d+.032);
}
function cooler(v,x,y,d,detail) {
  v.box('metal',pale,x,y+.34,d,.87,.62,.39);
  if(detail===0) {
    fan(v,x-.104,y+.34,d+.23,.247);
    v.pane('metal',steel,x+.2,x+.218,y+.066,y+.62,d+.23);
    for(const sign of [-1,1]) v.box('metal',cement,x+.29*sign,y+.03,d,.11,.084,.48,31);
  }
}
// Reserve a clear interior rectangle, including on concave flat roofs.
function serviceArea(p) {
  const [l,r,a,t]=bounds(p);
  if(p.length===4&&rectangles(p).length) return [l,r,a,t];
  const n=20,dx=(r-l)/n,dz=(t-a)/n,heights=new Int32Array(n);
  let best=0,out=null;
  for(let j=0;j<n;j++) {
    for(let i=0;i<n;i++) {
      const x=l+i*dx,z=a+j*dz;
      heights[i]=inside(p,x,z)&&inside(p,x+dx,z)&&inside(p,x,z+dz)&&inside(p,x+dx,z+dz)
        &&!p.some(v=>v[0]>x&&v[0]<x+dx&&v[1]>z&&v[1]<z+dz)?heights[i]+1:0;
      let h=heights[i];
      for(let k=i;k>=0&&h;k--) {
        h=min(h,heights[k]);
        const w=i-k+1;
        if(h*w>best) {best=h*w;out=[l+dx*k,x+dx,z+dz*(1-h),z+dz];}
      }
    }
  }
  return out;
}
function equipment(b,p,y) {
  const clear=serviceArea(p);
  if(!clear) return;
  const [l,r,a,t]=clear,turn=t-a>r-l;
  const W=max(r-l,t-a),D=min(r-l,t-a);
  if(W<3||D<2.3) return;
  const v=new Basis(b,(l+r)/2,(a+t)/2,turn?0:1,turn?1:0,y);
  const rng=random(b.seed+130),x=-W/2+min(W*.34,2.8+rng()*W*.17),z=-D/2+min(2.6,D*.45);
  const large=W>=7&&D>5.4&&(b.kind!=='shop'||W>12);
  if(large) {
    v.box('concrete',b.paint,x,1.27,z,3.55,2.54,2.92,31);
    v.box('metal',cement,x,2.61,z,3.78,.15,3.13);
    if(!b.detail) {
      v.box('metal',pale,x+.65,1.08,z+1.50,1,2.16,.10,61);
      v.pane('glass',blue,x+.47,x+.83,1.18,1.84,z+1.59);
      v.box('metal',steel,x-.95,1.78,z+1.56,1,.56,.2,61);
      for(let i=0;i<5;i++) v.pane('dark',coal,x-1.4,x-.5,1.55+i*.096,1.596+i*.096,z+1.705);
      for(const sign of [-1,1]) v.box('metal',steel,x-1.96,1.74,z+sign*.24,.054,3.48,.054);
      for(let i=0;i<10;i++) v.box('metal',steel,x-1.96,.34+i*.32,z,.044,.042,.47);
    }
  }
  if(!b.detail&&large&&D>8) {
    // Low exhaust curbs and a duct to the stairwell.
    const run=min(3,floor((W/2-x-5.6)/2.3));
    if(run>0) {
      v.box('metal',steel,x+1.09+run*1.12,.25,z,run*2.24-1.45,.38,.49);
      for(let j=0;j<run;j++) {
        const u=x+3.18+2.24*j;
        v.box('concrete',cement,u,.22,z,1.48,.46,1.39,31);
        v.box('metal',pale,u,.65,z,1.26,.48,1.14);
        v.box('metal',steel,u,.95,z,1.43,.15,1.31);
        for(let i=0;i<4;i++)
          v.pane('dark',coal,u-.52,u+.52,.51+i*.085,.56+i*.085,z+.61);
      }
    }
    for(let j=0;j<3;j++) {
      const u=x-1.1+j*.85;
      v.box('metal',steel,u,.27,.94,.157,.54,.157,15);
      v.box('metal',cement,u,.554,.94,.31,.12,.31);
    }
  }
  const tank=large&&W>12&&D>6;
  if(tank) {
    const tx=W*.5-2.36,tz=z+.12;
    v.box('metal',steel,tx,.405,tz,1.91,.81,1.82,31);
    v.box('metal',porcelain,tx,1.745,tz,2.38,1.87,2.15);
    if(!b.detail) {
      for(const sign of [-1,1]) {
        v.box('metal',steel,tx+sign*.59,1.78,tz,.065,1.91,2.23);
        v.box('metal',steel,tx,1.78,tz+sign*.52,2.46,1.99,.062);
      }
      v.box('metal',steel,tx+.2,2.85,tz,.49,.15,.5);
      v.box('metal',pale,tx+1.39,1.08,tz,.14,2.16,.14);
      v.box('metal',pale,tx+1.23,2.19,tz,.48,.14,.224);
    }
  }
  if(D>6||!large) {
    const Z=D*.5-1.35;
    v.box('metal',steel,-W*.5+1.48,.115,Z,1.22,.24,1.06,31);
    if(!b.detail) v.box('metal',pale,-W*.5+1.48,.30,Z,1.13,.16,.96);
    const count=min(b.detail?3:3+floor(rng()*5),floor((W-3.8)/1.24));
    for(let i=0;i<count;i++) cooler(v,W*.5-1.6-i*1.24,0,Z,b.detail);
    if(!b.detail&&count>0) {
      v.box('metal',steel,W*.5-1.6-(count-1)*.62,.11,Z-.48,count*1.24,.19,.22);
      if(large) {
        const length=Z-.48-z;
        v.box('metal',pale,x,.128,z+length/2,.27,.246,length);
        const end=W*.5-1.6-count*1.24+.62;
        if(end>x) v.box('metal',steel,(x+end)/2,.102,Z-.48,end-x,.152,.25);
      }
    }
  }
}
function flat(b,p) {
  const top=max(b.ridge,b.eave),y=b.lod===2?top:min(top-.42,max(top-.92,b.eave));
  b.wallTop=y;
  for(const tri of triangulate(p)) surface(b,'flatRoof',b.tile,tri.map(i=>p[i]),[0,1,0],y,0);
  if(b.lod===2) return;
  const inner=offset(p,-.185);
  for(let i=0;i<p.length;i++) {
    const a=p[i],c=next(p,i),L=dist(a,c),v=lineBasis(b,a,c);
    if(inner===p) {
      v.box('concrete',b.paint,L/2,(top+y)/2,-.09,L,top-y,.18,31);
    } else {
      v.pane(b.wall,b.paint,0,L,y,top,0);
      const A=inner[i],C=next(inner,i);
      lineBasis(b,C,A).pane('concrete',cement,0,dist(A,C),y,top,0);
      const strip=[a,c,C,A];
      for(let j=0;j<4;j++) {
        const [x,z]=strip[3-j];
        put(b.q,j*5,x,top,z,x,-z);
      }
      b.batch.metal.face(b,steel,b.q,4);
    }
    if(b.detail===0&&L>5&&b.kind!=='shop') {
      v.box('metal',steel,L/2,top+.58,-.09,L-.36,.055,.063);
      v.box('metal',steel,L/2,top+.26,-.09,L-.36,.036,.04);
      const spans=Math.ceil(L/1.85);
      for(let j=0;j<=spans;j++) v.box('metal',steel,.20+(L-.40)*j/spans,top+.28,-.09,.052,.56,.052,15);
    }
  }
  if(b.detail<2) equipment(b,p,y);
}

function opening(v,o) {
  const b=v.b,{x,y,w,h,door,shutter}=o;
  const l=x-w/2,r=x+w/2,t=y+h;
  const sash=door?b.door:b.frame;
  const glass=tint(b.glass,o.shade);
  if(b.lod===1) {
    v.pane('frame',sash,l,r,y,t,.045);
    if(b.detail<3) v.pane(door?'wood':'glass',door?timber:glass,l+.076,r-.076,y+.076,t-.076,.085);
    if(!door&&b.detail===1&&w>1.25) v.pane('frame',sash,x-.032,x+.032,y+.08,t-.08,.122);
    return;
  }
  // The four returns meet the actual cut in the wall. The glazing is
  // a tenth of a metre behind the wall plane.
  v.box('frame',sash,l-.04,y+h/2,-.032,.08,h,.144,4);
  v.box('frame',sash,r+.04,y+h/2,-.032,.08,h,.144,8);
  v.box('frame',sash,x,y-.04,-.032,w,.08,.144,16);
  v.box('frame',sash,x,t+.04,-.032,w,.08,.144,32);
  for(const sign of [-1,1]) {
    const m=x+sign*(w/2-.024);
    v.pane('frame',sash,m-.052,m+.052,y-.028,t+.028,.04);
  }
  v.pane('frame',sash,l+.076,r-.076,t-.075,t+.028,.04);
  v.pane('frame',sash,l+.076,r-.076,y-.028,y+.075,.04);
  // Inner frame meets glazing and closes the back of the reveal.
  if(door) v.pane('wood',b.door,l,r,y,t,-.103);
  else {
    const privacy=h<1||o.shade>1.1;
    const pane=privacy?tint(glass,1.65):glass;
    v.pane('glass',pane,l,x,y,t,-.103);
    v.pane('glass',w>1?tint(pane,o.shade<.9?1.25:.86):pane,x,r,y,t,-.103);
    if(!b.detail&&!b.apt&&!b.school) {
      // Exposed extrusions, with the two sliding tracks at different depths.
      for(const side of [-1,1]) {
        const left=side<0?l:x,right=side<0?x:r,d=side<0?-.056:-.018;
        v.pane('frame',sash,left+.022,right-.022,y+.062,y+.115,d);
        v.pane('frame',sash,left+.022,right-.022,t-.12,t-.052,d);
        const u=side<0?left+.074:right-.074;
        v.box('frame',sash,u,y+h*.5,-.046,.046,h-.156,.094,13);
      }
      if(h>1.55) v.pane('frame',sash,l+.045,r-.045,y+.68,y+.718,.075);
    }
  }
  if(door) {
    v.pane('glass',blue,l+.115,l+.238,y+.23,t-.20,-.062);
    if(!b.detail) {
      v.box('metal',steel,r-.18,y+1,.04,.042,.54,.076);
      v.box('metal',steel,r-.18,y+1,-.048,.112,.12,.134,60);
      v.box('metal',steel,r+.14,y+1.34,.052,.135,.23,.108,61);
    }
  } else {
    const n=w>3?round(w/.95):w>1?2:1;
    for(let j=1;j<n;j++) {
      const X=l+j*w/n;
      if(!b.detail) v.box('frame',sash,X,y+h/2,-.01,.059,h-.17,.105,13);
      else v.pane('frame',sash,X-.031,X+.031,y,t,-.04);
    }
    if(b.school||o.transom) v.pane('frame',sash,l+.04,r-.04,t-.393,t-.335,.078);
    if(!b.detail) {
      v.box('frame',sash,x,y-.075,.046,w+.108,.074,.162,61);
      if(shutter) {
        v.box('metal',b.trim,x,t+.16,.081,w+.17,.243,.215,61);
        v.pane('dark',b.gutter,l-.04,r+.04,t+.035,t+.063,.222);
        if(o.shade<.84) {
          const lower=t-h*(o.shade<.76?.93:.32);
          v.pane('metal',b.trim,l,r,lower,t,.115);
          for(let Y=lower+.02;Y<t-.02;Y+=.093)
            v.pane('metal',b.gutter,l,r,Y,Y+.017,.15);
        }
      }
    }
  }
}

function gallery(v,l,r,y,n,north) {
  const b=v.b,w=r-l,x=(l+r)/2,d=north?1.27:b.apt?1.55:1.04;
  if(w<1.3) return;
  const panel=!north&&(b.apt||b.solid);
  const color=b.apt?b.paint:b.accent;
  if(b.lod===1) {
    v.box('concrete',color,x,y+.43,d*.5,w,1.14,d,61);
    return;
  }
  v.box('concrete',b.paint,x,y-.065,d*.5,w,.20,d,61);
  const front=d-.064;
  if(north) {
    // The service corridor has a curb, open horizontal rails and a cover
    // over the uppermost doors. The sunny elevation has privacy walls.
    v.box('concrete',cement,x,y+.20,front,w,.33,.125,31);
    for(let j=0;j<3;j++) v.box('frame',b.frame,x,y+.51+.153*j,front,w-.32,.039,.055);
    for(let j=1;j<2*n;j++)
      v.box('frame',b.frame,l+.055+(w-.11)*j/(2*n),y+.677,front,.052,.622,.056,15);
    if(y+b.storey>b.wallTop)
      v.box('concrete',b.paint,x,b.wallTop-.132,d*.5,w+.11,.17,d+.11,61);
  } else if(panel) {
    v.box(b.wall,color,x,y+.475,front,w,.88,.126,31);
    for(const sign of [-1,1]) v.box(b.wall,color,x+sign*(w/2-.07),y+.475,(d-.127)/2,.14,.88,d-.127,28);
  } else {
    const bars=Math.ceil(w/.145);
    for(let i=0;i<=bars;i++) v.box('frame',b.frame,l+.06+(w-.12)*i/bars,y+.528,front,.034,.96,.045,15);
    v.box('frame',b.frame,x,y+.16,front,w,.048,.075);
  }
  const rail=panel?1.095:1.02;
  v.box('frame',b.frame,x,y+rail,front,w+.025,.064,.085);
  for(const sign of [-1,1]) {
    const X=x+sign*(w/2-.063);
    v.box('frame',b.frame,X,y+rail,(front-.0425)/2,.068,.064,front-.0425,60);
    if(north) v.box('concrete',b.paint,X,y+.511,(front-.063)/2,.126,.952,front-.063,29);
    if(!panel&&!north) for(let j=1;j<=6;j++) v.box('frame',b.frame,X,y+.528,front*j/7,.04,.96,.035,15);
  }
  const count=panel?Math.ceil(w/1.45):0;
  for(let j=0;j<=count&&panel;j++) v.box('frame',b.frame,l+.063+(w-.126)*j/count,y+1,front,.057,.19,.056,15);
  for(let i=0;i<n;i++) {
    const u=l+w*(i+.5)/n,bay=w/n;
    if(i>0&&b.apt) {
      const X=u-bay/2;
      if(north) v.box('concrete',b.paint,X,y+b.storey/2-.09,d-.26,.25,b.storey-.19,.28,15);
      else v.box('metal',pale,X,y+1.06,d*.46,.067,1.96,d*.84,63);
    }
    if(!north&&b.detail===0&&bay>2&&b.rng()<.77) {
      const len=min(2.82,bay-.42);
      for(const j of [-1,1]) v.box('metal',steel,u+j*len*.39,y+1.397,front,.046,.79,.056);
      v.box('metal',pale,u,y+1.825,front,len,.038,.038);
    }
  }
}
function entry(v,o) {
  const b=v.b,{x,y,h,w}=o;
  const wide=w+.72,top=y+h+.24;
  v.box('metal',b.trim,x,top,.54,wide,.136,1.11,61);
  if(b.lod===1) return;
  v.box('concrete',cement,x,b.ground-.19,.44,wide+.04,.64,.92,61);
  v.box('concrete',b.paint,x,b.ground+.193,.38,wide-.12,.14,.68,61);
  v.box('metal',steel,x,top-.104,.76,wide-.07,.084,.48,45);
  if(b.kind==='shop') v.box('metal',b.accent,x,top+.18,.97,wide,.27,.19);
}
function facade(b,side,index) {
  const {v,L}=side,rng=b.rng;
  const south=index===b.south,north=index===b.north;
  const corridor=b.apt&&north&&L>3.4;
  const front=b.apt?south&&L>3.4:b.kind==='house'&&south&&b.balcony&&L>3.55;
  const doorSide=index===b.entrance;
  const G=b.ground,H=b.wallTop,fh=b.storey;
  if(b.lod===2||L<1.35||H-G<1.8) {
    v.pane(b.wall,b.paint,0,L,G-1.5,H,0); return;
  }
  const house=b.kind==='house',shed=b.kind==='shed',shop=b.kind==='shop';
  const margin=min(.7,L*.11),span=L-2*margin;
  const density=b.detail>=3?1.65:1;
  const bays=clamp(round(span/((b.apt?(front||north?4.65:4):b.school?5.6:shop?3.7:3.32)*density)),1,24);
  const bay=span/bays;
  const entranceBay=side.entryLeft?0:bays-1;
  const balconyBays=b.apt?bays:b.wide?min(2,bays):1;
  const balconyStart=side.entryLeft?bays-balconyBays:0;
  const accent=house&&b.twoTone;
  const detailed=b.lod===0&&!b.detail;
  for(let f=0;f<b.floors;f++) {
    const base=G+f*fh,bot=f?base:G-1.5,top=f+1===b.floors?H:base+fh;
    const color=accent&&f===0?b.accent:b.paint;
    const slot=accent&&f===0?'siding':b.wall;
    const balcony=front&&(f>0||b.apt);
    let left=0;
    for(let i=0;i<bays;i++) {
      const door=corridor||(doorSide&&!f&&i===entranceBay);
      const tall=balcony&&i>=balconyStart&&i<balconyStart+balconyBays||shop&&!f;
      const small=!door&&!tall&&!b.school&&(north||shed||rng()<.18);
      if(!door&&!tall&&!b.school&&(shed||rng()<(north?.27:.14))) continue;
      const x=margin+(i+.5)*bay+(corridor?-.18*bay:0);
      const sill=door?.30:tall?.275:small?1.36:b.school?.81:.78;
      const crown=min(fh-.32,small?2.09:door?2.34:b.school?2.52:2.27);
      const w=min(bay-(b.school?.20:.34),door?(shed?2.55:1.025):small?pick(rng,[.66,1.19]):
        b.school?5.85:shop?3.28:tall?pick(rng,[2.49,2.55,2.04]):b.apt?1.78:pick(rng,[1.63,1.69,1.82,2.2]));
      if(w<.43||crown-sill<.35) continue;
      const o={x,y:base+sill,h:crown-sill,w,door,shade:.71+rng()*.52,
        shutter:house&&!door&&!small&&crown+.34<fh&&rng()<.58,transom:shop||tall&&b.transom};
      if(b.lod===0) {
        const l=x-w/2,r=x+w/2;
        v.pane(slot,color,left,l,bot,top,0);
        v.pane(slot,color,l,r,bot,o.y,0);
        v.pane(slot,color,l,r,o.y+o.h,top,0);
        left=r;
      }
      opening(v,o);
      if(door&&!corridor&&L>2.1&&!(shop&&south)) entry(v,o);
      if(corridor&&bay>3.4&&b.detail<2) {
        const X=x+bay*.40;
        v.pane('frame',b.frame,X-.51,X+.51,base+1.31,base+2.16,.043);
        v.pane('glass',b.glass,X-.44,X+.44,base+1.38,base+2.09,.082);
        if(detailed) v.box('metal',steel,x+.83,base+1.42,.071,.185,.23,.16,61);
      }
    }
    v.pane(slot,color,left,L,bot,top,0);
    if(shop&&south&&!f) {
      const top=base+min(2.56,fh-.16);
      v.box('metal',b.trim,L/2,top,.68,L-.27,.168,1.4,61);
      v.box('metal',b.accent,L/2,top+.05,1.43,L-.22,.37,.129);
      if(detailed) {
        v.box('metal',steel,L/2,top-.16,1.508,L-.18,.06,.08);
        for(let i=0;i<bays;i++) {
          const x=margin+(i+.5)*bay;
          v.box('metal',pale,x,top-.11,.85,min(1.24,bay*.75),.09,.22,47);
          if(i) v.box('wallTile',b.accent,x-bay/2,base+1.22,.112,.16,2.48,.256,61);
        }
        v.box('concrete',cement,L/2,G+.057,.52,L-.12,.2,1.08,61);
      }
    } else if(corridor||balcony) {
      const start=corridor?0:balconyStart,n=corridor?bays:balconyBays;
      const pad=b.apt?.18:margin+.025;
      gallery(v,start*bay+pad,L-(bays-start-n)*bay-pad,base+.165,n,corridor);
    } else if(f&&b.detail===0) {
      v.box('metal',b.trim,L/2,base,.039,L-.08,.108,.081,61);
    }
  }
  if(!detailed) return;
  v.box('concrete',cement,L*.5,G-.61,.035,L-.15,1.51,.081,61);
  const k=b.roofShape?.k;
  const drains=b.flat||k<0||abs(k?v.dz:v.dx)<.001;
  if(L>3&&!corridor&&(!front||!b.apt)&&side.pipe&&drains) {
    const x=.205;
    const roof=b.roofShape;
    let reach=.19;
    if(roof) {
      const a=roof.outer[index],c=next(roof.outer,index);
      reach=(a[1]-v.z)*v.dx-(a[0]-v.x)*v.dz+.079;
    }
    v.box('metal',b.gutter,x,(H+G)/2-.115,.108,.096,H-G-.23,.101);
    v.box('metal',b.gutter,x,H-.216,(reach+.076)*.5,.186,.114,reach+.045);
    v.box('metal',b.gutter,x,H-.087,reach,.105,.225,.106,15);
    for(let j=0;j<b.floors;j++) v.box('metal',steel,x,G+j*fh+.43,.106,.172,.068,.224,61);
  }
  if(!doorSide&&!corridor&&!front&&L>4&&(b.apt||house||shop)&&rng()<.89) {
    const x=L-margin-.51;
    cooler(v,x,G+.15,.37,0);
    v.box('metal',pale,L-.32,G+fh*.48,.076,.113,fh*.95,.165,61);
    v.box('metal',pale,(x+L-.32)/2,G+.49,.112,L-.32-x,.09,.117);
  }
}

function style(b) {
  const {kind,seed}=b,rng=random(seed);
  b.apt=kind==='apartment'; b.school=kind==='school';
  b.flat=b.apt||b.school||kind==='shop'||b.ridge<=b.eave+.025;
  b.gable=kind==='shed'||rng()<.41;
  b.over=kind==='shed'?.29:.44+rng()*.155;
  b.thick=b.lod===2?0:.185;
  b.wall=b.school?'plaster':b.apt?'wallTile':pick(rng,['plaster','siding','siding','plaster','wallTile']);
  b.paint=tint(walls[floor(rng()*(b.flat||rng()<.64?8:11))],.91+rng()*.15);
  if(b.school) b.paint=[.66+.06*rng(),.645,.61];
  b.accent=pick(rng,[walls[7],walls[8],walls[9],walls[4],walls[2]]);
  b.roof=kind==='shed'?'metalRoof':pick(rng,['kawara','slate','slate','metalRoof','kawara']);
  b.tile=b.flat?tint([.39,.407,.399],.73+.58*rng()):
    tint(tiles[floor(rng()*(rng()<.75?5:7))],.76+rng()*.57);
  if(b.roofType&&!b.apt&&!b.school&&kind!=='shop') {b.flat=b.roofType==='flat'; b.gable=b.roofType!=='hip';}
  if(b.roofSlot&&!b.flat) b.roof=b.roofSlot;
  if(b.roofTint) b.tile=b.roofTint;
  b.cap=tint(b.tile,1.15);
  b.frame=pick(rng,[steel,bronze,coal,pale,bronze]);
  b.trim=pick(rng,[b.frame,b.paint,pale,b.cap]);
  b.gutter=pick(rng,[b.frame,bronze,steel]);
  b.soffit=pick(rng,[pale,b.paint,cement]);
  b.glass=pick(rng,[blue,[.085,.119,.128],[.105,.136,.164],[.14,.17,.18]]);
  b.door=pick(rng,[timber,bronze,coal]);
  b.twoTone=rng()<.36; b.balcony=rng()<.82; b.wide=rng()<.53; b.solid=rng()<.64;
  b.transom=rng()<.4;
}
function draw(b,p) {
  b.tris=0;
  b.rng=random(b.seed+72);
  b.wallTop=b.eave-b.thick;
  if(b.flat) flat(b,p);
  else pitched(b,p);
  const height=b.wallTop-b.ground;
  b.floors=max(1,round(height/2.9));
  b.storey=height/b.floors;
  const sides=p.map((a,i)=>{
    const c=next(p,i),v=lineBasis(b,a,c);
    return {v,L:dist(a,c),sun:v.dx*b.c-v.dz*b.s,pipe:b.rng()<.72,entryLeft:b.rng()<.5};
  });
  const choose=sign=>{
    let best=-Infinity,id=0;
    sides.forEach(({sun,L},i)=>{
      const score=b.apt?(sign*sun>=-1e-8?L**1.55*(.80+sign*sun):-1):L*(.48+sign*sun);
      if(score>best) {best=score;id=i;}
    });
    return id;
  };
  b.south=choose(1); b.north=choose(-1);
  if(b.south===b.north) {
    let best=-Infinity;
    for(let i=0;i<sides.length;i++) if(i!==b.south) {
      const score=sides[i].L*(.85-sides[i].sun);
      if(score>best) {best=score;b.north=i;}
    }
  }
  b.entrance=b.apt?b.north:b.kind==='shop'||b.rng()<.64?b.south:b.north;
  for(let i=0;i<sides.length;i++) facade(b,sides[i],i);
}
export function createBuilder() {
  const batch=Object.fromEntries(SLOTS.map(s=>[s,new Batch()]));
  const q=new Float64Array(20),save=new Uint32Array(2*SLOTS.length);
  function add({ring,ground,eave,ridge,kind,seed=0,lod=0,roofType,across,roofSlot,roofTint}) {
    const b={batch,q,ground,eave,ridge,kind,seed,lod,detail:lod,roofType,across,roofSlot,roofTint};   // the last four come from the survey
    const p=plan(b,ring);
    if(!p) return;
    style(b);
    const limit=lod===2?60:lod===1?(b.apt||b.school?2000:500):b.apt?15000:b.school?32000:4000;
    let j=0;
    for(const s of SLOTS) {save[j++]=batch[s].n;save[j++]=batch[s].k;}
    // Retry just this building at reduced detail for unusually busy plans.
    let shape=lod===2&&p.length>19?simplify(p,18,.16):p;
    if(!simple(shape)) shape=p;
    for(;;) {
      draw(b,shape);
      if(b.tris<=limit) return;
      j=0;
      for(const s of SLOTS) {batch[s].n=save[j++];batch[s].k=save[j++];}
      if(b.lod===2) {
        shape=shape.length<=6?rect(bounds(p)):simplify(p,6,.2);
        if(!simple(shape)) shape=rect(bounds(p));
        b.gable=false;
      } else if(b.lod===0&&b.detail===0) b.detail=1;
      else if(b.lod===0) {b.lod=1;b.detail=1;}
      else if(b.detail<3) b.detail++;
      else {b.lod=b.detail=2;b.thick=0;}
    }
  }
  function finish() {
    return SLOTS.filter(slot=>batch[slot].k).map(slot=>({slot,geometry:batch[slot].geometry()}));
  }
  return {add,finish};
}
