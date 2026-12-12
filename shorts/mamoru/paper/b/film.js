/*
 MM-005「もしも別班に尾行されたら」の場面（3話 v10 の型）。ドラマの人物・絵は使わない。紙の町・お店・交番は ../a/ を再利用。
 性的な被害の場面は描かない。スマホの画面（着信・ビデオ通話・LINE・#9110 など）は合成で左に、水無瀬は右に。
 いまは手元のポーズ（M・A・B）で仮に作る。表C・表Dが届いたら差しかえる。
*/
import * as THREE from 'three';
import { buildWorld, ease, polar } from '../a/world.js';
import * as TW from '../a/town.js';
import * as RM from '../a/room.js';

const Q = new URLSearchParams(location.search);
const SCENE = Q.get('scene') || 's01_open';
const TM = (await (await fetch('./timing.json')).json())[SCENE];
const cap = (k) => TM.caps[k][0];
const DUR = TM.nf / 30;
const { ROAD, WALK, FACADE } = TW;

const shots = (list) => (t) => {
  let k = 0; for (let i = 0; i < list.length; i++) if (t >= list[i].from - 1e-6) k = i;
  const s = list[k], to = k + 1 < list.length ? list[k + 1].from : DUR;
  return s.cam(ease((t - s.from) / Math.max(0.01, to - s.from)), t);
};
const V = (tgt, az, pitch, dist, focus) => ({ tgt, pos: polar(tgt, az, pitch, dist), focus: focus || tgt });
const DEG = 180 / Math.PI;
const Z = (x, z, az, pitch, dist, y, span) => ({ ...V([x, y, z], az, pitch, dist, [x, y, z]), fov: 2 * Math.atan(span * 1.15 / 2 / dist) * DEG });
const lerp = (a, b, u) => a + (b - a) * u;
/** 引きから寄る（または寄りから引く）：a, b＝[x, z, y, span] */
const PUSH = (az, pitch, dist, a, b, pitchB = pitch) => (u) => Z(lerp(a[0], b[0], u), lerp(a[1], b[1], u), az, lerp(pitch, pitchB, u), dist, lerp(a[2], b[2], u), a[3] * Math.pow(b[3] / a[3], u));

const IN_CAR = 0.42;         // 車の中の胸から上の絵を、座った高さまで下げる
const MAN_SEAT = 1.15;       // 影の男も座った高さに
const town = (o = {}) => buildWorld({ town: true, tunnel: false, poses: o.poses || [], store: o.store, koban: o.koban, bank: o.bank, people: o.people || [] });
const room = (o = {}) => buildWorld({ room: true, tunnel: false, poses: o.poses || [], people: o.people || [] });
const HW = (span) => span * 1.15 * 9 / 16 / 2;              // 画面の横はばの半分（単位）
/** 右よせの画：水無瀬を画面の右（3/4）に置き、左をスマホの画面（合成）にあける */
const RIGHT = (x, z, az, pitch, dist, y, span) => Z(x - 0.5 * HW(span), z, az, pitch, dist, y, span);
const CU = (x, z, y = 3.15, span = 2.45) => Z(x, z, 0, 3, 18, y, span);     // 腰から上・胸から上の寄り（切り口を見せない）
const MX = 2.4, MZ = -0.6;                                   // 部屋で水無瀬が立つ所（ラグの右）
/** 車の位置：止まっている所から、ゆっくり走る・止まる。[[t, x], ...] */
const drive = (pts) => (t) => {
  if (t <= pts[0][0]) return pts[0][1];
  for (let i = 0; i < pts.length - 1; i++) if (t < pts[i + 1][0]) { const u = (t - pts[i][0]) / (pts[i + 1][0] - pts[i][0]); return lerp(pts[i][1], pts[i + 1][1], i === pts.length - 2 ? ease(u) * 0.5 + u * 0.5 : u); }
  return pts[pts.length - 1][1];
};

