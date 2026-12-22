import {trains} from './city-rolling.js';
import {alignment,buildPlatforms,trackwork} from './city-tracks.js';

export function railway(data){
  const rails=data.rails=alignment(data);
  const main=data.mainRail=rails.find(r=>r.route==='tokaido')??rails.find(r=>r.route==='ueno-tokyo')??
    rails.find(r=>r.route==='other'&&r.length>480&&r.path.every(p=>p.y>=0))??rails[0];
  data.mainPoint=main.track.getPointAt(main.u);
  trackwork(data,rails);
  trains(data,rails);
  buildPlatforms(data,rails);
}
