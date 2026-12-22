const {run}=require('../body/render.cjs')
const assert=require('node:assert/strict'),fs=require('node:fs')
process.chdir(__dirname)
const preview=process.argv.includes('--preview'),quick=process.argv.includes('--quick')
const key=preview?'v6/merge/.tmp/minase_v6.vrm':'v6',dir=preview?'.tmp/':'out/'
const {jaw}=JSON.parse(fs.readFileSync(dir+'assembly.json'))
const frames=JSON.parse(fs.readFileSync('../body/.tmp/film-v6.json'))
run(async({studio})=>{
  const call=await studio(),info=await call('open',key)
  const mixed={
    ordinary:{aa:.47,oh:.53},worriedSpeech:{sad:.56,aa:.84,oh:.16},
    limit:{sad:1,aa:1},limitOh:{sad:1,oh:1},blend:{sad:1,aa:.58,oh:.42},
    smileSpeech:{smile:.83,aa:.55,oh:.45}
  }
  const poses={neutral:{},...Object.fromEntries(info.expressions.map(name=>[name,{[name]:1}])),...mixed}
  const tests={}
  const spec={take:null,span:64,y:147,z:41,w:366,h:280,light:'cabin',hide:[8,12,13,14,15,16,17,18,19]}
  const views=quick?[[0,0],[45,-18],[76,9]]:[[0,0],[15,5],[38,-18],[-46,2],[65,-22],[-80,20],[90,0]]
  for(const [name,face]of Object.entries(poses)){
    if(quick&&!['neutral','aa','oh','sad','scream','openSmile','limit'].includes(name))continue
    for(const [yaw,pitch]of views)tests[name+' @ '+yaw]={...spec,yaw,pitch,face}
  }
  for(const [name,replay]of Object.entries(frames))tests[name]={...spec,w:512,h:410,pitch:6,take:'Drive',replay,face:null}
  const samples=[],batch=Object.entries(tests)
  while(batch.length){
    samples.push(...await call('jawSweep',key,jaw.changed,Object.fromEntries(batch.splice(0,30))))
  }
  const exposed=samples.filter(t=>t.diff>0)
  const target=exposed.find(p=>p.name==='DM-006_420')
  const errors=exposed.filter(p=>p!==target)
  const result={views,samples:samples.length,expected:target,unexpected:errors.length,errors}
  console.log('Jaw check',result.samples,'views',target,errors.length,errors.slice(0,4))
  fs.writeFileSync(dir+'jaw_check.json',JSON.stringify(result,null,2)+'\n')
  if(!preview){
    assert.equal(errors.length,0)
    assert(target&&target.diff>0)
  }
}).catch(e=>{console.error(e);process.exitCode=1})
