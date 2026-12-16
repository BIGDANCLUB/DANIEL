// Absolute 0..1 deformation on private copies of the loaded meshes.
// Offsets are in vehicle coordinates for the van, and in WBeam coordinates for the rail.
import * as T from 'three'
import { controls } from '../cars3d/rig.js'

const { smoothstep: smooth, clamp } = T.MathUtils
const bell = t => Math.exp(-t * t)
export const noseDepth = 2.5445
export const crushTravel = .326
const railPush = x => .094 * bell(x / .923) * (1 - smooth(Math.abs(x), 1.04, 1.38))

function buckle(x, y, z) {
  const radius = Math.abs(x)
  if (z < 1.96 || y > 1.097 || radius > .93) return 0
  const span = 1 - smooth(radius, .41, .906)
  const lower = smooth(y,.124,.439)
  const upper = 1 - smooth(y,.691,1.016)
  const load = lower * upper * smooth(z,1.96,2.43) * span
  // W-shaped contact bands, and two less regular folds in the chrome between them.
  const ridges = bell((y-.47-.019*x)/.051)+bell((y-.671+.029*x)/.058)
  const crease = bell((x-.24+.22*(y-.5))/.064) + .65*bell((x+.347-.37*(y-.49))/.058)
  const depth = (.192 + .051*ridges + .068*crease + .021*bell((x+.036)/.365)
    + .011*Math.sin(38*x+17*y)) * load
  // Keep the original wraparound skin, grille backing and trim under the beam envelope.
  const bound = (z - (noseDepth - crushTravel + railPush(x)) + .005) *
    smooth(y,.295,.414)*(1-smooth(y,.74,.837))
  return Math.max(0,depth,bound)
}

function privateShape(root,delta) {
  const pieces = []
  root.traverse(o=>{
    if(!o.isMesh) return
    const src=o.geometry, p=src.attributes.position
    const changes=[]
    for (let i=0;i<p.count;i++) {
      const v=delta(p.getX(i),p.getY(i),p.getZ(i))
      if(v) changes.push([i,...v])
    }
    if(!changes.length) return
    const geom = o.geometry = src.clone()
    const end = geom.attributes.position
    for(const [i,x,y,z] of changes)
      end.setXYZ(i,p.getX(i)+x,p.getY(i)+y,p.getZ(i)+z)
    geom.computeVertexNormals()
    geom.computeBoundingBox()
    const box = src.boundingBox || new T.Box3().setFromBufferAttribute(p)
    geom.boundingBox.union(box)
    geom.boundingSphere=geom.boundingBox.getBoundingSphere(new T.Sphere())
    const n = src.attributes.normal
    // Reuse the original authored normals beyond the affected vertices.
    const target = geom.attributes.normal
    const normal = new T.Vector3()
    const values = changes.map(([i])=>{
      normal.fromBufferAttribute(target,i)
      if(normal.lengthSq()<.01) normal.fromBufferAttribute(n,i)
      if(normal.x*n.getX(i)+normal.y*n.getY(i)+normal.z*n.getZ(i)<0) normal.negate()
      return normal.toArray()
    })
    target.copyArray(n.array)
    for(const a of [target,end]) a.setUsage(T.DynamicDrawUsage)
    pieces.push({src,geom,changes,values})
  })
  let weight=-1
  function set(amount){
    if(!Number.isFinite(amount)) throw new TypeError('Expected a finite deformation amount')
    amount=clamp(amount,0,1)
    if(amount===weight) return weight
    weight=amount
    const normal = new T.Vector3()
    for(const {src,geom,changes,values} of pieces){
      const p=src.attributes.position, n=src.attributes.normal
      const a=geom.attributes.position, b=geom.attributes.normal
      if(!weight){
        a.copyArray(p.array)
        b.copyArray(n.array)
      } else {
        for(let k=0;k<changes.length;k++){
          const [i,x,y,z]=changes[k]
          a.setXYZ(i,p.getX(i)+weight*x,p.getY(i)+weight*y,p.getZ(i)+weight*z)
          const v=values[k]
          normal.set(n.getX(i)*(1-weight)+weight*v[0],n.getY(i)*(1-weight)+weight*v[1],
                     n.getZ(i)*(1-weight)+weight*v[2]).normalize()
          b.setXYZ(i,normal.x,normal.y,normal.z)
        }
      }
      a.needsUpdate=b.needsUpdate=true
    }
    return weight
  }
  set(0)
  return {set, pieces}
}

export function dentVan(scene){
  const drive=controls(scene)
  const car=drive.car
  const pieces=[]
  for(const node of ['Frame','Nose','LightOptics']){
    pieces.push(privateShape(car.getObjectByName(node),(x,y,z)=>{
      const d=buckle(x,y,z)
      if(!d) return null
      const wave = Math.sin(x*23+y*12)+.45*Math.cos(x*49-13*y)
      return [.036*d*Math.sin(9*y+16*x),d*(.079*wave+.056*Math.sin(11*y)), -d]
    }))
  }
  function set(amount){
    for (const shape of pieces) shape.set(amount)
  }
  return {drive,set,pieces:pieces.flatMap(s=>s.pieces)}
}

export function dentRail(road){
  const beam=road.getObjectByName('WBeam')
  return privateShape(beam,(x,y)=>{
    const d=railPush(x)
    return d ? [0,-d*.102,d*(1.04+.077*Math.sin(y*38+x*2.5))] : null
  })
}
