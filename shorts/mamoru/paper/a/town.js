/*
 紙の町（MM-002）：道路・歩道・店の並び・コンビニ・交番・電柱・木、そして紙の車（窓が抜けていて中の人が見える）。
 座標：カメラは +z 側（手前）から見る。奥（-z）に建物の並び、z = -8 .. -3.5 が歩道、-3.5 .. 8 が道路。
 カードは yaw 0 でカメラ（+z）を向く。
*/
import * as THREE from 'three';
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import * as PR from './props.js';

export const ROAD = { curb: -3.5, far: -1.0, center: 1.8, near: 4.6, edge: 8.0 };     // z
export const WALK = -5.6;                                                             // 歩道の真ん中
export const FACADE = -9.0;                                                           // 建物の正面
const R = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
const sh = P2.shade;

/** 地面の印刷（world.js の printGround にわたす） */
export function townGround(K) {
  return ({ g, ppu, X, Z, rnd, torn }) => {
    // 道路（アスファルト）
    g.fillStyle = '#8d8a86'; g.fillRect(X(-70), Z(ROAD.curb), 140 * ppu, (ROAD.edge + 40) * ppu);
    for (let i = 0; i < 5200; i++) { const x = -70 + rnd() * 140, z = ROAD.curb + rnd() * 44; g.fillStyle = P2.rgba(rnd() < 0.5 ? '#6f6c68' : '#a9a5a0', 0.5); g.fillRect(X(x), Z(z), 0.06 * ppu, 0.06 * ppu); }
    // 白線：中央の破線と、両はしの線
    g.fillStyle = '#f4f1e8';
    for (let x = -70; x < 70; x += 4) g.fillRect(X(x), Z(ROAD.center) - 0.1 * ppu, 2.2 * ppu, 0.2 * ppu);
    g.fillRect(X(-70), Z(ROAD.curb + 0.5) - 0.08 * ppu, 140 * ppu, 0.16 * ppu);
    g.fillRect(X(-70), Z(ROAD.edge - 0.4) - 0.08 * ppu, 140 * ppu, 0.16 * ppu);
    // 横断歩道
    for (const cx of [-26, 22]) for (let k = 0; k < 7; k++) g.fillRect(X(cx - 2.6), Z(ROAD.curb + 0.9 + k * 1.5), 5.2 * ppu, 0.75 * ppu);
    // 道路の手前の歩道（カメラ側）
    g.fillStyle = '#d9cfba'; g.fillRect(X(-70), Z(ROAD.edge), 140 * ppu, 40 * ppu);
    // 奥の歩道（タイル）
    const T = 1.1;
    for (let x = -70; x < 70; x += T) for (let z = FACADE - 6; z < ROAD.curb; z += T) {
      const k = rnd(); g.fillStyle = k < 0.5 ? '#e3d7ba' : k < 0.85 ? '#d6c8a6' : '#cdbd98';
      g.fillRect(X(x) + 1, Z(z) + 1, T * ppu - 2, T * ppu - 2);
    }
    // 縁石（ふちの白い帯）と、点字ブロック
    const band = (z0, z1, col) => { const pts = []; for (let x = -70; x <= 70; x += 2) pts.push([x, z0]); for (let x = 70; x >= -70; x -= 2) pts.push([x, z1]); torn(pts, col); };
    band(ROAD.curb - 0.45, ROAD.curb, '#efe9dc');
    band(-7.0, -6.6, K.yellow);
  };
}

