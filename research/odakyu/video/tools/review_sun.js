// 実際の各駅の照明・PCF・出力 LUT で、同一の水平な舗装面を並べて比較する。
// 環境遮蔽はかけず、差が生じるのは直射が遮られた所だけ。
(async()=>{
  const T=await import('three');
  const {fixedShadows}=await import('./src/city-light.js');
  const {renderer,cities,optics}=window.reviewFrame;
  const gl=renderer.getContext(),rows=[];
  const camera=new T.OrthographicCamera(-16,16,9,-9,1,120);
  camera.position.set(0,60,0);camera.up.set(0,0,-1);camera.lookAt(0,0,0);
  const mesh=(s,geometry,color)=>{
    const surface=new T.Mesh(geometry,new T.MeshLambertMaterial({color}));
    surface.receiveShadow=true;
    s.add(surface);
    return surface;
  };
  function read(x,y){
    const pixels=new Uint8Array(24*24*4);
    gl.readPixels(x-12,y-12,24,24,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
    let sum=0;
    for(let i=0;i<pixels.length;i+=4)sum+=.2126*pixels[i]+.7152*pixels[i+1]+.0722*pixels[i+2];
    return sum/576;
  }
  for(const s of window.TIMELINE.scenes.filter(s=>s.kind==='station')){
    const d=cities.district(s.stations[0]), scene=new T.Scene();
    const key=d.scene.children.find(o=>o.isDirectionalLight).clone();
    const sky=d.scene.children.find(o=>o.isHemisphereLight).clone();
    scene.add(key,sky);
    for(const [z,c] of [[-4.5,0x838179],[4.5,0x404348]]){
      const patch=mesh(scene,new T.PlaneGeometry(32,9),c);
      patch.rotation.x=-Math.PI/2;patch.position.z=z;
    }
    const shade=mesh(scene,new T.BoxGeometry(9,1,18),0x222222);
    shade.position.copy(d.sun).multiplyScalar(31/d.sun.y);
    shade.castShadow=true;
    fixedShadows(scene);
    for(let i=0;i<16;i++){
      optics.view('city');
      renderer.shadowMap.needsUpdate=!i;
      renderer.render(scene,camera);
      optics.accumulate({city:1},i,16);
    }
    optics.combine({city:1});
    const az=Math.atan2(d.sun.x,d.sun.z)*180/Math.PI;
    for(const [label,y] of [['舗装',810],['車道',270]]){
      const lit=read(1620,y),shadow=read(960,y);
      rows.push([s.id,d.station,Math.round(az),Math.round(Math.asin(d.sun.y)*180/Math.PI),
        label,+lit.toFixed(2),+shadow.toFixed(2),+(lit/shadow).toFixed(2)]);
    }
    for(const m of scene.children){m.material?.dispose();m.geometry?.dispose();}
    key.dispose();
  }
  return rows;
})()
