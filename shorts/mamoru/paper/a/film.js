/*
 A案の台本（場面ごと）。?scene=s01_open のように選ぶ。紙の駅は world.js。
 人物は紙芝居：絵は三面図（正面・横・うしろ）と男の影絵だけ。動きは「起きる・倒れる・差しかえ・傾く・はずむ・沈む・すべる」。
*/
import * as THREE from 'three';
import { buildWorld, S, WALL_Z, ease, polar } from './world.js';
import { imageCard } from 'papercraft/lib/paperkit-3d.js';
import * as P2 from 'papercraft/lib/paperkit-2d.js';

const Q = new URLSearchParams(location.search);
const SCENE = Q.get('scene') || 's01_open';
const TM = (await (await fetch('./timing.json')).json())[SCENE];
const cap = (k) => TM.caps[k][0];
const DUR = TM.nf / 30;
const W0 = [2.0 * S, 1.25 * S];                      // 水無瀬のいつもの立ち位置（黄色いブロックのすぐうしろ）
const M0 = [0.2 * S, 3.2 * S], M1 = [1.35 * S, 2.15 * S];
const FACE_TRACK = Math.PI;                          // 線路の方を向く

const lerp3 = (a, b, u) => a.map((v, i) => v + (b[i] - v) * u);
/** shots: [{ from, cam(u, t) }]：ショットごとのカメラ（u はショットの中の 0..1） */
const shots = (list) => (t) => {
  let k = 0; for (let i = 0; i < list.length; i++) if (t >= list[i].from - 1e-6) k = i;
  const s = list[k], to = k + 1 < list.length ? list[k + 1].from : DUR;
  return s.cam(ease((t - s.from) / Math.max(0.01, to - s.from)), t);
};
const V = (tgt, az, pitch, dist, focus) => ({ tgt, pos: polar(tgt, az, pitch, dist), focus: focus || tgt });
/** 胸から上の絵のアップ：絵の下のふちが画面の外に出る距離で、ほぼ水平に */
const DEG = 180 / Math.PI;
/** 望遠で枠どり：y＝画面の中心の高さ、span＝画面の縦に入る高さ（単位）。遠くから狭い画角で撮る（ニアの 5 より手前に物を置かない） */
const Z = (x, z, az, pitch, dist, y, span) => ({ ...V([x, y, z], az, pitch, dist, [x, y, z]), fov: 2 * Math.atan(span * 1.15 / 2 / dist) * DEG });
/** 引きから寄る：a, b＝[x, z, y, span]。span は等比で縮める（ズームの速さが一定に見える） */
const PUSH = (az, pitch, dist, a, b, pitchB = pitch) => (u) => Z(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, az, pitch + (pitchB - pitch) * u, dist, a[2] + (b[2] - a[2]) * u, a[3] * Math.pow(b[3] / a[3], u));
const CU = (x, z, az, y = 3.0, span = 1.2) => ({ ...V([x, y, z], az, 3, 9, [x, y, z]), fov: 2 * Math.atan(span * 1.15 / 2 / 9) * 180 / Math.PI });

