import * as T from 'three';
import {direct} from './direction.js';
import {createOptics} from './optics.js';
import {createMap} from './map.js';
import {createCities} from './city.js';
import {createGraphs} from './graphs.js';
import {createBoards,diagram} from './boards.js';
import {overlay,family,preparePages} from './type.js';
import {titles,credits} from './titles.js';

export async function start(){
  const {width,height,duration}=window.TIMELINE;
  const canvas=document.querySelector('#screen');
  const renderer=new T.WebGLRenderer({canvas, antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  renderer.setSize(width,height,false);
  renderer.toneMapping=T.ACESFilmicToneMapping;
  renderer.toneMappingExposure=1;
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=T.PCFShadowMap;
  renderer.debug.onShaderError=(gl,program,vs,fs)=>{
    const error=[gl.getProgramInfoLog(program),gl.getShaderInfoLog(vs),gl.getShaderInfoLog(fs)].join(' ');
    throw new Error('GLSL: '+error);
  };
  canvas.addEventListener('webglcontextlost',()=>{window.__error='WebGL context lost';});
  const sheet=document.createElement('canvas');
  sheet.width=width;sheet.height=height;
  const ctx=sheet.getContext('2d',{willReadFrequently:true});
  await document.fonts.load('900 64px '+family,'東海道線 駅別乗車人員 1234567890');
  await document.fonts.ready;
  preparePages();
  const optics=createOptics(renderer,sheet);
  const map=await createMap(renderer);
  const graphs=createGraphs(renderer);
  const boards=createBoards(renderer);
  const cities=await createCities(renderer);


  // 1/120 秒の露光を16等分。4×4 の各領域に1点、縦横の位相も重複させない。
  // 毎コマ同じ配置を使い、車両やレールの縁にフレーム間の乱数を入れない。
  const offsets=Array.from({length:16},(_,i)=>{
    const x=(i*5+7)%16;
    const y=[9,3,14,4,1,11,6,12,2,8,15,5,13,7,0,10][x];
    return [(x-7.5)/16,(y-7.5)/16];
  });
  const shutter=1/(2*window.TIMELINE.fps);
  // ?plate=1：サムネイル用の素の絵（文字・パネルなし）。通常の書き出しでは使わない。
  const plate=new URLSearchParams(location.search).has('plate');
  renderer.shadowMap.autoUpdate=false;
  // Chrome's screenshot readback can leave the very next lighting pass
  // a few float ULPs away from the same draw without a capture. Present
  // an unchanged colour buffer before starting any exposure. Only
  // the depth buffer is cleared. The callback supplies no time to
  // the animation. Hidden tabs may suspend animation frame callbacks.
  function releaseCapture(){
    renderer.setRenderTarget(null);
    renderer.clearDepth();
    return new Promise(resolve=>{
      const frame=requestAnimationFrame(()=>setTimeout(done,0));
      // ほかの描画と同時でも、画面更新より先に次の露光へ入らない。
      const timeout=setTimeout(done,document.hidden?60:1200);
      function done(){
        cancelAnimationFrame(frame);
        clearTimeout(timeout);
        resolve();
      }
    });
  }
  async function drawFrame(t) {
    try {
      const d=direct(t);
      const {s,city}=d;
      await releaseCapture();
      cities.prepare(d);
      if(t>=d.shot.end-1.7&&t<=d.shot.end-1){
        optics.view('city');
        cities.warm(d,direct(d.shot.end+.02));
      }

      ctx.reset();
      let needShadow=true;
      for(const [i,jitter] of offsets.entries()){
        const time=d.t+shutter*((i+.5)/offsets.length-.5);
        let frame=direct(Math.max(s.start,Math.min(s.end-.000001,time)));
        // 文字とマーカーは露光中央で判定。サブサンプルが語頭をまたいでも先に見せない。
        // カットをまたぐ露光で別地区を重ねたり、別の街の影を使ったりしない。
        if(i===7||frame.shot!==d.shot||frame.target!==d.target||frame.insert!==d.insert||frame.line!==d.line)frame={...d};
        frame.jitter=jitter;frame.firstSample=needShadow;
        // Use one sharp text layer. Only the 3D camera is subpixel jittered.
        const ink=i===7&&!plate?ctx:null;
        ctx.save();
        if(frame.city<1){
          optics.view('map');
          map.frame(frame,ink);

        }
        if(frame.city>0){
          if(!city) cities.prepare(frame);
          optics.view('city');
          renderer.shadowMap.needsUpdate=needShadow;
          cities.frame(frame,ink);
          needShadow=false;
        }
        ctx.restore();
        optics.accumulate(frame,i,offsets.length);
      }
      optics.combine(d);
      if(!plate){
        if(s.kind==='credits')credits(ctx,d);else titles(ctx,d,cities.real(d.target));
        diagram(ctx,d);
        overlay(ctx,d);
      }
      // 路線と引き出し線はパネルの背後へ。字幕との間は画面上の余白で分ける。
      optics.finish();
      if(!plate&&s.kind!=='credits'){
        if(boards.handles(d))boards.frame(d);
        else graphs.frame(d);
      }
    }catch(e){
      window.__error=e.stack||String(e);
      throw e;
    }
  }
  let queue=Promise.resolve();
  function renderAt(t) {
    queue=queue.then(()=>drawFrame(t));
    return queue;
  }
  window.renderAt=renderAt;
  if(new URLSearchParams(location.search).has('review')){
    // 検査用の読み取り口。通常の書き出しでは呼ばない。
    window.reviewFrame={ctx,renderer,optics,direct,graphs,boards,cities,map};
  }
  const query=new URLSearchParams(location.search);
  const offset=Number(query.get('t'))||0;
  // Compile the city's shared PBR, instancing, sky filtering and shadow
  // shaders during setup. Only this first station becomes GPU-resident.
  const firstCity=window.TIMELINE.scenes.find(s=>s.kind==='station'&&s.end>offset);
  if(firstCity){
    const warm=direct(firstCity.start+7);
    cities.prepare(warm);
    optics.view('city');
    renderer.shadowMap.needsUpdate=true;
    cities.frame(warm,null);
  }
  await renderAt(offset);
  window.__ready=true;
  if(query.get('play')==='1'){
    let start;
    const tick=async stamp=>{
      start??=stamp;
      const t=offset+(stamp-start)/1000;
      await renderAt(Math.min(t,duration));
      if(t<duration) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
}