// ---- 建物の正面（紙の看板と窓） ----
const shopPaint = (wall, awning, glow = false) => (P) => {
  const { box } = P;
  P.gradient(sh(wall, 0.08), sh(wall, -0.08), 0); P.felt(0.8);
  // 2階の窓
  for (let i = 0; i < 3; i++) {
    const cx = box.x0 + box.w * (0.2 + i * 0.3);
    P.layer(R(cx - 0.9, box.y1 - 3.0, cx + 0.9, box.y1 - 1.2), '#c9dbe2', { rim: 0.5 });
    P.layer(R(cx - 0.9, box.y1 - 3.0, cx + 0.9, box.y1 - 2.85), sh(wall, -0.3));
  }
  // 1階の店先：ひさし、ガラス
  P.layer(R(box.x0 + 0.3, 0.3, box.x1 - 0.3, 3.6), '#dfeaee', { rim: 0.6 });
  if (glow) P.glow((gg) => gg.fillRect(box.x0 + 0.4, 0.4, box.w - 0.8, 3.1));
  P.layer((gg) => { for (let i = 0; i < 6; i++) { gg.fillStyle = i % 2 ? awning : '#f6f2ea'; gg.fillRect(box.x0 + i * box.w / 6, 3.7, box.w / 6, 0.9); } }, '#000', { lip: 1 });
  P.innerShade(sh(wall, -0.6), { alpha: 0.22 });
};
const housePaint = (wall, roof) => (P) => {
  const { box } = P;
  P.gradient(sh(wall, 0.06), sh(wall, -0.08), 0); P.felt(0.9);
  P.layer([[box.x0 - 0.2, box.y1 - 2.2], [box.x1 + 0.2, box.y1 - 2.2], [(box.x0 + box.x1) / 2, box.y1 + 0.2]], roof, { lip: 1 });
  P.layer(R(box.x0 + 0.8, 0, box.x0 + 2.0, 2.8), sh(wall, -0.35), { rim: 0.5 });
  P.layer(R(box.x1 - 2.6, 2.0, box.x1 - 0.8, 3.6), '#c9dbe2', { rim: 0.5 });
  P.innerShade(sh(wall, -0.6), { alpha: 0.2 });
};
// コンビニ：白い壁に3色の帯、明るいガラス
const storePaint = (P) => {
  const { box } = P;
  P.gradient('#f7f5ef', '#e6e2d8', 0); P.felt(0.6);
  P.layer(R(box.x0, box.y1 - 1.6, box.x1, box.y1 - 1.1), '#3e9a5a');
  P.layer(R(box.x0, box.y1 - 1.1, box.x1, box.y1 - 0.75), '#e2ad34');
  P.layer(R(box.x0, box.y1 - 0.75, box.x1, box.y1 - 0.4), '#d8452f');
  P.layer(R(box.x0 + 0.4, 0.2, box.x1 - 0.4, 4.4), '#e9f3f6', { rim: 0.6 });
  P.glow((gg) => gg.fillRect(box.x0 + 0.5, 0.3, box.w - 1.0, 4.0));
  P.layer((gg) => { for (let i = 0; i < 4; i++) for (let r = 0; r < 3; r++) gg.fillRect(box.x0 + 1.0 + i * (box.w - 2) / 4, 0.8 + r * 1.2, (box.w - 2) / 4 - 0.5, 0.15); }, '#b9c4c8', { shadow: 0.3 });
  P.layer(R(-0.9, 0.2, 0.9, 3.4), '#cfe2e8', { rim: 0.5 });       // 自動ドア
  P.innerShade('#4a4a50', { alpha: 0.15 });
};
// 交番：レンガ色の小さな建物、赤い丸いランプ、紺の札
const kobanPaint = (P) => {
  const { box } = P;
  P.gradient('#c98a5e', '#a96c44', 0); P.felt(0.8);
  P.marks('brick', { color: '#7a4a2a', alpha: 0.25, size: 0.5, units: true, width: 1.0 });
  P.layer(R(-1.2, 0, 1.2, 3.2), '#dfeaee', { rim: 0.6 });
  P.glow((gg) => gg.fillRect(-1.1, 0.1, 2.2, 3.0));
  P.layer(R(-1.9, box.y1 - 1.7, 1.9, box.y1 - 0.7), '#1f3a6e', { rim: 0.5 });
  P.layer((gg) => { gg.fillRect(-1.4, box.y1 - 1.3, 2.8, 0.18); }, '#f4f1e8', { shadow: 0 });   // 札の白い線（字の代わり）
  P.layer((gg) => { gg.beginPath(); gg.arc(0, box.y1 + 0.45, 0.42, 0, 7); gg.fill(); }, '#d23a2a', { rim: 0.4 });
  P.glow((gg) => { gg.beginPath(); gg.arc(0, box.y1 + 0.45, 0.32, 0, 7); gg.fill(); });
  P.innerShade('#4a2a14', { alpha: 0.22 });
};
// 銀行：石の壁、紺の看板帯に「¥」の丸いしるし、大きなガラス戸、横にATMコーナー
const bankPaint = (P) => {
  const { box } = P;
  P.gradient('#dfe3e6', '#c9cfd4', 0); P.felt(0.6);
  P.marks('brick', { color: '#a9b1b8', alpha: 0.25, size: 0.9, units: true, width: 1.0 });
  P.layer(R(box.x0, box.y1 - 1.7, box.x1, box.y1 - 0.5), '#1f3a6e', { lip: 0.8 });
  P.layer((gg) => { gg.beginPath(); gg.arc(box.x0 + 1.6, box.y1 - 1.1, 0.48, 0, 7); gg.fill(); }, '#e8c33c', { rim: 0.4 });
  P.layer((gg) => { gg.lineWidth = 0.12; gg.beginPath(); gg.moveTo(box.x0 + 1.35, box.y1 - 0.85); gg.lineTo(box.x0 + 1.6, box.y1 - 1.15); gg.lineTo(box.x0 + 1.85, box.y1 - 0.85); gg.moveTo(box.x0 + 1.6, box.y1 - 1.15); gg.lineTo(box.x0 + 1.6, box.y1 - 1.55); gg.moveTo(box.x0 + 1.38, box.y1 - 1.25); gg.lineTo(box.x0 + 1.82, box.y1 - 1.25); gg.stroke(); }, '#1f3a6e', { shadow: 0 });
  P.layer((gg) => { gg.fillRect(box.x0 + 2.6, box.y1 - 1.2, box.w - 4.2, 0.18); }, '#f4f1e8', { shadow: 0 });
  P.layer(R(-2.6, 0.2, 2.6, 4.4), '#dcecf2', { rim: 0.6 });
  P.glow((gg) => gg.fillRect(-2.5, 0.3, 5.0, 4.0));
  P.layer(R(-0.06, 0.2, 0.06, 4.4), '#8a949c');
  P.layer(R(box.x0 + 0.8, 0.2, box.x0 + 3.0, 4.0), '#cfe0e8', { rim: 0.5 });     // ATMコーナーの窓
  P.innerShade('#5a6470', { alpha: 0.18 });
};
const atmPaint = (P) => {
  const { box } = P;
  P.gradient('#9aa6b0', '#7c8892', 0); P.felt(0.5);
  P.layer(R(box.x0 + 0.2, 2.3, box.x1 - 0.2, 3.3), '#2b3540', { rim: 0.4 });
  P.glow((gg) => gg.fillRect(box.x0 + 0.3, 2.4, box.w - 0.6, 0.8));
  P.layer((gg) => { for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) gg.fillRect(box.x0 + 0.35 + c * 0.3, 1.4 + r * 0.25, 0.2, 0.16); }, '#e8ecef', { shadow: 0.2 });
  P.layer(R(box.x1 - 0.7, 1.5, box.x1 - 0.25, 1.62), '#1f2328');
  P.innerShade('#3a424a', { alpha: 0.25 });
};
export const atm = (H, x, z) => H.popup(R(-0.75, 0, 0.75, 3.6), atmPaint, { x, z, yaw: 0 });