const SC = {
  // ---- 1 つかみ：うしろから近づく男 → 横から、腕が上がり「でも」で押す ----
  async s01_open() {
    // 水無瀬のうしろに並ぶ乗客（電車を待つ列）
    const line = [0, 1, 2, 3, 4].map((k) => [W0[0] + 0.4 + (k % 2 ? 0.12 : -0.1), W0[1] + 3.3 + k * 1.2, 0, true, 1.3]);
    const w = await buildWorld({ people: [...line, [16, 4.0], [-12, 5.0]] });
    const mi = w.minase(W0, FACE_TRACK), m = w.man(M0);
    m.path = [[0, ...M0], [1.55, ...M1]];
    w.useCamera(shots([
      { from: 0, cam: PUSH(1.42, 4, 12, [W0[0], W0[1], 3.15, 1.75], [W0[0], W0[1], 3.0, 2.0]) },
      // 「後ろに並んでいるのは」：横顔から引いて、うしろに並ぶ列を見せる
      { from: 0.45, cam: PUSH(1.42, 4, 14, [W0[0], W0[1], 3.0, 2.0], [W0[0], W0[1] + 2.7, 2.0, 12], 12) },
      { from: 1.5, cam: (u) => { const tgt = [3.4 + 0.3 * u, 2.0, 3.6 - 0.3 * u]; return V(tgt, 1.42 - 0.06 * u, 30, 19 - 2 * u, [W0[0], 1.8, W0[1]]); } },
    ]));
    return { w, start: () => { mi.pose = 'M02'; mi.stand(); m.stand(); },
      cues: [[1.6, () => { m.heading = Math.atan2(W0[0] - M1[0], W0[1] - M1[1]); }],
             [2.05, () => { m.pose = 'push'; m.swap('flip'); }],
             [2.807, () => { mi.pose = 'M03'; mi.swap('cut'); mi.lean.set(0.1); m.lean.set(0.12); }]], actors: [mi, m] };
  },
  // ---- 2 押されたあと：線路側の低い所から、ふちで前へ傾く → 電車の光 → 男が背を向ける → 顔のアップ（光が強く） ----
  async s02_push() {
    const w = await buildWorld({ tunnel: false, backWall: true });
    const at = [W0[0], W0[1] + 0.36 * S];
    const mi = w.minase([at[0], at[1] - 0.6], FACE_TRACK), m = w.man([M1[0], M1[1] + 0.3]);
    m.heading = Math.atan2(at[0] - M1[0], at[1] - M1[1]);
    m.path = [[3.6, M1[0], M1[1] + 0.3], [6.3, M1[0] - 9, M1[1] + 6]];
    m.autoHeading = true;
    w.useCamera(shots([
      { from: 0, cam: (u) => V([at[0], 1.6, at[1] - 1.2], Math.PI - 0.35 + 0.1 * u, 16, 15 - 2 * u, [at[0], 1.6, at[1] - 0.6]) },
      { from: 1.9, cam: (u) => V([at[0] - 2, 2.0, at[1] - 1.4], -1.65 + 0.1 * u, 20, 20 - 2 * u, [at[0], 1.7, at[1] - 0.6]) },
      { from: 3.6, cam: (u) => V([M1[0] - 2, 2.0, M1[1] + 1.5], 1.2 - 0.1 * u, 30, 22, [M1[0], 1.8, M1[1]]) },
      { from: 4.8, cam: (u) => V([at[0], 3.0, at[1] - 0.6], Math.PI - 0.05, 6, 9 - 1.5 * u, [at[0], 3.0, at[1] - 0.6]) },
    ]));
    return { w, start: () => { mi.pose = 'M04'; mi.stand(); m.stand(); mi.lean.reset(0.12); m.pose = 'push'; m.swap('cut'); },
      cues: [[1.9, () => { mi.pose = 'M03'; mi.swap('cut'); mi.lean.reset(0.06); }], [3.65, () => { m.pose = null; m.swap('flip'); }], [4.8, () => { mi.pose = 'M04'; mi.swap('cut'); mi.lean.reset(0.1); }]],
      actors: [mi, m] };
  },
  // ---- 4 男がホームドアのないホームを、左右を見ながら歩く。カメラは前から下がる ----
  async s04_choose() {
    const w = await buildWorld({ pigeons: [[-14, 3.0], [-15.2, 3.7], [6, 3.2]] });
    const z = 3.0, m = w.man([12, z]);
    m.path = [[0, 12, z], [DUR, -6, z]];
    w.useCamera((t) => { const u = ease(t / DUR); const x = 12 - 18 * u; return V([x - 2, 2.0, z], -1.45, 32, 22 + 3 * u, [x, 1.9, z]); });
    return { w, start: () => { m.stand(); }, step: (t) => { m.roll = Math.sin(t * 2.4) * 0.06; }, actors: [m] };
  },
  // ---- 4b 別の駅（緑）：男がホームのふちを見下ろす → 背を向けて去る ----
  async s04b_other() {
    const w = await buildWorld({ colors: { tunnel: '#3f7a52', tunnelB: '#2f6040', band: '#3a8a4a', col: '#c9b48a' }, pigeons: [[-6, 3.0]], people: [[-20, 5.0], [24, 6.0]] });
    const p = [2, 1.0], m = w.man(p, FACE_TRACK);
    m.path = [[2.3, ...p], [3.47, p[0] - 3, p[1] + 4]];
    w.useCamera((t) => V([p[0], 2.0, p[1] + 1], 1.35, 30, 20 - 2 * ease(t / DUR), [p[0], 1.9, p[1]]));
    return { w, start: () => { m.stand(); m.lean.reset(0); }, cues: [[0.6, () => m.lean.set(0.18)], [2.2, () => { m.lean.set(0); }]], actors: [m] };
  },
  // ---- 5 ホームドアのある駅：閉まったドアの前で待つ。男が近づくが、手を下ろして離れる ----
  async s05_door() {
    const w = await buildWorld({ doors: true, pigeons: [[-8, 3.2]] });
    const at = [W0[0], 2.6], mi = w.minase(at, FACE_TRACK), m = w.man([at[0] + 6, at[1] + 5]);
    mi.pose = 'M05';
    m.path = [[0, at[0] + 6, at[1] + 5], [1.4, at[0] + 1.5, at[1] + 1.9], [2.2, at[0] + 1.5, at[1] + 1.9], [DUR, at[0] + 8, at[1] + 6]];
    w.useCamera((t) => PUSH(-0.5, 22, 22, [at[0] + 0.6, at[1] + 1.4, 2.2, 11], [at[0] + 0.2, at[1] + 0.3, 2.6, 5.0])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); m.stand(); }, cues: [[1.45, () => { m.pose = 'push'; m.swap('flip'); }], [2.1, () => { m.pose = null; m.swap('flip'); }]], actors: [mi, m] };
  },
  // ---- 6 真上に近い所から：黄色いブロックの前から、2歩うしろへ ----
  async s06_twostep() {
    const w = await buildWorld();
    const x = W0[0], z0 = 2.7, z1 = z0 + 1.3, z2 = z0 + 2.6, mi = w.minase([x, z0], FACE_TRACK);
    mi.pose = 'M05';
    mi.autoHeading = false;
    const t1 = cap(4) + 0.1, t2 = t1 + 0.6;
    mi.path = [[t1 - 0.35, x, z0], [t1, x, z1], [t2 - 0.35, x, z1], [t2, x, z2]];
    w.useCamera((t) => PUSH(0.2, 58, 22, [x, z0 + 0.6, 2.0, 13], [x, z2 - 0.2, 2.4, 7.5])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi], markers: { step1: [x, 0, z1], step2: [x, 0, z2], yellow: [x, 0, 2.0] } };
  },
  // ---- 7 真横から：うしろから押されて1歩よろけるが、ホームの上で止まる（赤い矢印） ----
  async s07_stagger() {
    const w = await buildWorld();
    const at = [W0[0], 4.9], mi = w.minase(at, FACE_TRACK), m = w.man([at[0], at[1] + 2.2], FACE_TRACK);
    mi.autoHeading = false;
    const tp = cap(1);
    mi.path = [[tp, ...at], [tp + 0.45, at[0], at[1] - 1.1]];
    const arrow = redArrow(w, [at[0], at[1] + 1.0]);
    w.useCamera((t) => PUSH(1.5, 16, 22, [at[0], at[1] + 0.4, 2.0, 9], [at[0], at[1] + 0.2, 2.2, 6.4])(ease(t / DUR)));
    return { w, start: () => { mi.pose = 'M02'; mi.stand(); m.stand(); arrow.reset(0); },
      cues: [[tp - 0.5, () => { m.pose = 'push'; m.swap('flip'); }], [tp, () => { mi.pose = 'M06'; mi.swap('cut'); mi.lean.set(0.12); w.H.fold(arrow, true); }],
             [tp + 0.6, () => { mi.lean.set(0); mi.pose = 'M07'; mi.swap('flip'); }], [tp + 1.2, () => { m.pose = null; m.swap('flip'); }]], actors: [mi, m] };
  },
  // ---- 8 混んだホーム：うしろにすき間なく人が並ぶ（黒い男もまぎれる） ----
  async s08_crowd() {
    const line = [0, 1, 2, 3, 4, 5].map((k) => [W0[0] + (k % 2 ? 0.12 : -0.1), W0[1] + 2.4 + k * 1.15]);   // 先頭の水無瀬、男、そのうしろに1列
    const w = await buildWorld({ people: [...line.map(([x, z]) => [x, z]), [16, 4.0], [21, 5.0], [-9, 4.0]], pigeons: [[-14, 3]] });
    const mi = w.minase(W0, FACE_TRACK), m = w.man([W0[0], W0[1] + 1.2], FACE_TRACK);
    mi.pose = 'M08';
    w.useCamera((t) => PUSH(-1.5, 12, 24, [W0[0], W0[1] + 3.2, 2.0, 11], [W0[0], W0[1] + 0.3, 2.8, 3.2])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); m.stand(); }, actors: [mi, m] };
  },
  // ---- 9 壁ぎわのベンチに座って待つ（ベンチのうしろに沈む＝座る） ----
  async s09_bench() {
    const bx = W0[0] + 4;
    const w = await buildWorld({ bench: bx, pigeons: [[bx - 6, 6.0], [bx + 5, 7.0]], tunnel: false, backWall: true });
    const at = [bx, WALL_Z - 2.05], mi = w.minase(at, FACE_TRACK);
    w.useCamera((t) => PUSH(Math.PI - 0.22, 14, 22, [bx, at[1], 2.2, 9.5], [bx, at[1], 1.6, 3.8])(ease(t / DUR)));
    return { w, start: () => { mi.pose = 'M10'; mi.stand(); }, cues: [[cap(2) - 0.25, () => { mi.pose = 'M09'; mi.swap('flip'); }]], actors: [mi] };
  },
  // ---- 9b 座れない時は壁ぎわに立つ：背中は壁、男は前を通りすぎるしかない ----
  async s10_wall() {
    const w = await buildWorld({ pigeons: [[-2, 3.0]], tunnel: false, backWall: true });
    const at = [W0[0], WALL_Z - 0.7], mi = w.minase(at, FACE_TRACK), m = w.man([at[0] + 14, at[1] - 3.6]);
    mi.pose = 'M10';
    m.path = [[1.6, at[0] + 14, at[1] - 3.6], [DUR, at[0] - 14, at[1] - 3.6]];
    w.useCamera((t) => PUSH(Math.PI - 0.3, 16, 26, [at[0], at[1] - 1.5, 2.2, 12], [at[0], at[1] - 0.6, 2.4, 6.2])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); m.stand(); }, actors: [mi, m], markers: { back: [at[0], 1.8, at[1] + 0.3] } };
  },
  // ---- イヤホンを片方はずす：横顔のアップ → うしろの足音にふり返る ----
  async s10b_ear() {
    const w = await buildWorld({ people: [[-30, 5]] });
    const mi = w.minase(W0, FACE_TRACK), m = w.man([W0[0] - 16, W0[1] + 5]);
    m.path = [[0, W0[0] - 16, W0[1] + 5], [DUR, W0[0] - 6, W0[1] + 5]];
    w.useCamera(shots([
      { from: 0, cam: (u) => CU(W0[0], W0[1], 1.45 + 0.08 * u, 3.0, 1.22 - 0.05 * u) },
      { from: 1.0, cam: (u) => CU(W0[0], W0[1], Math.PI - 0.3 + 0.06 * u, 3.0, 1.22) },
      { from: 2.0, cam: (u) => CU(W0[0], W0[1], 1.5 - 0.06 * u, 3.0, 1.2 - 0.05 * u) },
    ]));
    return { w, start: () => { mi.pose = 'M11'; mi.stand(); m.stand(); },
      cues: [[1.0, () => { mi.pose = 'M12'; mi.swap('cut'); }], [2.0, () => { mi.pose = 'M11'; mi.swap('cut'); }]], actors: [mi, m] };
  },
  // ---- ずっと近くに立つ人がいたら、だまって場所をかえる ----
  async s10c_move() {
    const w = await buildWorld();
    const mi = w.minase(W0, FACE_TRACK), m = w.man([W0[0] - 1.3, W0[1] + 1.0], FACE_TRACK);
    const dest = [-4.4 + 0.4, 6.05 - 1.6];
    mi.path = [[cap(4) - 0.1, ...W0], [DUR, ...dest]];
    const t0 = cap(4) - 0.1;
    const a = PUSH(0.5, 10, 22, [W0[0] - 0.6, W0[1] + 0.5, 2.2, 7.5], [W0[0], W0[1], 2.9, 2.8]);
    w.useCamera((t) => { if (t < t0) return a(ease(t / t0)); const u = ease((t - t0) / (DUR - t0)); const x = W0[0] + (dest[0] - W0[0]) * u, z = W0[1] + (dest[1] - W0[1]) * u; return V([x, 2.0, z + 0.6], 0.5, 30, 20, [x, 1.8, z]); });
    return { w, start: () => { mi.pose = 'M13'; mi.stand(); m.stand(); }, cues: [[cap(4) - 0.15, () => { mi.pose = 'M14'; mi.swap('flip'); }]], actors: [mi, m] };
  },
  // ---- もし落ちたら：線路の高さから、ホームの下のすき間へ体を入れる → 柱の非常停止ボタンを押す ----
  async s11_fall() {
    const w = await buildWorld({ button: -4.4, people: [[-7.5, 4.0]] });
    const mi = w.minase([W0[0], -3.2], 0);
    mi.autoHeading = false;
    mi.path = [[cap(2) - 0.2, W0[0], -3.2], [cap(5) + 0.2, W0[0], -0.7]];
    w.useCamera(shots([
      { from: 0, cam: (u) => V([W0[0], 0.2, -2.0], -0.1, 72, 15 - 1.5 * u, [W0[0], 0.2, -2.0]) },
      { from: cap(6) - 0.1, cam: (u) => V([-4.4, 3.4, 5.3], -0.35, 18, 11 - 1.5 * u, [-4.4, 3.3, 5.3]) },
    ]));
    return { w, start: () => { mi.pose = 'M04'; mi.stand(); mi.shown.h.reset(0); },
      cues: [[cap(7), () => { const btn = w.cols.find((c) => Math.abs(c.x + 4.4) < 0.2); btn && btn.group.traverse((o) => o.userData.setGlow?.(2.4)); }]], actors: [mi] };
  },
  // ---- しめ：スマホをしまって顔を上げ、まわりを見る → 正面の顔のアップ ----
  async s12_face() {
    const w = await buildWorld({ tunnel: false, backWall: true });
    const mi = w.minase(W0, FACE_TRACK);
    w.useCamera(shots([
      { from: 0, cam: (u) => CU(W0[0], W0[1], Math.PI - 0.25 + 0.12 * u, 2.55, 2.4 - 0.12 * u) },
      { from: 1.9, cam: (u) => CU(W0[0], W0[1], Math.PI, 3.1, 1.25 - 0.08 * u) },
    ]));
    return { w, start: () => { mi.pose = 'M15'; mi.stand(); }, cues: [[1.9, () => { mi.pose = 'M16'; mi.swap('cut'); }]], step: (t) => { mi.roll = t < 1.9 ? Math.sin(t * 3.2) * 0.03 : 0; }, actors: [mi] };
  },
  // ---- 最後：最初の画へ（男が歩いて来て、最初のカメラで終わる） ----
  async s13_loop() {
    const w = await buildWorld();
    const mi = w.minase(W0, FACE_TRACK);
    mi.pose = 'M02';
    const st = [M0[0] - 2.4 * 2.2 * 0.5, M0[1] + 2.4 * 2.2 * 0.85], m = w.man(st);
    m.path = [[0, ...st], [DUR, ...M0]];
    w.useCamera((t) => PUSH(1.42, 28, 12, [3.2, 4.4, 1.9, 10], [W0[0], W0[1], 3.15, 1.75], 4)(ease(t / DUR)));
    return { w, start: () => { mi.stand(); m.stand(); }, actors: [mi, m] };
  },
};

