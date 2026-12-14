import * as T from 'three'
import { barista } from './staff.js'
const V = (...p) => new T.Vector3(...p),
  Q = () => new T.Quaternion(),
  rad = Math.PI / 180
const { sin, cos, PI, exp } = Math,
  S = (a, b, t) => T.MathUtils.smoothstep(t, a, b)
const keys = { a: 'aa', i: 'ih', u: 'ou', e: 'ee', o: 'oh' }
function speak(events, id, t) {
  const w = { aa: 0, ih: 0, ou: 0, ee: 0, oh: 0 }
  for (const [role, b, a, e, v, c] of events) {
    if (role !== id || t < b - 0.08 || t > e + 0.05) continue
    const k = keys[v.toLowerCase()]
    if (!k) continue
    const vol = keys[v] ? 1 : 0.3,
      onset = Math.max(b - 0.035, a - (['m', 'p', 'b'].includes(c) ? 0.018 : 0.07))
    w[k] = Math.max(w[k], vol * S(onset, a + 0.024, t) * (1 - S(e - 0.045, e + 0.042, t)))
  }
  const sum = Math.max(
    1,
    Object.values(w).reduce((a, b) => a + b),
  )
  for (const k in w) w[k] /= sum
  return w
}
const blink = (t, ...at) => Math.max(0, ...at.map((x) => 1 - S(0.013, 0.097, Math.abs(x - t))))
function chin(bone, h) {
  // Left wrist in seated body coordinates. Two-link arm with the elbow out.
  const loc = (k) => bone(k).getWorldPosition(V())
  const align = (name, dir, thumb) => {
    let x = dir.clone().normalize(),
      y = thumb.clone().cross(x).normalize(),
      z = x.clone().cross(y)
    const q = Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z))
    bone(name).quaternion.copy(bone(name).parent.getWorldQuaternion(Q()).invert().multiply(q))
  }
  const shoulder = loc('leftUpperArm'),
    elbow = loc('leftLowerArm'),
    hand = loc('leftHand')
  const a = shoulder.distanceTo(elbow),
    b = elbow.distanceTo(hand)
  const d = loc('head')
      .add(V(-0.089, -0.157 + h, 0.129))
      .sub(shoulder),
    l = d.length()
  const f = (a * a + l * l - b * b) / (2 * l),
    axis = d.clone().normalize(),
    pole = V(0.5, -1, 0.48)
  const arm = pole
    .addScaledVector(axis, -pole.dot(axis))
    .setLength(Math.sqrt(Math.max(0, a * a - f * f)))
    .addScaledVector(axis, f)
  align('leftUpperArm', arm, V(0, 1, 1))
  align('leftLowerArm', d.sub(arm), V(-1, 0.15, 0))
  align('leftHand', V(-0.62, 0.82, -0.12), V(-1, -0.3, -0.2))
  for (const finger of ['Index', 'Middle', 'Ring', 'Little']) {
    for (const [i, j] of ['Proximal', 'Intermediate', 'Distal'].entries())
      bone('left' + finger + j).rotation.set(0, 0, -[0.83, 1.28, 0.84][i])
  }
}
export function stage({
  scene,
  town,
  van,
  yellow,
  mint,
  kan,
  min,
  K,
  M,
  player,
  poses,
  seat,
  layout,
  moras,
  car,
  wait,
  strap,
}) {
  const obj = (n) => town.getObjectByName(n),
    staff = barista()
  scene.add(staff)
  const dessert = obj('Dessert'),
    spoon = obj('Spoon'),
    custard = obj('Dessert_custard'),
    card = obj('Last_card')
  const door = obj('Entrance_door'),
    bell = obj('Door_bell'),
    base = spoon.quaternion.clone()
  const bone = (k) => K.humanoid.getNormalizedBoneNode(k)
  const position = (root, p, yaw = 0) => {
    root.position.fromArray(p)
    root.rotation.set(0, yaw * rad, 0)
    root.visible = true
  }
  // Soft tyre and underbody occlusion supplements the direct sun.
  function shade(parent, w, l, y, opacity, x = 0, z = 0) {
    const c = document.createElement('canvas')
    c.width = c.height = 256
    const ctx = c.getContext('2d')
    ctx.filter = 'blur(13px)'
    ctx.fillStyle = '#100c1f'
    ctx.beginPath()
    ctx.roundRect(28, 27, 200, 202, 37)
    ctx.fill()
    const m = new T.Mesh(
      new T.PlaneGeometry(w, l),
      new T.MeshBasicMaterial({
        map: new T.CanvasTexture(c),
        transparent: true,
        depthWrite: false,
        opacity,
        toneMapped: false,
      }),
    )
    m.rotation.x = -PI / 2
    m.position.set(x, y, z)
    parent.add(m)
    return m
  }
  for (const a of [van, mint, yellow]) {
    const l = a === van ? 5 : 3.4,
      w = a === van ? 1.89 : 1.474
    shade(a, w * 1.36, l * 1.23, 0.013, 0.73)
    const wheels = a.getObjectByName('Car').userData.wheels
    for (const [x, , z] of Object.values(wheels.centers)) shade(a, 0.46, 0.57, 0.014, 0.87, x, z)
  }
  const shadowV = shade(van, 3.0, 6.33, 0.01, 0.42, 0.45, -0.48),
    shadowY = shade(yellow, 2.5, 4.37, 0.01, 0.43, 0.41, -0.44)
  // The waiting driver is visible from high above, through the windscreen.
  const passenger = new T.Group()
  yellow.add(passenger)
  passenger.position.fromArray(yellow.getObjectByName('Car').userData.driver_hip)
  const blob = (p, size, color) => {
    const m = new T.Mesh(new T.SphereGeometry(1, 22, 18), new T.MeshStandardMaterial({ color }))
    m.position.set(...p)
    m.scale.set(...size)
    passenger.add(m)
  }
  blob([0, 0.27, 0], [0.19, 0.297, 0.122], 0x3d5066)
  blob([0, 0.576, 0.049], [0.098, 0.126, 0.095], 0xcf977a)
  blob([0, 0.622, 0.023], [0.113, 0.113, 0.125], 0x362a26)
  for (const sign of [-1, 1]) {
    blob([0.167 * sign, 0.345, 0.18], [0.047, 0.052, 0.166], 0x3d5066)
    blob([0.167 * sign, 0.347, 0.384], [0.036, 0.045, 0.063], 0xcf977a)
    blob([0.04 * sign, 0.586, 0.137], [0.009, 0.005, 0.005], 0x2d241e)
  }
  const loc = layout.blocking
  const place = (root, key) => position(root, loc[key].position, loc[key].yaw)
  const glass = van.getObjectByName('Pane_-1_2')
  function acting(id, t, s, u) {
    const drive = id <= 8 || id === 22 || id === 23
    const mix = (a, b, k, filter = () => true) => {
      for (const [n, v] of Object.entries(poses[a].bones)) {
        if (filter(n))
          bone(n).quaternion.fromArray(v.rotation).slerp(Q().fromArray(poses[b].bones[n].rotation), k)
      }
    }
    position(kan, [0, 0, 0])
    K.humanoid.resetNormalizedPose()
    const beat = sin(8 * s) * 0.031 + 0.015 * sin(16 * s),
      nod = S(0, 0.25, s) * (1 - S(0.25, 0.63, s))
    const expression = {
      blink: blink(t, 2.86, 10.91, 17.26, 19.92, 24.72, 26.21, 27.61, 32.77, 37.6, 41.63, 47.51, 49.51),
    }
    if (drive) {
      mix('drive', 'window', 0)
      for (const [side, sign] of [
        ['right', -1],
        ['left', 1],
      ]) {
        const a = bone(side + 'UpperLeg'),
          b = bone(side + 'LowerLeg'),
          c = bone(side + 'Foot')
        a.rotation.set(-1.856, 0, 0.033 * sign)
        const lower = Q().setFromEuler(new T.Euler(-0.695, 0, 0.025 * sign))
        b.quaternion.copy(a.quaternion).invert().multiply(lower)
        c.quaternion
          .copy(lower)
          .invert()
          .multiply(Q().setFromEuler(new T.Euler(-0.14, 0.049 * sign, 0)))
      }
      strap.visible = id >= 22
      if (id === 22) {
        const doorAngle = 0.94 * (1 - S(0, 0.42, s))
        car.door(doorAngle)
        bone('spine').rotation.z += 0.23 * (1 - S(0, 0.35, s))
      }
      if (id < 9) {
        const lean = id === 8 ? S(0, 0.6, s) * 0.29 : 0.04
        mix('drive', 'window', lean, (n) => ['spine', 'chest', 'upperChest'].includes(n))
        bone('neck').rotation.y = -0.36
        bone('head').rotation.set(
          -0.15 + beat + 0.11 * nod,
          -0.68 + 0.09 * cos(5 * s),
          -0.082 + 0.05 * sin(4 * s),
        )
        if (id === 3) chin(bone, 0.029 * S(0, 0.35, s))
        expression.lookRight = 0.45
        expression.happy = id === 8 ? 0.32 : 0.66
        expression.angry = id === 8 ? 0.38 : 0
      } else {
        const turn = id === 22 ? S(0, 0.33, s) * (1 - S(0.47, 0.96, s)) : 0
        bone('neck').rotation.y = -0.39 * turn
        bone('head').rotation.set(0.03, -0.72 * turn + 0.18, 0.07 * turn)
        expression.lookRight = turn
        expression.angry = 0.45
        expression.relaxed = 0.44
      }
      kan.position
        .fromArray(seat.driver_hip)
        .sub(bone('hips').position)
        .applyQuaternion(van.quaternion)
        .add(van.position)
      kan.rotation.y = van.rotation.y
    } else {
      mix('stand', 'one', 0)
      const point = (b, k) => mix('stand', b, k, (n) => /^right/.test(n))
      if (id === 13) {
        position(kan, [-2.17, 0.114, 0.68], 179)
        bone('spine').rotation.x = 0.13 + 0.12 * S(0, 0.54, s)
        bone('head').rotation.set(0.13 - 0.16 * nod + beat, 0.13 * sin(4 * s), -0.06)
        expression.surprised = 0.96 - 0.57 * S(0.34, 0.81, s)
        expression.happy = 0.45 * S(0.38, 0.98, s)
        expression.lookDown = 0.54
      } else if (id === 25) {
        let walk = s * 9
        position(kan, [0.07, 0.145 + 0.021 * Math.cos(2 * walk), 1.32 - 1.54 * s], 181)
        for (const side of ['right', 'left']) {
          const c = cos(walk + (side === 'left' ? PI : 0))
          bone(side + 'UpperLeg').rotation.x = -0.38 * c
          bone(side + 'LowerLeg').rotation.x = 0.36 * Math.max(0, -c)
          bone(side + 'UpperArm').rotateY((side === 'left' ? 1 : -1) * 0.16 * c)
          bone(side + 'UpperArm').rotation.x += 0.27 * c
        }
        bone('head').rotation.set(-0.07 + beat, -0.21 + 0.14 * sin(3 * s), 0)
        expression.happy = 0.72
      } else if (id === 27 || id === 31) {
        position(kan, [0.26, 0.145, -0.83], 106)
        const sad = id === 31 ? S(0.07, 1.59, s) : 0
        mix('one', 'down', 0.63 * sad, (n) => !/^right/.test(n))
        point(id === 27 ? 'point' : 'one', id === 27 ? 0.31 + 0.69 * S(0.02, 0.62, s) : 1)
        bone('rightShoulder').rotation.y += id === 27 ? 0.17 : 0.676
        bone('head').rotation.set(
          -0.04 + beat + 0.21 * sad,
          id === 27 ? -0.48 + 0.2 * u : -0.12 + 0.045 * sin(s * 4),
          -0.043 + 0.064 * sad,
        )
        expression.surprised = id === 27 ? 0.92 : 0.5 * (1 - sad)
        expression.sad = id === 31 ? 0.49 + 0.32 * sad : 0.19
        expression.lookDown = id === 31 ? 0.02 : 0.48
        expression.lookRight = 0.1
      } else {
        position(kan, [-0.38, 0.145, -1.84], 189)
        const sink = id === 19 ? S(0.25, 1.39, s) : 0
        if (id === 14) {
          point('one', 0.53 + 0.47 * S(0, 0.425, s))
          bone('rightShoulder').rotation.y += 0.276
        }
        if (id === 19) mix('stand', 'down', 0.53 * sink)
        bone('head').rotation.set(
          -0.14 + 0.14 * nod + beat + 0.27 * sink,
          -0.05 + 0.07 * sin(4 * s),
          -0.071 + 0.056 * sin(3 * s),
        )
        expression.happy = id === 19 ? 0.55 * (1 - sink) : 0.81
        expression.sad = 0.82 * sink
        expression.lookDown = 0.29 + 0.2 * sink
      }
    }
    const voice = speak(moras, 82, t)
    const amp = Object.values(voice).reduce((a, b) => a + b)
    const em = K.expressionManager
    em.resetValues()
    for (const [k, v] of Object.entries(expression))
      em.setValue(k, v * (['happy', 'angry', 'sad', 'surprised'].includes(k) ? 1 - 0.67 * amp : 1))
    for (const [k, v] of Object.entries(voice)) em.setValue(k, v)
    K.update(0)
    kan.updateMatrixWorld(true)
    K.springBoneManager?.reset()
    K.update(0.016)
  }
  return (id, t, s, u) => {
    let dynamic = []
    shadowV.visible = id === 23
    shadowY.visible = id === 24
    const shot = (p, q, f, yc = 0.48, focus = false, opts = {}) => ({ p, q, f, yc, focus, dynamic, ...opts })
    const close = (...a) => shot(...a.slice(0, 4), true, a[4])
    const view = (n, f, yc = 0.48, opts = {}) => {
      const a = layout.cameras[n]
      return close(a.position, a.target, f, yc, opts)
    }
    kan.visible = min.visible = staff.visible = false
    place(mint, 'minaseCar')
    place(van, id < 23 ? 'straddle' : 'corrected')
    place(yellow, id >= 24 ? 'next' : 'waiting')
    strap.visible = false
    glass.visible = id > 8
    passenger.visible = id === 24
    car.door(0)
    car.turn(0)
    car.travel(0)
    wait.turn(0)
    wait.travel(0)
    if (id === 6) position(yellow, [0.27, 0, 11.36], 182)
    const served = id >= 26
    dessert.position.fromArray(served ? layout.dessert.served : layout.dessert.case)
    card.rotation.y = served ? PI : 0
    custard.rotation.set(0, 0, 0)
    spoon.position.set(0.066, 0.02018, -0.045)
    spoon.quaternion.copy(base)
    spoon.visible = true
    door.rotation.y = 0
    bell.rotation.z = 0
    if ([1, 3, 5, 6, 7, 8, 13, 14, 17, 19, 22, 25, 27, 31].includes(id)) {
      acting(id, t, s, u)
      if (![1, 5, 6, 7].includes(id)) dynamic.push(kan)
    }
    if ([1, 2, 5, 6, 9, 10, 28].includes(id)) {
      position(min, [-1.64, 0, 5.64], 100)
      let take = 'Notice',
        time = t
      if (id === 1) min.visible = false
      if (id === 5 || id === 6) {
        take = 'Waiting'
        time = Math.max(0, t - 6.4)
      }
      if (id === 9) {
        take = 'StepBack'
        time = s * 1.23
      }
      if (id === 10) {
        position(min, [0.13, 0.117, 1.68], 181)
        take = 'WalkToCafe'
        time = 1.68 * s
      }
      if (id === 28) {
        position(min, [2.036, 0.41, -1.37], 90)
        take = 'Itadakimasu'
        time = s
      }
      player.seek(take, time)
      const em = M.expressionManager
      for (const [k, v] of Object.entries(speak(moras, 0, t))) em.setValue(k, v)
      em.setValue('press', 0)
      em.setValue('blink', Math.max(em.getValue('blink'), blink(t, 1.34, 12.27, 14.14, 44.88)))
      em.update()
      if (id !== 1) dynamic.push(min)
    }
    if (id === 22) dynamic.push(van.getObjectByName('Door_R'))
    if (id === 10 && s < 0.71) {
      // A short reverse angle at the beginning of the walk. The lower body is
      // hidden by the open door as he turns out and straightens up.
      const step = S(0, 0.75, s),
        rise = S(0.25, 0.79, s)
      min.visible = false
      glass.visible = false
      car.door(0.84 + 0.24 * S(0, 0.38, s))
      position(kan, [-0.872 - 0.507 * step, -0.218 + 0.218 * rise, 4.993 - 0.035 * step], -97 - 40 * step)
      K.humanoid.resetNormalizedPose()
      for (const [n, v] of Object.entries(poses.stand.bones)) {
        bone(n).quaternion.fromArray(v.rotation)
        if (/Leg|Foot/.test(n))
          bone(n).quaternion.slerp(Q().fromArray(poses.drive.bones[n].rotation), 0.47 * (1 - step))
      }
      bone('spine').rotation.x = 0.28 * (1 - rise)
      bone('head').rotation.set(0.146 * (1 - rise), -0.33, 0.03)
      K.expressionManager.resetValues()
      K.expressionManager.setValue('relaxed', 0.43)
      K.update(0)
      kan.updateMatrixWorld(true)
      K.springBoneManager?.reset()
      K.update(0.016)
      dynamic.push(kan, van.getObjectByName('Door_R'))
      return shot([-3.04, 1.58, 4.08], [-1.061, 1.383, 4.997], 40, 0.503)
    }
    if ([15, 21].includes(id)) {
      position(staff, [-0.4, 0.145, -3.66], 0)
      staff.act(t, s, id, speak(moras, 52, t), blink(t, 21.83, 30.49, 32.16))
      dynamic.push(staff)
    }
    if (id === 10 || id === 25) {
      const k = id === 10 ? S(0.29, 0.876, s) : S(0, 0.34, s)
      door.rotation.y = -1.53 * k
      bell.rotation.z = k * 0.26 * sin(s * 24)
      dynamic.push(door, bell)
    }
    switch (id) {
      case 1:
        return shot([-0.15, 1.48, 11], [0, 0.87, 6], 46, 0.49, false, { zoom: 1 + 0.086 * u })
      case 2:
        return close([-0.982, 1.548, 5.71], [-1.57, 1.545, 5.62], 44, 0.454)
      case 3:
        return close([-1.65, 1.49, 5.59], [-0.44, 1.474, 5.052], 25, 0.447)
      case 4:
        return close([-0.79, 0.72, 8.63], [-0.24, 0.795, 7.23], 43, 0.49, { zoom: 1.32, pan: 0.15 - 0.3 * u })
      case 5:
        return shot([0.44, 9.69, 11.22], [0, 0.4, 5.04], 42, 0.53, false, { zoom: 1.095 - 0.095 * u })
      case 6:
        return shot([0.54, 1.34, 11.24], [0, 1.04, 5.88], 60, 0.5, false, {
          zoom: 1 + 0.054 * u,
          tilt: 0.002 * sin(13 * s),
        })
      case 7:
        return close([-1.74, 1.17, 6.25], [-0.94, 1.066, 4.72], 36, 0.44, {
          zoom: 1.2,
          pan: -0.083 + 0.17 * u,
        })
      case 8:
        return close([-1.76, 1.51, 5.89], [-0.554, 1.46, 5.105], 24, 0.435)
      case 9:
        return close([-0.99, 1.56, 5.53], [-1.65, 1.528, 5.647], 45, 0.463)
      case 10:
        return shot([-1.93, 1.65, 2.91], [0.065, 1.38, 0.794], 53, 0.52)
      case 11:
        return close([-2.048, 1.339, -2.175], [-2.095, 1.203, -2.672], 27, 0.5, {
          exp: 1.35,
          zoom: 1 + 0.17 * u,
        })
      case 12:
        return view('sold', 32, 0.476, { exp: 1.32 })
      case 13:
        return close([-2.067, 1.727, -0.555], [-2.166, 1.733, 0.418], 33, 0.438)
      case 14:
        return close([-0.59, 1.77, -3.415], [-0.236, 1.725, -1.97], 33, 0.432)
      case 15:
        return close([-0.64, 1.736, -2.34], [-0.4, 1.719, -3.64], 37, 0.46)
      case 16:
        return shot([-2.295, 1.581, -0.697], [0.696, 0.872, 5.654], 46, 0.53)
      case 17:
        return close([-0.486, 1.728, -2.806], [-0.402, 1.785, -1.95], 31, 0.428)
      case 18:
        return close([1.36, 1.65, 2.856], [1.54, 1.901, 1.142], 58, 0.53)
      case 19:
        return close([-0.97, 1.795, -3.11], [-0.412, 1.75, -1.997], 31, 0.45)
      case 20:
        return close([-1.7, 1.456, -1.6], [-2.103, 1.201, -2.663], 24, 0.468, {
          exp: 1.31,
          zoom: 1 + 0.4 * u,
        })
      case 21:
        return close([-0.33, 1.747, -2.64], [-0.4, 1.74, -3.635], 36, 0.46)
      case 22:
        return close([0.304, 1.45, 5.65], [-0.42, 1.411, 5.08], 43, 0.446)
      case 23: {
        const k = 1 - (1 - u) ** 1.6
        van.position.set(1.25 - 0.73 * (1 - k) ** 2, 0, 4.8 + 3.78 * (1 - k))
        van.rotation.y = -0.31 * (1 - k)
        car.turn(0.239 * (1 - k))
        car.travel(-3.9 * k)
        dynamic.push(van)
        acting(23, t, s, u)
        dynamic.push(kan)
        return shot([0.04, 13.59, 11.93], [0.16, 0.34, 6.45], 42, 0.51)
      }
      case 24: {
        const k = 1 - (1 - u) ** 1.76
        yellow.position.set(-1.25 - 0.32 * (1 - k) ** 2, 0, 4.53 + 3.82 * (1 - k))
        yellow.rotation.y = -0.132 * (1 - k)
        wait.turn(0.16 * (1 - k))
        wait.travel(-3.84 * k)
        dynamic.push(yellow)
        return shot([-1.27, 7.12, 12.12], [-0.05, 0.63, 5.83], 48, 0.505)
      }
      case 25:
        return shot([-0.37, 1.763, -2.37], [0.027, 1.635, 0.415], 39, 0.46)
      case 26: {
        const k = S(0.01, 0.955, u)
        dessert.position.set(2.705 - 0.035 * k, 0.932 + 0.002 * (1 - k), -1.606 + 0.246 * k)
        dynamic.push(dessert)
        return close([2.944, 1.318, -0.852], [2.691, 0.999, -1.461], 49, 0.469, {
          exp: 1.31,
          zoom: 1.23,
          pan: -0.094 + 0.171 * k,
        })
      }
      case 27:
        return close([1.638, 1.734, -1.14], [0.41, 1.708, -0.778], 37, 0.464)
      case 28: {
        dessert.position.set(2.67, 0.932, -1.36)
        spoon.visible = false
        return close([2.903, 1.41, -1.546], [2.135, 1.352, -1.394], 35, 0.465)
      }
      case 29: {
        spoon.visible = true
        dessert.position.set(2.67, 0.932, -1.36)
        const k = S(0, 0.31, s),
          j = S(0.48, 0.97, s)
        spoon.position.set(-0.086 + 0.044 * k - 0.03 * j, 0.103 - 0.047 * k + 0.068 * j, 0.021)
        spoon.rotation.set(-0.14, -1.37, -0.36)
        const shake = sin(Math.max(0, s - 0.259) * 22) * exp(-3 * Math.max(0, s - 0.26))
        custard.rotation.z = -0.112 * shake
        custard.rotation.x = 0.048 * shake
        dynamic.push(custard, spoon)
        return close([2.735, 1.131, -1.034], [2.67, 0.992, -1.36], 43, 0.486, { exp: 1.27 })
      }
      case 30:
        return view('sold', 32, 0.468, { exp: 1.28, zoom: 1 + 0.124 * u })
      case 31:
        return close([1.557, 1.783, -1.11], [0.374, 1.749, -0.758], 36, 0.368, { zoom: 1 + 0.058 * u })
    }
  }
}
