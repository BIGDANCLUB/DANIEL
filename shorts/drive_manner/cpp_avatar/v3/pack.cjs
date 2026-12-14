// Offline playback with no network, local server or public URL.
const fs=require('node:fs'),path=require('node:path'),{gzipSync}=require('node:zlib')
const root=path.resolve('v3/.cache/node_modules')
const {buildSync}=require(path.join(root,'esbuild'))
const state=buildSync({entryPoints:['v3/preview.mjs'],nodePaths:[root],bundle:true,write:false,format:'iife',minify:true,legalComments:'inline',charset:'utf8'})
let source=fs.readFileSync('v3/preview.html','utf8')
for(const [name,ext] of [['GLB','glb'],['VRM','vrm']]){
  const data=gzipSync(fs.readFileSync('out/minase_v3.'+ext),{level:5})
  source=source.replace('@@'+name+'@@',data.toString('base64'))
}
const licences=['three','@pixiv/three-vrm','three-mesh-bvh'].map(n=>fs.readFileSync(path.join(root,n,'LICENSE'),'utf8')).join('\n')
source=source.replace('@@SCRIPT@@',()=>('/*\n'+licences+'\n*/\n'+state.outputFiles[0].text).replaceAll(/<\/script/gi,'<\\/script'))
fs.writeFileSync('out/v3/preview.html',source)
