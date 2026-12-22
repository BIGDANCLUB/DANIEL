import {trains} from './city-rolling.js';
import {alignment,buildPlatforms,trackwork} from './city-tracks.js';

export function railway(data){
  const rails=data.rails=alignment(data);
  // 駅の中心に近い小田急の線路。地上・高架を優先し、無ければ地下
  const own=rails.filter(r=>r.route==='odakyu'),close=own.filter(r=>r.near<70&&r.length>150);
  const main=data.mainRail=close.filter(r=>r.track.getPointAt(r.u).y>=0).sort((a,b)=>b.length-a.length)[0]??close[0]??own[0]??
    rails.find(r=>r.route==='other'&&r.length>480&&r.path.every(p=>p.y>=0))??rails[0];
  data.mainPoint=main.track.getPointAt(main.u);
  trackwork(data,rails);
  trains(data,rails);
  buildPlatforms(data,rails);
}
