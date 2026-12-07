/*
 A案：駅も全部「紙の飛び出す絵本」にする（最初のカット s01：スマホを見る水無瀬、うしろから黒い男、押す瞬間の手前まで）。
 paper spec
 BRIEF    地下鉄のホーム、11月の夜。駅名は出さない。主役＝水無瀬（ユーザー自身の三面図の絵を紙に印刷した切り絵）、
          黒い男（顔も服もない墨色のシルエット）。参考：ユーザーの papercraft 動画（紙のジオラマ、飛び出す絵本、暖かい光、
          上下のぼけ）＝クラフトの目標。中身（汽車・町）はまねしない。
 SUBJECT  ホームの端の黄色い点字ブロックの前に立つ水無瀬と、うしろから近づく黒い男。最初に目がいくのは水無瀬。
 STOCK    cardstock、繊維は控えめ。床は印刷した紙のシート。
 PALETTE  床 #e3d7ba / #cdbf9f（目地 #b3a585）、白線 #f1ecdf、点字ブロック #e2ad34、線路の床 #514a44（暗い床：上の紙より暗い）、
          まくら木 #7a6956、レール #b8b4ac、壁（トンネル）#2f7286 / #255c6c、柱 #d98a50、青い帯 #2f63b8、
          広告 #e07a6a / #8fd0a8 / #efd36a / #6aa6d8、墨 #2a2633、影の色＝暖かい琥珀
 LIGHT    key 暖かいクリーム、横から（azimuth 約 -55°、elevation 約 48°）、fill 1/3、影＝琥珀
 LENS     縦 1080x1920。ショットa：うしろ斜め上から（pitch 38°）、ショットb：横から（pitch 30°、奥はトンネルの壁が閉じる）。
          ピントは水無瀬、上下はぼける。
 FORMAT   1080x1920、30fps、3.67秒（110コマ）
 GROUND   ホームのタイル、白い端の線、黄色い点字ブロック、青い「＞」、線路（暗い床、まくら木、レール）
 LAYOUT   導線＝ホームの端と黄色い帯（ゆるく曲げた紙の切り口）。柱と小物の組（ゴミ箱・案内板・注意の立て札・ベンチ）、
          鳩、遠くの乗客2人。奥はトンネルの壁（広告の板）。
 MOTION   0.15秒で世界が手前から起き上がる（FlapSpring、8-15% のゆりもどし）。人物は紙芝居：ショットが変わると絵を差しかえ、
          男は腕を上げる絵へ（倒れて→起きる）、押す瞬間に水無瀬の紙が足もとを軸に前へ傾く。
 LIFE     鳩がつつく、紙くずがゆれる、蛍光灯のちらつき（光の強さ）
 TYPES    床＝印刷、壁＝backdrop flat、柱＝prismFold、ゴミ箱＝cross、案内板＝half-front cross、立て札＝V-fold、ベンチ＝カード、
          人物＝laminated cutout（imageCard）
 SOUND    なし（動画の声・BGM は合成で入る）
 BANNED   白いふち（シール）、つや、大きさを変える・フェード、灰色や黒の影、地平線・空・ページのふち
*/
import * as THREE from 'three';
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import { imageCard, prismFold } from 'papercraft/lib/paperkit-3d.js';
import { Spring } from 'papercraft/lib/paper-motion.js';
import { createHarness } from 'papercraft/templates/popup-3d/harness.js';