/** 押す力の赤い矢印（紙）：床から起き上がる */
function redArrow(w, at) {
  const pts = [[-1.4, 0.2], [0.3, 0.2], [0.3, 0], [1.4, 0.6], [0.3, 1.2], [0.3, 1.0], [-1.4, 1.0]];
  const paint = (P) => { P.gradient('#e3473a', '#b8281e', 0); P.felt(0.6); P.innerShade('#5a1008', { alpha: 0.3 }); };
  const h = w.H.popup(pts, paint, { x: at[0], z: at[1], yaw: Math.PI / 2 });
  return h;
}
/** イヤホン（白い小さな紙）：耳から外れて落ちる */
function earbud(w, mi) {
  const g = new THREE.Mesh(new THREE.SphereGeometry(0.11, 12, 8), new THREE.MeshLambertMaterial({ color: '#f6f2ea' }));
  g.castShadow = true; w.H.scene.add(g);
  let t0 = null, v = [0, 0, 0];
  return {
    pop() { t0 = 0; v = [0.6, 1.6, 0.3]; },
    update(t, dt) {
      const base = [mi.x - 0.15, 3.05, mi.z - 0.05];
      if (t0 === null) { g.position.set(...base); return; }
      t0 += dt; v[1] -= 9.8 * dt * 1.6;
      g.position.x += v[0] * dt * 2; g.position.y = Math.max(0.1, g.position.y + v[1] * dt * 2); g.position.z += v[2] * dt * 2;
    },
  };
}

