// Reuse the six real driver belt surfaces exported by record.cjs.
// This check includes the return paths and their mirrored stress poses.
const fs=require('node:fs'),path=require('node:path')
const {motion}=require('../body/motion.cjs')
process.chdir(path.join(__dirname,'../body'))
const read=f=>JSON.parse(fs.readFileSync('.tmp/'+f+'.json'))
const poses={...read('film-v6'),...read('head-turns')}
process.env.PROPS='.tmp/webbing-poses.json'
fs.writeFileSync(process.env.PROPS,JSON.stringify(poses))
const options={hair:true,only:Object.keys(poses),webbing:read('webbing'),out:'../merge/.tmp'}
const dest=process.argv.includes('--preview')?'../merge/.tmp/':'../merge/out/'
const r=motion(dest+'minase_v6.vrm',options)
fs.renameSync('../merge/.tmp/scan_preview.json',dest+'belt_arcs.json')
console.log('Replayed',r.samples,'poses with webbing')