const S = 2.2;                                   // 1 m = 2.2 単位（人の高さ 3.6）
const C = {
  floor: '#e3d7ba', floorB: '#d6c8a6', grout: '#b3a585', edge: '#f1ecdf', yellow: '#e2ad34', bed: '#514a44', sleeper: '#7a6956',
  rail: '#b8b4ac', tunnel: '#2f7286', tunnelB: '#255c6c', col: '#d98a50', band: '#2f63b8', ink: '#2a2633',
  ads: ['#e07a6a', '#8fd0a8', '#efd36a', '#6aa6d8'], cream: '#f3ead6', bin: '#8a9aa6', sign: '#2f5fa8', caution: '#e8c048', bench: '#b77a4a',
};
const load = (src) => new Promise((ok, ng) => { const i = new Image(); i.onload = () => ok(i); i.onerror = ng; i.src = src; });
const IM = {};
for (const k of ['minase_back', 'minase_side', 'man_walk', 'man_stand', 'man_push']) IM[k] = await load(`../cut/${k}.png`);
const FEET = await (await fetch('../cut/feet.json')).json();

const H = createHarness({ ground: C.floor, autoOpen: false, roam: true, crossTurn: 40, size: [1080, 1920],
  view: { pitch: 40, dist: 34, target: [3.2, 1.8, 4.0] }, bounds: { x0: -70, x1: 70, z0: -40, z1: 40 } });