/** 黒いコートの男（影）：path でうしろをつけてくる */
const follower = (w, at) => { const m = w.man(at, Math.PI / 2); m.pose = 'follow'; return m; };    // 腕を下ろした横向きの影（つかむ形に見えないように）

const SC = {
  // ---- 0 つかみ：うしろをふり返る（G4 の寄り；表I が届いたら I1） ----
  async s00_hook() {
    const w = await town({ poses: ['I1'], people: [[-12, -6.0]] });
    const m = follower(w, [-6.5, WALK - 0.6]);
    const mi = w.minase([1.0, WALK + 0.6], 0); mi.pose = 'I1';
    w.useCamera((t) => CU(1.0, WALK + 0.6, 3.15, lerp(2.75, 2.35, ease(t / DUR))));
    return { w, start: () => { mi.stand(); m.stand(); }, actors: [mi, m] };
  },
  // ---- 1 帰り道：水無瀬が歩く、うしろから男がついてくる ----
  async s01_open() {
    const w = await town({ poses: ['J1'], people: [[-20, -6.0], [24, -5.8]] });
    const mi = w.minase([-6, WALK], 0); mi.pose = 'J1';
    const m = follower(w, [-14, WALK - 0.4]);
    mi.path = [[0, -3, WALK], [DUR, 3, WALK]];
    m.path = [[0, -9, WALK - 0.4], [DUR, -3.2, WALK - 0.4]];
    w.useCamera((t) => { const u = ease(t / DUR); return Z(lerp(-5.5, 0.2, u), WALK, 0.1, 9, 30, 2.8, 13.5); });
    return { w, start: () => { mi.stand(); m.stand(); }, actors: [mi, m] };
  },
  // ---- 2 お店のガラス：立ち止まってガラスを見る（H1 仮→J3）、うしろの道に男 ----
  async s02_glass() {
    const w = await town({ poses: ['J3', 'I2'], store: 0, people: [[-14, -6.0]] });
    const mi = w.minase([1.2, FACADE + 3.4], 0); mi.pose = 'J3';
    const m = follower(w, [-4.6, FACADE + 4.6]);
    const tc = cap(2) - 0.1;
    w.useCamera(shots([
      { from: 0, cam: (u) => PUSH(0.08, 8, 28, [-1.0, FACADE + 4.0, 2.9, 12.5], [0.2, FACADE + 3.6, 2.8, 10])(u) },
      { from: tc, cam: (u) => CU(1.2, FACADE + 3.4, 3.15, 2.5 - 0.1 * u) },
    ]));
    return { w, start: () => { mi.stand(); m.stand(); }, actors: [mi, m], cues: [[tc, () => { mi.pose = 'I2'; mi.swap('cut'); }]] };
  },
  // ---- 2b 止まると、男も止まった ----
  async s02b_stop() {
    const w = await town({ poses: ['J3'], people: [[-20, -6.0]] });
    const mi = w.minase([0.6, WALK], 0); mi.pose = 'J3';
    const m = follower(w, [-6, WALK - 0.4]);
    m.path = [[0, -7.5, WALK - 0.4], [1.0, -5.2, WALK - 0.4], [DUR, -5.2, WALK - 0.4]];
    w.useCamera((t) => PUSH(0.12, 9, 30, [-2.5, WALK, 2.8, 13], [-2.0, WALK, 2.8, 11])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); m.stand(); }, actors: [mi, m] };
  },
  // ---- 3 もしも、相手がプロだったら（上から：町、水無瀬と男。作戦の書類は合成で） ----
  async s03_case() {
    const w = await town({ poses: ['J1'], people: [[-14, -5.8], [18, -6.2], [30, -5.4]] });
    const mi = w.minase([-12, WALK], 0); mi.pose = 'J1';
    const m = follower(w, [-20, WALK - 0.4]);
    mi.path = [[0, -12, WALK], [DUR, -2, WALK]];
    m.path = [[0, -20, WALK - 0.4], [DUR, -10, WALK - 0.4]];
    w.useCamera((t) => { const u = ease(t / DUR); return V([lerp(-12, -4, u), 1.5, -5], -0.3 + 0.25 * u, 40 - 6 * u, 46 - 10 * u, [lerp(-14, -6, u), 1.5, WALK]); });
    return { w, start: () => { mi.stand(); m.stand(); }, actors: [mi, m] };
  },
  // ---- 4 プロの尾行：人をかえ、距離をかえて（男が3人、入れかわる） ----
  async s04_after() {
    const w = await town({ poses: ['J1'], people: [] });
    const mi = w.minase([-6, WALK], 0); mi.pose = 'J1';
    const ms = [follower(w, [-16, WALK - 0.4]), follower(w, [-26, ROAD.near]), follower(w, [-30, WALK - 0.8])];
    mi.path = [[0, -6, WALK], [DUR, 6, WALK]];
    ms[0].path = [[0, -14, WALK - 0.4], [DUR * 0.45, -8, WALK - 0.4], [DUR * 0.6, -8, FACADE + 1.5]];
    ms[1].path = [[0, -22, ROAD.near], [DUR, -2, ROAD.near]];
    ms[2].path = [[0, -26, WALK - 0.8], [DUR * 0.4, -22, WALK - 0.8], [DUR, -4, WALK - 0.8]];
    w.useCamera((t) => { const u = ease(t / DUR); return V([lerp(-8, 0, u), 1.5, -3], 0.2, 30, 34, [lerp(-8, 0, u), 1.5, -3]); });
    return { w, start: () => { mi.stand(); ms.forEach((m) => m.stand()); }, actors: [mi, ...ms] };
  },
  // ---- 4b ふつうに走って逃げても、すぐ見つかる（走る H6 → 男が先回り） ----
  async s04b_real() {
    const w = await town({ poses: ['J2'], people: [[18, -6.0]] });
    const mi = w.minase([-6, WALK], 0); mi.pose = 'J2';
    const m1 = follower(w, [-12, WALK - 0.4]), m2 = follower(w, [6, FACADE + 4.2]);
    mi.path = [[0, -6, WALK], [DUR * 0.7, 2.5, WALK], [DUR, 2.8, WALK]];
    m1.path = [[0, -12, WALK - 0.4], [DUR, -3, WALK - 0.4]];
    m2.path = [[0, 9, FACADE + 4.2], [DUR * 0.7, 5.0, WALK - 0.6], [DUR, 4.6, WALK - 0.6]];
    w.useCamera((t) => Z(lerp(-3, 1.5, ease(t / DUR)), WALK, 0.08, 9, 30, 2.8, 14));
    return { w, start: () => { mi.stand(); m1.stand(); m2.stand(); }, actors: [mi, m1, m2] };
  },
  // ---- 6b 確認ルート：わざと遠回り（上から、ぐるっと回る道すじ。同じ男が2回出る） ----
  async s06b_route() {
    const w = await town({ poses: ['J1'], store: 10, people: [] });
    const mi = w.minase([-10, WALK], 0); mi.pose = 'J1';
    const m = follower(w, [-18, WALK - 0.4]);
    mi.path = [[0, -10, WALK], [DUR * 0.3, 0, WALK], [DUR * 0.5, 0, ROAD.near], [DUR * 0.7, -8, ROAD.near], [DUR, -8, WALK]];
    m.path = [[0, -18, WALK - 0.4], [DUR * 0.45, -2, WALK - 0.4], [DUR * 0.65, -2, ROAD.near - 0.4], [DUR, -6, ROAD.near - 0.4]];
    w.useCamera((t) => V([-4, 1.0, -0.5], 0.0, 50, 30, [-4, 1.0, -0.5]));
    return { w, start: () => { mi.stand(); m.stand(); }, actors: [mi, m] };
  },
  // ---- 6 ふり返るより、ガラスやミラーで（お店の前、H1 仮→J3） ----
  async s06_check() {
    const w = await town({ poses: ['J3'], store: 0 });
    const mi = w.minase([1.2, FACADE + 3.4], 0); mi.pose = 'J3';
    const m = follower(w, [-3.2, FACADE + 4.6]);
    w.useCamera((t) => RIGHT(1.2, FACADE + 3.4, 0.06, 8, 28, 2.8, 8.8 - 0.6 * ease(t / DUR)));
    return { w, start: () => { mi.stand(); m.stand(); }, actors: [mi, m] };
  },
  // ---- 7 角を2回曲がる（上から：水無瀬の道すじ、男がついてくる） ----
  async s07_turn() {
    const w = await town({ poses: ['J1'], people: [] });
    const mi = w.minase([-8, WALK], 0); mi.pose = 'J1';
    const m = follower(w, [-16, WALK]);
    mi.path = [[0, -8, WALK], [DUR * 0.35, 0, WALK], [DUR * 0.55, 0, ROAD.near], [DUR, 8, ROAD.near]];
    m.path = [[0, -16, WALK], [DUR * 0.55, -1, WALK], [DUR * 0.75, -1, ROAD.near], [DUR, 3, ROAD.near]];
    w.useCamera((t) => V([lerp(-4, 2, ease(t / DUR)), 1.0, -1], 0.0, 48, 26, [lerp(-4, 2, ease(t / DUR)), 1.0, -1]));
    return { w, start: () => { mi.stand(); m.stand(); }, actors: [mi, m] };
  },
  // ---- 8 出口が2つ以上ある大きなお店へ（歩いてお店の前へ） ----
  async s08_store() {
    const w = await town({ poses: ['J1'], store: 0, people: [[-9, -6.0]] });
    TW.shoppers(w.H, 0, FACADE + 2.4);
    const mi = w.minase([-9, WALK], 0); mi.pose = 'J1';
    mi.path = [[0.1, -9, WALK], [DUR - 0.3, -1.0, FACADE + 3.2]];
    w.useCamera((t) => { const u = ease(t / DUR); return Z(lerp(-5.5, -0.6, u), lerp(WALK, FACADE + 3.0, u), 0.06, 9, 30, lerp(3.2, 3.0, u), lerp(12, 9.5, u)); });
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 8b 店員さんに伝える（お店の前、店員＝緑のエプロンの紙の人） ----
  async s08b_help() {
    const w = await town({ poses: ['H8'], store: 0 });
    TW.human(w.H, 2.6, FACADE + 2.8, { h: 3.6, coat: '#3e8a5a', legs: '#2e3440', hair: '#4a2a1a' });
    const mi = w.minase([-0.6, FACADE + 3.2], 0); mi.pose = 'H8';
    w.useCamera((t) => PUSH(0.05, 8, 28, [0.6, FACADE + 3.2, 2.9, 10.5], [0.9, FACADE + 3.0, 2.8, 8.4])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 8b 中で見た目を変える（髪をまとめて帽子：仮 M38 → 表I） ----
  async s08b_coat() {
    const w = await town({ poses: ['I4', 'I5'], store: 0 });
    TW.shoppers(w.H, 0, FACADE + 2.4);
    const mi = w.minase([0.8, FACADE + 3.2], 0); mi.pose = 'I4';
    w.useCamera((t) => CU(0.8, FACADE + 3.2, 2.95, 2.36 - 0.06 * ease(t / DUR)));      // 顔を上に：字幕（68%）が口元にかからない
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[cap(2) - 0.1, () => { mi.pose = 'I5'; mi.swap('flip'); }]] };
  },
  // ---- 8c 入った所とちがう出口から、すばやく出る（お店の右から出て歩き去る） ----
  async s08c_exit() {
    const w = await town({ poses: ['J6'], store: 0, people: [[-10, -6.0]] });
    const mi = w.minase([4.6, FACADE + 2.6], 0); mi.pose = 'J6';
    const m = follower(w, [-5.5, WALK - 0.2]);
    mi.path = [[0, 4.6, FACADE + 2.6], [DUR, 12, WALK]];
    w.useCamera((t) => Z(lerp(3, 8, ease(t / DUR)), lerp(FACADE + 3.2, WALK, ease(t / DUR)), 0.06, 9, 30, 2.9, 12));
    return { w, start: () => { mi.stand(); m.stand(); }, actors: [mi, m] };
  },
  // ---- 9 すぐ 110番（電話の寄り：C1 仮→I3） ----
  async s09_call() {
    const w = await town({ poses: ['I3'], store: 0 });
    const mi = w.minase([1.0, FACADE + 3.4], 0); mi.pose = 'I3';
    w.useCamera((t) => CU(1.0, FACADE + 3.4, 2.95, 2.36 - 0.06 * ease(t / DUR)));      // 顔を上に：字幕が口元にかからない
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 10 家は知られちゃダメ：タクシーか迎え（手をふる B5、黄色いタクシーが来る） ----
  async s10_taxi() {
    const w = await town({ poses: ['J7'], store: 0 });
    const mi = w.minase([4.2, FACADE + 3.2], 0); mi.pose = 'J7';      // タクシーは左から来て、水無瀬の手前（左）で止まる      // タクシー（x 4.5 で止まる）にかくれない位置
    const C = TW.car(w.H, [-24, ROAD.far], '#e8c33c');
    const X = drive([[0, -24], [cap(1) + 0.3, -2.6], [DUR, -2.6]]);
    w.useCamera((t) => PUSH(0.06, 6, 30, [1.0, FACADE + 4.6, 3.2, 13], [1.8, FACADE + 3.6, 3.0, 9.5])(ease(t / DUR)));      // 低めのカメラ・左寄り：水無瀬が車の左に全身で見える
    return { w, start: () => { mi.stand(); }, actors: [mi], step: (t) => { C.x = X(t); C.update(); } };
  },
  // ---- 11 日時と場所をメモして相談（M46 メモ、部屋） ----
  async s11_record() {
    const w = await room({ poses: ['J8'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'J8';
    w.useCamera((t) => PUSH(0.06, 7, 26, [MX - 0.4, MZ, 2.8, 9.0], [MX, MZ, 2.6, 6.8])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 12 しめ：真剣（G7）→ やさしい笑顔（G9） ----
  async s12_face() {
    const w = await room({ poses: ['I7', 'I6', 'I9'] });
    const mi = w.minase([MX, MZ + 1.0], 0); mi.pose = 'I7';
    w.useCamera(shots([
      { from: 0, cam: (u) => Z(MX, MZ + 1.0, 0.08 - 0.05 * u, 3, 14, 3.1, 2.5 - 0.1 * u) },
      { from: cap(3) - 0.1, cam: (u) => Z(MX, MZ + 1.0, 0, 3, 14, 3.15, 2.3 - 0.08 * u) },
    ]));
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[cap(2) - 0.1, () => { mi.pose = 'I6'; mi.swap('cut'); }], [cap(3) - 0.1, () => { mi.pose = 'I9'; mi.swap('cut'); }]] };
  },
  // ---- 13 最後：最初（つかみ）の画へ ----
  async s13_loop() {
    const w = await town({ poses: ['I1'], people: [[-12, -6.0]] });
    const m = follower(w, [-6.5, WALK - 0.6]);
    const mi = w.minase([1.0, WALK + 0.6], 0); mi.pose = 'I1';
    w.useCamera((t) => CU(1.0, WALK + 0.6, 3.2, lerp(2.3, 2.4, ease(t / DUR))));
    return { w, start: () => { mi.stand(); m.stand(); }, actors: [mi, m] };
  },
};

const sc = await SC[SCENE]();
const { w } = sc;
const H = w.H;
{   // カメラから人物への線を場面じゅう集め、それをさえぎる電柱・木などは置かない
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
H.cue(0, () => { H.hinges.forEach((h) => h.reset(1)); sc.start(); });
for (const [t, fn] of (sc.cues || [])) H.cue(t, fn);
H.onStep((t, dt) => {
  sc.step?.(t, dt);
  for (const a of sc.actors) a.update(t, dt);
});
H.start();
window.__markers = () => ({});
window.__sceneNF = TM.nf;