const polePaint = (P) => { P.gradient('#9a958c', '#7c776f', 0.5); P.felt(0.6); const { box } = P; P.layer(R(box.x0 - 0.5, box.y1 - 1.6, box.x1 + 0.5, box.y1 - 1.45), '#5a564f'); };
const signPaint = (P) => { const { box } = P; P.fill('#6a6660'); P.felt(0.5); P.layer((gg) => { gg.beginPath(); gg.arc(0, box.y1 - 0.8, 0.75, 0, 7); gg.fill(); }, '#2f63b8', { rim: 0.4 }); P.layer((gg) => { gg.fillRect(-0.45, box.y1 - 0.92, 0.9, 0.24); }, '#f4f1e8', { shadow: 0 }); };
const treePaint = (P) => { const { box } = P; P.gradient('#6fa86a', '#4f8a52', 0.3); P.felt(0.9); P.marks('dot', { color: '#3e7044', alpha: 0.4, size: 0.05, density: 0.6 }); P.layer(R(-0.18, box.y0, 0.18, box.y0 + 1.6), '#7a5a3a'); };
const treePts = (() => { const p = [[-0.18, 0], [0.18, 0], [0.18, 1.6]]; for (let i = 0; i <= 14; i++) { const a = Math.PI * 0.08 + Math.PI * 0.84 * (1 - i / 14) - Math.PI * 0.5 + Math.PI * 0.5; const r = 1.6 + Math.sin(i * 2.3) * 0.15; p.push([Math.cos(a) * r, 3.4 + Math.sin(a) * r * 1.1]); } p.push([-0.18, 1.6]); return p; })();