// ---- 印刷した床 --------------------------------------------------------------------------------------------------
const edgeZ = (x) => 0.0 + Math.sin(x * 0.07) * 0.05 + Math.sin(x * 0.19 + 1) * 0.03;   // 手で切った紙の切り口（ほぼまっすぐ）
H.printGround(({ g, ppu, X, Z, rnd, torn }) => {
  // ホーム（z > 0）：タイル。1枚ずつ色をゆらし、目地は少しずらす
  const T = 1.32;
  for (let x = -70; x < 70; x += T) for (let z = 0; z < 40; z += T) {
    const k = rnd();
    g.fillStyle = k < 0.5 ? C.floor : k < 0.85 ? C.floorB : P2.shade(C.floor, 0.06);
    g.fillRect(X(x) + 1, Z(z) + 1, T * ppu - 2, T * ppu - 2);
  }
  g.strokeStyle = P2.rgba(C.grout, 0.55); g.lineWidth = 0.06 * ppu;
  for (let x = -70; x < 70; x += T) { g.beginPath(); g.moveTo(X(x + (rnd() - 0.5) * 0.04), Z(0)); g.lineTo(X(x), Z(40)); g.stroke(); }
  for (let z = 0; z < 40; z += T) { g.beginPath(); g.moveTo(X(-70), Z(z)); g.lineTo(X(70), Z(z + (rnd() - 0.5) * 0.04)); g.stroke(); }
  // 線路（z < 0）：暗い床、砂利、まくら木、レール、ホームの下の影
  const strip = (z0, z1, col, fr) => { const pts = []; for (let x = -70; x <= 70; x += 2) pts.push([x, z0 + (z0 === 0 ? edgeZ(x) : 0)]); for (let x = 70; x >= -70; x -= 2) pts.push([x, z1]); torn(pts, col, fr); };
  strip(0, -40, C.bed, 'rgba(0,0,0,0)');
  for (let i = 0; i < 2600; i++) { const x = -70 + rnd() * 140, z = -40 + rnd() * 40; g.fillStyle = rnd() < 0.5 ? P2.rgba('#6f665c', 0.6) : P2.rgba('#3c3631', 0.6); g.beginPath(); g.arc(X(x), Z(z), (0.05 + rnd() * 0.07) * ppu, 0, 7); g.fill(); }
  const gr = g.createLinearGradient(0, Z(0), 0, Z(-1.9)); gr.addColorStop(0, 'rgba(30,22,20,0.55)'); gr.addColorStop(1, 'rgba(30,22,20,0)');
  g.fillStyle = gr; g.fillRect(X(-70), Z(-1.9), 140 * ppu, 1.9 * ppu);
  for (let x = -70; x < 70; x += 1.32) {
    const j = (rnd() - 0.5) * 0.08;
    g.fillStyle = P2.shade(C.sleeper, (rnd() - 0.5) * 0.12); g.fillRect(X(x + j), Z(-5.6), 0.42 * ppu, 4.4 * ppu);
    g.fillStyle = P2.rgba('#3a3029', 0.35); g.fillRect(X(x + j) + 0.42 * ppu, Z(-5.6), 0.07 * ppu, 4.4 * ppu);
  }
  for (const rz of [-2.24, -4.6]) {
    g.fillStyle = P2.rgba('#2a2420', 0.55); g.fillRect(X(-70), Z(rz) + 0.1 * ppu, 140 * ppu, 0.14 * ppu);
    g.fillStyle = C.rail; g.fillRect(X(-70), Z(rz) - 0.1 * ppu, 140 * ppu, 0.18 * ppu);
    g.fillStyle = P2.rgba('#fbf6ea', 0.6); g.fillRect(X(-70), Z(rz) - 0.1 * ppu, 140 * ppu, 0.05 * ppu);
  }
  // 白い端の線、黄色い点字ブロック（点の列）
  const band = (z0, z1, col) => { const pts = []; for (let x = -70; x <= 70; x += 2) pts.push([x, z0 + edgeZ(x)]); for (let x = 70; x >= -70; x -= 2) pts.push([x, z1 + edgeZ(x)]); torn(pts, col); };
  band(0, 0.55, C.edge);
  band(1.6, 2.35, C.yellow);
  for (let x = -70; x < 70; x += 0.3) for (const z of [1.78, 2.0, 2.2]) {
    g.fillStyle = P2.rgba(P2.shade(C.yellow, -0.25), 0.55); g.beginPath(); g.arc(X(x + 0.03), Z(z + edgeZ(x)) + 0.03 * ppu, 0.07 * ppu, 0, 7); g.fill();
    g.fillStyle = P2.rgba('#fff2c8', 0.6); g.beginPath(); g.arc(X(x), Z(z + edgeZ(x)), 0.05 * ppu, 0, 7); g.fill();
  }
  // 青い「＞」（乗車位置）：5m ごと、3列
  g.lineWidth = 0.22 * ppu; g.lineCap = 'round'; g.lineJoin = 'round';
  for (let k = -13; k <= 13; k++) {
    const cx = (k * 5 + 2.5) * S;
    for (let r = 0; r < 3; r++) for (const dx of [-0.6, 0.6]) {
      const x = cx + dx * S, z = 4.4 + r * 0.92;
      g.strokeStyle = P2.rgba('#3d6fd0', 0.85);
      g.beginPath(); g.moveTo(X(x - 0.35), Z(z - 0.3)); g.lineTo(X(x + 0.1), Z(z)); g.lineTo(X(x - 0.35), Z(z + 0.3)); g.stroke();
    }
  }
  // 紙くず・すすけ（少しだけ）
  for (let i = 0; i < 40; i++) { const x = -40 + rnd() * 80, z = 2.6 + rnd() * 20; g.fillStyle = P2.rgba(rnd() < 0.5 ? '#f6efe0' : '#a99a7c', 0.7); g.save(); g.translate(X(x), Z(z)); g.rotate(rnd() * 3); g.fillRect(-0.12 * ppu, -0.08 * ppu, 0.24 * ppu, 0.16 * ppu); g.restore(); }
});

