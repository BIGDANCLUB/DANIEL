module.exports = async function ({ invoke, binary, out }) {
  for (const k of ['v3', 'v4']) await invoke('open', k)
  const shoot = async (name, method, ...args) => {
    binary(out + 'compare_' + name + '.jpg', await invoke('comparison', method, ...args))
    console.log('comparison', name)
  }
  await shoot('reference', 'overlay')
  await shoot('reference_faces', 'expressions')
  await shoot('vowels', 'vowels')
  await shoot('body', 'silhouette')
  await shoot('distance', 'distance')
  await shoot('hair_light', 'hairAndLight')
  const views = ['front', 'angle', 'side', 'close']
  for (const light of ['day', 'cabin']) {
    for (const id of views) await shoot(light + '_' + id, 'portrait', light, id)
    await shoot(
      light + '_angles',
      'overview',
      views.map((id) => [light, id]),
      light === 'day' ? '昼の町での見え方' : '車内での見え方',
    )
  }
  await shoot(
    'overview',
    'overview',
    [
      ['day', 'front'],
      ['day', 'angle'],
      ['cabin', 'side'],
      ['cabin', 'close'],
    ],
    '水無瀬の顔  /  v3 と v4',
  )
}