/** 町の並び。put(x, z, r, h, fn) は world.js の「さえぎらなければ置く」。opts.store / opts.koban：その x に置く */
export function townDress(H, put, opts = {}) {
  const row = [];
  const W = 7.6;
  const skip = (x) => [opts.store, opts.koban, opts.bank].some((v) => v != null && Math.abs(x - v) < W);
  const shops = [['#e8d6b8', '#d8452f'], ['#d9e2e4', '#2f6fb0'], ['#efe0c8', '#3e9a5a'], ['#e6d0d0', '#8a4f9a'], ['#dcd6c4', '#e2ad34']];
  let k = 0;
  for (let x = -64; x <= 64; x += W, k++) {
    if (skip(x)) continue;
    const house = k % 3 === 2;
    const [wall, aw] = shops[k % shops.length];
    const h = house ? 7.5 : 9 + (k % 2) * 1.5;
    row.push(H.popup(R(-W / 2 + 0.15, 0, W / 2 - 0.15, h), house ? housePaint(wall, ['#7a4a3a', '#4a5a7a', '#5a6a4a'][k % 3]) : shopPaint(wall, aw, k % 4 === 1), { x, z: FACADE, yaw: 0, res: 0.7 }));
  }
  if (opts.store != null) row.push(H.popup(R(-7, 0, 7, 7.2), storePaint, { x: opts.store, z: FACADE + 0.2, yaw: 0, res: 0.8 }));
  if (opts.bank != null) { row.push(H.popup(R(-7, 0, 7, 8.4), bankPaint, { x: opts.bank, z: FACADE + 0.2, yaw: 0, res: 0.8 })); row.push(atm(H, opts.bank - 4.6, FACADE + 1.2)); }
  if (opts.koban != null) row.push(H.popup(R(-3.2, 0, 3.2, 6.0), kobanPaint, { x: opts.koban, z: FACADE + 0.6, yaw: 0, res: 0.9 }));
  // 歩道の電柱・標識・木・自販機
  for (let x = -60, i = 0; x < 60; x += 11, i++) {
    const z = ROAD.curb - 1.0;
    if (i % 3 === 0) put(x, z, 0.5, 12, () => H.popup(R(-0.28, 0, 0.28, 12), polePaint, { x, z, cross: 'half' }));
    else if (i % 3 === 1) put(x, z, 1.6, 5, () => H.popup(treePts, treePaint, { x, z, cross: true }));
    else put(x, z, 0.6, 4, () => H.popup(R(-0.08, 0, 0.08, 3.4).concat([]), signPaint, { x, z }));
  }
  if (opts.store != null) {
    put(opts.store + 8.6, FACADE + 2.2, 1.6, 4.4, () => PR.vending(H, opts.store + 8.6, FACADE + 2.2, '#2f6fb0', 0));
    put(opts.store - 8.4, FACADE + 2.0, 1.2, 2, () => PR.recycle(H, opts.store - 8.4, FACADE + 2.0));
  }
  return row;
}

