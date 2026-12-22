// Trace a visible speck back to a mesh and draw-space triangle without
// changing a material, UV or render path. Arguments match "proof" views.
module.exports=async({page})=>{
  const options=JSON.parse(process.argv[3])
  const result=await page.evaluate(async ([options,key])=>{
    const t=await import('three')
    const s=window.studio
    await s.open(key)
    const {root,asset}=s.models[key]
    const hit={}
    const point=v=>[v.x*1006/1.68,1014.7375-v.y*1006/1.68,v.z*1006/1.68].map(p=>+p.toFixed(4))
    for(const [name,{probe,...opts}] of Object.entries(options)){
      s.draw(key,opts)
      const camera=s.camera(opts)
      camera.updateMatrixWorld(true)
      const ray=new t.Raycaster()
      hit[name]=[]
      for(const [x,y] of probe){
        ray.setFromCamera(new t.Vector2((x+.5)/opts.w*2-1,1-(y+.5)/opts.h*2),camera)
        const matches=ray.intersectObject(root,true).filter(({object:o})=>o.isSkinnedMesh&&o.visible)
        hit[name].push([x,y,matches.slice(0,3).map(({object:o,face:{a,b,c},point:p,faceIndex:i})=>{
          const mesh=asset.parser.associations.get(o)?.meshes
          const name=asset.parser.json.meshes[mesh]?.name||o.parent.name
          const xyz=[a,b,c].map(k=>point(o.localToWorld(o.getVertexPosition(k,new t.Vector3()))))
          return {name,style:o.material?.name,point:point(p),i,verts:[a,b,c],xyz}
        })])
      }
    }
    return hit
  },[options,process.argv[4]||"v6"])
  console.log(JSON.stringify(result))
}
