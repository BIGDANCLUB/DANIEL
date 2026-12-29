// Optional numerical integration test using only the joints in the project's unposed drivers.
import { strict as assert } from 'node:assert'
import { readFileSync } from 'node:fs'
import * as T from '../cpp_avatar/staff/.cache/node_modules/three/build/three.module.js'
import { seated } from '../cpp_avatar/mobs/rig.mjs'

function readScene(path) {
  const buffer = readFileSync(new URL(path, import.meta.url))
  assert.equal(buffer.toString('ascii', 0, 4), 'glTF')
  return JSON.parse(buffer.subarray(20, 20 + buffer.readUInt32LE(12)))
}

function skeleton(id) {
  const gltf = readScene('../cpp_avatar/mobs/out/mob' + id + '_v1.vrm')
  const nodes = gltf.nodes.map((n) => {
    const joint = new T.Bone()
    joint.name = n.name
    if (n.translation) joint.position.fromArray(n.translation)
    if (n.rotation) joint.quaternion.fromArray(n.rotation)
    if (n.scale) joint.scale.fromArray(n.scale)
    return joint
  })
  gltf.nodes.forEach((n, i) => {
    for (const child of n.children ?? []) nodes[i].add(nodes[child])
  })
  const bones = gltf.extensions.VRMC_vrm.humanoid.humanBones
  return (name) => nodes[bones[name].node]
}

for (const vehicle of ['ambulance', 'ambulance_far']) {
  const data = readScene('./out/' + vehicle + '.glb')
  const spec = data.nodes.find((n) => n.name === 'World').extras
  const hub = new T.Vector3(...spec.steering_center)
  const normal = new T.Vector3(...spec.steering_axis)
  const steeringPlane = new T.Plane().setFromNormalAndCoplanarPoint(normal, hub)
  for (const id of [1, 2, 3]) {
    const joint = skeleton(id)
    const pose = seated(T, joint, id, spec)
    const offset = new T.Vector3(...spec.driver_hip)
      .add(new T.Vector3(...pose.offset))
      .sub(joint('hips').position)
    const world = (name) => joint(name).getWorldPosition(new T.Vector3()).add(offset)
    for (const row of Object.values(pose.rotations)) assert(row.every(Number.isFinite))
    for (const side of ['left', 'right']) {
      const grip = pose.grip[side]
      const contact = new T.Vector3(...grip.center)
      const wrist = new T.Vector3(...grip.wrist)
      assert(world(side + 'Hand').distanceTo(wrist) < 1e-5, 'Unreachable wrist')
      assert(Math.abs(steeringPlane.distanceToPoint(contact)) < 1e-5, 'Wheel plane')
      assert(Math.abs(hub.distanceTo(contact) - spec.steering_radius) < 1e-5, 'Wheel radius')
      assert(world(side + 'Foot').y > spec.floor_y, 'Ankle below floor')
    }
    console.log(vehicle, 'mob' + id, 'seat and grip OK')
  }
}
