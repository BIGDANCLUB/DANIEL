// Vertical 9:16 lenses. All points in metres. +X is on the driver's left.
const lens=(eye,at,fov,extra={})=>({eye,at,fov,...extra})
function top(x,z,height){
  return lens([x,54,z],[x,0,z],2*Math.atan(height/108)*180/Math.PI,{top:true,radius:height*.69})
}
export function cameraFor(set,s,name=s.cut.name,u=s.u){
  switch(name){
    case 'overhead': return top(.8,-7,26)
    case 'site': return top(6.5,2,24)
    case 'end': return top(2.5,-9.6,40.8+1.8*u)
    case 'establish': return lens([-5.8,5.47,-6.2],[5.83,1.25,.02],34,{radius:19})
    case 'together': return lens([-1.6,6.2,-.67],[6.8,.9,1.68],90,{radius:15})
    case 'parking': return lens([1.94,2.63,.8],[5.55,1.46,3.89],72,{radius:11})
    case 'gate': return lens([.81,1.46,-.68],[5.2,1.68,-.85],81)
    case 'sign': return lens([3.25,2.62,-11.5],[3.25,2.65,-8.575],30-1.5*u,{radius:17})
    case 'pov': return lens([.16,1.276,-5.41],[.02,1.055,-1.8],56-2*u,{glass:true,feed:true})
    case 'flash': return lens([.02,1.274,-3.87],[.01,1.16,-1.76],77-2*u)
    case 'sticker': return lens([.295,1.369,-2.84],[.258,1.337,-1.776],52)
    case 'empty': return lens([1.59,1.515,.71],[-.195,1.117,.096],68,{glass:true,fill:.86})
    case 'seat': return lens([-.122,1.44,-.17],[.31,1.081,-.694],77,{glass:true,fill:.53})
    case 'wagon': return lens([1.79,2.01,4.99],[.18,1.11,.102],46)
    case 'gap': return lens([-.24,5.98,2.81],[.079,.56,-1.12],61,{radius:13})
    case 'queue': return lens([1.74,3.09,-1.8],[.594,1.14,-7.02],60,{radius:29})
    default: throw Error('Unknown camera '+name)
  }
}