// ---- 奥：トンネルの壁（背景の紙、上はフレームの外まで） ------------------------------------------------------
const wallPaint = (seed) => (P) => {
  const { box, r } = P;
  P.gradient(P2.shade(C.tunnel, 0.1), P2.shade(C.tunnelB, -0.05), 0); P.felt(0.8);
  P.layer([[box.x0 - 1, box.y0 - 1], [box.x1 + 1, box.y0 - 1], [box.x1 + 1, box.y0 + 1.4], [box.x0 - 1, box.y0 + 1.2]], P2.shade(C.tunnelB, -0.25), { lip: 0, shadow: 0.6 });
  for (let i = 0; i < 2; i++) {             // 広告の板：クリームの枠の上に色の紙、その上に模様
    const cx = box.x0 + box.w * (0.27 + i * 0.46) + (r() - 0.5) * 1.2, y0 = box.y0 + 2.4, w = 5.6, h = 3.2;
    P.layer([[cx - w / 2, y0], [cx + w / 2, y0], [cx + w / 2, y0 + h], [cx - w / 2, y0 + h]], C.cream, { rim: 0.6 });
    const col = C.ads[(seed + i * 3) % C.ads.length];
    P.layer([[cx - w / 2 + 0.25, y0 + 0.25], [cx + w / 2 - 0.25, y0 + 0.25], [cx + w / 2 - 0.25, y0 + h - 0.25], [cx - w / 2 + 0.25, y0 + h - 0.25]], col);
    P.layer((gg) => { gg.beginPath(); gg.arc(cx - w * 0.18, y0 + h * 0.55, h * 0.26, 0, 7); gg.fill(); gg.fillRect(cx + 0.1, y0 + h * 0.62, w * 0.3, h * 0.12); gg.fillRect(cx + 0.1, y0 + h * 0.36, w * 0.22, h * 0.1); }, P2.shade(col, -0.3));
  }
  P.layer([[box.x0 - 1, box.y0 + 7.0], [box.x1 + 1, box.y0 + 7.0], [box.x1 + 1, box.y0 + 7.5], [box.x0 - 1, box.y0 + 7.5]], P2.shade(C.tunnel, 0.25), { lip: 1 });
  P.marks('dot', { color: P2.shade(C.tunnelB, -0.4), alpha: 0.35, size: 0.012, density: 0.4 });
  P.innerShade(P2.shade(C.tunnelB, -0.6), { alpha: 0.25 });
};
const wallPts = (w, h) => [[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]];
for (let k = -4; k <= 4; k++) H.popup(wallPts(16.2, 13), wallPaint(k + 4), { x: k * 16, z: -9.2, yaw: 0, res: 0.7 });

