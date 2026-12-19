export const faces = [
  ['にやにや', {}],
  ['見下し笑い', { happy: 1, lookDown: 0.84 }],
  ['おどろき', { surprised: 1 }],
  ['しょんぼり', { sad: 0.81, relaxed: 0.19 }],
  ['怒り', { angry: 1 }],
  ['泣き', { sad: 1 }],
  ['歯を見せて笑う', { happy: 1 }],
  ['口を閉じる', { relaxed: 1 }],
  ['まばたき', { blink: 1 }],
  ['下を見る', { lookDown: 1 }],
  ['あ', { aa: 1 }],
  ['い', { ih: 1 }],
  ['う', { ou: 1 }],
  ['え', { ee: 1 }],
  ['お', { oh: 1 }],
  ['左目を閉じる', { blinkLeft: 1 }],
  ['右目を閉じる', { blinkRight: 1 }],
  ['左を見る', { lookLeft: 1 }],
  ['右を見る', { lookRight: 1 }],
  ['上を見る', { lookUp: 1 }],
]

export function applyPose(vrm, preset, face) {
  const root = vrm.scene
  vrm.humanoid.resetNormalizedPose()
  if (preset) vrm.humanoid.setNormalizedPose(preset.bones)
  const em = vrm.expressionManager
  em.resetValues()
  for (const [k, v] of Object.entries({ ...preset?.expressions, ...face })) em.setValue(k, v)
  vrm.update(0)
  root.updateMatrixWorld(true)
  vrm.springBoneManager?.reset()
  vrm.update(1 / 60)
}
