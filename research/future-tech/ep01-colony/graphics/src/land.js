import * as T from '../vendor/three.module.js'

export function landscape(parent,rand,texture,band){
  const pi=Math.PI, width=3.2*pi/3
  const houses=[],trees=[]
  const lake=x=>.58*Math.sin(x*.93)+.28*Math.cos(x*2.2)
  const radius=x=>.055+.39*Math.pow(.5+.5*Math.sin(x*1.34),4)
  const map=texture(512,4096,(c,w,h)=>{
    c.scale(w/width,h/32)
    c.translate(width/2,16)
    c.fillStyle='#639553';c.fillRect(-2,-16,4,32)
    for(let i=-64;i<64;i++)for(let j=-7;j<7;j++){
      const x=i*.25,z=j*.25
      const city=Math.sin(x*1.8+z*3)+Math.cos(z*6-x)>.1
      c.fillStyle=city?['#c6bba2','#98a695','#b0b1a5'][i*i%3]:['#367654','#5c924c','#99b553','#759f45'][Math.floor(rand()*4)]
      c.fillRect(z,x,.251,.251)
      c.fillStyle=city?'#eee3c9':'#c5c880'
      c.fillRect(z,x,.012,.25);c.fillRect(z,x,.25,.012)
      for(let k=0;k<(city?8:15);k++){
        const a=x+.035+rand()*.19,b=z+.035+rand()*.19
        if(Math.abs(b)>1.62||Math.abs(b-lake(a))<radius(a)+.06)continue
        const height=city?.025+rand()**4*.19:.017+rand()*.028
        const size=city?.025+rand()*.04:.024+rand()*.025
        c.fillStyle='#152c3566';c.fillRect(b-size/2,a-size/2,size,size+height*.45)
        ;(city?houses:trees).push([a,b,height,size])
      }
    }
    for(const [extra,color] of [[.04,'#e3d49d'],[.018,'#70d3c0'],[0,'#239aba'],[-.028,'#167ba6']]){
      c.fillStyle=color;c.beginPath()
      for(const s of [1,-1])for(let i=-1600;i<=1600;i++){
        const x=s*i/100
        c.lineTo(lake(x)+s*(radius(x)+extra+.01*Math.sin(x*45)),x)
      }
      c.closePath();c.fill()
    }
  })
  map.anisotropy=4
  const ground=new T.MeshBasicMaterial({map,side:T.BackSide})
  const dummy=new T.Object3D()
  for(let i=0;i<3;i++){
    const angle=pi+i*2*pi/3
    const strip=band(parent,ground,3.18,32,angle-pi/6,pi/3)
    const uv=strip.geometry.attributes.uv
    for(let k=0;k<uv.count;k++){
      if(i===1)uv.setY(k,1-uv.getY(k))
      if(i===2)uv.setX(k,1-uv.getX(k))
    }
    for(const city of [true,false]){
      const list=city?houses:trees
      const geo=city?new T.BoxGeometry():new T.ConeGeometry(.55,1,4)
      const mesh=new T.InstancedMesh(geo,new T.MeshLambertMaterial(),list.length)
      parent.add(mesh)
      const colors=city?[0xf8f2df,0xd1dce1,0xa7c6cf,0xceb694,0x7698ac]:[0x277347,0x408239,0x245c41]
      list.forEach(([x,z,h,w],k)=>{
        const a=angle+(i===2?z:-z)/3.2,r=3.183-h/2
        dummy.position.set(i===1?-x:x,r*Math.cos(a),r*Math.sin(a))
        dummy.rotation.x=a+pi
        dummy.scale.set(w,h+.009,w)
        dummy.updateMatrix()
        mesh.setMatrixAt(k,dummy.matrix)
        mesh.setColorAt(k,new T.Color(colors[Math.floor(rand()*colors.length)]))
      })
    }
  }
  const mist=texture(128,128,c=>{
    const g=c.createRadialGradient(64,64,0,64,64,64)
    g.addColorStop(0,'white');g.addColorStop(1,'#ffffff00')
    c.fillStyle=g;c.fillRect(0,0,128,128)
  })
  const vapor=new T.SpriteMaterial({map:mist,transparent:true,opacity:.22,depthWrite:false})
  for(let i=0;i<42;i++){
    const x=rand()*28-14,y=rand()*1.4-.7,z=rand()*2-1
    for(let j=0;j<8;j++){
      const puff=new T.Sprite(vapor)
      puff.position.set(x+rand()*2,y+rand()*.2,z+rand()*.5)
      puff.scale.set(.5+rand(),.15+rand()*.32,1)
      parent.add(puff)
    }
  }
}
