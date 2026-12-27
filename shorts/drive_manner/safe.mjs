// ショート画面のボタンやチャンネル名と重ならない位置（safe.json）。film.mjs（試し）と compose.py（本番）で同じ数字を使う。
export const safe = await (await fetch(new URL('./safe.json', import.meta.url))).json()
// 字幕を上げた分、映像を上を基準に少し引く（顔と字幕の位置関係は前と同じ）
export function pull(camera, w, h) { const z = 1 / safe.zoom, on = () => camera.setViewOffset(w, h, -(z - 1) / 2 * w, 0, z * w, z * h); on(); return (flat) => flat ? camera.clearViewOffset() : on() }
export function spot(c, im) { const cap = !c.art.startsWith('note') && c.art !== 'result'; return [Math.round((cap ? safe.cx : 540) - im.width / 2), c.art === 'result' ? safe.result : cap ? (c.up ? safe.up : safe.cap) : safe.note] }
