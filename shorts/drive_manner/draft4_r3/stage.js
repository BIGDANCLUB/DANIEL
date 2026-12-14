import * as T from 'three'
const V = (...p) => new T.Vector3(...p),
  Q = () => new T.Quaternion(),
  rad = Math.PI / 180
const { sin, cos, PI, exp } = Math,
  S = (a, b, t) => T.MathUtils.smoothstep(t, a, b)
const keys = { a: 'aa', i: 'ih', u: 'ou', e: 'ee', o: 'oh' }
const blink = (t, ...at) => Math.max(0, ...at.map((x) => 1 - S(0.013, 0.097, Math.abs(x - t))))
function chin(bone, h, watch = false) {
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
      .add(watch ? V(0.043, -0.218, 0.21) : V(h < 0 ? -0.03 : -0.089, -0.157 + h, h < 0 ? 0.326 : 0.129))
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
  align('leftLowerArm', d.sub(arm), watch ? V(0, 0.36, -0.94) : V(-1, 0.15, 0))
  if (watch) align('leftHand', V(-1, 0.27, 0.08), V(0, 0.36, -0.94))
  else align('leftHand', V(-0.62, 0.82, -0.12), V(-1, -0.3, -0.2))
  for (const finger of ['Index', 'Middle', 'Ring', 'Little']) {
    for (const [i, j] of ['Proximal', 'Intermediate', 'Distal'].entries())
      bone('left' + finger + j).rotation.set(0, 0, -[0.83, 1.28, 0.84][i])
  }
}
export function stage({
  revision,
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
  staff,
  service,
  F,
  mintCar,
  mintSeat,
  lot,
  times,
}) {
  const obj = (n) => town.getObjectByName(n)
  const dessert = obj('Dessert'),
    card = obj('Last_card')
  const door = obj('Entrance_door'),
    bell = obj('Door_bell')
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
  const contact = [
    shade(scene, 0.93, 0.63, 0.016, 0.59, -5.02, 5.45),
    shade(scene, 1.04, 0.7, 0.016, 0.63, -1.58, 5.34),
  ]
  const footShade = shade(scene, 0.94, 0.81, 0.161, 0.5)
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
  // A plain coin follows his fingertip to the slit on the right of the keypad.
  const coin = new T.Mesh(
    new T.CylinderGeometry(0.013, 0.013, 0.002, 32),
    new T.MeshStandardMaterial({ color: 0xddd7bf, metalness: 0.75, roughness: 0.27 }),
  )
  coin.rotation.set(0, 0.31, Math.PI / 2)
  scene.add(coin)
  const loc = layout.blocking
  const place = (root, key) => position(root, loc[key].position, loc[key].yaw)
  const glass = van.getObjectByName('Pane_-1_2')
  const mouth = new Map(moras.map(([t, who, v, a]) => [Math.round(t * 100), { who, v, a }]))
  function talk(actor, who, t, blinks, face = {}) {
    if (t >= times.watch) blinks = blinks.map((b) => b + 2.0)
    const em = actor.expressionManager
    const w = { aa: 0, ih: 0, ou: 0, ee: 0, oh: 0 }
    for (let i = -4; i <= 4; i++) {
      const m = mouth.get(Math.round(t * 100) + i)
      if (m?.who === who && keys[m.v]) w[keys[m.v]] += (m.a * (5 - Math.abs(i))) / 25
    }
    const a = Object.values(w).reduce((p, q) => p + q, 0)
    if (actor !== K) em.setValue('press', 0)
    for (const [k, v] of Object.entries(face))
      em.setValue(k, v * (['happy', 'sad', 'angry', 'surprised'].includes(k) ? 1 - 0.57 * a : 1))
    for (const [k, v] of Object.entries(w)) em.setValue(k, v)
    em.setValue('blink', Math.max(em.getValue('blink') || 0, blink(t, ...blinks)))
    em.update()
  }
  function mix(a, b, k, test = () => true, humanoid = K.humanoid) {
    for (const [key, v] of Object.entries(poses[a].bones)) {
      if (test(key))
        humanoid
          .getNormalizedBoneNode(key)
          .quaternion.fromArray(v.rotation)
          .slerp(Q().fromArray(poses[b].bones[key].rotation), k)
    }
  }
  function walk(phase, stride) {
    for (const side of ['right', 'left']) {
      const c = cos(phase + (side === 'right' ? 0 : PI))
      bone(side + 'UpperLeg').rotation.x = -stride * c
      bone(side + 'LowerLeg').rotation.x = 0.36 * Math.max(0, -c)
      bone(side + 'UpperArm').rotation.x += 0.3 * c
    }
  }
  // Parameter follows the driver's hip out of the seat. Reverse the same arc to board.
  function throughDoor(isMint, k, dynamic) {
    const root = isMint ? min : kan,
      vehicle = isMint ? mint : van,
      hm = (isMint ? M : K).humanoid
    const hip = V(...(isMint ? mintSeat : seat).driver_hip)
    const out = S(0.22, 0.85, k),
      stand = S(0.59, 0.94, k),
      twist = S(0.12, 0.66, k)
    const control = isMint ? mintCar : car
    control.door(1.08 * S(0, 0.38, k))
    dynamic.push(vehicle.getObjectByName('Door_R'))
    if (isMint) {
      player.seek('Waiting', 0.4)
      M.expressionManager.setValue('seatDrape', 1 - S(0.36, 0.91, k))
    }
    mix('drive', 'stand', S(0.04, 0.52, k), (key) => !/Leg|Foot/.test(key), hm)
    mix('drive', 'stand', S(0.36, 0.91, k), (key) => /Leg|Foot/.test(key), hm)
    const b = (key) => hm.getNormalizedBoneNode(key)
    b('spine').rotation.x += 0.28 * sin(PI * out)
    b('head').rotation.set(0.12 * sin(PI * out) - 0.05, -0.42 + 0.16 * twist, 0.02)
    const yaw = -(1.61 * twist + 0.44 * stand)
    root.rotation.set(0, yaw, 0)
    hip.x -= out * (isMint ? 0.87 : 1.02)
    hip.z += 0.08 * sin(PI * out)
    hip.y = T.MathUtils.lerp(hip.y, b('hips').position.y, stand) - 0.06 * sin(PI * out)
    root.position
      .copy(hip)
      .add(vehicle.position)
      .sub(b('hips').position.clone().applyQuaternion(root.quaternion))
    root.visible = true
    hm.update()
    root.updateMatrixWorld(true)
  }

  function seatedLegs(k = 0) {
    for (const [side, sign] of [
      ['right', -1],
      ['left', 1],
    ]) {
      const straighten = S(0.41 + sign * 0.035, 0.91, k)
      const thigh = bone(side + 'UpperLeg'),
        leg = bone(side + 'LowerLeg'),
        foot = bone(side + 'Foot')
      thigh.rotation.set(-1.856 * (1 - straighten), 0, 0.033 * sign * (1 - straighten))
      const lower = Q().setFromEuler(
        new T.Euler(-0.695 * (1 - straighten), 0, 0.025 * sign * (1 - straighten)),
      )
      leg.quaternion.copy(thigh.quaternion).invert().multiply(lower)
      foot.quaternion
        .copy(lower)
        .invert()
        .multiply(Q().setFromEuler(new T.Euler(-0.14 * (1 - straighten), 0.049 * sign * (1 - straighten), 0)))
    }
  }

  // The driver backs into the gap only after the free edge clears his body.
  // On exit he turns towards the machine and walks out of the shot.
  function vanDoor(boarding, u, dynamic) {
    const k = boarding ? 1 - S(0.24, 0.99, u) : S(0, 0.82, u)
    throughDoor(false, k, dynamic)
    // Lift his hips over the side bolster and keep both soles above the
    // sill while the legs pivot. The outside foot reaches the pavement first.
    const out = S(0.22, 0.85, k)
    kan.position.y += 0.06 * sin(PI * out) + 0.071 * S(0.16, 0.38, k) * (1 - S(0.51, 0.73, k))
    // Keep the shoes up during the sideways shift. Land behind the lock
    // base (rear edge z=4.55), then follow the free strip to the machine.
    if (!boarding) {
      kan.position.z -= 0.805 * S(0.45, 0.81, k)
      kan.position.x -= 0.115 * S(0.42, 0.71, k)
    }
    seatedLegs(boarding ? k : k * (1 - 0.32 * S(0.31, 0.52, k) * (1 - S(0.71, 0.96, k))))
    bone('head').rotation.x += 0.21 * sin(PI * k)
    bone('spine').rotation.x += 0.14 * sin(PI * k)
    if (boarding) {
      car.door(1.08 * S(0, 0.26, u) * S(0, 0.38, k))
      const approach = S(0.14, 0.39, u)
      kan.position.z -= 0.69 * (1 - approach)

      kan.rotation.y += 2.42 * (1 - approach)
      const reach = 1 - S(0.14, 0.27, u)
      const pull = S(0, 0.185, u)
      bone('rightUpperArm').rotation.z += (0.46 - 0.52 * pull) * reach
      bone('rightUpperArm').rotateY((0.77 - 0.28 * pull) * reach)
      bone('rightLowerArm').rotateY((0.12 + 1.23 * pull) * reach)
    } else {
      const leave = S(0.74, 1, u)
      kan.position.x -= 0.51 * leave
      kan.position.z -= 0.16 * leave
      if (leave > 0) walk(8 * u, 0.34 * leave)
    }
  }

  // Raise the left wrist clear of the rim, rotate the dial towards his eyes,
  // then settle back into the two-handed grip. Work in the driver's local frame.
  function checkTime(lift) {
    const keys = Object.keys(poses.drive.bones).filter((k) => k.startsWith('left') && !/Leg|Foot|Toe/.test(k))
    const start = keys.map((k) => bone(k).quaternion.clone())
    chin(bone, 0, true)
    keys.forEach((k, i) => bone(k).quaternion.slerp(start[i], 1 - lift))
  }

  function waiting(name, t, s, face, beat) {
    const a = t - times.watch - 0.45
    const lift = S(0.25, 0.63, a) * (1 - S(1.16, 1.98, a))
    const look = S(0.13, 0.58, a) * (1 - S(1.12, 1.61, a))
    const shock = name === 'shock' ? S(0, 0.18, s) : 0
    const tense = 1 - S(0.39, 0.67, a)
    const tap = (0.5 + 0.5 * cos(22 * (t - times.watch))) * (1 - S(-0.16, 0, a))
    for (const [i, joint] of ['Proximal', 'Intermediate', 'Distal'].entries()) {
      bone('leftIndex' + joint).rotateZ([0.73, 0.56, 0.39][i] * tap)
    }
    if (lift > 0) checkTime(lift)
    bone('neck').rotation.x = 0.16 * look - 0.07 * shock
    bone('head').rotation.set(
      -0.085 + 0.36 * look + beat - 0.16 * shock,
      0.17 * look + 0.13 * tense * sin(6 * a),
      -0.06 * tense - 0.08 * look + 0.03 * shock,
    )
    face.lookDown = 0.96 * look
    face.angry = tense
    face.relaxed = 0.47 * tense
    face.surprised = name === 'shock' ? 1 : 0.88 * (1 - tense)
    const sink = S(1.74, 3.3, a) * (1 - shock)
    face.surprised *= 1 - 0.78 * sink
    face.sad = 0.89 * sink
    bone('head').rotation.x += 0.13 * sink
    bone('head').rotation.z -= 0.1 * sink
  }

  return (name, t, s, u) => {
    const dynamic = []
    coin.visible = false
    const shot = (p, q, f, yc = 0.48, focus = false, opts = {}) => ({ p, q, f, yc, focus, dynamic, ...opts })
    const close = (p, q, f, yc = 0.48, opts = {}) => shot(p, q, f, yc, true, opts)
    const view = (key, f, yc = 0.48, opts = {}, focus = true) => {
      const c = layout.cameras[key]
      return shot(c.position, c.target, f, yc, focus, opts)
    }
    const oneOf = (...names) => names.includes(name)
    const inVan = revision && oneOf('turn', 'tap', 'watch', 'frozen', 'dread', 'shock')
    const moving = oneOf('arrival', 'line', 'overhead', 'park')
    const beat = 0.025 * sin(9 * s) + 0.014 * sin(17 * s),
      nod = S(0.01, 0.26, s) * (1 - S(0.26, 0.58, s))
    kan.visible = min.visible = staff.visible = false
    place(mint, 'minaseCar')
    place(van, t >= times.rush && t < times.line ? 'corrected' : 'straddle')
    place(yellow, 'turning')
    yellow.visible = name === 'turn'
    shadowY.visible = yellow.visible
    shadowV.visible = moving
    footShade.visible = name === 'leave'
    for (const patch of contact) patch.visible = name === 'rant'
    strap.visible = inVan || oneOf('arrival', 'driver', 'driverSide', 'overhead', 'park', 'release')
    glass.visible = !oneOf('driver', 'driverSide', 'board', 'vanExit', 'returnVan', 'payExit')
    car.door(0)
    mintCar.door(0)
    car.travel(0)
    car.turn(0)
    const served = t >= times.sold
    dessert.position.fromArray(served ? layout.dessert.served : layout.dessert.case)
    card.rotation.y = served ? PI : 0
    door.rotation.y = bell.rotation.z = 0
    for (const id of [3, 4]) {
      const amount =
        S(times['lock' + id] + 0.055, times['lock' + id] + 0.49, t) *
        (1 - S(times.release, times.release + 0.325, t))
      lot.lift(id, amount)
      if (oneOf('lock3', 'lock4', 'release', 'release4')) dynamic.push(obj('Flap_' + id))
    }
    if (moving) {
      const k = S(0.02, 0.96, u)
      if (name === 'park') {
        // Pull clear of the stripe then reverse on the opposite steering lock.
        const a = S(0, 0.43, u),
          b = S(0.43, 0.91, u)
        van.position.set(0.625 * (a * a + 2 * b - b * b), 0, 4.8 + 3.92 * (a - b))
        van.rotation.y = 0.314 * (a - b)
        car.turn(0.23 * (1 - a) - 0.23 * (1 - b) * a)
        car.travel(4 * (a - b))
      } else {
        const d =
          name === 'line'
            ? 1.92 + (times.line - t + 0.53) * 0.57
            : name === 'arrival'
              ? 1.92 - 0.46 * u
              : 1.46 * (1 - k)
        van.position.z += d
        van.position.x = 0.012 * d * d
        van.rotation.y = 0.024 * d
        car.turn(0.024 * d)
        car.travel(d)
      }
      dynamic.push(van)
    }
    if (name === 'turn') {
      const d = 0.69 * S(0, 0.4, u) - 0.55 * S(0.61, 1, u)
      yellow.position.x -= 0.91 * d
      yellow.position.z -= 0.36 * d
      yellow.rotation.y += 0.14 * (S(0, 0.4, u) + S(0.61, 1, u))
      wait.turn(0.44 - 0.84 * S(0.31, 0.74, u))
      wait.travel(d)
      dynamic.push(yellow)
    }
    if (oneOf('enter', 'outDoor', 'rush', 'leave')) {
      const a = S(0, 0.32, name === 'enter' ? s - 0.92 : name === 'leave' ? s - 1.04 : s)
      door.rotation.y = -1.53 * a
      bell.rotation.z = a * 0.3 * sin(22 * s)
      dynamic.push(door, bell)
    }
    if (
      inVan ||
      oneOf('returnVan', 'payExit') ||
      oneOf(
        'arrival',
        'line',
        'driver',
        'driverSide',
        'overhead',
        'vanExit',
        'rant',
        'wave',
        'enter',
        'lucky',
        'smug',
        'bow',
        'leave',
        'outDoor',
        'watch',
        'frozen',
        'dread',
        'shock',
        'slump',
        'board',
        'release',
        'park',
        'rush',
        'tears',
      )
    ) {
      K.humanoid.resetNormalizedPose()
      K.expressionManager.resetValues()
      const face = {}
      position(kan, [0, 0, 0])
      mix('stand', 'drive', 0)
      const head = bone('head'),
        spine = bone('spine')
      head.rotation.set(beat + 0.11 * nod, -0.06 + 0.06 * sin(s * 5), -0.04)
      if (inVan || moving || oneOf('driver', 'driverSide', 'release')) {
        mix('drive', 'window', 0)
        seatedLegs()
        const glance = name === 'driver' ? -S(0.16, 1, s) : name === 'driverSide' ? -1 : 0.14
        bone('neck').rotation.y = 0.34 * glance
        head.rotation.set(-0.1 + beat + 0.08 * nod, 0.67 * glance + 0.08 * cos(s * 5), -0.07)
        face.lookRight = Math.max(0, -0.56 * glance)
        face.happy = name === 'driverSide' ? 0.73 : 0.22
        if (inVan) {
          bone('neck').rotation.y = 0
          face.happy = 0
          waiting(name, t, s, face, beat)
        } else if (revision && oneOf('driver', 'driverSide')) {
          const glance = S(0.12, 0.84, s) - 1.67 * S(1.19, 1.93, s) + 0.67 * S(2.32, 2.88, s)
          face.angry = 0.71 * (1 - S(1.82, 2.32, s))
          face.happy = 0.9 * S(1.92, 2.62, s)
          head.rotation.x += 0.11 * sin(PI * S(1.74, 2.5, s))
          bone('neck').rotation.y = 0.22 * glance
          head.rotation.y = 0.47 * glance + 0.05 * sin(4 * s)
          face.lookLeft = Math.max(0, 0.6 * glance)
          face.lookRight = Math.max(0, -0.6 * glance)
        } else if (name === 'driverSide') chin(bone, 0.027 * S(0, 0.4, s))
        kan.position
          .fromArray(seat.driver_hip)
          .sub(bone('hips').position)
          .applyQuaternion(van.quaternion)
          .add(van.position)
        kan.rotation.y = van.rotation.y
      } else if (oneOf('returnVan', 'payExit')) {
        vanDoor(name === 'returnVan', u, dynamic)
        face[name === 'returnVan' ? 'angry' : 'sad'] = 0.93
        face.lookDown = 0.44
      } else if (oneOf('board', 'vanExit')) {
        const exit = S(0, 1.96, s)
        throughDoor(false, name === 'board' ? 1 - u : exit, dynamic)
        // At the first exit both locks are flat. Allow for their steel cover.
        seatedLegs(exit)
        kan.position.y +=
          0.06 * sin(PI * S(0.22, 0.85, exit)) + 0.071 * S(0.16, 0.38, exit) * (1 - S(0.51, 0.73, exit))
        bone('head').rotation.x += 0.21 * sin(PI * exit)
        bone('spine').rotation.x += 0.14 * sin(PI * exit)
        const look = S(1.82, 2.37, s)
        head.rotation.y += 0.49 * look
        head.rotation.x += 0.26 * look - 0.13 * S(2.48, 3.09, s)
        face.happy = name === 'board' ? 0 : 0.84 - 0.68 * look
        face.angry = 0.83 * look
        face.sad = name === 'board' ? 0.79 : 0
        face.lookDown = 0.34
      } else if (oneOf('rant', 'wave')) {
        position(kan, [-1.6, 0, 5.34], -93)
        if (name === 'wave') {
          mix('stand', 'one', 1, (key) => key.startsWith('right') && !/Index|Ring|Middle|Little/.test(key))
          bone('rightShoulder').rotation.y += 0.41
          bone('rightLowerArm').rotateY(0.37 * sin(s * 14))
          bone('rightHand').rotateZ(0.33 * cos(14 * s))
          kan.rotation.y -= 0.92 * S(0.42, 0.91, s)
          kan.position.z -= 0.48 * S(0.5, 0.92, s)
          face.happy = 0.82
        } else {
          const protest = S(0.04, 0.43, s) * (1 - S(1.13, 1.69, s))
          spine.rotation.x = 0.08 + 0.1 * nod + 0.13 * protest
          bone('leftUpperArm').quaternion.premultiply(Q().setFromAxisAngle(V(1, 0, 0), -0.93 * protest))
          bone('leftLowerArm').rotateY(-0.15 * protest)
          bone('leftHand').rotateY(0.52 * protest)
          head.rotation.set(-0.04 + beat, 0.05 * sin(s * 4), 0.08)
          face.angry = 0.88
        }
      } else if (name === 'enter') {
        const step = Math.max(0, s - 0.68)
        const wave = 1 - S(0.43, 0.89, s)
        const turn = S(0.29, 0.97, s)
        position(kan, [0.075, 0.138 + 0.016 * cos(16.8 * step), 1.78 - 1.64 * step], -56 - 123 * turn)
        mix('stand', 'one', wave, (key) => key.startsWith('right') && !/Index|Ring|Middle|Little/.test(key))
        if (step > 0) walk(8.4 * step, 0.37 * S(0, 0.2, step))
        bone('rightShoulder').rotation.y += 0.41 * wave
        bone('rightLowerArm').rotateY(0.37 * sin(14 * s) * wave)
        bone('rightHand').rotateZ(0.33 * cos(14 * s) * wave)
        head.rotation.y += 0.38 * sin(PI * turn)
        face.happy = 0.82
      } else if (oneOf('outDoor', 'rush')) {
        const reverse = name === 'outDoor',
          fast = name === 'rush',
          a = s * (fast ? 12 : 8.4)
        position(
          kan,
          [
            0.075,
            0.138 + 0.016 * cos(2 * a),
            reverse ? -0.87 + (revision ? 2.52 : 1.5) * s : 1.39 - s * (fast ? 2.13 : 1.64),
          ],
          reverse ? 0 : 181,
        )
        walk(a, fast ? 0.52 : 0.37)
        spine.rotation.x = fast ? 0.21 : 0.065
        head.rotation.set(beat - 0.08, -0.22 + 0.09 * sin(5 * s), 0.02)
        face[fast ? 'surprised' : reverse ? 'angry' : 'happy'] = 0.72
      } else if (name === 'lucky') {
        position(kan, [-2.17, 0.114, 0.68], 179)
        spine.rotation.x = 0.14 + 0.09 * S(0, 0.63, s)
        head.rotation.set(0.09 - 0.15 * nod + beat, 0.09 * sin(5 * s), -0.06)
        face.surprised = 0.85 * (1 - S(0.21, 0.68, s))
        face.happy = 0.82 * S(0.24, 0.8, s)
        face.lookDown = 0.41
      } else if (name === 'leave') {
        // Pivot on the counter side and walk to the same door in one shot.
        const turn = S(0.08, 0.79, s)
        const d = Math.max(0, s - 0.49)
        const stride = S(0, 0.23, d)
        position(
          kan,
          [-0.38 + 0.455 * S(0, 0.79, d), 0.145 + 0.016 * cos(18 * d) * stride, -1.96 + 2.12 * d * stride],
          189 - 189 * turn,
        )
        walk(9 * d, 0.4 * stride)
        footShade.position.set(kan.position.x, 0.161, kan.position.z)
        dynamic.push(footShade)
        // Reach the inside of the swinging door, then let the hand trail it.
        const press = S(0.74, 1.02, s) * (1 - S(1.13, 1.49, s))
        bone('leftUpperArm').quaternion.premultiply(Q().setFromAxisAngle(V(1, 0, 0), -1.17 * press))
        bone('leftLowerArm').rotateY(-0.14 * press)
        bone('leftHand').rotateZ(0.41 * press)
        head.rotation.set(-0.07 + beat + 0.17 * nod, -0.51 * sin(PI * turn), 0.04)
        face.angry = 0.95
      } else if (oneOf('smug', 'bow')) {
        position(kan, [-0.38, 0.145, -1.96], 189)
        if (name === 'smug') {
          const fall = S(0.94, 1.61, s)
          const boast = S(0.04, 0.31, s) * (1 - S(0.85, 1.28, s))
          head.rotation.set(
            -0.1 + beat - 0.18 * boast + 0.33 * fall,
            -0.21 - 0.19 * boast,
            -0.11 + 0.18 * fall,
          )
          spine.rotation.x += 0.15 * fall - 0.09 * boast
          bone('rightShoulder').rotation.z += 0.12 * boast
          face.happy = 0.99 * (1 - S(0.89, 1.27, s))
          face.angry = 0.97 * fall
        } else {
          const slump = S(0.31, 0.94, s)
          face.surprised = 1 - 0.67 * slump
          face.sad = 0.85 * slump
          head.rotation.set(0.22 * slump + beat, -0.13, -0.08)
          spine.rotation.x = 0.13 - 0.22 * sin(PI * slump)
        }
      } else if (oneOf('watch', 'frozen', 'dread', 'shock')) {
        const a = t - times.watch - 0.45
        const wrist = 1 - S(1.63, 2.61, a)
        position(kan, [-1.57, 0.016 * Math.abs(sin(10 * a)) * wrist, 5.9], -32)
        walk(a * 10, 0.14 * wrist)
        kan.rotation.y = 0
        chin(bone, -0.094 - 0.112 * (1 - wrist))
        kan.rotation.y = -32 * rad
        head.rotation.set(0.49 * wrist + beat + 0.1 * nod, 0.12 * wrist, -0.09)
        face.lookDown = 0.82 * wrist
        face.surprised = name === 'shock' ? 1 : 0.6
        if (name === 'shock') {
          mix('stand', 'recline', 0.19 * S(0, 0.25, s))
          head.rotation.x = -0.14 + beat
        } else face.sad = 0.47 * (1 - wrist)
      } else if (name === 'slump') {
        position(kan, [-8.76, 0, 7.476], 192)
        if (revision) {
          const walkIn = 1 - S(0, 0.59, s)
          kan.position.z += 0.94 * walkIn
          kan.position.x += 0.43 * walkIn
          kan.rotation.y += 0.43 * walkIn
          kan.position.y += 0.027 * Math.abs(sin(s * 11)) * walkIn
          s = Math.max(0, (s - 0.47) * 1.14)
        }
        const a = S(0.15, 1.71, s)
        mix('stand', 'down', 0.5 * a)
        mix('stand', 'point', S(0.23, 0.77, s) * (1 - S(1.32, 1.79, s)), (k) => k.startsWith('right'))
        bone('rightUpperArm').rotateOnWorldAxis(V(1, 0, 0), 0.578 * S(0.23, 0.77, s) * (1 - S(1.32, 1.79, s)))
        if (revision && t - times.slump < 0.54)
          walk((t - 2.0) * 11, 0.33 * (1 - S(0.32, 0.54, t - times.slump)))
        coin.visible = s > 0.28 && s < 1.03
        const slot = V(-8.506, 1.076, 6.896)
        coin.position
          .copy(bone('rightIndexDistal').localToWorld(V(-0.039, 0, 0)))
          .lerp(slot, S(0.58, 0.81, s))
          .addScaledVector(V(0.305, 0, 0.952), -0.018 * S(0.84, 1.03, s))
        dynamic.push(coin)
        head.rotation.x = 0.16 + 0.17 * a + beat
        face.sad = 0.85
        face.lookDown = 0.44
      } else {
        position(kan, [0.26, 0.145, -0.83], 106)
        const sink = S(0.12, 1.48, s)
        if (revision) {
          mix('stand', 'down', 0.12 + 0.88 * sink)
          face.lookDown = 0.58 * sink
        } else {
          mix('one', 'down', 0.65 * sink)
          bone('rightShoulder').rotation.y += 0.62
        }
        head.rotation.set(0.01 + beat + 0.19 * sink, -0.12 + 0.035 * sin(s * 5), -0.05)
        const sob = 0.046 * sin(24 * s) * S(0.55, 0.94, s) * (1 - S(1.49, 2.32, s))
        spine.rotation.z += sob * 0.36
        head.rotation.x += sob
        face.sad = 0.36 + 0.64 * sink
        face.surprised = 0.81 * (1 - sink)
      }
      talk(
        K,
        'kanamori',
        t,
        [2.23, 4.38, 9.92, 12.99, 18.54, 23.18, 26.88, 30.61, 35.21, 37.51, 43.47, 45.52, 48.21, 53.86],
        face,
      )
      K.update(0)
      kan.updateMatrixWorld(true)
      K.springBoneManager?.reset()
      K.update(0.016)
      dynamic.push(kan)
    }
    if (oneOf('rant', 'mintExit', 'returnMint', 'warning', 'reaction', 'pointing', 'smile', 'serve')) {
      if (oneOf('mintExit', 'returnMint')) {
        throughDoor(true, name === 'returnMint' ? 1 - u : u, dynamic)
      } else if (oneOf('smile', 'serve')) {
        position(min, [2.036, 0.41, -1.37], 90)
        player.seek('Itadakimasu', name === 'serve' ? 0 : 0.3 + 1.32 * s)
        if (name === 'smile') {
          const fold = S(0.03, 0.42, s) * (1 - S(0.87, 1.26, s))
          for (const [side, sign] of [
            ['left', 1],
            ['right', -1],
          ]) {
            const joint = (k) => M.humanoid.getNormalizedBoneNode(side + k)
            // Bring both hands up from the table with a soft bend at the elbows.
            const aim = (k, tip, target) => {
              const part = joint(k),
                start = part.getWorldPosition(V())
              const before = joint(tip).getWorldPosition(V()).sub(start).normalize()
              const after = min.localToWorld(target).sub(start).normalize()
              const parent = part.parent.getWorldQuaternion(Q())
              const delta = parent
                .clone()
                .invert()
                .multiply(Q().setFromUnitVectors(before, after))
                .multiply(parent)
              part.quaternion.premultiply(Q().slerp(delta, fold))
            }
            aim('UpperArm', 'LowerArm', V(0.187 * sign, 0.6, 0.155))
            aim('LowerArm', 'Hand', V(0.005 * sign, 0.749, 0.263))
            const hand = joint('Hand')
            const upright = Q().setFromRotationMatrix(
              new T.Matrix4().makeBasis(V(0, sign, 0), V(sign, 0, 0), V(0, 0, -1)),
            )
            hand.quaternion.slerp(
              hand.parent.getWorldQuaternion(Q()).invert().multiply(min.quaternion).multiply(upright),
              Math.min(1, fold * 1.32),
            )
            aim('ThumbMetacarpal', 'ThumbDistal', V(0.028 * sign, 0.802, 0.192))
            for (const finger of ['Index', 'Middle', 'Ring', 'Little'])
              for (const k of ['Proximal', 'Intermediate', 'Distal'])
                joint(finger + k).quaternion.slerp(Q(), Math.min(1, fold * 1.32))
          }
          M.humanoid.update()
        }
      } else {
        position(min, [-5.03, 0, 5.45], 98)
        player.seek(
          name === 'reaction' ? 'StepBack' : 'Notice',
          name === 'warning' ? 0.3 + s : name === 'rant' ? 1.35 + 0.45 * s : s,
        )
        if (name === 'reaction') {
          const point = S(1.36, 2.06, s)
          mix('stand', 'point', point, (k) => k.startsWith('right'), M.humanoid)
          M.humanoid.getNormalizedBoneNode('rightShoulder').rotateY(0.22 * point)
          M.humanoid.getNormalizedBoneNode('rightUpperArm').rotateOnWorldAxis(V(1, 0, 0), -0.38 * point)
          M.humanoid.update()
        }
        if (name === 'pointing') {
          mix('stand', 'point', 0.45 + 0.55 * S(0.04, 0.53, s), (k) => k.startsWith('right'), M.humanoid)
          M.humanoid.getNormalizedBoneNode('rightShoulder').rotateY(0.22)
          M.humanoid
            .getNormalizedBoneNode('rightUpperArm')
            .rotateOnWorldAxis(V(1, 0, 0), -0.38 * S(0, 0.51, s))
          M.humanoid.update()
        }
      }
      talk(M, 'minase', t, [7.26, 8.84, 14.68, 16.43, 52.81])
      dynamic.push(min)
    }
    if (oneOf('window', 'no', 'bow', 'serve', 'smug')) {
      position(staff, [-0.4, 0.145, -3.66], 0)
      if (name === 'smug') {
        service.seek('No', 1.48 * Math.max(0, s - 0.92))
      } else if (name === 'window') {
        service.seek('Window', 1.39 * s)
        position(staff, [-0.279, 0.145, -3.773], 38)
        F.humanoid.getNormalizedBoneNode('neck').rotateY(-0.24)
        F.humanoid.getNormalizedBoneNode('head').rotateY(-0.39)
        F.humanoid.update()
      } else if (name === 'serve') {
        position(staff, [2.692, 0.171, -1.771], 0)
        if (s < 0.31) service.seek('Carry', 0.55 + (1.45 * s) / 0.31)
        else service.seek('Place', (2.45 * (s - 0.31)) / 0.84)
        staff.updateMatrixWorld(true)
        staff.getObjectByName('ServingPlate').getWorldPosition(dessert.position)
        dynamic.push(dessert)
      } else service.seek(name === 'bow' ? 'Bow' : 'No', name === 'bow' ? 0.43 + 1.65 * s : 1.48 * s)
      talk(F, 'staff', t, [24.01, 27.71, 49.31])
      dynamic.push(staff)
    }
    // Fit the posed shoe vertices to the pavement and the tops of the
    // recessed plate and end caps. Only shift up if the sole goes below them.
    if (oneOf('payExit', 'returnVan', 'vanExit', 'leave')) {
      const v = new T.Vector3()
      let low = 10,
        overlap = 10,
        maxZ = -10,
        count = 0,
        lift = 0
      kan.updateMatrixWorld(true)
      kan.traverse((m) => {
        if (!m.isSkinnedMesh || !/Oxford/i.test(m.name + m.parent.name)) return
        const a = m.geometry.attributes.position
        for (let i = 0; i < a.count; i++) {
          m.applyBoneTransform(i, v.fromBufferAttribute(a, i)).applyMatrix4(m.matrixWorld)
          low = Math.min(low, v.y)
          if (v.y < 0.17) maxZ = Math.max(maxZ, v.z)
          if (v.z >= 4.54 && v.z <= 5.06 && v.x > -2.19 && v.x < -0.31) {
            overlap = Math.min(overlap, v.y)
            const top = name === 'payExit' ? 0.164 : Math.abs(v.x + 1.25) > 0.68 ? 0.081 : 0.052
            lift = Math.max(lift, top - v.y)
          }
          count++
        }
      })
      lift = Math.max(lift, (name === 'leave' ? 0.158 : 0) - low)
      if (!count || lift > 0.145) throw Error('Check shoe motion ' + name + ' ' + t + ' ' + lift)
      kan.position.y += lift
      kan.updateMatrixWorld(true)
      if (location.search === '?shoes')
        console.log(
          'shoe',
          Math.round(t * 30),
          count,
          (low + lift).toFixed(3),
          (overlap + lift).toFixed(3),
          maxZ.toFixed(3),
          lift.toFixed(3),
        )
    }
    if (revision) {
      switch (name) {
        case 'driver':
          return close([0.38, 1.39, 5.85], [-0.435, 1.361, 5.214], 57, 0.565)
        case 'driverSide':
          return close([-0.775, 1.406, 5.88], [-0.432, 1.384, 5.11], 62, 0.582)
        case 'payExit':
          return shot([-4.6, 4.37, 3.02], [-1.06, 0.85, 4.96], 42, 0.55, false, { zoom: 1 + 0.022 * u })
        case 'returnVan':
          return shot([-3.53, 1.53, 3.79], [-1.11, 1.24, 4.9], 43, 0.547)
        case 'turn':
          return shot([-0.31, 1.61, 5.18], [0.33, 1.08, 9.37], 78, 0.452, false, { zoom: 1, exp: 1.44 })
        case 'tap':
          return close([0.036, 1.29, 5.64], [-0.273, 1.151, 5.443], 52, 0.49)
        case 'watch':
          return close([0.232, 1.51, 5.526], [-0.397, 1.32, 5.269], 61, 0.532)
        case 'frozen':
          return close([-0.616, 1.426, 5.89], [-0.436, 1.395, 5.137], 55, 0.48)
        case 'dread':
          return close([0.014, 1.442, 5.792], [-0.43, 1.411, 5.116], 48, 0.492)
        case 'shock':
          return close([-0.319, 1.41, 5.895], [-0.44, 1.426, 5.098], 49, 0.486, {
            zoom: 1 + 0.18 * S(0, 0.24, s),
            tilt: 0.009 * sin(s * 54) * exp(-3 * s),
          })
        case 'meter':
          return view('lot_screen_3', 59, 0.347, { zoom: 1 + 0.08 * (s % 0.63) })
        case 'slump':
          return shot([-6.91, 1.51, 6.96], [-8.582, 1.35, 7.225], 46, 0.56)
        case 'tears':
          return close([1.557, 1.783, -1.11], [0.374, 1.749, -0.836], 40, 0.35, {
            zoom: 1 + 0.102 * u,
            tilt: -0.032 * S(0.81, 1.49, s),
          })
      }
    }
    switch (name) {
      case 'line':
      case 'arrival':
        return shot([0.08, 12.86, 8.65], [0, 0, 5.87], 38, 0.465, false, { zoom: 1 })
      case 'firstSign':
        return close([1.46, 1.94, 3.28], [1.54, 1.63, 1.155], 46, 0.49, { zoom: 1 + 0.022 * u })
      case 'driver':
        return close([0.24, 1.49, 5.86], [-0.443, 1.449, 5.08], 37, 0.512)
      case 'driverSide':
        return close([-1.65, 1.49, 5.59], [-0.44, 1.474, 5.052], 27, 0.53)
      case 'overhead':
        return view('lot_overhead', 42, 0.55, { zoom: 1.09 - 0.09 * u, near: 0.39 }, false)
      case 'mintExit':
      case 'returnMint':
        return shot([-8.4, 1.42, 3.73], [-7.16, 1.407, 4.49], 40, 0.526)
      case 'warning':
        return close([-4.37, 1.574, 5.51], [-5.016, 1.542, 5.43], 39, 0.475)
      case 'vanExit':
      case 'board':
        return shot([-4.82, 1.54, 3.89], [-1.19, 1.15, 5.07], 41, 0.52)
      case 'paint':
        return close([-1.74, 1.17, 6.25], [-0.94, 1.066, 4.72], 36, 0.44, {
          zoom: 1.2,
          pan: -0.083 + 0.17 * u,
        })
      case 'rant':
        return shot([-6.22, 3.66, 8.55], [-3.61, 1.02, 5.21], 60, 0.53, false, { zoom: 1 + 0.032 * u })
      case 'reaction':
        return close([-3.71, 1.61, 6.33], [-4.94, 1.46, 5.38], 48, 0.514)
      case 'pointing':
        return close([-4.04, 1.61, 6.16], [-4.82, 1.46, 5.34], 49, 0.514)
      case 'rules':
        return close([1.534, 1.76, 3.311], [1.54, 1.896, 1.15], 39, 0.45)
      case 'wave':
        return close([-3.3, 1.68, 5.32], [-1.55, 1.521, 4.74], 43, 0.48)
      case 'enter':
        return shot([-2.44, 2.17, 3.52], [0.013, 1.2, 1.26], 48, 0.545)
      case 'case':
        return close([-2.15, 1.37, -1.65], [-2.3, 1.201, -2.643], 46, 0.828, {
          exp: 1.35,
          zoom: 1 + 0.045 * u,
        })
      case 'last':
      case 'sold':
        return view('sold', 32, 0.795, { exp: 1.32 })
      case 'lucky':
        return close([-2.067, 1.727, -0.555], [-2.166, 1.733, 0.418], 33, 0.444)
      case 'window':
        return close([-0.64, 1.736, -2.34], [-0.34, 1.629, -3.64], 41, 0.46)
      case 'outside':
        return shot([1.54, 9.66, 9.4], [0.05, 0.32, 4.8], 48, 0.54, false, { zoom: 1.06 - 0.06 * u })
      case 'smug':
        return shot([1.24, 1.77, -3.33], [-0.38, 1.594, -2.88], 82, 0.498, true, {
          exp: 1.32,
          zoom: 1 + 0.025 * u,
        })
      case 'no':
        return close([-0.33, 1.747, -2.64], [-0.4, 1.74, -3.635], 38, 0.512)
      case 'oneBay':
        return shot([3.61, 2.34, 5.51], [1.06, 1.29, 2.34], 56, 0.55)
      case 'leave':
        return shot([0.55, 2.46, 2.58], [0.075, 1.495, 0.19], 50, 0.54, true, { exp: 1.32, zoom: 1 })
      case 'outDoor':
        return shot([0.86, 1.62, 2.44], [0.095, 1.511, 0.19], 51, 0.51)
      case 'turn':
        return shot([-4.29, 3.86, 12.09], [0.21, 0.88, 8.37], 60, 0.48)
      case 'watch':
        return shot([-3.18, 1.43, 8.26], [-1.57, 1.027, 5.9], 46, 0.524)
      case 'frozen':
        return close([-2.66, 1.79, 7.24], [-1.55, 1.483, 6.01], 33, 0.48)
      case 'dread':
        return close([-1.82, 1.67, 6.95], [-1.589, 1.64, 5.956], 30, 0.43)
      case 'lock3':
      case 'lock4':
        return view('lot_lock_' + name.at(-1), 74, 0.53, { zoom: 1 + 0.08 * u })
      case 'shock':
        return close([-2.36, 1.55, 6.77], [-1.58, 1.639, 5.91], 31, 0.47, {
          zoom: 1 + 0.19 * S(0, 0.24, s),
          tilt: 0.009 * sin(s * 54) * exp(-3 * s),
        })
      case 'meter':
        return view('lot_screen_3', 59, 0.347, { zoom: 1 + 0.08 * (s % 0.74) })
      case 'slump':
        return shot([-7.1, 1.49, 6.926], [-8.582, 1.361, 7.232], 48, 0.56)
      case 'release':
      case 'release4':
        return view(name === 'release' ? 'lot_lock_3' : 'lot_lock_4', 45, 0.5, { zoom: 1 })
      case 'park':
        return shot([0.57, 14.05, 10.17], [0.62, 0.42, 6.65], 43, 0.486, false, { near: 0.42, zoom: 1 })
      case 'rush':
        return shot([-0.065, 1.763, -2.37], [0.065, 1.635, 0.415], 46, 0.505)
      case 'bow':
        return shot([2.06, 1.89, -2.43], [-0.4, 1.454, -2.77], 66, 0.51, true, { exp: 1.29 })
      case 'serve':
        return shot([3.46, 1.543, -0.26], [2.65, 1.34, -1.527], 53, 0.55, false, { exp: 1.27 })
      case 'smile':
        return shot([3.41, 1.56, -1.16], [2.24, 1.139, -1.363], 55, 0.457, true, { exp: 1.27 })
      case 'tears':
        return close([1.557, 1.783, -1.11], [0.374, 1.749, -0.758], 36, 0.348, { zoom: 1 + 0.058 * u })
    }
    throw Error(name)
  }
}
