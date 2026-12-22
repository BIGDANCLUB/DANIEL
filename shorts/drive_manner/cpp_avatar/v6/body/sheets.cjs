const fs=require('node:fs')
module.exports=async({call,key,out,tmp,binary},names=[])=>{
  for(const name of names.length?names:['body','shoulder','hands','seated','lower','moves']){
    const image=await call('sheet',name,key,{})
    binary(tmp+name+'_plate.jpg',image)
    fs.renameSync(tmp+name+'_plate.jpg',out+'compare_'+name+'.jpg')
    console.log('compare_'+name+'.jpg')
  }
}
