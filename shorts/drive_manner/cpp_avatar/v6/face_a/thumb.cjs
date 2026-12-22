// An independent copy of the unmodified A portrait and facial atlas.
// No writes to the source tree or reliance on its temporary directory.
const fs=require('node:fs'),crypto=require('node:crypto')
const model=fs.readFileSync('../../out/minase_v5_A_approved.vrm')
if(crypto.createHash('sha256').update(model).digest('hex')!=='e96f0553d8dbddfd9c3c781c1da2ee9eddb5a57d496780c37ab29a0bb3953bc3')throw Error('Original A has changed')
const end=20+model.readUInt32LE(12)
const doc=JSON.parse(model.toString('utf8',20,end))
function extract(image,name){
  const view=doc.bufferViews[image.bufferView]
  const pos=end+8+(view.byteOffset||0)
  fs.writeFileSync('.tmp/'+name+'.png',model.subarray(pos,pos+view.byteLength))
}
extract(doc.images.find(o=>o.name==='Minase | complexion'),'approved_map')
extract(doc.images[doc.extensions.VRMC_vrm.meta.thumbnailImage],'thumb')
