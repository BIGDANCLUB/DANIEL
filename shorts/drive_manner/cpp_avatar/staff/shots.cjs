// Render the requested checks from a fresh load of the binary files.
const keep={},samples={}
const directions={front:0,oblique:37,side:-90,back:180}
for(const [key,a] of Object.entries(directions)){
  keep[key]={kind:'vrm',showT:true,a,w:key==='side'?920:key==='oblique'?1360:1652,h:1652,span:1256,y:625}
  keep['face_'+key]={kind:'vrm',a,w:935,h:1080,span:225,y:117}
  samples['stand_'+key]={kind:'vrm',a,w:626,h:1380,span:1268,y:622,bg:0xf8f6f0}
}
keep.portrait={kind:'vrm',a:0,w:1080,h:1350,span:303,y:162}
keep.serving={kind:'vrm',take:'Place',time:1.63,w:1080,h:1920,span:685,y:435,z:223,a:-9,pitch:11,bg:'cafe'}
keep.plate_close={take:'Carry',time:1.49,w:1460,h:826,span:257,y:405,z:199,pitch:16,a:4,bg:'cafe'}
keep.shake_head={kind:'vrm',take:'No',time:1.195,w:1080,h:1920,span:318,y:155,z:43,pitch:2,bg:'cafe'}
keep.leaf={kind:'vrm',w:906,h:762,y:306,span:127,x:24,z:73,a:22}
keep.shoes={kind:'vrm',w:1122,h:636,y:1145,span:213,a:-21,z:38,pitch:14}
keep.bow_detail={kind:'vrm',w:1022,h:1080,y:366,span:491,a:-168,z:0,pitch:5}
const exp=['smile','bow','troubled','firm','smilingEyes','blink','blinkLeft','blinkRight','happy','relaxed','aa','ih','ou','ee','oh','lookLeft','lookRight','lookUp','lookDown','press']
for(const key of exp){
   samples['ex_'+key]={kind:'vrm',exp:key==='smile'?{}:{[key]:1},w:536,h:590,span:208,y:106,z:40,bg:0xf8f6f0}
}
const actions={Window:[.26,.9,1.35,2.31],Bow:[.52,1.31,1.79,2.33],No:[.15,.49,.84,1.18],Carry:[0,.54,1.39,1.98],Place:[.21,1.13,1.65,2.41]}
for(const [take,times] of Object.entries(actions)){
  for(const [i,time] of times.entries()){
    let o={kind:'vrm',take,time,w:750,h:655,bg:'cafe',span:671,y:304,z:81,a:9,pitch:4}
    if(take==='Window')Object.assign(o,{x:-137,y:277,span:602,z:45,a:-4})
    if(take==='Bow')Object.assign(o,{a:-28,pitch:5,span:673,y:304})
    if(take==='No')Object.assign(o,{y:132,span:265,a:0,pitch:2,z:43})
    if(take==='Carry')Object.assign(o,{y:611,span:1288,z:98,a:-19,pitch:3,w:492,h:910,bg:0xf8f6f0})
    if(take==='Place')Object.assign(o,{y:[288,394,427,404][i],span:[658,712,702,761][i],z:196,a:-16,pitch:13})
    samples[take+i]=o
  }
}
for(const [k,time] of [.2,.75,1.3,1.68,2.21].entries()){
   samples['profile'+k]={take:'Place',time,y:604,z:151,span:1290,a:-78,pitch:4,w:621,h:935,bg:0xf8f6f0}
}
for(const [k,t] of [1.52,1.65,1.83,2.17].entries()){
   samples['rim'+k]={take:'Place',time:t,y:621,z:271,span:246,a:-14,pitch:14,w:812,h:515,bg:'cafe'}
}
module.exports={keep,samples}