// ---- 柱（四角い紙の筒）と、そのまわりの小物の組 ---------------------------------------------------------------
const colPaint = (P) => {
  const { box } = P;
  P.gradient(P2.shade(C.col, 0.1), P2.shade(C.col, -0.08), 0.3); P.felt(0.9);
  P.marks('brick', { color: P2.shade(C.col, -0.28), alpha: 0.28, size: 0.22, units: true, width: 1.2 });
  P.layer([[box.x0 - 1, 2.2], [box.x1 + 1, 2.2], [box.x1 + 1, 2.65], [box.x0 - 1, 2.65]], C.band, { lip: 1, shadow: 1 });
  P.layer([[box.x0 - 1, 0], [box.x1 + 1, 0], [box.x1 + 1, 0.35], [box.x0 - 1, 0.35]], P2.shade(C.col, -0.35), { lip: 0.5 });
  P.innerShade(P2.shade(C.col, -0.6), { alpha: 0.25 });
};
const column = (x, z) => {
  const s = 1.55, node = prismFold([[-s / 2, 0], [s / 2, 0], [s / 2, -s], [-s / 2, -s]], { h: 12, roof: 'none', paints: { wall: colPaint }, paper: H.paper, print: H.cardOpts(x, z) });
  return H.popup(null, null, { node, x, z: z + s / 2, height: 12 });
};
const binPaint = (P) => { P.gradient(P2.shade(C.bin, 0.12), P2.shade(C.bin, -0.1), 0); P.felt(0.8); P.marks('stripe', { color: P2.shade(C.bin, -0.3), alpha: 0.35, size: 0.12 }); const { box } = P; P.layer([[box.x0, box.y1 - 0.35], [box.x1, box.y1 - 0.35], [box.x1, box.y1], [box.x0, box.y1]], '#3e8f6a'); P.innerShade('#26323a', { alpha: 0.3 }); };
const signPaint = (P) => {
  const { box } = P; P.fill('#5d5a58'); P.felt(0.6);
  const y0 = box.y1 - 2.0;
  P.layer([[box.x0, y0], [box.x1, y0], [box.x1, box.y1], [box.x0, box.y1]], C.sign, { rim: 0.6 });
  P.layer((gg) => { gg.beginPath(); gg.moveTo(-0.8, y0 + 1.0); gg.lineTo(0.2, y0 + 1.0); gg.lineTo(0.2, y0 + 1.45); gg.lineTo(0.9, y0 + 0.85); gg.lineTo(0.2, y0 + 0.25); gg.lineTo(0.2, y0 + 0.7); gg.lineTo(-0.8, y0 + 0.7); gg.closePath(); gg.fill(); }, C.cream);
};
const cautionPaint = (P) => { P.gradient(P2.shade(C.caution, 0.1), P2.shade(C.caution, -0.1), 0); P.felt(0.7); const { box } = P; P.layer((gg) => { gg.beginPath(); gg.moveTo(0, box.y0 + box.h * 0.75); gg.lineTo(box.w * 0.3, box.y0 + box.h * 0.3); gg.lineTo(-box.w * 0.3, box.y0 + box.h * 0.3); gg.closePath(); gg.fill(); }, '#2a2633'); P.layer((gg) => { gg.fillRect(-0.06, box.y0 + box.h * 0.42, 0.12, box.h * 0.2); }, C.caution, { shadow: 0 }); };
const benchPaint = (P) => { P.gradient(P2.shade(C.bench, 0.1), P2.shade(C.bench, -0.12), 0); P.felt(0.8); P.marks('hatch', { color: P2.shade(C.bench, -0.35), alpha: 0.4, size: 0.12 }); P.innerShade('#3a2412', { alpha: 0.3 }); };
const benchPts = [[-2.4, 0], [-2.2, 0], [-2.2, 0.9], [2.2, 0.9], [2.2, 0], [2.4, 0], [2.4, 1.3], [2.2, 1.3], [2.2, 2.4], [-2.2, 2.4], [-2.2, 1.3], [-2.4, 1.3]];
const binPts = P2.shape.rect(1.1, 1.9);
const signPts = [[-0.12, 0], [0.12, 0], [0.12, 3.6], [1.1, 3.6], [1.1, 5.6], [-1.1, 5.6], [-1.1, 3.6], [-0.12, 3.6]];
const cautionPts = [[-0.7, 0], [0.7, 0], [0.25, 2.3], [-0.25, 2.3]];
const pigeonPaint = (col) => (P) => { P.fill(col); P.felt(0.6); const { box } = P; P.layer((gg) => { gg.beginPath(); gg.ellipse(box.x0 + box.w * 0.62, box.y0 + box.h * 0.75, box.h * 0.2, box.h * 0.18, 0, 0, 7); gg.fill(); }, '#6d7a86'); P.layer((gg) => { gg.beginPath(); gg.ellipse(box.x0 + box.w * 0.4, box.y0 + box.h * 0.45, box.w * 0.28, box.h * 0.17, 0.3, 0, 7); gg.fill(); }, '#4f8a7c'); P.draw((gg) => { gg.fillStyle = '#2a2633'; gg.beginPath(); gg.arc(box.x0 + box.w * 0.68, box.y0 + box.h * 0.8, box.h * 0.04, 0, 7); gg.fill(); }); };
const pigeonPts = [[-0.55, 0.1], [-0.1, 0.0], [0.35, 0.2], [0.5, 0.55], [0.62, 0.75], [0.48, 0.9], [0.3, 0.8], [0.15, 0.6], [-0.3, 0.55], [-0.7, 0.35]];

