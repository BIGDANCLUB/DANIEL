// Temporary rehearsal clock from dm008/factcheck_v1.md. Seconds, independent of fps.
import { ease } from '../aori3d/motion.mjs'
export { ease }
export const pulse = (t,a,b,d=.18) => ease(t,a,a+d)*(1-ease(t,b-d,b))
export const blink = (t,...beats) => Math.max(0,...beats.map(b=>1-ease(Math.abs(t-b),.016,.106)))
const source = [
  ['1',1.6,'minase','overhead pov','えっ、通れない…'],
  ['2',1.8,'card','sign flash empty','ここに停めて 30分'],
  ['3',1.9,'police','check window call','運転手さん、いませんか？'],
  ['4',1.6,'card','photo mark','放置駐車を確認中'],
  ['5',1.7,'kirara','entry walk','ちょっと！何してんの！？'],
  ['6a',1.8,'police','turn pair nod','運転手さんですか？'],
  ['6b',1.9,'police','showSign sign cop','ここ、駐車禁止ですよ'],
  ['7',1.9,'kirara','mother angry','子供の迎えなんだけど！？'],
  ['8',1.5,'child','startle back','うわぁーん！'],
  ['9',1.8,'kirara','point mother','ほら！泣いちゃったじゃん！'],
  ['10',2.1,'police','showQueue gap queue','後ろの車が、通れないんです'],
  ['11',2,'minase','driver bow','すみません、通りたくて…'],
  ['12',1.9,'kirara','glance angry','ちょっとくらい待てないの！？'],
  ['13',1.8,'police','writing cop','先に、お車の移動を'],
  ['14a',1.6,'kirara','mother glance','まだ30分よ！'],
  ['14b',2,'kirara','avert pair','ママ友と話してただけ！'],
  ['15',1.7,'minase','driver eyes','おしゃべりだったんだ…'],
  ['16',2,'police','showLot parking','送迎用、空いてますよ'],
  ['17',2.2,'kirara','together site mother','遠いの！歩けっての！？','門のすぐ横'],
  ['18',1.5,'child','hold grip','うわぁぁーん！'],
  ['19',2.3,'kirara','mother sky angry','子供の迎えも許されないわけ！？'],
  ['20',2,'police','showCar wagon cop','お車を、移してください'],
  ['21',2.2,'kirara','pair mother angry','だから少子化が進むんでしょ！'],
  ['22',1.5,'police','stunned cop','しょ、少子化…？'],
  ['23',2,'kirara','point finger angry','あんた、子育ての敵よ！'],
  ['24',1.5,'child','legs heels','うわぁぁーん！！'],
  ['25',1.6,'police','worried cop','あの、お子さんが…'],
  ['26',1.9,'kirara','hold mother angry','あんたが泣かせたんでしょ！'],
  ['27',1.8,'minase','sigh driver','声、いちばん大きいの…'],
  ['28',1.5,'kirara','pair writing end','聞いてんの！？','話は、終わらない…'],
]
let t=.2
const round=n=>Math.round(n*1000)/1000
export const cuts=[]
export const cues=source.map(([id,length,speaker,shot,line,card])=>{
  const start=t, end=round(t+length), views=shot.split(' ')
  t=round(end+.1)
  const from=id==='1'?0:start
  const until=id==='28'?end+.6:t
  const fractions=({'1':[0,.55,1],'5':[0,.69,1],'9':[0,.64,1],'23':[0,.29,.6,1],'24':[0,.34,1],'28':[0,.2,.43,1]})[id] ??
    Array.from({length:views.length+1},(_,i)=>i/views.length)
  const times=fractions.map(k=>round(from+(until-from)*k))
  views.forEach((name,i)=>cuts.push({id,name,start:times[i],end:times[i+1]}))
  return {id,start,end,speaker,line,card,views}
})
export const duration=cuts.at(-1).end
export const byId=Object.fromEntries(cues.map(c=>[c.id,c]))
export const at=(id,offset=0)=>byId[id].start+offset
export function sample(seconds){
  const t=Math.min(duration,Math.max(seconds,0))
  const cut=cuts.find(c=>t<c.end)??cuts.at(-1)
  const cue=byId[cut.id], local=t-cue.start
  return {seconds:t,cut,cue,id:cue.id,local,u:(t-cut.start)/(cut.end-cut.start),
    progress:local/(cue.end-cue.start),speaker:t>=cue.start&&t<cue.end ? cue.speaker:null}
}
// Mouth weights are opt-in. For production pass five vowel weights in options.lips.
export function vowels(s,role,options){
  const zero={aa:0,ih:0,ou:0,ee:0,oh:0}
  if(s.speaker!==role) return zero
  if(options.lips) return {...zero,...options.lips}
  if(!options.rehearse) return zero
  const t=s.local,f=role==='kirara'?4.1:3.53
  const v=Math.min(1,pulse(t,0,s.cue.end-s.cue.start,.086))*(.25+.74*Math.sin(t*Math.PI*f)**2)
  const pattern=role==='kirara'?['aa','ee','aa','oh','ih','aa']:['ou','aa','ee','ih','oh','aa']
  zero[pattern[Math.floor(t*f)%pattern.length]]=v*(role==='kirara'?.89:.59)
  return zero
}
