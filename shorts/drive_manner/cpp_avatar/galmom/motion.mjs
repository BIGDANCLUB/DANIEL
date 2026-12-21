// Generate the same motion for glTF AnimationMixer and the VRM expression manager.
// Distances in metres, time in seconds, Y up, the actor initially looks along +Z.
import lib from './dependencies.cjs'
import { pathToFileURL } from 'node:url'
const { Vector3, Quaternion, Matrix4, Euler } = await import(pathToFileURL(lib + '/three/build/three.module.js'))
import { readFileSync } from 'node:fs'
const vec = (...v) => new Vector3(...v),
  q = () => new Quaternion()
const euler = (x = 0, y = 0, z = 0) => q().setFromEuler(new Euler(x, y, z, 'YXZ'))
const X = vec(1, 0, 0),
  Y = vec(0, 1, 0),
  Z = vec(0, 0, 1)
const side = (s) => (s > 0 ? 'left' : 'right')
const ease = (x, a, b) => {
  const f = Math.max(0, Math.min(1, (x - a) / (b - a)))
  return f * f * (3 - 2 * f)
}
const poses = JSON.parse(readFileSync('../kanamori/out/poses.json')).poses
export const durations = { Drive: 3, Window: 3.4, ExitCar: 4.8, Point: 2.25, FoldArms: 2.7, Rant: 3.25, Phone: 2.8 }
const fps = 30
function basis(x, y) {
  x = x.clone().normalize()
  const z = x.clone().cross(y).normalize()
  return q().setFromRotationMatrix(new Matrix4().makeBasis(x, z.clone().cross(x), z))
}
function hand(s, forward, thumb) {
  const x = forward.clone().multiplyScalar(s)
  return basis(x, thumb.clone().cross(x))
}
function between(keys, t) {
  let j = 1
  while (j < keys.length - 1 && t > keys[j][0]) j++
  const a = keys[j - 1],
    b = keys[j],
    f = ease(t, a[0], b[0])
  return a.slice(1).map((v, i) => v + (b[i + 1] - v) * f)
}
const sample = (p, t) => vec(...between(p, t))
// Analytic two-link solve. The pole selects a knee or elbow half-plane.
function bend(a, b, start, end, pole) {
  const v = end.clone().sub(start)
  const d = Math.max(Math.abs(a - b) + 0.00001, Math.min(a + b - 0.00001, v.length()))
  const along = (a * a - b * b + d * d) / (2 * d)
  const dir = v.normalize(),
    axis = pole.clone().addScaledVector(dir, -pole.dot(dir)).normalize()
  const upper = dir
    .clone()
    .multiplyScalar(along)
    .addScaledVector(axis, Math.sqrt(Math.max(0, a * a - along * along)))
  const lower = dir.multiplyScalar(d).sub(upper)
  return [upper, lower]
}
export function performance(doc, seat) {
  const bones = doc.skins[0].joints.map((i) => doc.nodes[i])
  const offset = {},
    parent = {}
  for (const b of bones) {
    offset[b.name] = vec(...b.translation)
    for (const ch of b.children || []) parent[bones[ch].name] = b.name
  }
  const hip = vec(...seat.driver_hip),
    wheel = vec(...seat.steering_center)
  const rest = offset.hips
  function frame(name, t) {
    const rotation = {},
      expression = {}
    let position = rest.clone(),
      door = 0, window = 0, steering = 0
    for (const b of bones) rotation[b.name] = q()
    const orient = (b) => (parent[b] ? orient(parent[b]).multiply(rotation[b]) : rotation[b].clone())
    const locate = (b) =>
      parent[b]
        ? locate(parent[b]).add(offset[b].clone().applyQuaternion(orient(parent[b])))
        : position.clone()
    const absolute = (b, world) => (rotation[b] = orient(parent[b]).invert().multiply(world))
    function reach(s, wrist, pole, palm) {
      const k = side(s),
        a = k + 'UpperArm',
        b = k + 'LowerArm',
        h = k + 'Hand'
      const [u, v] = bend(offset[b].length(), offset[h].length(), locate(a), wrist, pole)
      const normal = u.clone().cross(v).normalize().multiplyScalar(-s)
      absolute(a, basis(u.multiplyScalar(s), normal))
      absolute(b, basis(v.multiplyScalar(s), normal))
      absolute(h, palm)
    }
    function leg(s, target, pole, yaw, tip = 0) {
      const k = side(s),
        a = k + 'UpperLeg',
        b = k + 'LowerLeg',
        h = k + 'Foot'
      const [u, v] = bend(offset[b].length(), offset[h].length(), locate(a), target, pole)
      // Keep creases facing forward, accounting for each leg’s bind direction.
      const yawQ = euler(0, yaw)
      for (const [bone, link, d] of [
        [a, b, u],
        [b, h, v],
      ]) {
        const restDir = offset[link].clone().normalize().applyQuaternion(yawQ)
        absolute(bone, q().setFromUnitVectors(restDir, d.normalize()).multiply(yawQ))
      }
      absolute(h, euler(tip, yaw))
    }
    function relax(s, k) {
      for (const [digit, i] of ['Index', 'Middle', 'Ring', 'Little'].map((a, i) => [a, i])) {
        for (const [part, bend] of [
          ['Proximal', 0.72],
          ['Intermediate', 1.26],
          ['Distal', 0.67],
        ]) {
          rotation[side(s) + digit + part] = euler(0, 0, -s * bend * k * (0.86 + 0.08 * i))
        }
      }
    }
    const armKeys = (s) =>
      Object.keys(rotation).filter((b) => b.startsWith(side(s)) && !/(Leg|Foot|Toes)/.test(b))
    function blendArm(s, f, fn) {
      const before = Object.fromEntries(armKeys(s).map((k) => [k, rotation[k].clone()]))
      fn()
      for (const [k, o] of Object.entries(before)) rotation[k] = o.slerp(rotation[k], f)
    }
    const blink=(center)=>Math.exp(-(((t-center)/.064)**2))
    const pulse=(from,to,fade=.2)=>ease(t,from,from+fade)*(1-ease(t,to-fade,to))
    const speak=(phase,gain)=>{
        const syllable=(.5-.5*Math.cos(2*Math.PI*(t-phase)*3.83))
        expression.rant=gain*(.14+.83*syllable)
        expression.angry=gain*(.97-expression.rant)
    }
    function restArm(s){
      rotation[side(s)+'UpperArm']=euler(0,0,-s*1.32)
      rotation[side(s)+'LowerArm']=euler(-.076,0,-s*.014)
      rotation[side(s)+'Hand']=euler(-.36*s,-s*.048,-s*.04)
      relax(s,.239)
    }
    for(const s of [-1,1])restArm(s)
    if (['Drive','Window','ExitCar'].includes(name)){
      const exit=name==='ExitCar', outside=name==='Window'
      const clock=exit?t:0
      window=outside?ease(t,.063,1.09):0
      steering=name==='Drive'?.13*Math.sin(t*2*Math.PI/3)**3:0
      const turn=ease(clock,.83,2.27),up=ease(clock,2.79,3.9),stand=ease(clock,3.29,4.19)
      const lean=outside?ease(t,.83,2.15):0
      const duck=ease(clock,.65,1.52)*(1-stand)
      const swing=-1.53*turn+.32*stand
      position=sample([
        [0,...hip.toArray()],[.81,...hip.toArray()],[1.47,-.495,.759,.128],
        [2.12,-.711,.798,.059],[2.75,-.903,.815,.045],
        [3.47,-1.142,.802,.023],[4.2,-1.25,rest.y,.016]
      ],clock)
      position.lerp(vec(-.494,.96,.19),lean)
      door=seat.driver_door.open_degrees*Math.PI/180*ease(clock,.276,1.39)
      rotation.hips=euler(0,swing-.535*lean)
      rotation.spine=euler(-.101*(1-turn)+.275*duck+.49*lean,-.34*lean,.35*lean)
      rotation.chest=euler(-.061*(1-turn)+.225*duck+.281*lean,-.15*lean,.06*duck+.08*lean)
      rotation.neck=euler(.085*(1-turn)+.146*duck-.32*lean,-.312*ease(clock,.075,.76)*(1-turn)-.276*lean,-.145*lean)
      rotation.head=euler(.077*(1-turn)+.141*duck-.285*lean,
         -.417*ease(clock,.036,.64)*(1-turn)-.131*lean-.126*(outside?pulse(.13,1.55):0),
         -.033*Math.sin(t*4)*lean)
      if(outside){
        // Pivot towards the open pane. A world-space tilt keeps the line
        // of the shoulders horizontal enough to clear the belt rail.
        const headPitch=.069+.041*Math.sin(t*8.1)
        rotation.hips=euler(0,0,.49*lean).multiply(euler(0,-.53*lean))
        const leanTo=(key,roll,yaw)=>{
          const world=euler(0,0,roll).multiply(euler(0,yaw))
          absolute(key,orient(key).slerp(world,lean))
        }
        leanTo('spine',.87,-.89)
        leanTo('chest',.998,-1.23)
        leanTo('neck',.63,-1.35)
        absolute('head',orient('head').slerp(euler(headPitch,-1.23+.091*Math.sin(t*3),-.121),lean))
      }
      if(name==='Drive'){
         rotation.head=euler(.077+.033*Math.sin(t*3.1),-.137*pulse(.24,1.84,.5))
         expression.lookRight=.58*pulse(.13,1.74,.33)
         expression.blink=blink(1.99)
      } else if(exit){
         expression.angry=.84*pulse(.3,4.73,.71)
         expression.blink=blink(1.76)+blink(3.67)
         expression.lookDown=.61*pulse(1.22,3.53,.51)
      } else {
         expression.lookRight=.65*pulse(.11,2.22,.44)
         expression.blink=blink(.89)
         speak(2.0,pulse(1.55,3.38,.22))
      }
      const fw=Z.clone().applyQuaternion(rotation.hips), across=X.clone().applyQuaternion(rotation.hips)
      const floor=rest.y+offset.rightUpperLeg.y+offset.rightLowerLeg.y+offset.rightFoot.y+.00135
      for(const s of [-1,1]){
        const ankle=vec(hip.x+s*.107,seat.floor_y+floor,.604)
        const target=s<0?sample([
          [0,...ankle.toArray()],[.72,...ankle.toArray()],[1.27,-.823,.531,.378],
          [1.88,-1.052,.464,.049],[2.34,-1.141,.252,-.139],[2.71,-1.162,floor,-.142],
          [3.29,-1.162,floor,-.142],[3.78,-1.302,floor+.036,-.117],[4.17,-1.302,floor,-.117]
        ],clock):sample([
          [0,...ankle.toArray()],[1.49,...ankle.toArray()],[1.99,-.608,.512,.53],
          [2.54,-.936,.446,.307],[2.91,-1.182,.219,.185],[3.38,-1.201,floor,.147]
        ],clock)
        const swingLeg=s<0?ease(clock,.7,1.96):ease(clock,1.37,2.84)
        const yaw=-1.54*swingLeg+.33*stand+.039*s
        leg(s,target,Z.clone().applyQuaternion(euler(0,yaw+.09*s*(1-up))),yaw)
        blendArm(s,1-stand,()=>{
          const key=side(s)
          for (const b of armKeys(s)) if(/(Index|Middle|Ring|Little|Thumb)/.test(b))
            rotation[b]=q().fromArray(poses.drive.bones[b].rotation)
          const axis=vec(...seat.steering_axis),steer=q().setFromAxisAngle(axis,steering)
          const grip=vec(s*(seat.steering_radius+.022),.004,-.069).applyQuaternion(steer).add(wheel)
          reach(s,grip,vec(s*.25,-1,-.22),steer.multiply(hand(s,axis,Y)))
          if(outside){
             const release=s<0?ease(t,.122,.669):ease(t,.853,1.72)
             blendArm(s,release,()=>{
               const w=s<0?sample([[.22,-.588,1.067,.418],[.786,-.633,1.176,.309],
                   [1.82,-.896,1.165,.343],[2.36,-.897,1.166,.358],[3.4,-.901,1.163,.364]],t)
                   :vec(-.387,1.204,.49)
               reach(s,w,vec(s*.37,-.83,-.75),s<0?hand(s,vec(-.72,-.42,.83),vec(.4,-.036,.86)):hand(s,vec(.069,-.285,1),vec(-1,.02,.1)))
               relax(s,s<0?.22:.88)
             })
          }
          const release=s<0?ease(clock,.03,.363):ease(clock,.81,1.43)
          blendArm(s,release,()=>{
            const brace=ease(clock,1.1,1.76)*(1-ease(clock,2.41,3.22))
            const wrist=position.clone().addScaledVector(fw,.205+.065*brace)
              .addScaledVector(across,s*(.217+.069*brace)).addScaledVector(Y,.096+.139*brace-.082*up)
            if(s<0){
              const hinge=vec(...seat.driver_door.pivot)
              const handle=vec(-.657,.856,.228).sub(hinge).applyQuaternion(euler(0,door)).add(hinge)
              wrist.lerp(handle,1-ease(clock,.866,2.26))
            }
            const thumb=across.clone().multiplyScalar(-s).addScaledVector(Y,.76)
            reach(s,wrist,across.clone().multiplyScalar(s*.78).addScaledVector(Y,-.82),
                hand(s,fw.clone().addScaledVector(Y,-.76-1.26*up),thumb))
            relax(s,.42)
          })
        })
      }
    } else {
      if(name==='FoldArms'){
        const f=ease(t,.12,1.51)
        // Brace both shoes flat, shifting the weight while folding the arms.
        position.x=-.012*f
        position.y-=.009+.003*f
        for (const s of [-1,1]) {
          const k=side(s)
          const ankle=rest.clone().add(offset[k+'UpperLeg']).add(offset[k+'LowerLeg']).add(offset[k+'Foot'])
          ankle.x=s*.184
          leg(s,ankle,vec(s*.31,0,1),s*.142)
        }
        rotation.chest=euler(-.071*f,-.08*f)
        rotation.neck=euler(-.042*f,.11*f)
        rotation.head=euler(.052*f,-.063*f,.093*f)
        expression.lookDown=.82*f
        expression.happy=.48*ease(t,1.36,2.19)
        expression.blink=blink(.361)
        for(const s of [-1,1]){
          const v=s>0?ease(t,.145,1.05):ease(t,.4,1.56)
          const curve=Math.sin(v*Math.PI)
          blendArm(s,v,()=>{
            rotation[side(s)+'Shoulder']=euler(0,-s*.31)
            const wrist=vec(-s*(.081-.162*curve),s<0?1.136:.953,(s<0?.228:.189)+.154*curve)
            reach(s,wrist,vec(s*.62,s<0?-.47:-1.1,s<0?.69:.23),hand(s,vec(-s,.18,-.48),Y))
            relax(s,.26)
          })
        }
      } else if(name==='Point'){
        const f=pulse(.071,2.24,.463)
        const jab=pulse(.731,1.01,.145)+.62*pulse(1.29,1.62,.156)
        rotation.chest=euler(.056*f,-.134*f)
        rotation.head=euler(.082*f,-.275*f,.076*jab)
        expression.lookRight=.67*f
        speak(.192,f)
        blendArm(-1,f,()=>{
          rotation.rightShoulder=euler(0,.29,-.038)
          const forward=vec(-.538,.093-.19*jab,1)
          const wrist=vec(-.256-.03*jab,1.147+.034*Math.cos(t*7.14),.352+.030*jab)
          reach(-1,wrist,vec(-.72,-1,.003),hand(-1,forward,Y))
          for(const b of armKeys(-1)) if(/(Index|Middle|Ring|Little|Thumb)/.test(b))
            rotation[b]=q().fromArray(poses.point.bones[b].rotation)
        })
        blendArm(1,.9*f,()=>{
          reach(1,vec(.211,.893,.039),vec(1,-.05,-.78),hand(1,vec(-.53,-.77,.47),Z))
          relax(1,.32)
        })
      } else if(name==='Rant'){
        const f=pulse(.031,3.23,.425), rhythm=Math.sin(t*8.35), change=Math.sin(t*4.63)
        rotation.spine=euler((.078+.027*rhythm)*f,.091*f*change)
        rotation.chest=euler((.06+.042*rhythm)*f,.13*change*f,.037*rhythm*f)
        rotation.head=euler((-.051+.135*rhythm)*f,-.31*change*f,-.1*f*change)
        expression.blink=blink(1.56)
        expression.lookLeft=.37*f*Math.max(-change,0)
        expression.lookRight=.37*f*Math.max(change,0)
        speak(.08,f)
        for(const s of [-1,1]){
          const beat=t*6.66+s*1.44
          const high=(.5+.5*Math.sin(beat))
          const palm=vec(s*(.275+.097*Math.sin(beat*.717)),1.036+.257*high,.235+.137*(1.-high))
          blendArm(s,f,()=>{
            const swipe=Math.sin(beat+.83)
            reach(s,palm,vec(.81*s,-.966,-.34),
              hand(s,vec(-.23*s,.02+high*.9,.89-.31*high),vec(-s,.43*swipe,.31)))
            relax(s,.065+.22*(1.-high))
            for (const [i,d] of ['Index','Middle','Ring','Little'].entries())
              rotation[side(s)+d+'Proximal'].multiply(euler(0,(i-1.51)*s*.127))
          })
        }
      } else if(name==='Phone'){
        const f=pulse(.022,2.76,.728)
        const tilt=Math.sin(t*3.55)
        expression.phone=1
        expression.lookDown=.87*f
        expression.lookRight=.43*f
        expression.relaxed=.42*f
        expression.blink=blink(2.28)
        rotation.chest=euler(.031*f,-.137*f)
        rotation.neck=euler(.081*f,-.083*f)
        rotation.head=euler((.18+.038*tilt)*f,-.14*f,-.066*f)
        // Keep the grip unchanged while the wrist raises the screen.
        blendArm(-1,f,()=>{
          const wrist=vec(-.223+.04*Math.sin(Math.PI*f),1.091+.027*tilt,.307)
          reach(-1,wrist,vec(-.67,-1,-.41),hand(-1,vec(.923,.16,.295),vec(-.09,1,.337)))
        })
        relax(-1,.13)
        rotation.rightThumbMetacarpal=euler(-.26,-.113,.85)
        rotation.rightThumbProximal=euler(.048,.31,.68)
      }
    }
    return {
      ...Object.fromEntries(Object.entries(rotation).map(([b, r]) => [b, r.toArray()])),
      '@hips': position.toArray(),
      '@door': [door], '@window': [window], '@wheel': [steering],
      ...Object.fromEntries(Object.entries(expression).map(([k, v]) => ['$' + k, [v]])),
    }
  }
  const takes = {}
  for (const [key, duration] of Object.entries(durations)) {
    const frames = Math.round(fps * duration)
    const samples = Array.from({ length: frames + 1 }, (_, i) => frame(key, i / fps))
    // Damp short IK turns near full extension without changing held poses.
    if (['ExitCar','Window','Point','Rant'].includes(key)) {
      for (const b of bones) {
        const track = samples.map((row) => q().fromArray(row[b.name]))
        for (let i = 0; i <= frames; i++) {
          const sum = [0, 0, 0, 0]
          for (let j = -5; j <= 5; j++) {
            const v = track[Math.max(0, Math.min(frames, i + j))]
            const w = Math.exp((-j * j) / 7.2) * (v.dot(track[i]) < 0 ? -1 : 1)
            v.toArray().forEach((n, k) => (sum[k] += w * n))
          }
          samples[i][b.name] = q().fromArray(sum).normalize().toArray()
        }
      }
    }
    const tracks = []
    const keys = new Set(samples.flatMap(Object.keys))
    for(const name of keys){
      const start = samples[0][name] || [0]
      const data = []
      let same = true
      for (const row of samples) {
        let values = row[name] || [0]
        if (
          values.length === 4 &&
          data.length &&
          q()
            .fromArray(data, data.length - 4)
            .dot(q().fromArray(values)) < 0
        )
          values = values.map((x) => -x)
        if (values.some((x, i) => Math.abs(x - start[i]) > 1e-6)) same = false
        data.push(...values)
      }
      if (same && start.length === 4 && Math.abs(start[3]) > 0.99999999) continue
      if (same && start.length === 1 && start[0] === 0) continue
      tracks.push([name, (same ? start : data).map((n) => +n.toFixed(9))])
    }
    takes[key] = { frames, tracks }
  }
  return { fps, takes }
}