const groups = [[-4.4, 6.05], [13.2, 11.0], [30.8, 6.05], [-22, 6.05]];   // 横からのカメラの前は空ける
const cols = groups.map(([x, z]) => column(x, z));
const props = [
  H.popup(binPts, binPaint, { x: 15.6, z: 11.4, cross: true }),
  H.popup(signPts, signPaint, { x: -2.0, z: 6.6, cross: 'half-front' }),
  H.popup(cautionPts, cautionPaint, { x: 10.6, z: 12.2, cross: 'quarter', angle: 120 }),
  H.popup(benchPts, benchPaint, { x: 24.0, z: 8.4, yaw: 0 }),
  H.popup(binPts, binPaint, { x: -6.8, z: 6.9, cross: true, scale: 0.9 }),
  H.popup(cautionPts, cautionPaint, { x: 33.2, z: 7.4, cross: 'quarter', angle: 120 }),
];
const pigeons = [[9.0, 2.9, '#8c97a3'], [10.2, 3.6, '#9aa1a8'], [-1.5, 3.2, '#7f8a96']].map(([x, z, c]) => ({ x, z, h: H.popup(pigeonPts, pigeonPaint(c), { x, z, scale: 0.9 }) }));

// 遠くの乗客（紙の人形：コートの色だけ）
const personPts = (w = 1.3, h = 3.5) => [[-w * 0.28, 0], [-w * 0.1, 0], [-w * 0.08, h * 0.42], [w * 0.08, h * 0.42], [w * 0.1, 0], [w * 0.28, 0], [w * 0.32, h * 0.5], [w * 0.5, h * 0.72], [w * 0.36, h * 0.8], [w * 0.16, h * 0.82], [w * 0.2, h * 0.94], [0, h], [-w * 0.2, h * 0.94], [-w * 0.16, h * 0.82], [-w * 0.36, h * 0.8], [-w * 0.5, h * 0.72], [-w * 0.32, h * 0.5]];
const personPaint = (coat, legs) => (P) => { const { box } = P; P.fill(coat); P.felt(0.8); P.layer([[box.x0, box.y0], [box.x1, box.y0], [box.x1, box.y0 + box.h * 0.45], [box.x0, box.y0 + box.h * 0.45]], legs); P.layer((gg) => { gg.beginPath(); gg.arc(0, box.y0 + box.h * 0.92, box.w * 0.16, 0, 7); gg.fill(); }, '#e9c9a8'); P.layer((gg) => { gg.beginPath(); gg.arc(0, box.y0 + box.h * 0.96, box.w * 0.17, 0, Math.PI); gg.fill(); }, '#3a2a22'); P.innerShade('#2a1a10', { alpha: 0.3 }); };
H.popup(personPts(), personPaint('#5f8a6a', '#6b5b4a'), { x: 21.0, z: 3.8 });
H.popup(personPts(1.25, 3.3), personPaint('#b8644e', '#33384a'), { x: 27.5, z: 4.6 });
H.popup(personPts(1.3, 3.6), personPaint('#4b5e8c', '#2e2e36'), { x: -14.0, z: 4.2 });

// ---- 人物：紙芝居の切り絵（ショットごとに絵を差しかえ） ------------------------------------------------------
const figure = (key, height, flip = false) => {
  const card = imageCard(IM[key], { height, paper: H.paper, thickness: 0.08, rim: 0.05, tooth: 0.32, contact: 0.18, flipX: flip, maxPx: 2048 });
  const f = FEET[key], w = height * f.aspect;
  card.position.x = (0.5 - (flip ? 1 - f.foot : f.foot)) * w;   // 足もとを折り目の上に
  const tilt = new THREE.Group(); tilt.add(card);
  const node = new THREE.Group(); node.add(tilt);
  return { node, tilt };
};
const W0 = [2.0 * S, 1.25 * S];                    // 水無瀬の立ち位置（Blender の W0）
const M0 = [0.2 * S, 3.2 * S], M1 = [1.35 * S, 2.15 * S];
const mk = (key, h, x, z, flip) => { const f = figure(key, h, flip); const hd = H.popup(null, null, { node: f.node, x, z, yaw: 0, height: h, level: true }); return { ...f, h: hd }; };
const minBack = mk('minase_back', 3.6, ...W0);
const minSide = mk('minase_side', 3.6, ...W0, true);
const manWalk = mk('man_walk', 3.95, ...M0);
const manStand = mk('man_stand', 3.95, ...M1);
const manPush = mk('man_push', 3.95, ...M1);
const lean = new Spring({ value: 0, hz: 2.0, zeta: 0.42 });
const manLean = new Spring({ value: 0, hz: 2.4, zeta: 0.5 });