const sc = await SC[SCENE]();
const { w } = sc;
const H = w.H;
{   // カメラから人物（頭・胸・ひざ）への線を場面じゅう集め、それをさえぎる小物・柱は置かない
  const posAt = (a, t) => {
    const P = a.path; if (!P) return [a.x, a.z];
    if (t <= P[0][0]) return [P[0][1], P[0][2]];
    if (t >= P[P.length - 1][0]) return [P[P.length - 1][1], P[P.length - 1][2]];
    for (let i = 0; i < P.length - 1; i++) if (t >= P[i][0] && t < P[i + 1][0]) { const u = ease((t - P[i][0]) / (P[i + 1][0] - P[i][0])); return [P[i][1] + (P[i + 1][1] - P[i][1]) * u, P[i][2] + (P[i + 1][2] - P[i][2]) * u]; }
    return [a.x, a.z];
  };
  const rays = [], keep = [];
  for (let t = 0; t <= DUR + 1e-6; t += 0.1) {
    const C = w.cam(t).pos;
    for (const a of sc.actors) { const [x, z] = posAt(a, t); for (const y of [0.6, 1.8, 3.2]) rays.push([C, [x, y, z]]); keep.push([x, z, 1.2]); }
  }
  w.dress(rays, keep);
}
H.cue(0, () => {
  H.hinges.forEach((h) => h.reset(1));     // 最初の場面だけ平らから起きる。ほかは起きた世界から
  sc.start();
});
for (const [t, fn] of (sc.cues || [])) H.cue(t, fn);
H.onStep((t, dt) => {
  sc.step?.(t, dt);
  for (const a of sc.actors) a.update(t, dt);
});
H.start();
// 書き出し用：画面上の目印（compose の「1歩」「2歩」など）。540x960 の画面の px で返す
window.__markers = () => {
  const out = {};
  for (const [k, p] of Object.entries(sc.markers || {})) {
    const v = new THREE.Vector3(...p).project(H.camera);
    out[k] = [+(((v.x + 1) / 2) * 540).toFixed(1), +(((1 - v.y) / 2) * 960).toFixed(1), +v.z.toFixed(2)];
  }
  return out;
};
window.__sceneNF = TM.nf;
