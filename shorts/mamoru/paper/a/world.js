/*
 A案の紙の駅（共通の部分）。場面ごとの台本は film.js。
 paper spec（全場面共通）
 BRIEF    地下鉄のホーム、11月の夜。駅名は出さない。人物は紙芝居の切り絵：水無瀬＝ユーザー自身の三面図（正面・横・うしろ）、
          黒い男＝墨色のシルエット。参考＝ユーザーの papercraft 動画（紙のジオラマ・飛び出す絵本・暖かい光・上下のぼけ）。
 STOCK    cardstock、繊維は控えめ。床は印刷した紙のシート。
 PALETTE  床 #e3d7ba / #d6c8a6（目地 #b3a585）、白線 #f1ecdf、点字ブロック #e2ad34、線路 #514a44（暗い床）、まくら木 #7a6956、
          レール #b8b4ac、トンネル #2f7286 / #255c6c（別の駅は緑 #3f7a52）、柱 #d98a50、帯 #2f63b8、ホームの壁 #efe6d2、
          広告 #e07a6a / #8fd0a8 / #efd36a / #6aa6d8、墨 #2a2633、影＝暖かい琥珀
 LIGHT    key 暖かいクリーム、横から、fill 1/3、影＝琥珀（場面によって電車の光で明るく）
 LENS     縦 1080x1920、ピントは主役、上下はぼける。カメラは場面ごと（film.js）
 MOTION   世界は手前から起き上がる（最初の場面だけ平らから）。人物は紙芝居：カメラとの向きで正面・横・うしろの絵を選び、
          ポーズの差しかえは「倒れて→起きる」、押されると足もとを軸に傾く、歩くときは小さくはずむ。
 LIFE     鳩がつつく
 BANNED   白いふち（シール）、つや、大きさを変える・フェード、灰色や黒の影、地平線・空・ページのふち
*/
import * as THREE from 'three';
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import { imageCard, prismFold } from 'papercraft/lib/paperkit-3d.js';
import { Spring } from 'papercraft/lib/paper-motion.js';
import * as PR from './props.js';
import * as TW from './town.js';
import * as RM from './room.js';
import { createHarness } from 'papercraft/templates/popup-3d/harness.js';

export const S = 2.2;                                   // 1 m = 2.2 単位（人の高さ 3.6）
export const C = {
  floor: '#e3d7ba', floorB: '#d6c8a6', grout: '#b3a585', edge: '#f1ecdf', yellow: '#e2ad34', bed: '#514a44', sleeper: '#7a6956',
  rail: '#b8b4ac', tunnel: '#2f7286', tunnelB: '#255c6c', col: '#d98a50', band: '#2f63b8', ink: '#2a2633', wall: '#efe6d2',
  ads: ['#e07a6a', '#8fd0a8', '#efd36a', '#6aa6d8'], cream: '#f3ead6', bin: '#8a9aa6', sign: '#2f5fa8', caution: '#e8c048', bench: '#b77a4a',
  door: '#e9e6de', doorB: '#c9c4b8',
};
export const WALL_Z = 5.2 * S;                           // ホームのうしろの壁（Blender の WALL_Y）
export const ease = (u) => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };
export const polar = (tgt, az, pitch, dist) => { const p = pitch * Math.PI / 180; return [tgt[0] + dist * Math.sin(az) * Math.cos(p), tgt[1] + dist * Math.sin(p), tgt[2] + dist * Math.cos(az) * Math.cos(p)]; };
const load = (src) => new Promise((ok, ng) => { const i = new Image(); i.onload = () => ok(i); i.onerror = ng; i.src = src; });

/** 紙の駅をつくる。opts: tunnel/tunnelB/band（色をかえて別の駅に）、doors（ホームドア）、bench（ベンチの x）、
 *  people（遠くの乗客 [[x, z, coat, legs], ...]）、button（非常ボタンを印刷する柱の x）、pigeons（[[x, z], ...]） */
