/*
 B案：Blender の3Dの駅（背景）に、水無瀬を「厚紙の切り絵」として重ねる（透明背景で1コマずつ書き出す）。
 paper spec（B案は人物だけが紙。駅は Blender の画のまま）
 BRIEF   地下鉄のホーム、11月の夜。主役：水無瀬（ユーザー自身の三面図）をそのまま紙に印刷した切り絵。紙芝居の動き。
 STOCK   cardstock、繊維は控えめ（tooth 0.35）
 LIGHT   key = Blender の太陽と同じ向き（影の向きを背景と合わせる）、frontal fill 1/3、影色は暖かい琥珀
 LENS    Blender のカメラをそのまま（ぼけは付けない：背景にぼけがないので合わせる）
 MOTION  場面の頭で折り目から起き上がる（FlapSpring：8-15% のゆりもどし、1秒で静止）。
         カットが変わると絵を差しかえ（紙芝居）、押された瞬間は足もとを軸に前へ傾く（ばね）。
 BANNED  大きさを変える・フェードで出す・白いふち（シール）・つやのある質感
*/
import * as THREE from 'three';
import { paperTextures, imageCard, hinge, paperLights, PAPER_LIGHT, Spring } from 'papercraft/lib/paperkit-3d.js';

const q = new URLSearchParams(location.search);
const W = +(q.get('w') || 1080), H = +(q.get('h') || 1920);
const B2T = (v) => new THREE.Vector3(v[0], v[2], -v[1]);   // Blender (z 上) → three (y 上)

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.setClearColor(0x000000, 0);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(50, W / H, 0.05, 200);
PAPER_LIGHT.leak.value.set('#7a4a2a');      // 影の色：暖かい琥珀（灰色・黒にしない）

const load = (src) => new Promise((ok, ng) => { const i = new Image(); i.onload = () => ok(i); i.onerror = ng; i.src = src; });

async function main() {
  const data = await (await fetch(q.get('cam'))).json();
  const fps = data.fps, nf = data.nf;
  const cue = data.cue;                   // { cut: 秒, push: 秒, shots: [{ from, view, flip }] }
  const paper = paperTextures(renderer, { color: '#f4ecdf', unitsPerTile: 0.18, normalStrength: 2.0 });
  const imgs = {};
  for (const k of ['front', 'side', 'back']) imgs[k] = await load(`cut/minase_${k}.png`);

  // 光：Blender の太陽と同じ向き（背景の影と同じ方へ落ちる）
  const keyDir = data.sunDir;             // 物から光へ（three 座標）
  const root0 = B2T(data.cams[0].root);
  const lights = paperLights(scene, { keyDir, keyIntensity: 2.2, fillIntensity: 1.7, skyIntensity: 0.9, target: root0, shadowExtent: 4, mapSize: 2048, distance: 12 });

  // 影だけを受ける床（ホームの床と同じ高さ）
  const catcher = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShadowMaterial({ color: '#6b3d1c', opacity: 0.34 }));
  catcher.rotation.x = -Math.PI / 2;
  catcher.receiveShadow = true;
  scene.add(catcher);

  // 紙の水無瀬：ショットごとの絵（紙芝居）。足もとの折り目で立つ。
  const HEIGHT = 1.62;
  const cards = [];
  for (const sh of cue.shots) {
    const card = imageCard(imgs[sh.view], { height: HEIGHT, paper, thickness: 0.028, rim: 0.012, tooth: 0.35, contact: 0.16, flipX: !!sh.flip, maxPx: 2048 });
    const tilt = new THREE.Group();      // 押されて前へ傾く（足もとを軸に、カードの面の中で回る）
    tilt.add(card);
    const h = hinge(tilt, { size: 0.55, open: 0 });
    h.reset(0);
    scene.add(h.group);
    cards.push({ ...sh, card, tilt, h, lean: new Spring({ value: 0, hz: 2.0, zeta: 0.42 }) });
  }

  const camAt = (i) => {
    const c = data.cams[Math.min(nf - 1, Math.max(0, i))];
    camera.position.copy(B2T(c.pos));
    camera.up.copy(B2T(c.up));
    camera.lookAt(B2T(c.pos).add(B2T(c.fwd)));
    camera.fov = c.fovy; camera.updateProjectionMatrix();
    return c;
  };

  let started = false;
  const dt = 1 / fps;
  window.frame = (i) => {                 // i = 0 から順に呼ぶ（ばねは決まった刻みで進める）
    const t = i / fps;
    const c = camAt(i);
    const root = B2T(c.root);
    const shotIdx = cue.shots.reduce((a, s, k) => (t >= s.from - 1e-6 ? k : a), 0);
    cards.forEach((cd, k) => {
      const on = k === shotIdx;
      cd.h.group.visible = on;
      if (!on) return;
      if (!cd.started) {                   // そのショットの頭：最初のショットは起き上がり、次からは立った状態で差しかえ
        cd.started = true;
        if (k === 0) cd.h.set(1, 0.08); else cd.h.reset(1);
      }
      // カメラの方を向く（水平だけ）
      const yaw = Math.atan2(camera.position.x - root.x, camera.position.z - root.z);
      cd.h.group.position.copy(root);
      cd.h.group.rotation.y = yaw;
      if (cue.push != null && t >= cue.push && !cd.pushed && cd.lean) { cd.pushed = true; cd.lean.set(cd.pushDir * 0.36); }
      cd.tilt.rotation.z = -cd.lean.step(dt);
      cd.h.update(dt);
    });
    lights.key.target.position.copy(root); lights.key.target.updateMatrixWorld();
    renderer.render(scene, camera);
    return renderer.domElement.toDataURL('image/png');
  };
  cards.forEach((cd) => { cd.pushDir = cd.pushDir ?? 1; });
  window.ready = true;
  started = true;
}
main().catch((e) => { window.error = String(e.stack || e); });
