const fs=require('node:fs'),validator=require('../v3/.cache/node_modules/gltf-validator')
;(async()=>{
 const r=await validator.validateBytes(new Uint8Array(fs.readFileSync('../out/minase_v7.vrm')),{maxIssues:1000})
 const {numErrors,numWarnings,messages}=r.issues
 console.log({numErrors,numWarnings},messages.filter(m=>m.severity<=1).slice(0,8))
 fs.writeFileSync('out/validator.json',JSON.stringify(r,null,2))
 if(numErrors)process.exitCode=1
})()
