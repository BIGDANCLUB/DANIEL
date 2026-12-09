/*
 駅の小物（紙）。world.js の dress() が、柱のまわりと壁ぎわに「組」で置く（4〜8の違う小物で1組、同じ組はくり返さない）。
 カメラと水無瀬のあいだに入る物は、その場面では置かない（sightBlocked）。
 TYPES  自動販売機・段ボール＝折った箱（prismFold）、案内の柱・時計・植木・消火器・ゴミ箱＝十字（cross）、
        ベンチ・スーツケース・立て看板＝カード、リサイクルの箱＝カードの3つ並び
*/
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import { prismFold } from 'papercraft/lib/paperkit-3d.js';

const R = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
const sh = P2.shade;

// ---- 自動販売機：正面に飲み物の段、ボタン、光るパネル ----
const vendFront = (body) => (P) => {
  const { box } = P;
  P.gradient(sh(body, 0.12), sh(body, -0.1), 0.2); P.felt(0.7);
  const x0 = box.x0 + 0.22, x1 = box.x1 - 0.7, y0 = box.y0 + 1.7, y1 = box.y1 - 0.35;
  P.layer(R(x0, y0, x1, y1), '#efe8d8', { rim: 0.6 });                    // 見本の窓
  const cols = ['#d8452f', '#2f7fc0', '#e8b22c', '#3e9a5a', '#f2f0ea', '#8a4f9a'];
  P.layer((g) => {                                                       // 飲み物の缶・ペットボトル（4段）
    for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) {
      g.fillStyle = cols[(r * 2 + c) % cols.length];
      const cx = x0 + 0.2 + c * (x1 - x0 - 0.4) / 4, cy = y0 + 0.25 + r * (y1 - y0 - 0.4) / 4;
      g.beginPath(); g.roundRect(cx - 0.13, cy, 0.26, 0.42, 0.06); g.fill();
    }
  }, '#000');
  P.layer((g) => { for (let r = 0; r < 4; r++) g.fillRect(x0 + 0.1, y0 + 0.2 + r * (y1 - y0 - 0.4) / 4 - 0.06, x1 - x0 - 0.2, 0.05); }, '#9a9488', { shadow: 0.4 });
  P.layer(R(x1 + 0.12, y0 + 0.4, box.x1 - 0.15, y0 + 1.4), '#2b2b33');  // お金を入れる所
  P.layer((g) => { g.beginPath(); g.arc(x1 + 0.34, y0 + 0.9, 0.08, 0, 7); g.fill(); g.fillRect(x1 + 0.22, y0 + 0.55, 0.25, 0.08); }, '#d8c06a', { shadow: 0 });
  P.layer(R(x0, box.y0 + 0.45, x1, box.y0 + 1.2), '#26262c', { lip: 0.5 }); // 取り出し口
  P.glow((g) => { g.fillRect(x0 + 0.05, y0 + 0.05, x1 - x0 - 0.1, y1 - y0 - 0.1); });
  P.innerShade(sh(body, -0.6), { alpha: 0.25 });
};
const vendSide = (body) => (P) => { P.gradient(sh(body, 0.02), sh(body, -0.18), 0); P.felt(0.7); P.innerShade(sh(body, -0.6), { alpha: 0.3 }); };
export function vending(H, x, z, body = '#c8392f', yaw = Math.PI) {
  const node = prismFold([[-1.15, 0], [1.15, 0], [1.15, -1.5], [-1.15, -1.5]], { h: 4.4, roof: 'flat', paints: { wall: [vendFront(body), vendSide(body), vendSide(body), vendSide(body)], roof: vendSide(body) }, paper: H.paper, print: H.cardOpts(x, z) });
  return H.popup(null, null, { node, x, z, yaw, height: 4.4 });
}
// ---- 段ボール（小さな箱を2つ重ねる） ----
const kraft = (P) => { P.gradient('#c9a06a', '#a7804e', 0.3); P.felt(1); P.layer(R(P.box.x0 - 1, P.box.y1 - 0.18, P.box.x1 + 1, P.box.y1 - 0.1), '#d9c08e', { shadow: 0.3 }); P.innerShade('#4a2e12', { alpha: 0.3 }); };
export function boxes(H, x, z, yaw = 0.3) {
  const a = prismFold([[-0.6, 0], [0.6, 0], [0.6, -0.9], [-0.6, -0.9]], { h: 0.9, roof: 'flat', paints: { wall: kraft, roof: kraft }, paper: H.paper, print: H.cardOpts(x, z) });
  return H.popup(null, null, { node: a, x, z, yaw, height: 0.9 });
}
// ---- ベンチ（2色） ----
const benchPts = [[-2.4, 0], [-2.2, 0], [-2.2, 0.9], [2.2, 0.9], [2.2, 0], [2.4, 0], [2.4, 1.3], [2.2, 1.3], [2.2, 2.4], [-2.2, 2.4], [-2.2, 1.3], [-2.4, 1.3]];
const benchPaint = (c) => (P) => { P.gradient(sh(c, 0.1), sh(c, -0.12), 0); P.felt(0.8); P.layer((g) => { for (let i = 0; i < 4; i++) g.fillRect(-2.2, 1.35 + i * 0.26, 4.4, 0.16); }, sh(c, 0.12)); P.layer(R(-2.3, 0.82, 2.3, 1.02), sh(c, -0.2)); P.innerShade('#3a2412', { alpha: 0.3 }); };
export const bench = (H, x, z, c = '#b77a4a', yaw = 0) => H.popup(benchPts, benchPaint(c), { x, z, yaw });
// ---- リサイクルの箱（3色、印刷したマーク） ----
const binPts = [[-0.45, 0], [0.45, 0], [0.5, 1.6], [-0.5, 1.6]];
const binPaint = (c, mark) => (P) => {
  P.gradient(sh(c, 0.12), sh(c, -0.12), 0); P.felt(0.7);
  P.layer(R(-0.5, 1.4, 0.5, 1.6), sh(c, -0.25));
  P.layer((g) => { g.beginPath(); if (mark === 0) g.arc(0, 0.95, 0.2, 0, 7); else if (mark === 1) { g.moveTo(-0.2, 0.75); g.lineTo(0.2, 0.75); g.lineTo(0, 1.15); } else g.rect(-0.18, 0.78, 0.36, 0.34); g.fill(); }, '#f3ead6', { shadow: 0.5 });
  P.innerShade('#1f2a30', { alpha: 0.28 });
};
export function recycle(H, x, z, yaw = 0) {
  return [['#3a6fb0', 0], ['#3e9a5a', 1], ['#e2ad34', 2]].map(([c, m], i) => H.popup(binPts, binPaint(c, m), { x: x + (i - 1) * 1.05 * Math.cos(yaw), z: z - (i - 1) * 1.05 * Math.sin(yaw), yaw }));
}
// ---- 時刻表の柱（文字のかわりに色の帯と格子） ----
const boardPts = [[-0.12, 0], [0.12, 0], [0.12, 2.6], [1.3, 2.6], [1.3, 5.2], [-1.3, 5.2], [-1.3, 2.6], [-0.12, 2.6]];
const boardPaint = (P) => {
  P.fill('#55524f'); P.felt(0.6);
  P.layer(R(-1.3, 2.6, 1.3, 5.2), '#2d3440', { rim: 0.6 });
  P.layer(R(-1.15, 4.6, 1.15, 5.05), '#2f63b8');
  P.layer((g) => { for (let r = 0; r < 5; r++) { g.fillRect(-1.1, 2.8 + r * 0.33, 0.5, 0.18); g.fillRect(-0.45, 2.8 + r * 0.33, 1.5 * (0.5 + ((r * 37) % 10) / 20), 0.18); } }, '#e8dfc8', { shadow: 0.4 });
  P.layer((g) => { for (let r = 0; r < 5; r++) g.fillRect(0.75, 2.8 + r * 0.33, 0.3, 0.18); }, '#e2ad34', { shadow: 0.3 });
};
export const timetable = (H, x, z) => H.popup(boardPts, boardPaint, { x, z, cross: 'half-front' });
// ---- 時計の柱 ----
const clockPts = (() => { const p = [[-0.1, 0], [0.1, 0], [0.1, 3.4]]; for (let i = 0; i <= 24; i++) { const a = -Math.PI / 2 + Math.PI * 2 * i / 24; p.push([Math.cos(a + Math.PI) * -0.85 * -1, 0]); } return null; })();
const clockOutline = () => { const p = [[-0.1, 0], [0.1, 0], [0.1, 3.3]]; for (let i = 1; i < 24; i++) { const a = -Math.PI / 2 + 0.25 + (Math.PI * 2 - 0.5) * i / 24; p.push([Math.cos(a) * 0.85, 4.1 + Math.sin(a) * 0.85]); } p.push([-0.1, 3.3]); return p; };
const clockPaint = (P) => {
  P.fill('#4f4c49'); P.felt(0.6);
  P.layer((g) => { g.beginPath(); g.arc(0, 4.1, 0.82, 0, 7); g.fill(); }, '#f3ead6', { rim: 0.6 });
  P.layer((g) => { for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.fillRect(Math.cos(a) * 0.62 - 0.04, 4.1 + Math.sin(a) * 0.62 - 0.04, 0.08, 0.08); } g.save(); g.translate(0, 4.1); g.rotate(-0.9); g.fillRect(-0.04, 0, 0.08, 0.48); g.restore(); g.save(); g.translate(0, 4.1); g.rotate(2.2); g.fillRect(-0.03, 0, 0.06, 0.62); g.restore(); }, '#2a2633', { shadow: 0.4 });
};
export const clock = (H, x, z) => H.popup(clockOutline(), clockPaint, { x, z, cross: 'half-front' });
// ---- 植木鉢（葉は数えられる大きさで） ----
const plantOutline = (r) => { const p = [[-0.55, 0], [0.55, 0], [0.65, 1.0]]; for (let i = 0; i <= 10; i++) { const a = Math.PI * i / 10; p.push([Math.cos(a) * (1.1 + (i % 2) * 0.25), 1.0 + Math.sin(a) * (1.6 + (i % 2) * 0.3)]); } p.push([-0.65, 1.0]); return p.map(([x, y]) => [x, y]); };
const plantPaint = (P) => {
  const { r } = P;
  P.gradient('#5f8a4a', '#3f6a3a', 0); P.felt(0.8);
  P.layer((g) => { for (let i = 0; i < 18; i++) { const a = Math.PI * (0.1 + 0.8 * r()), d = 0.4 + r() * 1.1; const x = Math.cos(a) * d, y = 1.2 + Math.sin(a) * d * 1.3; g.save(); g.translate(x, y); g.rotate(a - Math.PI / 2 + (r() - 0.5)); g.beginPath(); g.ellipse(0, 0, 0.13, 0.32, 0, 0, 7); g.fill(); g.restore(); } }, '#86b25e');
  P.layer(R(-0.6, 0, 0.6, 1.0), '#c07a4a', { rim: 0.5 });
  P.layer(R(-0.66, 0.85, 0.66, 1.02), '#a8663a');
};
export const plant = (H, x, z) => H.popup(plantOutline(), plantPaint, { x, z, cross: true });
// ---- 消火器の箱（赤） ----
const extPaint = (P) => { P.gradient('#d44a35', '#a8301f', 0); P.felt(0.6); P.layer(R(-0.35, 0.3, 0.35, 1.3), '#f3ead6', { rim: 0.5 }); P.layer((g) => { g.beginPath(); g.roundRect(-0.15, 0.45, 0.3, 0.7, 0.1); g.fill(); }, '#c8392f'); };
export const extinguisher = (H, x, z) => H.popup(R(-0.5, 0, 0.5, 1.6), extPaint, { x, z, cross: 'half' });
// ---- スーツケース・紙袋 ----
const casePaint = (c) => (P) => { P.gradient(sh(c, 0.1), sh(c, -0.12), 0); P.felt(0.7); P.layer((g) => { for (let i = 0; i < 3; i++) g.fillRect(-0.5 + i * 0.4, 0.15, 0.08, 1.3); }, sh(c, -0.2)); P.layer(R(-0.2, 1.6, 0.2, 1.85), '#3a3640'); P.innerShade('#1a1418', { alpha: 0.3 }); };
export const suitcase = (H, x, z, c = '#5a8ab0') => H.popup([[-0.65, 0], [0.65, 0], [0.65, 1.6], [0.25, 1.6], [0.25, 1.9], [-0.25, 1.9], [-0.25, 1.6], [-0.65, 1.6]], casePaint(c), { x, z });
const bagPaint = (c) => (P) => { P.gradient(sh(c, 0.1), sh(c, -0.1), 0); P.felt(0.9); P.layer(R(-0.45, 0.35, 0.45, 0.6), '#f3ead6'); P.innerShade('#2a1a10', { alpha: 0.25 }); };
export const bag = (H, x, z, c = '#e0a86a') => H.popup([[-0.5, 0], [0.5, 0], [0.45, 1.1], [0.3, 1.1], [0.2, 1.45], [-0.2, 1.45], [-0.3, 1.1], [-0.45, 1.1]], bagPaint(c), { x, z });
// ---- 立て看板（V字に開く）：ポスター ----
const aboardPaint = (c) => (P) => { P.fill('#7a6956'); P.felt(0.6); P.layer(R(-0.75, 0.6, 0.75, 2.6), '#f3ead6', { rim: 0.6 }); P.layer(R(-0.6, 0.75, 0.6, 2.45), c); P.layer((g) => { g.beginPath(); g.arc(0, 1.9, 0.32, 0, 7); g.fill(); g.fillRect(-0.45, 1.0, 0.9, 0.18); g.fillRect(-0.45, 1.3, 0.6, 0.14); }, sh(c, -0.35)); };
export const aboard = (H, x, z, c = '#8fd0a8') => H.popup([[-0.85, 0], [0.85, 0], [0.8, 2.7], [-0.8, 2.7]], aboardPaint(c), { x, z, cross: 'quarter', angle: 125 });

/** 線分（カメラ→水無瀬）が、x,z の柱（半径 r、高さ h）をさえぎるか */
export function sightBlocked(rays, x, z, r, h) {
  for (const [C, T] of rays) {
    const dx = T[0] - C[0], dz = T[2] - C[2], L2 = dx * dx + dz * dz;
    if (L2 < 1e-6) continue;
    let u = ((x - C[0]) * dx + (z - C[2]) * dz) / L2;
    if (u < 0.02 || u > 0.97) continue;
    const px = C[0] + dx * u, pz = C[2] + dz * u, y = C[1] + (T[1] - C[1]) * u;
    if (Math.hypot(px - x, pz - z) < r + 0.35 && y < h + 0.2) return true;
  }
  return false;
}
