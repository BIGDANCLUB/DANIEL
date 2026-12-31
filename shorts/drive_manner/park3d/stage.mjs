// DM-021. Local forward +Z, driver's right -X. No vehicles or cast.
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish } from '../highway3d/studio.mjs'

export const EXIT = { x: 0, width: 4.6, barZ: 0, payX: -1.03, vanZ: -3.15, sedanZ: -3.04 }
export const ENTRY = { x: 7.8, yaw: Math.PI, ticketX: 8.83, z: -0.85 }
const clamp = T.MathUtils.clamp

// The glTF UV origin is top left. Replace the embedded panel material in place.
function display(face, w, h) {
  const canvas = document.createElement('canvas')
  canvas.width = w
  canvas.height = h
  const ctx = canvas.getContext('2d')
  const map = new T.CanvasTexture(canvas)
  map.flipY = false
  map.colorSpace = T.SRGBColorSpace
  map.anisotropy = 4
  face.material = new T.MeshBasicMaterial({ name: face.material.name, map, toneMapped: false })
  face.castShadow = false
  return (draw) => {
    ctx.save()
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    draw(ctx, w, h)
    ctx.restore()
    map.needsUpdate = true
  }
}

export async function createSet() {
  const url = new URL('./out/park.glb', import.meta.url)
  const root = finish((await new GLTFLoader().loadAsync(url.href)).scene)
  // Keep decals on the correct side of their backing even in wide shots.
  root.traverse((o) => {
    if (o.isMesh && /Print$|^Bay|Arrow$|^Stripe$|Text$|Header$/.test(o.material.name)) {
      Object.assign(o.material, { polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 })
      o.castShadow = false
    }
  })
  const obj = (name) => root.getObjectByName(name)
  const bar = obj('ExitBar'),
    cameraPan = obj('CameraPan'),
    cameraHead = obj('CameraHead')
  const props = Object.fromEntries(['Ticket', 'Invoice', 'Tablet'].map((n) => [n, obj(n)]))
  const pay = display(obj('PayScreen'), 960, 512)
  const tablet = display(obj('TabletScreen'), 960, 600)
  const gate = (fraction) => {
    bar.rotation.z = (-Math.PI / 2) * clamp(fraction, 0, 1)
  }

  // The neutral view is baked into the head geometry. Pan about Y, then tilt about the local axle.
  function aim(x, y, z) {
    const dx = x + 2.73,
      dz = z - 2.67
    const heading = Math.atan2(dx, dz) - 2.71
    cameraPan.rotation.y = Math.atan2(Math.sin(heading), Math.cos(heading))
    cameraHead.rotation.setFromRotationMatrix(
      new T.Matrix4().makeRotationAxis(
        new T.Vector3(Math.cos(2.71), 0, -Math.sin(2.71)),
        clamp(Math.atan2(3.78 - y, Math.hypot(dx, dz)), -0.15, 0.92) - 0.375,
      ),
    )
  }

  const messages = {
    idle: ['#113251', '駐車券を', '入れてください'],
    fee: ['#113251', '駐車料金', '400円'],
    call: ['#113251', '係員を', 'お呼びします'],
    paid: ['#006645', '精算完了', 'ありがとうございました'],
  }
  let last
  function screen(state = 'idle') {
    if (state === last) return
    const [bg, top, bottom] = messages[state]
    pay((c, w, h) => {
      c.fillStyle = bg
      c.fillRect(0, 0, w, h)
      c.fillStyle = '#4cdae8'
      c.fillRect(0, 0, w, 16)
      c.fillStyle = '#ffe354'
      c.font = '900 157px "Noto Sans CJK JP"'
      c.fillText(top, 480, 151, 900)
      c.fillStyle = '#fff'
      c.font = '900 ' + (state === 'fee' ? 192 : 122) + 'px "Noto Sans CJK JP"'
      c.fillText(bottom, 480, 365, 902)
    })
    last = state
  }

  // Optional evidence image (canvas, image or video). Supply the car and date from the shot.
  function record({ plate = '', date = '', frame } = {}) {
    tablet((c, w, h) => {
      c.fillStyle = '#0d2036'
      c.fillRect(0, 0, w, h)
      c.fillStyle = '#c52939'
      c.fillRect(0, 0, w, 121)
      c.font = '900 76px "Noto Sans CJK JP"'
      c.fillStyle = '#fff'
      c.fillText('先週・未精算', 480, 56)
      if (frame) {
        const fw = frame.videoWidth || frame.width,
          fh = frame.videoHeight || frame.height
        const scale = Math.min(530 / fw, 440 / fh)
        c.drawImage(frame, 289 - (fw * scale) / 2, 358 - (fh * scale) / 2, fw * scale, fh * scale)
      }
      const x = frame ? 758 : 480
      c.font = '700 42px "Noto Sans CJK JP"'
      c.fillText(date, x, 242, 366)
      c.font = '900 62px "Noto Sans CJK JP"'
      c.fillStyle = '#ffdd7b'
      c.fillText(plate, x, 350, 372)
    })
  }
  screen()
  record()
  return {
    root,
    bar,
    gate,
    cameraPan,
    cameraHead,
    aim,
    screen,
    tablet,
    record,
    props,
    payStation: obj('PayStation'),
    call: obj('CallButton'),
    office: obj('Office'),
  }
}