// ---- 紙の車：横から見た形、窓は抜いてある（中の人が見える） ----
const carPts = (L = 9.2) => {
  const h0 = 0.7, belt = 2.15, roof = 3.25;
  return [[-L / 2, h0], [-L / 2 + 0.2, 0.45], [L / 2 - 0.2, 0.45], [L / 2, h0], [L / 2, belt - 0.2], [L / 2 - 0.6, belt], [L / 2 - 2.2, belt + 0.1],
    [L / 2 - 3.4, roof], [-L / 2 + 2.6, roof], [-L / 2 + 1.2, belt + 0.2], [-L / 2 + 0.2, belt], [-L / 2, belt - 0.3]];
};
const carHoles = (L = 9.2) => {
  const belt = 2.2, top = 3.05;
  return [
    [[L / 2 - 2.55, belt + 0.05], [L / 2 - 3.5, top], [0.25, top], [0.25, belt + 0.05]],               // 前の窓（運転席）
    [[-0.1, belt + 0.05], [-0.1, top], [-L / 2 + 2.7, top], [-L / 2 + 1.5, belt + 0.05]],                // うしろの窓
  ];
};
const carPaint = (body) => (P) => {
  const { box } = P;
  P.gradient(sh(body, 0.14), sh(body, -0.12), 0.2); P.felt(0.6);
  P.layer(R(box.x0 - 1, 1.15, box.x1 + 1, 1.3), sh(body, -0.3), { shadow: 0.3 });                     // ドアの線
  P.layer(R(0.05, 0.6, 0.17, 2.15), sh(body, -0.3), { shadow: 0.2 });
  P.layer(R(1.0, 1.55, 1.6, 1.7), '#d9d6cc');                                                         // 取っ手
  P.layer(R(-2.6, 1.55, -2.0, 1.7), '#d9d6cc');
  for (const cx of [box.x1 - 1.9, box.x0 + 1.9]) {                                                    // タイヤ
    P.layer((gg) => { gg.beginPath(); gg.arc(cx, 0.75, 0.82, 0, 7); gg.fill(); }, '#2b2a2e', { lip: 0.6 });
    P.layer((gg) => { gg.beginPath(); gg.arc(cx, 0.75, 0.38, 0, 7); gg.fill(); }, '#b9b6ae');
  }
  P.layer(R(box.x1 - 0.45, 1.6, box.x1 - 0.05, 1.95), '#f3e6a8');                                    // ライト
  P.layer(R(box.x0 + 0.05, 1.6, box.x0 + 0.4, 1.95), '#d8452f');
  // 初心者マーク（若葉）
  P.layer((gg) => { gg.beginPath(); gg.moveTo(box.x0 + 1.0, 1.5); gg.lineTo(box.x0 + 1.4, 1.9); gg.lineTo(box.x0 + 1.4, 1.35); gg.closePath(); gg.fill(); }, '#e2c12c');
  P.layer((gg) => { gg.beginPath(); gg.moveTo(box.x0 + 1.8, 1.5); gg.lineTo(box.x0 + 1.4, 1.9); gg.lineTo(box.x0 + 1.4, 1.35); gg.closePath(); gg.fill(); }, '#3e9a5a');
  P.innerShade(sh(body, -0.6), { alpha: 0.25 });
};
// 車内の奥（向こう側のドアの内がわ）：車と同じ形。灰色の内装に、座席の背もたれとヘッドレスト、向こうの窓
const interiorPaint = (P) => {
  const { box } = P;
  P.gradient('#6d6872', '#4a4650', 0); P.felt(0.7);
  P.layer(R(box.x0 - 1, 0, box.x1 + 1, 2.15), '#57525c');                                            // ドアの内張り
  P.layer(R(box.x0 - 1, 2.05, box.x1 + 1, 2.2), '#3a3640');
  for (const [x0, x1] of [[0.6, 2.3], [-2.9, -1.0]]) {                                                // 座席（前・うしろ）
    P.layer((gg) => { gg.beginPath(); gg.roundRect(x0, 1.2, x1 - x0, 1.55, 0.35); gg.fill(); }, '#2f2c34', { lip: 0.6 });
    P.layer((gg) => { gg.beginPath(); gg.roundRect(x0 + (x1 - x0) * 0.25, 2.75, (x1 - x0) * 0.5, 0.42, 0.15); gg.fill(); }, '#2f2c34', { lip: 0.5 });
  }
  P.layer((gg) => { gg.fillRect(box.x1 - 1.2, 2.2, 0.12, 0.9); }, '#2a2730');                         // ハンドルの軸
  P.layer((gg) => { gg.beginPath(); gg.ellipse(box.x1 - 1.25, 2.35, 0.12, 0.55, 0, 0, 7); gg.fill(); }, '#26232b', { lip: 0.4 });   // ハンドル
  P.innerShade('#1e1c22', { alpha: 0.3 });
};

/** 車：{ x, z, roll, update() }。中の人（actor）は seats で場所を返す */
export function car(H, at = [0, ROAD.far], body = '#e9e4da') {
  const parts = [];
  // うしろの座席の板（中の人の背景）、車体（手前）
  parts.push({ h: H.popup(carPts(), interiorPaint, { x: at[0], z: at[1] - 0.9, yaw: 0, res: 0.8 }), dz: -0.9 });   // 車内の奥（車と同じ形）
  parts.push({ h: H.popup(carPts(), carPaint(body), { x: at[0], z: at[1] + 0.9, yaw: 0, holes: carHoles(), res: 1.2 }), dz: 0.9 });
  const C = { x: at[0], z: at[1], roll: 0, parts };
  C.update = () => {
    for (const p of parts) { p.h.group.position.x = C.x; p.h.group.position.z = C.z + p.dz; p.h.group.rotation.z = C.roll; }
  };
  /** 座席の場所：driver（前・右）、passenger（前・左）。前は +x */
  C.seat = (which) => [C.x + (which === 'driver' ? 1.6 : -1.5), C.z];
  return C;
}

