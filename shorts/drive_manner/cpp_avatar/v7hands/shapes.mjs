// Degrees. Index → little finger [MCP, PIP, DIP, spread towards thumb, optional roll].
// Thumb [x,y,z] in local XYZ order for metacarpal, proximal and distal.
// Angles are tabulated for the raw left hand and mirrored on the right.
const folded=[[31,-6,-16],[0,34,-13],[4,58,-1]]
export const shapes={
  open: [[4,4,1,11],[1,4,1,1],[4,6,2,-8],[7,9,4,-22],[[4,-10,9],[0,2,9],[0,-9,2]]],
  soft: [[12,19,10,3],[18,26,12,0],[23,32,16,-2],[30,35,14,-6],[[10,6,-5],[0,7,-2],[0,9,0]]],
  point:[[1,3,2,1],[76,88,57,-18,-2],[81,89,55,-25,-5],[88,86,52,-35,-7],folded],
  peace:[[2,5,2,15],[1,4,2,-12],[81,89,55,-25,-5],[88,86,52,-35,-7],folded],
  fist: [[64,91,60,-9,1],[75,93,58,-16,-2],[83,94,52,-20,-6],[89,93,51,-26,-11],[[31,-13,-20],[0,36,-12],[4,48,-4]]],
  cover:[[7,10,4,-1.9],[9,11,5,-.5],[11,14,7,1.3],[14,17,9,2.4],[[21,17,-4],[0,12,0],[0,10,0]]],
  wheel:[[41.24,61.39,35.71,-2],[43.64,67.38,41.58,-.5],[40.55,58.23,37.62,1],[25.47,46.32,31.93,3],
         [[36.12,-8.27,-25.05],[.04,-6.11,-9.14],[0,5,18]]],
  wave: [[8,12,6,6],[5,9,4,1],[8,12,6,-3],[14,15,8,-8],[[4,-6,4],[0,-5,3],[0,5,2]]]
}
export function applyShape(bone,side,from='open',to=from,amount=0,thumbAmount=amount){
  if(!['right','left'].includes(side)||!shapes[from]||!shapes[to])throw new Error('Unknown hand or pose')
  const s=side==='left'?1:-1, rad=Math.PI/180, t=Math.min(1,Math.max(0,amount))
  const blend=(a,b,u=t)=>a.map((v,i)=>rad*(v*(1-u)+b[i]*u))
  for(const [i,f] of ['Index','Middle','Ring','Little'].entries()){
    const q=blend([0,1,2,3,4].map(k=>shapes[from][i][k]??0),[0,1,2,3,4].map(k=>shapes[to][i][k]??0))
    for(const [k,j] of ['Proximal','Intermediate','Distal'].entries())
      bone(side+f+j).rotation.set(k?0:q[4],k?0:-s*q[3],-s*q[k],'XYZ')
  }
  for(const [k,j] of ['Metacarpal','Proximal','Distal'].entries()){
    const [x,y,z]=blend(shapes[from][4][k],shapes[to][4][k],Math.min(1,Math.max(0,thumbAmount)))
    bone(side+'Thumb'+j).rotation.set(x,s*y,s*z,'XYZ')
  }
}
