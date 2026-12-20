// A silent 12.5 second pose reel. Render the actual skinned model at 24 fps.
import * as T from 'three'
import { showroom } from '../../merge3d/luxury_views.mjs'
import { kowamotePlayer } from './player.mjs'
import { illuminate } from '../v4/light.mjs'
export async function reel(asset) {
  const rig = kowamotePlayer(asset)
  const { scene, renderer, sedan, drive } = await showroom(true)
  const w = 1152,
    h = 768
  renderer.setSize(w, h)
  const carCam = new T.PerspectiveCamera(38, w / h, 0.03, 100)
  carCam.position.set(-4.79, 1.35, -1.694)
  carCam.lookAt(-1.109, 0.96, 0.094)
  sedan.add(asset.scene)
  asset.scene.traverse((o) => {
    if (!o.isMesh) return
    o.castShadow = true
    o.material.toneMapped = false
  })
  const studio = new T.Scene()
  const sun = new T.DirectionalLight(),
    hemi = new T.HemisphereLight()
  illuminate(sun, hemi, 'day')
  studio.add(sun, sun.target, hemi)
  studio.background = new T.Color(0xe7e6e2)
  function lens(eye, aim, span) {
    const camera = new T.OrthographicCamera(-span * 0.75, span * 0.75, span * 0.5, -span * 0.5, 0.015, 100)
    camera.position.fromArray(eye)
    camera.lookAt(...aim)
    return camera
  }
  const look = lens([1.23, 1.19, 4], [0, 1.594, 0], 0.823)
  const fold = lens([-0.65, 1.307, 4], [0, 1.346, 0], 1.39)
  const hand = lens([-0.83, 1.422, 4], [-0.09, 1.613, 0], 0.781)
  for (let i = 0; i < 300; i++) {
    if (i < 111) {
      drive.door(rig.seek('ExitCar', i / 24))
      renderer.render(scene, carCam)
    } else {
      if (i === 111) {
        studio.add(asset.scene)
        renderer.toneMapping = T.NoToneMapping
        renderer.shadowMap.enabled = false
      }
      if (i < 164) {
        rig.seek('LookDown', (i - 111) / 24)
        renderer.render(studio, look)
      } else if (i < 222) {
        rig.seek('FoldArms', (i - 164) / 24)
        renderer.render(studio, fold)
      } else {
        const blink = Math.max(0, 1 - Math.abs(i - 291) / 2.1)
        rig.seek(
          'LowerGlasses',
          (i - 222) / 24,
          blink ? { blink, angry: 0.89 * (1 - blink), lookDown: 0.44 * (1 - blink) } : {},
        )
        renderer.render(studio, hand)
      }
    }
    await window.saveFrame(String(i).padStart(4, '0'), renderer.domElement.toDataURL('image/jpeg', 0.966))
  }
}
