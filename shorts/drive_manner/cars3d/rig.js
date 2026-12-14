// Three.js GLTFLoader scene -> small independent controls. All angles in radians.
export function controls(scene) {
  const node=name=>{
    const n=scene.getObjectByName(name)
    if(!n)throw Error('Missing car node '+name)
    return n
  }
  const car=node('Car')
  const rig=car.userData
  const door=node(rig.driver_door.node)
  const steer=rig.wheels.steer_nodes.map(node)
  const roll=rig.wheels.spin_nodes.map(node)
  const steering=node(rig.steering_node)
  const axis=car.position.clone().fromArray(rig.steering_axis).normalize()
  return {
    car,
    door(openAngle){door.rotation.y=openAngle},
    turn(rightAngle,leftAngle=rightAngle){
      steer[0].rotation.y=rightAngle
      steer[1].rotation.y=leftAngle
    },
    travel(distanceMetres){
      for(const wheel of roll)wheel.rotation.x=distanceMetres/rig.wheels.radius
    },
    steeringWheel(angle){steering.quaternion.setFromAxisAngle(axis,angle)},
  }
}