/** 紙コップ（ふた付き）と、ペットボトル：小さな立体 */
export function cup(H) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.2, 0.62, 18), new THREE.MeshLambertMaterial({ color: '#f3ede0' }));
  const sleeve = new THREE.Mesh(new THREE.CylinderGeometry(0.255, 0.225, 0.26, 18), new THREE.MeshLambertMaterial({ color: '#8a5a3a' }));
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.07, 18), new THREE.MeshLambertMaterial({ color: '#ffffff' }));
  lid.position.y = 0.34; sleeve.position.y = -0.02;
  for (const m of [body, sleeve, lid]) { m.castShadow = true; g.add(m); }
  H.scene.add(g);
  return g;
}
export function bottle(H) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.85, 16), new THREE.MeshLambertMaterial({ color: '#cfe6d0', transparent: true, opacity: 0.92 }));
  const label = new THREE.Mesh(new THREE.CylinderGeometry(0.225, 0.225, 0.32, 16), new THREE.MeshLambertMaterial({ color: '#3e9a5a' }));
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.14, 12), new THREE.MeshLambertMaterial({ color: '#f4f1e8' }));
  cap.position.y = 0.5; label.position.y = -0.05;
  for (const m of [body, label, cap]) { m.castShadow = true; g.add(m); }
  H.scene.add(g);
  return g;
}

// ---- 紙の人（家族・友だち・お客さん）：シルエットに服の色 ----
const humanPts = (h = 3.4, w = 1.25) => [[-w * 0.28, 0], [-w * 0.1, 0], [-w * 0.08, h * 0.42], [w * 0.08, h * 0.42], [w * 0.1, 0], [w * 0.28, 0], [w * 0.32, h * 0.5], [w * 0.5, h * 0.72], [w * 0.36, h * 0.8], [w * 0.16, h * 0.82], [w * 0.2, h * 0.94], [0, h], [-w * 0.2, h * 0.94], [-w * 0.16, h * 0.82], [-w * 0.36, h * 0.8], [-w * 0.5, h * 0.72], [-w * 0.32, h * 0.5]];
const humanPaint = (coat, legs, hair = '#3a2a22', smile = true) => (P) => {
  const { box } = P;
  P.fill(coat); P.felt(0.8);
  P.layer(R(box.x0, box.y0, box.x1, box.y0 + box.h * 0.45), legs);
  P.layer((gg) => { gg.beginPath(); gg.arc(0, box.y0 + box.h * 0.9, box.w * 0.17, 0, 7); gg.fill(); }, '#ecd0b0');
  P.layer((gg) => { gg.beginPath(); gg.arc(0, box.y0 + box.h * 0.94, box.w * 0.18, 0, Math.PI); gg.fill(); }, hair);
  if (smile) P.layer((gg) => { gg.lineWidth = 0.05; gg.beginPath(); gg.arc(0, box.y0 + box.h * 0.88, box.w * 0.06, 0.2, Math.PI - 0.2); gg.stroke(); }, '#5a3a2a', { shadow: 0 });
  P.innerShade('#2a1a10', { alpha: 0.25 });
};
export function human(H, x, z, { h = 3.4, coat = '#4b7ab8', legs = '#2e3a4c', hair = '#3a2a22', yaw = 0 } = {}) {
  return H.popup(humanPts(h, 1.25 * h / 3.4), humanPaint(coat, legs, hair), { x, z, yaw });
}
/** 家族：小さな家の前に、父・母・子ども */
export function family(H, x, z) {
  const out = [H.popup(R(-3.2, 0, 3.2, 5.6), housePaint('#f0e2c8', '#c0563e'), { x, z: z - 1.4, yaw: 0, res: 0.8 })];
  out.push(human(H, x - 1.5, z, { h: 3.7, coat: '#4b6fa8', legs: '#2e3440' }));
  out.push(human(H, x + 0.1, z + 0.1, { h: 3.4, coat: '#d68aa0', legs: '#5a4a60', hair: '#4a2a1a' }));
  out.push(human(H, x + 1.4, z + 0.2, { h: 2.3, coat: '#f0c040', legs: '#4a6aa0' }));
  return out;
}
/** お店のお客さん（人がいるお店）：店の前と中に何人か */
export function shoppers(H, x, z) {
  return [human(H, x - 3.6, z, { h: 3.5, coat: '#6a9a6a', legs: '#3a3a3a' }), human(H, x + 3.4, z + 0.3, { h: 3.3, coat: '#c47a4a', legs: '#3a3440' }),
    human(H, x - 1.2, z - 1.4, { h: 3.4, coat: '#8a6aa0', legs: '#2e2e36' }), human(H, x + 1.6, z - 1.5, { h: 3.2, coat: '#e0b050', legs: '#3a4a5a' })];
}
