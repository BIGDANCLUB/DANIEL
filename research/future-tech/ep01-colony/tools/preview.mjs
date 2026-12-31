// Offline CPU preview for environments where Chromium cannot open sockets.
// Rasterize the same three.js geometry, cameras and maps with simplified lighting.
import {createRequire} from 'node:module'
import {writeFileSync} from 'node:fs'
import * as T from '../graphics/vendor/three.module.js'
import {setup} from '../graphics/src/main.js'
const {createCanvas}=createRequire(import.meta.url)('/opt/node-tools/node_modules/@napi-rs/canvas')
globalThis.document={querySelector:()=>canvas,createElement:()=>createCanvas(1,1)}
const W=1920,H=1080,canvas=createCanvas(W,H),ctx=canvas.getContext('2d')
const frame=ctx.createImageData(W,H),rgb=frame.data,depth=new Float32Array(W*H)
const maps=new Map()
const sun=new T.Vector3(5,8,-2).normalize()
const fog=[184,222,241]
function triangle(a,b,c,col,map,haze,opacity){
  const det=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
  if(!det)return
  const left=Math.max(0,Math.ceil(Math.min(a.x,b.x,c.x)))
  const right=Math.min(W-1,Math.floor(Math.max(a.x,b.x,c.x)))
  const top=Math.max(0,Math.ceil(Math.min(a.y,b.y,c.y)))
  const bottom=Math.min(H-1,Math.floor(Math.max(a.y,b.y,c.y)))
  for(let y=top;y<=bottom;y++)for(let x=left;x<=right;x++){
    const j=((x-a.x)*(c.y-a.y)-(y-a.y)*(c.x-a.x))/det
    const k=((y-a.y)*(b.x-a.x)-(x-a.x)*(b.y-a.y))/det
    if(j<0||k<0||j+k>1)continue
    const A=(1-j-k)*a.d,B=j*b.d,C=k*c.d,d=A+B+C,p=y*W+x
    if(d<=depth[p])continue
    if(opacity===1)depth[p]=d
    let q=0,alpha=opacity
    if(map){
      const u=(A*a.u+B*b.u+C*c.u)/d,v=1-(A*a.v+B*b.v+C*c.v)/d
      q=4*(Math.min(map.width-1,Math.max(0,Math.floor(u*map.width)))+map.width*Math.min(map.height-1,Math.max(0,Math.floor(v*map.height))))
      alpha*=map.data[q+3]/255
    }
    const f=haze?Math.exp(-.0132/(d*d)):1
    for(let l=0;l<3;l++){
      const color=col[l]*(map?map.data[q+l]:255)
      rgb[p*4+l]=rgb[p*4+l]*(1-alpha)+alpha*(color*f+fog[l]*(1-f))
    }
  }
}
function render(scene,camera){
  depth.fill(0)
  for(let i=0;i<rgb.length;i+=4){rgb[i]=3;rgb[i+1]=7;rgb[i+2]=18;rgb[i+3]=255}
  scene.updateMatrixWorld();camera.updateMatrixWorld()
  const scale=H*.5*camera.projectionMatrix.elements[5]
  const objects=[]
  scene.traverseVisible(o=>{if(o.geometry)objects.push(o)})
  for(const o of objects.sort((a,b)=>Number(a.material.transparent)-Number(b.material.transparent))){
    const m=o.material,g=o.geometry,attr=g.attributes
    const tex=m.map?.image
    if(tex&&!maps.has(tex))maps.set(tex,tex.getContext('2d').getImageData(0,0,tex.width,tex.height))
    const map=maps.get(tex)
    const matrix=new T.Matrix4(),model=new T.Matrix4()
    for(let id=0;id<(o.isInstancedMesh?o.count:1);id++){
      const color=m.color.clone()
      if(o.isInstancedMesh){o.getMatrixAt(id,model);model.premultiply(o.matrixWorld);o.getColorAt(id,color)}
      else model.copy(o.matrixWorld)
      color.convertLinearToSRGB()
      matrix.multiplyMatrices(camera.matrixWorldInverse,model)
      if(o.isSprite)matrix.makeScale(o.scale.x,o.scale.y,1).setPosition(new T.Vector3().setFromMatrixPosition(o.matrixWorld).applyMatrix4(camera.matrixWorldInverse))
      const vertices=[]
      for(let i=0;i<attr.position.count;i++){
        const p=new T.Vector3().fromBufferAttribute(attr.position,i).applyMatrix4(matrix)
        const d=-1/p.z,x=W/2+p.x*scale*d,y=H/2-p.y*scale*d
        if(o.isPoints){
          if(d>0&&x>0&&x<W&&y>0&&y<H){
            const q=4*(Math.floor(x)+W*Math.floor(y))
            if(depth[q/4]===0)for(const offset of [0,4,4*W]){rgb[q+offset]=160;rgb[q+offset+1]=184;rgb[q+offset+2]=204}
          }
        }else vertices.push({x,y,d,u:attr.uv.getX(i),v:attr.uv.getY(i)})
      }
      if(o.isPoints)continue
      const normal=new T.Vector3()
      for(let i=0;i<g.index.count;i+=3){
        const index=g.index.array, a=vertices[index[i]],b=vertices[index[i+1]],c=vertices[index[i+2]]
        if(a.d<=0||b.d<=0||c.d<=0)continue
        const back=(b.x-a.x)*(c.y-a.y)>(b.y-a.y)*(c.x-a.x)
        if(m.side!==T.DoubleSide&&back!==(m.side===T.BackSide))continue
        let light=1
        if(attr.normal&&!m.isMeshBasicMaterial){
          normal.fromBufferAttribute(attr.normal,index[i]).transformDirection(model)
          light=.56+.64*Math.max(0,normal.dot(sun)*(back?-1:1))
        }
        triangle(a,b,c,[color.r*light,color.g*light,color.b*light],map,scene.fog&&m.fog,m.opacity)
      }
    }
  }
  ctx.putImageData(frame,0,0)
}
const draw=setup({setSize(){},debug:{},render})
for(const t of process.argv.slice(2).map(Number)){
  const start=performance.now()
  draw(t)
  writeFileSync(new URL('../out/stills/'+t+'.png',import.meta.url),canvas.toBuffer('image/png'))
  console.log(t,((performance.now()-start)/1000).toFixed(3)+'s')
}
