// Lens positions in the model's drawing space. The prop transforms and all
// lighting live in stage.mjs. No changes are made to a rendered avatar.
const tall={w:1080,h:1920}
const portrait={w:838,h:880,span:173,y:103,z:13,bg:0xf9fafb}
const car={take:'Drive',time:.17,show:'drive',w:1760,h:1640,span:780,y:345,z:141}
const window={...car,show:'window',w:1920,h:1380,y:164,z:110,a:79,pitch:4,distance:1340,span:582,time:1.51}
const inside={...window,...tall,a:78,y:143,z:106,distance:1370,span:663}
const cafe={take:'Itadakimasu',show:'cafe',...tall,y:185,z:95,a:-5,pitch:7,distance:980,span:513,time:.748}
const smile={...cafe,y:144,z:16,a:-9,pitch:6,distance:728,span:317}
const notice={take:'Notice',...tall,y:139,z:15,a:5,pitch:-4,distance:676,span:321,show:'lot',time:.748}
const keep={
  drive_side:{...car,a:90},
  drive_three_quarter:{...car,a:37,pitch:7,span:810,time:1.28},
  drive_window:window, drive_vertical:inside,
  grip:{...car,show:'grip',w:1600,h:1152,span:126,x:-101,y:247,z:236,a:23,pitch:17},
  knees:{...car,w:1456,h:1036,span:334,y:455,z:210,a:-53,pitch:17},
  notice, itadakimasu:smile, cafe, 
  profile:{...portrait,take:'Vowels',w:1248,h:1336,a:-90,y:94,z:-5,span:190},
  hair_ends:{take:'Vowels',w:1110,h:1336,y:294,z:-10,span:280,a:180}
}
const shots={
  thumb:{...portrait,w:640,h:640,y:115,span:242,take:'Itadakimasu',time:.085,a:-11,bg:0xe7f1f2},
  gripL:{...keep.grip,x:100,a:-36,pitch:8},
  gripR:{...keep.grip,a:154,pitch:17},
  bowed:{...cafe,time:1.09,a:-25,pitch:29,y:310,z:220,w:834,h:688,span:208},
  driver:{...car,a:3,pitch:21,y:300,z:129,span:675},
  knee_side:{...car,a:90,y:462,z:161,span:375,w:1340,h:936},
  knee_inside:{...car,a:90,y:462,z:161,span:375,w:1340,h:936,hideCloth:true,show:'studio'},
  calm:{...portrait,take:'Vowels'},stern:{...portrait,take:'Notice',time:.48},
  talking:{...portrait,take:'Notice',time:.748},
  bright:{...portrait,take:'Itadakimasu',time:.123},
  happy:{...portrait,take:'Itadakimasu',time:.75},
}
const vowels=['aa','ih','ou','ee','oh']
vowels.forEach((k,i)=>{
  shots[k]={...portrait,take:'Vowels',time:.24+.5*i}
  shots[k+'_lip']={w:620,h:384,y:145,z:47,span:32,take:'Vowels',time:.24+.5*i}
})
const lines={Notice:[.085,.26,.45,.74,.937,1.04,1.29,1.67,2.05],Itadakimasu:[.08,.305,.522,.74,.963,1.094,1.254,1.432,1.87],
 Waiting:[.14,.4,.55,.67,.907,1.2,1.415,1.74,1.96],
 CallStaff:[.109,.41,.702,.951,1.076,1.32,1.437,1.758,1.969]}
for(const [name,times] of Object.entries(lines))
 times.forEach((time,i)=>{shots[name+i]={...portrait,w:500,h:554,span:163,y:104,take:name,time,a:name==='Itadakimasu'?-8:4}})
const movement={
  Turn:{frames:[0,9,15,21,32,48,55,65],views:[
    {w:448,h:584,y:225,span:476,a:1},
    {w:448,h:584,y:220,span:470,a:163},
    {w:448,h:416,y:141,x:-33,z:-9,span:95,a:46}
  ]},
  RaiseHand:{frames:[0,8,14,19,26,34,54,65],views:[
    {w:485,h:651,y:298,span:674,a:0,x:-76},
    {w:485,h:651,y:275,span:633,a:153,x:-62},
    {w:485,h:406,y:594,span:395,a:-19}
  ]},
  Walk:{frames:[0,5,9,14,18,23,27,32],views:[
    {w:588,h:1032,y:517,span:1060,a:-44},
    {w:588,h:1032,y:517,span:1060,a:96,z:12},
    {w:544,h:528,y:451,span:505,a:163}
  ]},
  StepBack:{frames:[0,5,9,14,21,25,30,38],views:[
    {w:588,h:1032,y:517,span:1060,a:76,z:-44}
  ]}
}
for(const [name,{frames,views}] of Object.entries(movement))
 for(const [j,opt] of views.entries())frames.forEach((f,i)=>{
  shots[name+'_'+j+'_'+i]={...opt,z:opt.z??0,take:name,time:f/30}
 })
module.exports={keep,shots,lines,movement,vowels}
// Clean vertical plates, 30 fps. One key at the end of each take serves as
// interpolation support, not an extra frame on the edit timeline.
module.exports.movies={
  notice:[[63,notice]],itadakimasu:[[60,smile]],pudding:[[60,cafe]],drive:[[90,inside]],
  motion:[[66,{take:'Turn',a:9,y:207,z:0,span:451}],
          [66,{take:'Turn',a:161,y:218,z:0,span:447}],
          [66,{take:'RaiseHand',a:8,y:350,x:-80,z:0,span:930}],
          [72,{take:'WalkToCafe',a:-52,y:519,z:0,span:1067,follow:true}]]
}
