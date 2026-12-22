const fs=require('node:fs')
module.exports=async({call,key,out,tmp,binary},names=[])=>{
  for(const name of names.length?names:['body','shoulder','hands','seated','lower','moves','grip']){
    const data=['turns','detail','r1_r2'].includes(name)?JSON.parse(fs.readFileSync(tmp+'film-'+key+'.json')):{}
    const image=await call('sheet',name,key,data)
    binary(tmp+key+'_'+name+'_plate.jpg',image)
    fs.renameSync(tmp+key+'_'+name+'_plate.jpg',out+'compare_'+name+'.jpg')
    console.log('compare_'+name+'.jpg')
  }
}
