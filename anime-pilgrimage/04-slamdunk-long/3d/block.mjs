// FILM=../04-slamdunk-long/3d ... node render.mjs prof ../04-slamdunk-long/3d/block.mjs : a square of the map cut out like a scale model (thumbnails)
// env OUT=prefix  BLOCKS='[{"x":..,"z":..,"axis":275,"l":-34,"r":34,"near":-26,"far":44,"depth":7,"cam":{...}}]' -> prefix_0.png + prefix_0.json (screen outline)
import fs from 'node:fs';
export default async page => {
  for (const [i, b] of JSON.parse(process.env.BLOCKS).entries()) {
    const r = await page.evaluate(b => {
      window.CAM = b.cam; window.renderAt(b.t || 1); const u = document.getElementById('c').toDataURL('image/png'), { THREE, camera } = window.DBG; camera.updateMatrixWorld();
      const rad = Math.PI / 180, a = [Math.sin(b.axis * rad), -Math.cos(b.axis * rad)], s = [Math.sin((b.axis - 90) * rad), -Math.cos((b.axis - 90) * rad)];
      const P = (p, q) => [b.x + a[0] * p + s[0] * q, b.z + a[1] * p + s[1] * q], pr = (x, y, z) => { const v = new THREE.Vector3(x, y, z).project(camera); return [(v.x + 1) / 2, (1 - v.y) / 2]; };
      const C = [[b.l, b.near], [b.r, b.near], [b.r, b.far], [b.l, b.far]], sides = [];
      for (let k = 0; k < 4; k++) { const [p0, q0] = C[k], [p1, q1] = C[(k + 1) % 4], top = [], sea = []; for (let j = 0; j <= 80; j++) { const [x, z] = P(p0 + (p1 - p0) * j / 80, q0 + (q1 - q0) * j / 80), y = window.ground(x, z); top.push(pr(x, y, z)); } sides.push({ top, base: [[p0, q0], [p1, q1]].map(c => { const [x, z] = P(...c); return pr(x, -b.depth, z); }) }); }
      window.CAM = null; return { u, sides };
    }, b);
    fs.writeFileSync(`${process.env.OUT}_${i}.png`, Buffer.from(r.u.split(',')[1], 'base64')); fs.writeFileSync(`${process.env.OUT}_${i}.json`, JSON.stringify(r.sides));
  }
};