export async function buildWorld(opts = {}) {
  const K = { ...C, ...(opts.colors || {}) };
  const IM = {};
  for (const k of ['minase_front', 'minase_back', 'minase_side', 'man_walk', 'man_stand', 'man_push', 'man_sidewalk', ...Array.from({ length: 16 }, (_, i) => `M${String(i + 1).padStart(2, '0')}`), ...(opts.poses || [])]) IM[k] = await load(`../cut/${k}.png`);
  const FEET = await (await fetch('../cut/feet.json')).json();
  // 線路側から壁を見る場面は、光も線路側から当てる（壁と人物の顔が影にならないように）
  const light = opts.backWall ? { keyDir: [-0.7, 0.95, -0.6], fillDir: [0.4, 0.45, -1.0], fillIntensity: 1.1, skyIntensity: 0.6 } : { skyIntensity: 0.55, fillIntensity: 0.95 };
  const H = createHarness({ ground: K.floor, autoOpen: false, roam: true, crossTurn: 40, size: [1080, 1920], light, lens: { exposure: 0.92 },
    view: { pitch: 40, dist: 34, target: [3.2, 1.8, 4.0] }, bounds: { x0: -70, x1: 70, z0: -40, z1: 40 } });

  // ---- 印刷した床 ----
  const edgeZ = (x) => Math.sin(x * 0.07) * 0.05 + Math.sin(x * 0.19 + 1) * 0.03;   // 手で切った紙の切り口
  if (opts.room) H.printGround(RM.roomGround());
  else if (opts.town) H.printGround(TW.townGround(K));
  else H.printGround(({ g, ppu, X, Z, rnd, torn }) => {
    const T = 1.32;
    for (let x = -70; x < 70; x += T) for (let z = 0; z < 40; z += T) {
      const k = rnd();
      g.fillStyle = k < 0.5 ? K.floor : k < 0.85 ? K.floorB : P2.shade(K.floor, 0.06);
      g.fillRect(X(x) + 1, Z(z) + 1, T * ppu - 2, T * ppu - 2);
    }
    g.strokeStyle = P2.rgba(K.grout, 0.55); g.lineWidth = 0.06 * ppu;
    for (let x = -70; x < 70; x += T) { g.beginPath(); g.moveTo(X(x + (rnd() - 0.5) * 0.04), Z(0)); g.lineTo(X(x), Z(40)); g.stroke(); }
    for (let z = 0; z < 40; z += T) { g.beginPath(); g.moveTo(X(-70), Z(z)); g.lineTo(X(70), Z(z + (rnd() - 0.5) * 0.04)); g.stroke(); }
    const strip = (z0, z1, col, fr) => { const pts = []; for (let x = -70; x <= 70; x += 2) pts.push([x, z0 + (z0 === 0 ? edgeZ(x) : 0)]); for (let x = 70; x >= -70; x -= 2) pts.push([x, z1]); torn(pts, col, fr); };
    strip(0, -40, K.bed, 'rgba(0,0,0,0)');
    for (let i = 0; i < 2600; i++) { const x = -70 + rnd() * 140, z = -40 + rnd() * 40; g.fillStyle = rnd() < 0.5 ? P2.rgba('#6f665c', 0.6) : P2.rgba('#3c3631', 0.6); g.beginPath(); g.arc(X(x), Z(z), (0.05 + rnd() * 0.07) * ppu, 0, 7); g.fill(); }
    // ホームの下のすき間（退避スペース）：ふちのすぐ下の、いちばん暗い帯
    const gr = g.createLinearGradient(0, Z(0), 0, Z(-1.9)); gr.addColorStop(0, 'rgba(24,16,14,0.78)'); gr.addColorStop(0.45, 'rgba(24,16,14,0.5)'); gr.addColorStop(1, 'rgba(24,16,14,0)');
    g.fillStyle = gr; g.fillRect(X(-70), Z(-1.9), 140 * ppu, 1.9 * ppu);
    for (let x = -70; x < 70; x += 1.32) {
      const j = (rnd() - 0.5) * 0.08;
      g.fillStyle = P2.shade(K.sleeper, (rnd() - 0.5) * 0.12); g.fillRect(X(x + j), Z(-5.6), 0.42 * ppu, 4.4 * ppu);
      g.fillStyle = P2.rgba('#3a3029', 0.35); g.fillRect(X(x + j) + 0.42 * ppu, Z(-5.6), 0.07 * ppu, 4.4 * ppu);
    }
    for (const rz of [-2.24, -4.6]) {
      g.fillStyle = P2.rgba('#2a2420', 0.55); g.fillRect(X(-70), Z(rz) + 0.1 * ppu, 140 * ppu, 0.14 * ppu);
      g.fillStyle = K.rail; g.fillRect(X(-70), Z(rz) - 0.1 * ppu, 140 * ppu, 0.18 * ppu);
      g.fillStyle = P2.rgba('#fbf6ea', 0.6); g.fillRect(X(-70), Z(rz) - 0.1 * ppu, 140 * ppu, 0.05 * ppu);
    }
    const band = (z0, z1, col) => { const pts = []; for (let x = -70; x <= 70; x += 2) pts.push([x, z0 + edgeZ(x)]); for (let x = 70; x >= -70; x -= 2) pts.push([x, z1 + edgeZ(x)]); torn(pts, col); };
    band(0, 0.55, K.edge);
    band(1.6, 2.35, K.yellow);
    for (let x = -70; x < 70; x += 0.3) for (const z of [1.78, 2.0, 2.2]) {
      g.fillStyle = P2.rgba(P2.shade(K.yellow, -0.25), 0.55); g.beginPath(); g.arc(X(x + 0.03), Z(z + edgeZ(x)) + 0.03 * ppu, 0.07 * ppu, 0, 7); g.fill();
      g.fillStyle = P2.rgba('#fff2c8', 0.6); g.beginPath(); g.arc(X(x), Z(z + edgeZ(x)), 0.05 * ppu, 0, 7); g.fill();
    }
    g.lineWidth = 0.22 * ppu; g.lineCap = 'round'; g.lineJoin = 'round';
    for (let k = -13; k <= 13; k++) {
      const cx = (k * 5 + 2.5) * S;
      for (let r = 0; r < 3; r++) for (const dx of [-0.6, 0.6]) {
        const x = cx + dx * S, z = 4.4 + r * 0.92;
        g.strokeStyle = P2.rgba('#3d6fd0', 0.85);
        g.beginPath(); g.moveTo(X(x - 0.35), Z(z - 0.3)); g.lineTo(X(x + 0.1), Z(z)); g.lineTo(X(x - 0.35), Z(z + 0.3)); g.stroke();
      }
    }
    for (let i = 0; i < 40; i++) { const x = -40 + rnd() * 80, z = 2.6 + rnd() * 20; g.fillStyle = P2.rgba(rnd() < 0.5 ? '#f6efe0' : '#a99a7c', 0.7); g.save(); g.translate(X(x), Z(z)); g.rotate(rnd() * 3); g.fillRect(-0.12 * ppu, -0.08 * ppu, 0.24 * ppu, 0.16 * ppu); g.restore(); }
  });

  // ---- 奥：トンネルの壁 ----
  const wallPaint = (seed) => (P) => {
    const { box, r } = P;
    P.gradient(P2.shade(K.tunnel, 0.1), P2.shade(K.tunnelB, -0.05), 0); P.felt(0.8);
    P.layer([[box.x0 - 1, box.y0 - 1], [box.x1 + 1, box.y0 - 1], [box.x1 + 1, box.y0 + 1.4], [box.x0 - 1, box.y0 + 1.2]], P2.shade(K.tunnelB, -0.25), { lip: 0, shadow: 0.6 });
    for (let i = 0; i < 2; i++) {
      const cx = box.x0 + box.w * (0.27 + i * 0.46) + (r() - 0.5) * 1.2, y0 = box.y0 + 2.4, w = 5.6, h = 3.2;
      P.layer([[cx - w / 2, y0], [cx + w / 2, y0], [cx + w / 2, y0 + h], [cx - w / 2, y0 + h]], K.cream, { rim: 0.6 });
      const col = K.ads[(seed + i * 3) % K.ads.length];
      P.layer([[cx - w / 2 + 0.25, y0 + 0.25], [cx + w / 2 - 0.25, y0 + 0.25], [cx + w / 2 - 0.25, y0 + h - 0.25], [cx - w / 2 + 0.25, y0 + h - 0.25]], col);
      P.layer((gg) => { gg.beginPath(); gg.arc(cx - w * 0.18, y0 + h * 0.55, h * 0.26, 0, 7); gg.fill(); gg.fillRect(cx + 0.1, y0 + h * 0.62, w * 0.3, h * 0.12); gg.fillRect(cx + 0.1, y0 + h * 0.36, w * 0.22, h * 0.1); }, P2.shade(col, -0.3));
    }
    P.layer([[box.x0 - 1, box.y0 + 7.0], [box.x1 + 1, box.y0 + 7.0], [box.x1 + 1, box.y0 + 7.5], [box.x0 - 1, box.y0 + 7.5]], P2.shade(K.tunnel, 0.25), { lip: 1 });
    P.marks('dot', { color: P2.shade(K.tunnelB, -0.4), alpha: 0.35, size: 0.012, density: 0.4 });
    P.innerShade(P2.shade(K.tunnelB, -0.6), { alpha: 0.25 });
  };
  const rectPts = (w, h) => [[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]];
  if (opts.tunnel !== false && !opts.town && !opts.room) for (let k = -4; k <= 4; k++) H.popup(rectPts(16.2, 13), wallPaint(k + 4), { x: k * 16, z: -9.2, yaw: 0, res: 0.7 });
  // ---- ホームのうしろの壁（クリームの壁、腰の高さに青い帯）：線路側から見る場面の背景 ----
  const backPaint = (P) => {
    const { box } = P;
    P.gradient(P2.shade(K.wall, 0.06), P2.shade(K.wall, -0.06), 0); P.felt(0.8);
    P.marks('brick', { color: P2.shade(K.wall, -0.2), alpha: 0.22, size: 0.6, units: true, width: 1.0 });
    P.layer([[box.x0 - 1, 2.2], [box.x1 + 1, 2.2], [box.x1 + 1, 2.6], [box.x0 - 1, 2.6]], K.band, { lip: 1 });
    P.layer([[box.x0 - 1, 0], [box.x1 + 1, 0], [box.x1 + 1, 0.4], [box.x0 - 1, 0.4]], P2.shade(K.wall, -0.3), { lip: 0.5 });
    P.innerShade(P2.shade(K.wall, -0.6), { alpha: 0.18 });
  };
  if (opts.backWall) for (let k = -4; k <= 4; k++) H.popup(rectPts(16.2, 13), backPaint, { x: k * 16, z: WALL_Z + 0.4, yaw: Math.PI, res: 0.6 });   // 線路側から見る場面だけ

  // ---- 柱（四角い紙の筒） ----
  const colPaint = (button) => (P) => {
    const { box } = P;
    P.gradient(P2.shade(K.col, 0.1), P2.shade(K.col, -0.08), 0.3); P.felt(0.9);
    P.marks('brick', { color: P2.shade(K.col, -0.28), alpha: 0.28, size: 0.22, units: true, width: 1.2 });
    P.layer([[box.x0 - 1, 2.2], [box.x1 + 1, 2.2], [box.x1 + 1, 2.65], [box.x0 - 1, 2.65]], K.band, { lip: 1, shadow: 1 });
    P.layer([[box.x0 - 1, 0], [box.x1 + 1, 0], [box.x1 + 1, 0.35], [box.x0 - 1, 0.35]], P2.shade(K.col, -0.35), { lip: 0.5 });
    if (button) {      // 非常停止ボタン：黄色い枠に赤い丸
      const cx = (box.x0 + box.x1) / 2, y = 3.3;
      P.layer([[cx - 0.5, y - 0.5], [cx + 0.5, y - 0.5], [cx + 0.5, y + 0.5], [cx - 0.5, y + 0.5]], '#e8c33c', { rim: 0.6 });
      P.layer((gg) => { gg.beginPath(); gg.arc(cx, y, 0.32, 0, 7); gg.fill(); }, '#d23a2a');
      P.glow((gg) => { gg.beginPath(); gg.arc(cx, y, 0.22, 0, 7); gg.fill(); });
    }
    P.innerShade(P2.shade(K.col, -0.6), { alpha: 0.25 });
  };
  const column = (x, z, button = false) => {
    const s = 1.55, node = prismFold([[-s / 2, 0], [s / 2, 0], [s / 2, -s], [-s / 2, -s]], { h: 12, roof: 'none', paints: { wall: colPaint(button) }, paper: H.paper, print: H.cardOpts(x, z) });
    return H.popup(null, null, { node, x, z: z + s / 2, height: 12 });
  };
  const cols = [];

  // ---- いまある小物（新しくは足さない） ----
  const binPaint = (P) => { P.gradient(P2.shade(K.bin, 0.12), P2.shade(K.bin, -0.1), 0); P.felt(0.8); P.marks('stripe', { color: P2.shade(K.bin, -0.3), alpha: 0.35, size: 0.12 }); const { box } = P; P.layer([[box.x0, box.y1 - 0.35], [box.x1, box.y1 - 0.35], [box.x1, box.y1], [box.x0, box.y1]], '#3e8f6a'); P.innerShade('#26323a', { alpha: 0.3 }); };
  const signPaint = (P) => {
    const { box } = P; P.fill('#5d5a58'); P.felt(0.6);
    const y0 = box.y1 - 2.0;
    P.layer([[box.x0, y0], [box.x1, y0], [box.x1, box.y1], [box.x0, box.y1]], K.sign, { rim: 0.6 });
    P.layer((gg) => { gg.beginPath(); gg.moveTo(-0.8, y0 + 1.0); gg.lineTo(0.2, y0 + 1.0); gg.lineTo(0.2, y0 + 1.45); gg.lineTo(0.9, y0 + 0.85); gg.lineTo(0.2, y0 + 0.25); gg.lineTo(0.2, y0 + 0.7); gg.lineTo(-0.8, y0 + 0.7); gg.closePath(); gg.fill(); }, K.cream);
  };
  const cautionPaint = (P) => { P.gradient(P2.shade(K.caution, 0.1), P2.shade(K.caution, -0.1), 0); P.felt(0.7); const { box } = P; P.layer((gg) => { gg.beginPath(); gg.moveTo(0, box.y0 + box.h * 0.75); gg.lineTo(box.w * 0.3, box.y0 + box.h * 0.3); gg.lineTo(-box.w * 0.3, box.y0 + box.h * 0.3); gg.closePath(); gg.fill(); }, '#2a2633'); P.layer((gg) => { gg.fillRect(-0.06, box.y0 + box.h * 0.42, 0.12, box.h * 0.2); }, K.caution, { shadow: 0 }); };
  const benchPaint = (P) => { P.gradient(P2.shade(K.bench, 0.1), P2.shade(K.bench, -0.12), 0); P.felt(0.8); P.marks('hatch', { color: P2.shade(K.bench, -0.35), alpha: 0.4, size: 0.12 }); P.innerShade('#3a2412', { alpha: 0.3 }); };
  const benchPts = [[-2.4, 0], [-2.2, 0], [-2.2, 0.9], [2.2, 0.9], [2.2, 0], [2.4, 0], [2.4, 1.3], [2.2, 1.3], [2.2, 2.4], [-2.2, 2.4], [-2.2, 1.3], [-2.4, 1.3]];
  const binPts = P2.shape.rect(1.1, 1.9);
  const signPts = [[-0.12, 0], [0.12, 0], [0.12, 3.6], [1.1, 3.6], [1.1, 5.6], [-1.1, 5.6], [-1.1, 3.6], [-0.12, 3.6]];
  const cautionPts = [[-0.7, 0], [0.7, 0], [0.25, 2.3], [-0.25, 2.3]];
  const pigeonPaint = (col) => (P) => { P.fill(col); P.felt(0.6); const { box } = P; P.layer((gg) => { gg.beginPath(); gg.ellipse(box.x0 + box.w * 0.62, box.y0 + box.h * 0.75, box.h * 0.2, box.h * 0.18, 0, 0, 7); gg.fill(); }, '#6d7a86'); P.layer((gg) => { gg.beginPath(); gg.ellipse(box.x0 + box.w * 0.4, box.y0 + box.h * 0.45, box.w * 0.28, box.h * 0.17, 0.3, 0, 7); gg.fill(); }, '#4f8a7c'); P.draw((gg) => { gg.fillStyle = '#2a2633'; gg.beginPath(); gg.arc(box.x0 + box.w * 0.68, box.y0 + box.h * 0.8, box.h * 0.04, 0, 7); gg.fill(); }); };
  const pigeonPts = [[-0.55, 0.1], [-0.1, 0.0], [0.35, 0.2], [0.5, 0.55], [0.62, 0.75], [0.48, 0.9], [0.3, 0.8], [0.15, 0.6], [-0.3, 0.55], [-0.7, 0.35]];
  // ---- ホームドア（腰の高さの柵と扉：閉じたまま） ----
  if (opts.doors) {
    const doorPaint = (P) => { const { box } = P; P.gradient(P2.shade(K.door, 0.05), P2.shade(K.doorB, -0.05), 0); P.felt(0.7); P.layer([[box.x0 + 0.3, box.y0 + 1.2], [box.x1 - 0.3, box.y0 + 1.2], [box.x1 - 0.3, box.y1 - 0.4], [box.x0 + 0.3, box.y1 - 0.4]], '#9fb6c4', { rim: 0.5 }); P.layer([[box.x0 - 1, box.y1 - 0.35], [box.x1 + 1, box.y1 - 0.35], [box.x1 + 1, box.y1], [box.x0 - 1, box.y1]], K.band); P.innerShade('#3a3a40', { alpha: 0.22 }); };
    for (let k = -8; k <= 8; k++) H.popup(rectPts(4.2, 2.9), doorPaint, { x: k * 4.4 + 0.4, z: 0.9, yaw: 0 });
  }
  // （もとからある小物の形と印刷）

  // ---- 小物・柱・乗客は、カメラと人物が決まってから置く（さえぎる物は置かない） ----
  // ---- 乗客（紙の人形：コートの色だけ） ----
  const personPts = (w = 1.3, h = 3.5) => [[-w * 0.28, 0], [-w * 0.1, 0], [-w * 0.08, h * 0.42], [w * 0.08, h * 0.42], [w * 0.1, 0], [w * 0.28, 0], [w * 0.32, h * 0.5], [w * 0.5, h * 0.72], [w * 0.36, h * 0.8], [w * 0.16, h * 0.82], [w * 0.2, h * 0.94], [0, h], [-w * 0.2, h * 0.94], [-w * 0.16, h * 0.82], [-w * 0.36, h * 0.8], [-w * 0.5, h * 0.72], [-w * 0.32, h * 0.5]];
  const personPaint = (coat, legs) => (P) => { const { box } = P; P.fill(coat); P.felt(0.8); P.layer([[box.x0, box.y0], [box.x1, box.y0], [box.x1, box.y0 + box.h * 0.45], [box.x0, box.y0 + box.h * 0.45]], legs); P.layer((gg) => { gg.beginPath(); gg.arc(0, box.y0 + box.h * 0.92, box.w * 0.16, 0, 7); gg.fill(); }, '#e9c9a8'); P.layer((gg) => { gg.beginPath(); gg.arc(0, box.y0 + box.h * 0.96, box.w * 0.17, 0, Math.PI); gg.fill(); }, '#3a2a22'); P.innerShade('#2a1a10', { alpha: 0.3 }); };
  const COATS = [['#5f8a6a', '#6b5b4a'], ['#b8644e', '#33384a'], ['#4b5e8c', '#2e2e36'], ['#8a6a9a', '#3a3440'], ['#c49a4a', '#4a4038'], ['#6a7a8a', '#2e3a44']];
  let bench = null, pigeons = [], people = [];
  function dress(rays = [], keep = []) {
    const ok = (x, z, r, h) => !PR.sightBlocked(rays, x, z, r, h) && !keep.some(([kx, kz, kr]) => Math.hypot(x - kx, z - kz) < kr + r);
    const put = (x, z, r, h, fn) => (ok(x, z, r, h) ? fn() : null);
    if (opts.room) {      // 紙の部屋：壁・窓・ベッド・机・本棚など
      RM.roomDress(H, put, opts);
      people = (opts.people || []).map(([x, z, h, must, yaw], i) => (!must && !ok(x, z, 0.8, 3.6)) ? null : H.popup(personPts(1.3, h || 3.5 - (i % 3) * 0.15), personPaint(...COATS[i % COATS.length]), { x, z, yaw: yaw || 0 }));
      return;
    }
    if (opts.town) {      // 紙の町：建物の並び・電柱・木・店、歩く人
      TW.townDress(H, put, opts);
      people = (opts.people || []).map(([x, z, h, must, yaw], i) => (!must && !ok(x, z, 0.8, 3.6)) ? null : H.popup(personPts(1.3, h || 3.5 - (i % 3) * 0.15), personPaint(...COATS[i % COATS.length]), { x, z, yaw: yaw || 0 }));
      return;
    }
    for (const [x, z] of (opts.columns || [[-39.6, 6.05], [-22, 6.05], [-4.4, 6.05], [13.2, 6.05], [30.8, 6.05], [48.4, 6.05]]))
      put(x, z - 0.8, 1.9, 12, () => cols.push(column(x, z, opts.button != null && Math.abs(x - opts.button) < 0.1)));
    if (opts.bench != null) bench = H.popup(benchPts, benchPaint, { x: opts.bench, z: WALL_Z - 1.6, yaw: 0, res: 1.2 });
    // 壁ぎわの列：自販機・ベンチ・リサイクル・時刻表・植木・時計・消火器・段ボール・立て看板（同じ物は続けない）
    const KINDS = ['vending', 'bench', 'recycle', 'timetable', 'plant', 'bench2', 'clock', 'extinguisher', 'boxes', 'aboard', 'vending2', 'suitcase'];
    let k = 0;
    for (let x = -60 + (opts.seed || 0) * 1.7; x < 60; x += 6.6, k++) {
      if (opts.bench != null && Math.abs(x - opts.bench) < 4) continue;
      const z = WALL_Z - 1.3 - (k % 3) * 0.35, kind = KINDS[k % KINDS.length];
      const r = { vending: 1.6, vending2: 1.6, bench: 2.4, bench2: 2.4, recycle: 1.7, boxes: 0.9 }[kind] || 0.9;
      const h = { vending: 4.4, vending2: 4.4, timetable: 5.2, clock: 5.0, plant: 3.0 }[kind] || 2.5;
      put(x, z, r, h, () => {
        switch (kind) {
          case 'vending': return PR.vending(H, x, z + 0.7, '#c8392f');
          case 'vending2': return PR.vending(H, x, z + 0.7, '#2f6fb0');
          case 'bench': return PR.bench(H, x, z, '#b77a4a');
          case 'bench2': return [PR.bench(H, x, z, '#5f8a6a'), PR.bag(H, x + 1.4, z - 0.9, '#e0a86a')];
          case 'recycle': return PR.recycle(H, x, z);
          case 'timetable': return PR.timetable(H, x, z);
          case 'plant': return PR.plant(H, x, z);
          case 'clock': return PR.clock(H, x, z);
          case 'extinguisher': return PR.extinguisher(H, x, z);
          case 'boxes': return [PR.boxes(H, x, z), PR.boxes(H, x + 1.2, z - 0.4, -0.2)];
          case 'aboard': return PR.aboard(H, x, z, ['#8fd0a8', '#efd36a', '#e07a6a'][k % 3]);
          case 'suitcase': return [PR.suitcase(H, x, z, '#5a8ab0'), PR.bag(H, x + 1.1, z - 0.3, '#d08a9a')];
        }
        return null;
      });
    }
    // 柱のそばの組（ゴミ箱・立て札・案内板）と、もとからある小物
    put(15.6, 9.8, 0.7, 2, () => H.popup(binPts, binPaint, { x: 15.6, z: 9.8, cross: true }));
    put(-2.0, 6.6, 1.2, 5.6, () => H.popup(signPts, signPaint, { x: -2.0, z: 6.6, cross: 'half-front' }));
    put(10.6, 8.2, 0.8, 2.3, () => H.popup(cautionPts, cautionPaint, { x: 10.6, z: 8.2, cross: 'quarter', angle: 120 }));
    put(-6.8, 6.9, 0.7, 2, () => H.popup(binPts, binPaint, { x: -6.8, z: 6.9, cross: true, scale: 0.9 }));
    put(33.2, 7.4, 0.8, 2.3, () => H.popup(cautionPts, cautionPaint, { x: 33.2, z: 7.4, cross: 'quarter', angle: 120 }));
    put(-24.2, 7.2, 0.7, 3, () => PR.plant(H, -24.2, 7.2));
    put(28.6, 7.3, 0.6, 1.6, () => PR.extinguisher(H, 28.6, 7.3));
    put(-41.6, 7.0, 1.0, 2.7, () => PR.aboard(H, -41.6, 7.0, '#6aa6d8'));
    pigeons = (opts.pigeons || [[9.0, 2.9], [10.2, 3.6], [-1.5, 3.2]]).filter(([x, z]) => ok(x, z, 0.5, 1)).map(([x, z], i) => ({ x, z, h: H.popup(pigeonPts, pigeonPaint(['#8c97a3', '#9aa1a8', '#7f8a96'][i % 3]), { x, z, scale: 0.9 }) }));
  people = (opts.people || [[21.0, 3.8], [27.5, 4.6], [-14.0, 4.2]]).map(([x, z, h, must, yaw], i) => {
    const [coat, legs] = COATS[i % COATS.length];
    if (!must && !ok(x, z, 0.8, 3.6)) return null;      // must：列の人など、話に要る乗客は消さない
    return H.popup(personPts(1.3, h || 3.5 - (i % 3) * 0.15), personPaint(coat, legs), { x, z, yaw: yaw || 0 });
  });

    // 乗客の足もとに荷物
    people.forEach((p, i) => { if (p && i % 2 === 0) put(p.x + 0.9, p.z + 0.2, 0.7, 2, () => (i % 4 === 0 ? PR.suitcase(H, p.x + 0.9, p.z + 0.2, '#7a5aa0') : PR.bag(H, p.x + 0.9, p.z + 0.2))); });
  }
  // ---- 人物：紙芝居の切り絵 ----
  const figureCard = (key, height, flip, base = 0) => {
    const card = imageCard(IM[key], { height, paper: H.paper, thickness: 0.08, rim: 0.05, tooth: 0.32, contact: base ? 0 : 0.18, flipX: flip, maxPx: 2048 });
    const f = FEET[key], w = height * f.aspect;
    card.position.x = (0.5 - (flip ? 1 - f.foot : f.foot)) * w;
    card.position.y = base;          // 胸から上の絵：胸の高さに
    const tilt = new THREE.Group(); tilt.add(card);
    const node = new THREE.Group(); node.add(tilt);
    const h = H.popup(null, null, { node, x: 0, z: 0, yaw: 0, height, level: true });
    h.group.visible = false;
    return { node, tilt, h };
  };
  const cams = { pos: [0, 10, 30] };
  /** 人物。views: { front, back, side(右向きの絵), sideFacesLeft } のキー。カメラとの向きで絵を選ぶ。 */
  function actor({ height, views, poses = {}, at = [0, 0], heading = 0 }) {
    const cards = {};
    const get = (key, flip, h = height, base = 0) => { const k = key + (flip ? '|f' : ''); if (!cards[k]) cards[k] = figureCard(key, h, flip, base); return cards[k]; };
    const A = { x: at[0], z: at[1], heading, pose: null, lean: new Spring({ value: 0, hz: 2.0, zeta: 0.42 }), sink: new Spring({ value: 0, hz: 2.2, zeta: 0.7 }),
      hop: 0, bob: 0, shown: null, path: null, opened: false, hidden: false, roll: 0 };
    const pick = () => {
      const dx = cams.pos[0] - A.x, dz = cams.pos[2] - A.z;
      const az = Math.atan2(dx, dz), right = [Math.cos(az), -Math.sin(az)];     // カメラの右
      const facesRight = Math.sin(A.heading) * right[0] + Math.cos(A.heading) * right[1] > 0;
      if (A.pose) {
        const p = poses[A.pose], v = p.view || 'side';
        return { key: p.key, flip: v === 'side' ? (p.facesLeft ? facesRight : !facesRight) : false, view: v, h: p.height, base: p.base || 0 };
      }
      let rel = az - A.heading; rel = Math.atan2(Math.sin(rel), Math.cos(rel));
      if (Math.abs(rel) < 0.85) return { key: views.front, flip: false, view: 'front' };
      if (Math.abs(rel) > 2.3) return { key: views.back, flip: false, view: 'back' };
      return { key: views.side, flip: views.sideFacesLeft ? facesRight : !facesRight, view: 'side' };
    };
    A.posePick = pick;
    /** 絵の差しかえ。mode: 'cut'（すぐ）, 'flip'（前の絵が倒れて、次が起きる） */
    A.swap = (mode = 'cut') => {
      const p = pick(), c = get(p.key, p.flip, p.h || height, p.base || 0);
      if (A.shown === c) return;
      const old = A.shown;
      A.shown = c;
      c.h.group.visible = !A.hidden;
      if (mode === 'flip' && old) { H.fold(old.h, false); setTimeoutFlap(old); H.fold(c.h, true, 0.12); }
      else { if (old) old.h.group.visible = false; c.h.reset(A.opened ? 1 : 0); }
    };
    const pending = [];
    const setTimeoutFlap = (old) => pending.push({ card: old, left: 0.8 });
    A.rise = (delay = 0) => { A.opened = true; if (!A.shown) A.swap('cut'); A.shown.h.reset(0); H.fold(A.shown.h, true, delay); };
    A.stand = () => { A.opened = true; if (!A.shown) A.swap('cut'); A.shown.h.reset(1); };
    A.fall = () => { if (A.shown) H.fold(A.shown.h, false); };
    A.hide = (on = true) => { A.hidden = on; if (A.shown) A.shown.h.group.visible = !on; };
    A.update = (t, dt) => {
      for (let i = pending.length - 1; i >= 0; i--) { pending[i].left -= dt; if (pending[i].left <= 0) { if (pending[i].card !== A.shown) pending[i].card.h.group.visible = false; pending.splice(i, 1); } }
      if (A.path) {        // [[t, x, z], ...]：区間ごとになめらかに。動いている間ははずむ
        const P = A.path; let moving = false;
        if (t <= P[0][0]) { A.x = P[0][1]; A.z = P[0][2]; }
        else if (t >= P[P.length - 1][0]) { A.x = P[P.length - 1][1]; A.z = P[P.length - 1][2]; }
        else for (let i = 0; i < P.length - 1; i++) if (t >= P[i][0] && t < P[i + 1][0]) {
          const u = ease((t - P[i][0]) / (P[i + 1][0] - P[i][0]));
          A.x = P[i][1] + (P[i + 1][1] - P[i][1]) * u; A.z = P[i][2] + (P[i + 1][2] - P[i][2]) * u; moving = Math.hypot(P[i + 1][1] - P[i][1], P[i + 1][2] - P[i][2]) > 0.05;
          if (moving && A.autoHeading !== false) A.heading = Math.atan2(P[i + 1][1] - P[i][1], P[i + 1][2] - P[i][2]);
        }
        A.bob = moving ? 1 : Math.max(0, A.bob - dt * 4);
      }
      const want = pick();
      if (A.shown && (A.shown !== cards[want.key + (want.flip ? '|f' : '')])) A.swap('cut');
      const L = A.lean.step(dt), K2 = A.sink.step(dt);
      for (const c of Object.values(cards)) {
        c.h.group.position.set(A.x, 0, A.z);
        c.h.group.rotation.y = Math.atan2(cams.pos[0] - A.x, cams.pos[2] - A.z);
      }
      if (A.shown) {
        const s = A.shown, pk = pick();
        const facing = pk.view === 'side' ? ((pk.key === views.side && views.sideFacesLeft ? pk.flip : !pk.flip) ? 1 : -1) : 0;
        // 横向き：絵の面の中で前へ傾く。正面・うしろ：折り目の向き（カメラの方／奥）へ傾く
        s.h.sway = pk.view === 'front' ? -L : pk.view === 'back' ? L : 0;
        s.tilt.rotation.z = -L * facing + A.roll + Math.sin(t * 9) * 0.035 * A.bob;
        s.tilt.position.y = -K2 + Math.abs(Math.sin(t * 9)) * 0.07 * A.bob;
      }
    };
    return A;
  }
  // 水無瀬のポーズの絵（ref/anime/poses の 01〜16）：view＝どこから見た絵か。高さは絵の px から（立ち姿 1185px ＝ 3.6）、
  // 胸から上の絵は頭の大きさを立ち姿にそろえ、胸の高さ（base）に置く
  const MP = {};
  const VIEW = { M01: 'back', M02: 'side', M03: 'side', M04: 'front', M05: 'back', M06: 'side', M07: 'side', M08: 'back', M09: 'front', M10: 'front',
    M11: 'side', M12: 'front', M13: 'front', M14: 'front', M15: 'front', M16: 'front' };
  const BUST = { M11: 1.28, M12: 1.3, M15: 2.36, M16: 1.14 };
  const FIX = {};      // 高さを決めて置く全身の絵
  // 汎用ポーズ M17〜M112（MINASE_PROMPTS.md の表1〜6）：横向きは右向き、うしろ向きはこの番号
  const SIDE = [19, 23, 25, 31, 82, 88, 89, 94, 98, 103, 107, 108], BACK = [20, 21, 24, 28];
  for (let i = 17; i <= 112; i++) { const k = `M${i}`; if (!IM[k]) continue; VIEW[k] = SIDE.includes(i) ? 'side' : BACK.includes(i) ? 'back' : 'front'; if (i >= 49 && i <= 64) BUST[k] = 1.32; }
  for (const k of ['T01', 'T02', 'T03']) if (IM[k]) { VIEW[k] = 'front'; BUST[k] = 2.0; }      // 冒頭タイトル用：腰から上の大きな絵
  // MM-002 の絵：A1〜A9＝腰から上（A1 は右向きの横顔）、B1〜B9＝全身（B3 は右へ歩く横向き）。B は 416px ＝ 立ち姿 3.6
  for (let i = 1; i <= 9; i++) {
    const a = `A${i}`, b = `B${i}`;
    if (IM[a]) { VIEW[a] = i === 1 ? 'side' : 'front'; BUST[a] = 2.0; }
    if (IM[b]) { VIEW[b] = i === 3 ? 'side' : 'front'; FIX[b] = 3.6 * IM[b].naturalHeight / 416; }
  }
  // MM-003 の絵：C1〜C9＝腰から上（MINASE_PROMPTS の表C）、D1〜D9＝全身（表D、D3 は右へ歩く横向き）。D は 428px ＝ 立ち姿 3.6
  for (let i = 1; i <= 9; i++) {
    const c = `C${i}`, d = `D${i}`;
    if (IM[c]) { VIEW[c] = 'front'; BUST[c] = 2.0; }
    if (IM[d]) { VIEW[d] = i === 3 ? 'side' : 'front'; FIX[d] = 3.6 * IM[d].naturalHeight / 428; }
  }
  // MM-004 の絵：G1〜G9＝腰から上（表G）、H1〜H9＝全身（表H、H6 は右へ歩く横向き）。H は 404px ＝ 立ち姿 3.6
  for (let i = 1; i <= 9; i++) {
    const g = `G${i}`, h = `H${i}`;
    if (IM[g]) { VIEW[g] = 'front'; BUST[g] = 2.0; }
    if (IM[h]) { VIEW[h] = i === 6 ? 'side' : 'front'; FIX[h] = 3.6 * IM[h].naturalHeight / 404; }
  }
  // MM-005 の絵：I1〜I9＝腰から上（表I）、J1〜J9＝全身（表J、J1・J2・J5・J6 は右へ向かう横向き）。J は 402px ＝ 立ち姿 3.6
  for (let i = 1; i <= 9; i++) {
    const a = `I${i}`, b = `J${i}`;
    if (IM[a]) { VIEW[a] = 'front'; BUST[a] = 2.0; }
    if (IM[b]) { VIEW[b] = [1, 2, 5, 6].includes(i) ? 'side' : 'front'; FIX[b] = 3.6 * IM[b].naturalHeight / 402; }
  }
  for (const [k, v] of Object.entries(VIEW)) {
    const hpx = IM[k].naturalHeight, h = BUST[k] || FIX[k] || 3.6 * hpx / 1185;
    MP[k] = { key: k, view: v, facesLeft: k === 'M11', height: h, base: BUST[k] ? 3.6 - h : 0 };
  }
  const minase = (at, heading = Math.PI) => actor({ height: 3.6, views: { front: 'minase_front', back: 'minase_back', side: 'minase_side', sideFacesLeft: true }, poses: MP, at, heading });
  const man = (at, heading = Math.PI) => actor({ height: 3.95, views: { front: 'man_walk', back: 'man_walk', side: 'man_stand' },
    poses: { push: { key: 'man_push', flip: false }, pushL: { key: 'man_push', flip: true }, seat: { key: 'man_stand' }, follow: { key: 'man_sidewalk' } }, at, heading });

  /** カメラ：cam(t) → { tgt, pos, focus }。人物の絵の向きもこのカメラで決まる。 */
  let camFn = null;
  function useCamera(cam) {
    camFn = cam;
    H.setCameraController((t, dt, ctx) => {
      const c = cam(t);
      cams.pos = c.pos;
      ctx.target.set(...c.tgt); ctx.camera.position.set(...c.pos); ctx.camera.lookAt(ctx.target);
      const fov = c.fov || ctx.frame.fovY;                 // アップは遠くから望遠で（カメラの手前 5 単位は写らない）
      if (Math.abs(ctx.camera.fov - fov) > 1e-4) { ctx.camera.fov = fov; ctx.camera.updateProjectionMatrix(); }
      if (c.focus) ctx.setFocus(...c.focus);
      ctx.fitShadow(ctx.lights, ctx.target);
    });
    cams.pos = cam(0).pos;
  }
  return { H, K, actor, minase, man, useCamera, dress, cols, cams, get bench() { return bench; }, get pigeons() { return pigeons; }, get people() { return people; }, get cam() { return camFn; } };
}
