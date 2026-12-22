// Split the connected ribbons of the long hair without touching the fringe.
// Satin, underside and ink are separate primitives with the same ribbon
// order. Assign the same release profile to all sides of each lock.
const assert=require('node:assert/strict')
const S=1.68/1006
function ramp(a,b,x){
  const q=Math.min(1,Math.max(0,(x-a)/(b-a)))
  return q*q*(3-2*q)
}
function ribbons(indices,n){
  const parent=Uint32Array.from({length:n},(_,i)=>i)
  function root(i){while(i!==parent[i])i=parent[i]=parent[parent[i]];return i}
  for(let k=0;k<indices.length;k+=3){
    const a=root(indices[k])
    parent[root(indices[k+1])]=a;parent[root(indices[k+2])]=a
  }
  const groups=new Map()
  for(let i=0;i<n;i++){
    const j=root(i)
    if(!groups.has(j))groups.set(j,[])
    groups.get(j).push(i)
  }
  return [...groups.values()]
}
function bind(w,j,k,pairs){
  const rows=[...pairs].filter(([,v])=>v>0).sort((a,b)=>b[1]-a[1]).slice(0,4)
  const unit=65535/rows.reduce((s,p)=>s+p[1],0)
  let rest=65535
  for(let n=3;n>=0;n--){
    const [id,part]=rows[n]||[0,0]
    const v=n?Math.round(unit*part):rest
    j[k+n]=v?id:0;w[k+n]=v;rest-=v
  }
}
// Diffuse changes in tangent along each ribbon. Averaging between
// unrelated locks would make them turn together again.
function fairRibbon(points,strand,j,w,pos){
  const rows=strand<15?51:strand<23?33:strand===23?41:strand===24?36:strand<27?25:21
  const across=points.length/rows
  assert(Number.isInteger(across))
  const entries=[]
  for(let n=across;n<points.length-across;n++){
    const i=points[n],y=1014.7375-pos[3*i+1]/S,z=pos[i*3+2]/S
    const x=Math.abs(pos[i*3]/S)
    const upper=ramp(82,121,y)*ramp(304,249,y)
    const side=ramp(-66,-31,z)*ramp(27,50,x)*ramp(183,148,y)
    const constrained=ramp(28,46,x)*ramp(-69,-52,z)*ramp(151,185,y)*ramp(253,225,y)
    const amount=upper*(1.-side)*(1.-constrained)
    if(amount<.001)continue
    const neighbours=[[points[n-across],.24],[points[n+across],.24]]
    if(n%across)neighbours.push([points[n-1],.086])
    if(n%across<across-1)neighbours.push([points[n+1],.086])
    neighbours.push([i,1/amount-neighbours.reduce((s,p)=>s+p[1],0)])
    entries.push([i,neighbours])
  }
  for(let pass=0;pass<8;pass++){
    const pending=[]
    for(const [i,neighbours]of entries){
      const weights=new Map()
      for(const [k,f]of neighbours)for(let t=k*4;t<k*4+4;t++)if(w[t])
        weights.set(j[t],(weights.get(j[t])||0)+f*w[t])
      pending.push([i,weights])
    }
    for(const [i,weights]of pending)bind(w,j,4*i,weights)
  }
}
module.exports=function lengths(d){
  const {g}=d,sk=g.skins[0],mesh=g.meshes.find(m=>parseInt(m.name)===5)
  const joint=name=>sk.joints.findIndex(i=>g.nodes[i].name===name)
  const head=joint('head'),neck=joint('neck'),anchor=joint('HairNape'),mid=joint('HairMid')
  assert(Math.min(head,neck,anchor,mid)>=0)
  const raw=(a,C)=>{
    const b=d.raw(a),offset=g.accessors[a].byteOffset||0
    return new C(b.buffer,b.byteOffset+offset,(b.length-offset)/C.BYTES_PER_ELEMENT)
  }
  let count=0,changed=0
  for(const p of mesh.primitives){
    const a=p.attributes,pos=raw(a.POSITION,Float32Array)
    const j=raw(a.JOINTS_0,Uint8Array),w=raw(a.WEIGHTS_0,Uint16Array)
    const colors=g.materials[p.material].name==='Minase | raven satin'?raw(a.COLOR_0,Uint16Array):null
    const seated=p.targets[mesh.extras.targetNames.indexOf('seatDrape')].POSITION
    const sm=raw(seated,Float32Array)
    assert.equal(g.accessors[p.indices].componentType,5123)
    const pieces=ribbons(raw(p.indices,Uint16Array),pos.length/3)
    count=Math.max(count,pieces.length)
    for(const [strand,points]of pieces.entries()){
      // Larger back panels continue a little further around the occiput.
      // Fine outer locks slide sooner and keep their own line of fall.
      const outer=strand>=15
      const delay=[0,-4,5,-1,6,-7,2,6,-4,8,-7,1,5,-4,0,
                  -12,8,-6,12,-8,6,8,-13,4,-3,6,-6,0,0][strand]||0
      for(const i of points){
        const x=pos[3*i]/S,y=1014.7375-pos[3*i+1]/S,z=pos[3*i+2]/S
        if(y<82||y>352)continue
        const rear=ramp(-21,-64,z)
        const ear=ramp(-77,-47,z)*ramp(189,157,y)*ramp(5,31,Math.abs(x))
        const tucked=ramp(-4,-13,x)*ramp(41,17,Math.abs(x))*rear*ramp(86,135,y)*ramp(213,176,y)
        const shoulder=ramp(36,56,x)*ramp(-70,-46,z)*ramp(163,201,y)*ramp(266,228,y)
        const freedom=(1-ear)*(1-tucked)*(1-shoulder)*(.34+.65*rear)*ramp(81,112,y)*ramp(352,270,y)
        const slide=ramp(-2,-22,x)*ramp(51,27,Math.abs(x))*rear*ramp(106,139,y)*ramp(220,170,y)
        const release=y-delay*.45+4*slide
        const upper=1-ramp(69,198,release+(strand===17?6:strand===22?11:strand===16?4:0))
        const linger=ramp(147,229,release)*ramp(332,231,release)*ramp(-52,-80,z)
          *ramp(53,15,Math.abs(x))*(outer?1:.63)
        const skull=upper+.139*(1-upper)*linger
        const drape=ramp(122,outer?291:271,release)
        const inNeck=(1-skull)*(1-drape)
        const spring=(1-skull)*drape
        const long=ramp(143,241,y)
        const target=new Map([[head,skull*freedom],[neck,inNeck*freedom],
          [anchor,spring*(1-long)*freedom],[mid,spring*long*freedom]])
        for(let c=4*i;c<4*i+4;c++)if(w[c]){
          target.set(j[c],(target.get(j[c])||0)+w[c]*(1-freedom)/65535)
        }
        bind(w,j,4*i,target)
        const loosen=ramp(128,193,y)*ramp(328,239,y)*rear*(1-slide)
        const fan=(outer?3.4:1.82)*loosen
        pos[3*i]+=S*fan*(Math.sin(strand*2.72)+.83*Math.sign(x))
        pos[3*i+2]-=S*fan*(1.21+.41*Math.sin(strand*1.41))
        // The long outer locks have slack below the occiput. Keep the
        // far ends over the back, then gradually settle under gravity.
        const trail=ramp(141,239,y)*ramp(354,244,y)*ramp(139,176,y-17*slide)
        const drift=ramp(148,213,y)*ramp(292,238,y)
        const shift=({15:-4,16:-9,17:-14,18:-9,19:-6,21:-8,22:-6})[strand]||0
        const shell=({15:3,16:2,17:4,18:10,19:4,21:5,22:7})[strand]||0
        sm[3*i]+=S*shift*trail
        sm[3*i+2]-=S*shell*drift
        // Two fine over-locks and a loose end slide past the layer
        // underneath. Start below the ear and fade back before the tips.
        const billow=ramp(157,217,y)*ramp(336,254,y)
        if(strand===22){
          sm[3*i+2]-=S*(-11.6*billow+2.35*ramp(108,144,y)*ramp(216,174,y))
          sm[3*i]+=S*billow*(3.5-3*ramp(211,271,y))
        }else if(strand===21){
          sm[3*i]-=S*billow*(7.7+1.9*ramp(183,224,y))
        }else if(strand===26){
          sm[3*i]-=S*ramp(157,205,y)*ramp(348,243,y)*21.8
          sm[3*i+2]-=S*billow*2.7
        }
        // A long outer layer falls further out than the underlying
        // ribbons. Release each after its own point below the crown.
        const drop=ramp(107,195,y)*ramp(352,219,y)
        if(strand===16){
          sm[3*i]-=S*drop*12*ramp(156,211,y)
          sm[3*i+2]-=S*drop*3.8*ramp(160,207,y)
        }else if(strand===17){
          sm[3*i]-=S*drop*21
          sm[3*i+2]-=S*drop*14.2
        }else if(strand===21){
          sm[3*i]-=S*drop*12
        }else if(strand===15){
          sm[3*i]-=S*ramp(147,212,y)*ramp(331,218,y)*21
          sm[3*i+2]-=S*ramp(160,205,y)*ramp(328,222,y)*3.4
        }else if(strand===18){
          sm[3*i]+=S*ramp(158,229,y)*ramp(335,268,y)*6.4
          sm[3*i+2]-=S*drop*7
        }else if(strand===19){
          const releaseSide=ramp(180,225,y)*ramp(314,232,y)
          sm[3*i]-=S*releaseSide*4.1
          sm[3*i+2]-=S*releaseSide*1.4
        }else if(strand===22){
          const part=ramp(142,191,y)
          sm[3*i]+=S*drop*5.3*part
          sm[3*i+2]-=S*drop*(12-6*ramp(130,213,y))*part
        }
        // A loose layer drops along the outside of the turn before
        // merging into the fall below the shoulder.
        const fall=ramp(155,222,y)*ramp(372,252,y)
        const high=ramp(104,168,y)*ramp(284,196,y)
        const fallSafe=fall*ramp(173,197,y)
        const tuck=({15:10,16:8,17:8,19:-1,21:7,22:8,26:2})[strand]||0
        sm[3*i]-=S*tuck*fallSafe
        if(strand===17){
          sm[3*i]-=S*high*5.1*ramp(157,206,y)
          sm[3*i+2]-=S*high*7.4
        }else if(strand===22){
          sm[3*i]-=S*high*15.7
          sm[3*i+2]-=S*high*7.6
        }else if(strand===18){
          sm[3*i]-=S*high*7
        }else if(strand===16||strand===19){
          sm[3*i+2]+=S*fallSafe*1.6
        }
        const liftBack=ramp(109,169,y)*ramp(272,205,y)
        if(strand>=7&&strand<=12){
          sm[3*i]-=S*liftBack*(2.8+4.6*Math.cos(2.6*strand))
          sm[3*i+2]-=S*liftBack*(4.1+3.4*Math.sin(1.2*strand))
        }
        // Offset the far curtain on the outside of the arc.
        const edge=({11:2,12:5,13:6.5,14:7,18:5,20:6,23:1.5})[strand]||0
        const slack=edge*ramp(89,158,y)*ramp(248,156,y)
        sm[3*i]+=S*.85*slack
        sm[3*i+2]-=S*.8*slack
        if(strand===18||strand===20){
          sm[3*i+2]+=S*(strand===18?4.65:.82)*ramp(163,222,y)*ramp(320,249,y)
        }
        // Preserve the highlights on the crown. Below the jaw, a
        // small difference in value helps separate overlapping locks.
        if(colors){
          const mask=ramp(109,176,y)*ramp(334,269,y)
          const shade=1-mask*(.086+.084*Math.cos(strand*2.7))
          for(let c=0;c<3;c++)colors[i*4+c]=Math.round(shade*colors[i*4+c])
        }
        changed++
      }
      fairRibbon(points,strand,j,w,pos)
    }
    for(const [key,attribute] of [[a.POSITION,pos],[seated,sm]])for(let k=0;k<3;k++){
      const b=g.accessors[key]
      let lo=Infinity,hi=-Infinity
      for(let i=k;i<attribute.length;i+=3){lo=Math.min(lo,attribute[i]);hi=Math.max(hi,attribute[i])}
      b.min[k]=lo;b.max[k]=hi
    }
  }
  return {count,changed}
}
