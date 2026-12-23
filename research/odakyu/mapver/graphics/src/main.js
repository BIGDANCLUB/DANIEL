import * as T from 'three';
import {direct,visits,visualEvents} from './direction.js';
import {createOptics} from './optics.js';
import {createMap} from './map.js';
import {createCities} from './city.js';
import {overlay,loadPhotos} from './overlay.js';
import {loadInset} from './route.js';
import {family} from './type.js';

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
  await document.fonts.load('900 64px '+family,'小田急線 駅別乗降人員 1234567890');
  await document.fonts.ready;
  const icon=new Image();
  icon.src=new URL('../channel_icon_ekimachi3d.png',import.meta.url).href;
  await icon.decode();
  await loadPhotos();
  const optics=createOptics(renderer,sheet);
  const map=await createMap(renderer);
  await loadInset();
  const cities=await createCities(renderer);


  // 1/120 秒の露光を16等分。4×4 の各領域に1点、縦横の位相も重複させない。
  // 毎コマ同じ配置を使い、車両やレールの縁にフレーム間の乱数を入れない。
  // ?samples=4 など：GPU の無い環境で書き出すときに 1 コマの露光数を減らす。
  const few={1:[[0,0]],4:[[-.125,-.375],[.375,-.125],[-.375,.125],[.125,.375]],
    8:[[.0625,-.1875],[-.0625,.1875],[.3125,.0625],[-.1875,-.3125],[-.3125,.3125],[-.4375,-.0625],[.1875,.4375],[.4375,-.4375]]};
  const offsets=few[new URLSearchParams(location.search).get('samples')]??Array.from({length:16},(_,i)=>{
    const x=(i*5+7)%16;
    const y=[9,3,14,4,1,11,6,12,2,8,15,5,13,7,0,10][x];
    return [(x-7.5)/16,(y-7.5)/16];
  });
  // ?still=1：影は街ごとに 1 回だけ作り、毎コマの描き直しを省く。
  const still=new URLSearchParams(location.search).has('still');let shaded=null;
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
      await releaseCapture();
      cities.prepare(d);
      const next=d.opening?visits[0]:visits[d.index+1];
      if(next&&cities.district(next.station)&&t>=next.start-1.8&&t<=next.start-1){
        optics.view('city');
        cities.warm(direct(next.start+1));
      }
      ctx.reset();
      for(const [i,jitter] of offsets.entries()){
        const time=d.t+shutter*((i+.5)/offsets.length-.5);
        const sample=direct(time);
        // 露光中央で背景の組を決定。遷移の両端をまたぐサブサンプルには同じ組を使う。
        const frame=sample.target!==d.target||sample.s!==d.s||!d.city&&sample.city||d.city===1&&sample.city<1?
          {...d,jitter}:{...sample,jitter};
        if(d.city<1){
          optics.view('map');
          map.frame(frame);
        }
        if(d.city>0){
          optics.view('city');
          renderer.shadowMap.needsUpdate=i===0&&(!still||shaded!==d.target);shaded=d.target;
          cities.frame(frame);
        }
        optics.accumulate(frame,i,offsets.length);
      }
      optics.combine(d);
      if(!plate){
        overlay(ctx,d,cities,icon);
        optics.finish();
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
    window.reviewFrame={ctx,renderer,optics,direct,cities,map,events:visualEvents(cities)};
  }
  const query=new URLSearchParams(location.search);
  const offset=Number(query.get('t'))||0;
  // Compile the city's shared PBR, instancing, sky filtering and shadow
  // shaders during setup. Only this first station becomes GPU-resident.
  const firstCity=visits.find(s=>s.end>offset);
  if(firstCity&&cities.district(firstCity.station)){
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
