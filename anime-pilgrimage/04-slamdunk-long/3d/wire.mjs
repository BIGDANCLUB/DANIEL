// node render.mjs prof ../04-slamdunk-long/3d/wire.mjs : the same view as lines only (white on black), to lay over a picture in thumbnails.  env OUT, VIEWS=[{"t":..,"cam":{...}}]
import fs from 'node:fs';
export default async page => {
  for (const [i, v] of JSON.parse(process.env.VIEWS).entries()) {
    const u = await page.evaluate(v => {
      window.CAM = v.cam; window.renderAt(v.t); const { THREE, renderer, scene, camera } = window.DBG, hid = [];
      scene.traverse(o => { if (o.visible && (o.isSprite || o.material?.isShaderMaterial)) { o.visible = false; hid.push(o); } });
      const solid = new THREE.MeshBasicMaterial({ color: 0, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2 }), line = new THREE.MeshBasicMaterial({ color: 0xffffff, wireframe: true });
      const bg = scene.background; scene.background = new THREE.Color(0); renderer.setRenderTarget(null); renderer.autoClear = false; renderer.clear();
      scene.overrideMaterial = solid; renderer.render(scene, camera); scene.background = null; scene.overrideMaterial = line; renderer.render(scene, camera);
      const u = document.getElementById('c').toDataURL('image/png'); scene.overrideMaterial = null; scene.background = bg; hid.forEach(o => { o.visible = true; }); window.CAM = null; return u;
    }, v);
    fs.writeFileSync(`${process.env.OUT}_${i}.png`, Buffer.from(u.split(',')[1], 'base64'));
  }
};
