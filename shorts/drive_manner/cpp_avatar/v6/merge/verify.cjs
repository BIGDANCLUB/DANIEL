// Read the deliverables, including the model metadata and actual movie
// streams. Reject mixing old comparison sheets with a newer assembly.
const assert=require('node:assert/strict')
const fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto')
process.chdir(__dirname)
const sha=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const summary={}
const boards=['body','hands','grip','shoulder','lower','moves','seated','films']
for(const key of ['body','v6']){
  const dir=key==='body'?'../body/out/':'out/'
  const model=dir+(key==='body'?'minase_v6_body.vrm':'minase_v6.vrm')
  const since=fs.statSync(model).mtimeMs
  const current=f=>{
    assert(fs.statSync(f).mtimeMs>=since-1,'Please refresh '+f)
    return f
  }
  const read=n=>JSON.parse(fs.readFileSync(current(dir+n+'.json')))
  const rec=summary[key]={}
  const checkBin=(file,ext)=>{
    const r=read('validator_'+ext),size=fs.statSync(current(file)).size
    assert.equal(r.bytes,size)
    assert.equal(r.errors,0);assert(r.vsV4<=2.5)
    assert.equal(r.joints,73)
    assert(Object.values(r.matches).every(Boolean))
    assert(Math.abs(r.height-1.68)<.000001)
    const c=read(ext==='vrm'?'check':'check_glb')
    assert.deepEqual(c.takes,r.takes)
    assert.equal(c.takes.length,11)
    assert.equal(Object.values(c.frames).reduce((a,b)=>a+b),734)
    if(ext==='vrm'){
      assert.equal(c.bones,52);assert.equal(c.expressions.length,30)
      assert.deepEqual([...c.expressions].sort(),r.expressions)
    }
    rec[ext]={sha256:sha(file),size,ratio:+r.vsV4.toFixed(4),errors:r.errors,warnings:r.warnings}
  }
  checkBin(model,'vrm')
  const scan=(n,num)=>{
    const r=read(n)
    assert.equal(r.samples,num)
    assert.deepEqual(r.hits,{},n+' collision')
    rec[n]={samples:r.samples,pairsWithHits:Object.keys(r.hits).length}
  }
  scan('motion',740)
  scan('film_motion',16);scan('film_skin',16)
  const fit=read('fit')
  for(const p of [fit.phoneBox,fit.wheelFit,fit.webbing]){
    assert(p.tested>0);assert.equal(p.crossings,0)
  }
  assert.equal(fit.webbing.edges,0)
  rec.grip={wheelClearanceMm:fit.wheelFit.closestMM,phoneHits:fit.phoneBox.crossings}
  const frames=read('films')
  assert.equal(frames.actor,key);assert.equal(frames.results.length,16)
  for(const episode of ['DM-003','DM-006'])assert.equal(frames.results.filter(p=>p.id===episode).length,8)
  for(const p of frames.results){
    assert(p.belt.tested>0);assert.equal(p.crossings,0);assert.equal(p.shoulder,0)
    assert.equal(p.belt.edges,0);assert.equal(p.belt.crossings,0)
    if(p.phone){assert(p.phone.tested>0);assert.equal(p.phone.crossings,0)}
  }
  rec.belt={shots:16,hits:frames.intersections,phoneShots:frames.results.filter(p=>p.phone).length}
  assert(rec.belt.phoneShots>=3)
  const timing=read('timing')
  assert(timing.count>=9&&timing.ratio<=1.6)
  rec.timing={medianMs:timing.v6Ms,v4Ms:timing.v4Ms,ratio:+timing.ratio.toFixed(4)}
  rec.proportions=read('proportions')[key]
  if(key==='body'){
    scan('self8',740);scan('self16',740)
  }else{
    checkBin('out/minase_v6.glb','glb')
    scan('turns',96);scan('belt_arcs',112);scan('midpoints',723)
    const p=read('playback')
    assert.equal(p.frames,734);assert.equal(p.bones,73)
    assert.equal(Object.keys(p.clips).length,11);assert(p.meshes>0)
    assert(p.positionMm<.05&&p.rotationElement<.0001&&p.targetWeight<.0001)
    rec.playback={frames:p.frames,bones:p.bones,meshes:p.meshes,maxPositionMm:p.positionMm,maxTargetWeight:p.targetWeight}
    const seam=read('neck')
    assert.equal(seam.vertices,64);assert.equal(seam.gapMm,0);assert.equal(seam.maxNormalDifference,0)
    assert(seam.sameMToonAsV5);rec.seam=seam
    const a=read('assembly')
    rec.face=a.head;rec.headHash=a.sha256
    const identity=read('face_identity'),jaw=read('jaw_check')
    assert(identity.parts.includes('07 / Fringe')&&identity.parts.includes('25 / Lips'))
    assert(identity.shoutEdits>0&&identity.morphs>=170&&identity.originalVertices>=57000)
    assert.equal(identity.extraJawVertices,Object.values(a.jaw.changed).reduce((n,x)=>n+(x.extra||0),0))
    assert.equal(jaw.samples,(30+7)*7+16)
    assert.equal(jaw.unexpected,0)
    assert.equal(jaw.expected.name,'DM-006_420');assert(jaw.expected.diff>0)
    rec.faceIdentity=identity
    rec.jaw=jaw
    const input=process.env.FACE||'../face_a/out/minase_v6_face_a.vrm'
    assert.equal(sha(input),a.sha256,'The head source has been updated')
    boards.push('overview','face','expressions','light','turns','detail','r1_r2')
    rec.video={}
    for(const name of ['body','face']){
      const f=current(dir+'spin_'+name+'.mp4')
      const s=JSON.parse(cp.execFileSync('ffprobe',['-v','error','-show_streams','-of','json',f])).streams[0]
      assert.equal(+s.nb_frames,144);assert.equal(+s.duration,6)
      assert.equal(s.codec_name,'h264');assert.equal(s.pix_fmt,'yuv420p')
      assert.equal(s.width,name==='body'?768:972);assert.equal(s.height,name==='body'?1280:1080)
      // Decode every frame and catch both corruption and a frozen export.
      const data=cp.execFileSync('ffmpeg',['-v','error','-xerror','-threads','1','-i',f,
        '-map','0:v:0','-threads','1','-f','framemd5','-'],{encoding:'utf8'})
      const hashes=data.split('\n').filter(x=>x.startsWith('0,')).map(line=>line.split(',').pop().trim())
      assert.equal(hashes.length,144);assert.equal(new Set(hashes).size,144)
      rec.video[name]={width:s.width,height:s.height,frames:+s.nb_frames,seconds:+s.duration,uniqueFrames:new Set(hashes).size,sha256:sha(f)}
    }
  }
  rec.images=boards.map(name=>{
    const path=current(dir+'compare_'+name+'.jpg'),jpg=fs.readFileSync(path)
    assert.equal(jpg.readUInt16BE(0),0xffd8);assert.equal(jpg.readUInt16BE(jpg.length-2),0xffd9)
    cp.execFileSync('ffmpeg',['-v','error','-xerror','-threads','1','-i',path,'-threads','1','-f','null','-'])
    return name
  })
  console.log(key,rec.vrm,rec.timing,rec.images.length,'comparison sheets')
}
fs.writeFileSync('out/verification.json',JSON.stringify(summary,null,2)+'\n')
