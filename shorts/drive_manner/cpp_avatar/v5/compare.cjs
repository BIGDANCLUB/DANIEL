// One WebGL scene for both models. The two location backgrounds are rendered
// only once per camera and shared by the old and new model.
module.exports = async function ({ invoke, binary, out }, selection = []) {
  const requested = (name) => !selection.length || selection.includes(name)
  await invoke('open', 'v5')
  if (['day', 'cabin', 'vowels', 'articulation', 'overview', 'eyes', 'rounds'].some(requested))
    await invoke('open', 'v4')
  const write = (name, data) => {
    binary(out + 'compare_' + name + '.jpg', data)
    console.log('Sheet', name)
  }
  const shoot = async (id, method = id, ...args) => write(id, await invoke('comparison', method, ...args))
  for (const name of [
    'expressions',
    'video',
    'vowels',
    'articulation',
    'eyes',
    'blends',
    'movements',
    'lights',
  ])
    if (requested(name)) await shoot(name)
  for (const start of [0, 15, 30]) {
    const name = 'spin_face' + (start || '')
    if (requested(name)) await shoot(name, 'overlay', 'face', start)
  }
  if (requested('spin_body1')) await shoot('spin_body1', 'overlay', 'body', 0)
  if (requested('spin_body2')) await shoot('spin_body2', 'overlay', 'body', 180)
  if (requested('cast')) write('cast', await invoke('lineup'))
  if (requested('stress')) write('stress', await invoke('stress', 'v5'))
  for (const light of ['day', 'cabin']) {
    if (!requested(light)) continue
    const views = ['front', 'angle', 'side', 'close']
    for (const id of views) await shoot(light + '_' + id, 'portrait', light, id)
    await shoot(
      light + '_angles',
      'overview',
      views.map((id) => [light, id]),
      light === 'day' ? '昼の町での見え方' : '車内での見え方',
    )
  }
  if (requested('rounds')) {
    await invoke('open', 'v5_r1')
    await invoke('open', 'v5_r2')
    await shoot('rounds')
  }
  if (requested('overview')) await shoot('overview', 'highlights')
}
