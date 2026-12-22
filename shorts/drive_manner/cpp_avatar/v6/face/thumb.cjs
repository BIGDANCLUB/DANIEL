// Keep the VRM metadata and its original portrait when building a draft.
const fs=require('node:fs')
const model=fs.readFileSync('../../out/minase_v5.vrm')
const end=20+model.readUInt32LE(12)
const doc=JSON.parse(model.toString('utf8',20,end))
const image=doc.images[doc.extensions.VRMC_vrm.meta.thumbnailImage]
const view=doc.bufferViews[image.bufferView]
const pos=end+8+(view.byteOffset||0)
fs.writeFileSync('.tmp/thumb.png',model.subarray(pos,pos+view.byteLength))
