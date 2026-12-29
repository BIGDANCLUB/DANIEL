const fs=require('node:fs'),validator=require('../../v3/.cache/node_modules/gltf-validator')
;(async()=>{
 const r=await validator.validateBytes(new Uint8Array(fs.readFileSync(__dirname+'/body.glb')),{maxIssues:500})
 const {numErrors,numWarnings,messages}=r.issues
 console.log({numErrors,numWarnings},messages.filter(m=>m.severity<=1).slice(0,4))
 fs.writeFileSync(__dirname+'/out/validator.json',JSON.stringify(r,null,2))
 if(numErrors)process.exitCode=1
})()
