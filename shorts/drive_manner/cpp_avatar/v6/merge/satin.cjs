// Only the lengths and side locks receive a cooler, narrower grazing
// highlight. Keep the complete source material on the fringe.
module.exports=function satin(d){
  const {g}=d
  const index=g.materials.findIndex(m=>m.name==='Minase | raven satin')
  if(index<0)throw Error('Missing outer hair')
  const cloth=structuredClone(g.materials[index])
  cloth.name='Minase | hair lengths'
  const shader=cloth.extensions.VRMC_materials_mtoon
  shader.parametricRimColorFactor=[.083,.069,.109]
  shader.parametricRimFresnelPowerFactor=23.7
  shader.parametricRimLiftFactor=-.054
  const id=g.materials.push(cloth)-1
  for(const m of g.meshes)if([4,5,6].includes(parseInt(m.name)))
    for(const p of m.primitives)if(p.material===index)p.material=id
  const S=1.68/1006
  let corrected=0
  for(const m of g.meshes)if([4,5,6].includes(parseInt(m.name)))for(const p of m.primitives){
    const name=g.materials[p.material].name
    if(name!=='Contour'&&name!=='Raven')continue
    const a=p.attributes,P=d.raw(a.POSITION),C=d.raw(a.COLOR_0)
    for(let i=0;i<g.accessors[a.POSITION].count;i++){
      const k=i*8,red=C.readUInt16LE(k),blue=C.readUInt16LE(k+4)
      if(red<=blue)continue
      const y=1014.7375-P.readFloatLE(i*12+4)/S,z=P.readFloatLE(i*12+8)/S
      // The side-facing inner cap appears between the overlapping
      // locks above each temple. It should stay dark under side light.
      const cap=parseInt(m.name)===6?Math.min(1,Math.max(0,(106-y)/23),Math.max(0,(z-6)/16)):0
      const lower=parseInt(m.name)===5?Math.min(1,Math.max(0,(y-104)/62)):0
      const factor=.43+.54*cap+.225*lower
      for(let n=0;n<3;n++){
        const before=C.readUInt16LE(k+2*n),after=[633,556,1150][n]
        C.writeUInt16LE(Math.round(before+(after-before)*factor),k+2*n)
      }
      corrected++
    }
  }
  return {material:cloth.name,fringe:g.materials[index].name,corrected}
}