// ---- カメラ（2ショット）と出来事の時間 --------------------------------------------------------------------------
const T_B = 1.55, T_UP = 2.05, T_PUSH = 2.807, DUR = 110 / 30;
const ease = (u) => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };
const polar = (tgt, az, pitch, dist) => { const p = pitch * Math.PI / 180; return [tgt[0] + dist * Math.sin(az) * Math.cos(p), tgt[1] + dist * Math.sin(p), tgt[2] + dist * Math.cos(az) * Math.cos(p)]; };
const cam = (t) => {
  if (t < T_B) { const u = ease(t / T_B); const tgt = [3.3 + 0.4 * u, 1.9, 4.6 - 0.6 * u]; return { tgt, pos: polar(tgt, -0.5 + 0.08 * u, 40 - 3 * u, 30 - 4 * u) }; }
  const u = ease((t - T_B) / (DUR - T_B)); const tgt = [3.4 + 0.3 * u, 2.0, 3.6 - 0.3 * u];
  return { tgt, pos: polar(tgt, 1.42 - 0.06 * u, 30, 19 - 2.0 * u) };
};
H.setCameraController((t, dt, ctx) => {
  const c = cam(t);
  ctx.target.set(...c.tgt); ctx.camera.position.set(...c.pos); ctx.camera.lookAt(ctx.target);
  ctx.setFocus(W0[0], 1.8, W0[1]);
  ctx.fitShadow(ctx.lights, ctx.target);
});
const show = (o, on) => { o.h.group.visible = on; };
const faceCam = (o) => { const c = cam(H.__t || 0).pos, g = o.h.group; g.rotation.y = Math.atan2(c[0] - g.position.x, c[2] - g.position.z); };

H.cue(0.1, () => { H.setOpen(true); });
H.cue(T_B, () => {                     // カット：横から。人物は立った絵に差しかえ（紙芝居）
  show(minBack, false); show(manWalk, false); show(minSide, true); show(manStand, true);
  minSide.h.reset(1); manStand.h.reset(1); manPush.h.reset(0);
});
H.cue(T_UP, () => { H.fold(manStand.h, false); show(manPush, true); H.fold(manPush.h, true, 0.14); });
H.cue(T_PUSH, () => { lean.set(0.36); manLean.set(0.12); });
H.cue(T_UP + 0.75, () => { show(manStand, false); });   // 倒れた絵は片づける
H.onRestart(() => { lean.reset(0); manLean.reset(0); show(minBack, true); show(manWalk, true); show(minSide, false); show(manStand, false); show(manPush, false); });
H.onStep((t, dt) => {
  H.__t = t;
  const u = ease(t / T_B);                                         // 男は歩いて近づく（小さくはずむ）
  manWalk.h.group.position.set(M0[0] + (M1[0] - M0[0]) * u, 0, M0[1] + (M1[1] - M0[1]) * u);
  manWalk.tilt.position.y = Math.abs(Math.sin(t * 9)) * 0.06 * (u < 1 ? 1 : 0);
  manWalk.tilt.rotation.z = Math.sin(t * 9) * 0.035;
  for (const o of [minBack, minSide, manWalk, manStand, manPush]) faceCam(o);
  minSide.tilt.rotation.z = -lean.step(dt);
  manPush.tilt.rotation.z = -manLean.step(dt);
  pigeons.forEach((p, i) => { p.h.sway = Math.max(0, Math.sin(t * 5 + i * 2.1)) ** 6 * 0.35; });   // 鳩がつつく
});
H.start();
