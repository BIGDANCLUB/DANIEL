/*
 MM-003「ニセ警察のビデオ通話詐欺」の場面。紙の部屋は ../a/room.js、町は ../a/town.js、人物は ../a/world.js。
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

/** 車と、中の二人（水無瀬＝前の席、影の男＝となり） */
function rig(w, x0, pose = 'M50') {
  const C = TW.car(w.H, [x0, ROAD.far]);
  const mi = w.minase([x0 + 1.1, ROAD.far - 0.3], Math.PI / 2), m = w.man([x0 - 0.9, ROAD.far - 0.6], Math.PI / 2);
  mi.autoHeading = false; m.autoHeading = false;
  mi.pose = pose; m.pose = 'seat';
  const R = { C, mi, m, inside: true, miOff: 1.1, mOff: -0.9 };
  R.place = () => {
    C.update();
    if (R.inside) { mi.x = C.x + R.miOff; mi.z = ROAD.far - 0.3; }
    m.x = C.x + R.mOff; m.z = ROAD.far - 0.6;
  };
  R.start = () => { mi.stand(); m.stand(); mi.sink.reset(IN_CAR); m.sink.reset(MAN_SEAT); R.place(); };
  return R;
}
/** 車の位置：止まっている所から、ゆっくり走る・止まる。[[t, x], ...] */
const drive = (pts) => (t) => {
  if (t <= pts[0][0]) return pts[0][1];
  for (let i = 0; i < pts.length - 1; i++) if (t < pts[i + 1][0]) { const u = (t - pts[i][0]) / (pts[i + 1][0] - pts[i][0]); return lerp(pts[i][1], pts[i + 1][1], i === pts.length - 2 ? ease(u) * 0.5 + u * 0.5 : u); }
  return pts[pts.length - 1][1];
};

const SC = {
  // ---- 0 つかみ用：水無瀬（電話中）に寄った画。右に水無瀬、左は着信画面（合成）、引き→ひざ上へ寄る ----
  async s00_hook() {
    const w = await room({ poses: ['M95'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'M95';
    w.useCamera((t) => RIGHT(MX, MZ, 0, 5, 24, lerp(2.5, 2.75, ease(t / DUR)), lerp(3.6, 2.7, ease(t / DUR))));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 1 つかみ：部屋（引き、右に水無瀬・左に着信の画面）→ 電話に出る（A8 の寄り） ----
  async s01_open() {
    const w = await room({ poses: ['M95', 'C1'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'M95';
    const tc = cap(1) - 0.1;
    w.useCamera(shots([
      { from: 0, cam: (u) => RIGHT(MX - 0.3 * (1 - u), MZ, 0, 8, 26, 2.7, 9 - 1.2 * u) },
      { from: tc, cam: (u) => CU(MX, MZ, 3.15, 2.5 - 0.12 * u) },
    ]));
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[tc, () => { mi.pose = 'C1'; mi.swap('cut'); }]] };
  },
  // ---- 2 ビデオ通話：こわがる水無瀬（右）、左にビデオ通話の画面（制服の影・逮捕状：合成） ----
  async s02_video() {
    const w = await room({ poses: ['C2', 'M71'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'C2';
    const tc = cap(2) - 0.1;
    w.useCamera(shots([
      { from: 0, cam: (u) => CU(MX, MZ, 3.15, 2.5) },
      { from: tc, cam: (u) => RIGHT(MX, MZ, 0, 6, 26, 2.6, 7.4 - 0.6 * u) },
    ]));
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[tc, () => { mi.pose = 'M71'; mi.swap('cut'); }]],
      step: (t) => { mi.roll = t > tc ? Math.sin(t * 7) * 0.012 : 0; } };
  },
  // ---- 3 事件：町を上から（家の並び、日付の札は合成で） ----
  async s03_case() {
    const w = await town({ poses: ['D3'], people: [[-14, -5.8], [18, -6.2], [30, -5.4]] });
    const mi = w.minase([-16, WALK], 0); mi.pose = 'D3';
    mi.path = [[0, -16, WALK], [DUR, -4, WALK]];
    w.useCamera((t) => { const u = ease(t / DUR); return V([lerp(-12, -2, u), 1.5, -5], -0.3 + 0.25 * u, 40 - 6 * u, 46 - 10 * u, [lerp(-14, -5, u), 1.5, WALK]); });
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 4 その後：泣く（胸から上 M57）→ がっくり（A4）。撮影の場面は描かない ----
  async s04_after() {
    const w = await room({ poses: ['C3', 'C4'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'C3';
    const tc = cap(4) - 0.1;
    w.useCamera(shots([
      { from: 0, cam: (u) => CU(MX, MZ, 3.0, 1.6 - 0.1 * u) },
      { from: tc, cam: (u) => CU(MX, MZ, 3.15, 2.5 - 0.1 * u) },
    ]));
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[tc, () => { mi.pose = 'C4'; mi.swap('cut'); }]] };
  },
  // ---- 4b 逮捕：交番の前に影の男2人と警察官（紙の人）。札は合成で ----
  async s04b_arrest() {
    const w = await town({ poses: [], koban: 0, people: [[-12, -6.0], [10, -5.6]] });
    const m1 = w.man([-1.6, FACADE + 3.4], 0), m2 = w.man([1.4, FACADE + 3.6], 0);
    TW.human(w.H, 3.0, FACADE + 3.0, { h: 3.7, coat: '#1f3a6e', legs: '#1f2a44', hair: '#1f2a44' });      // 警察官（紺）
    TW.human(w.H, -3.2, FACADE + 3.0, { h: 3.7, coat: '#1f3a6e', legs: '#1f2a44', hair: '#1f2a44' });
    w.useCamera((t) => PUSH(0.05, 8, 30, [0, FACADE + 4.6, 3.0, 12.5], [0, FACADE + 3.6, 2.8, 10])(ease(t / DUR)));
    return { w, start: () => { m1.stand(); m2.stand(); m1.lean.reset(0.08); m2.lean.reset(0.1); }, actors: [m1, m2] };
  },
  // ---- 6 なぜ：「警察です」と言われると、あわてる（部屋で考える） ----
  async s06_why() {
    const w = await room({ poses: ['M38', 'M72'] });
    const mi = w.minase([0.6, MZ], 0); mi.pose = 'M72';
    w.useCamera((t) => PUSH(0.08, 8, 26, [-0.6, MZ, 2.8, 11], [0.6, MZ, 2.6, 6.4])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[cap(2) - 0.1, () => { mi.pose = 'M38'; mi.swap('flip'); }]] };
  },
  // ---- 7 本物の警察はビデオ通話で手帳・逮捕状を見せない（右に×のポーズ、左に×のついた画面） ----
  async s07_video() {
    const w = await room({ poses: ['D5'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'D5';
    w.useCamera((t) => RIGHT(MX, MZ, 0.04, 6, 26, 2.6, 7.6 - 0.6 * ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 7b LINE に誘導されたら詐欺（右に指を立てる、左に LINE の画面） ----
  async s07b_line() {
    const w = await room({ poses: ['M33'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'M33';
    w.useCamera((t) => RIGHT(MX, MZ, -0.04, 6, 26, 2.6, 7.4 - 0.5 * ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 7c ビデオ通話で「身体検査」はない（右に身がまえる M97、左に×のついた画面：合成） ----
  async s07c_check() {
    const w = await room({ poses: ['M97'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'M97';
    w.useCamera((t) => RIGHT(MX, MZ, 0.03, 6, 26, 2.6, 7.4 - 0.5 * ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 8 警察がお金を振り込ませることはない：銀行の ATM の前（右に×、左に振込画面×） ----
  async s08_money() {
    const w = await town({ poses: ['D5'], bank: 0, people: [[8, -6.0]] });
    const mi = w.minase([-2.2, FACADE + 3.0], 0); mi.pose = 'D5';
    w.useCamera((t) => RIGHT(-2.2, FACADE + 3.0, 0.05, 8, 28, 2.8, 8.6 - 0.6 * ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 8b 「だれにも言うな」は合図、すぐ家族に話す（部屋に来た家族） ----
  async s08b_secret() {
    const w = await room({ poses: ['D6'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'D6';
    RM.familyInRoom(w.H, -2.4, MZ - 0.4);
    w.useCamera((t) => PUSH(0.06, 7, 26, [0.2, MZ, 2.8, 9.5], [0.4, MZ, 2.6, 8])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 9 すぐ電話を切る（右にきっぱり、左に「切る」ボタン） ----
  async s09_hangup() {
    const w = await room({ poses: ['D7'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'D7';
    w.useCamera((t) => RIGHT(MX, MZ, 0, 6, 26, 2.6, 7.2 - 0.5 * ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 9b 自分で調べた番号か #9110 にかけ直す（交番の前、左に #9110 の画面） ----
  async s09b_call() {
    const w = await town({ poses: ['D8', 'M102'], koban: 0 });
    const mi = w.minase([1.6, FACADE + 3.2], 0); mi.pose = 'M102';
    w.useCamera((t) => RIGHT(1.6, FACADE + 3.2, 0.04, 8, 28, 2.8, 8.4 - 0.6 * ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[cap(2) - 0.1, () => { mi.pose = 'D8'; mi.swap('flip'); }]] };
  },
  // ---- 10 「+」から始まる番号には出ない（部屋、左に着信画面） ----
  async s10_number() {
    const w = await room({ poses: ['D2', 'D5'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'D2';
    w.useCamera((t) => RIGHT(MX, MZ, -0.03, 6, 26, 2.6, 7.4 - 0.5 * ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[cap(2) - 0.1, () => { mi.pose = 'D5'; mi.swap('flip'); }]] };
  },
  // ---- 10b 振り込んでしまったら、すぐ銀行と警察に（銀行へ急ぐ → 電話） ----
  async s10b_bank() {
    const w = await town({ poses: ['D3', 'D4'], bank: 0, people: [[-9, -6.0], [9, -5.8]] });
    const mi = w.minase([-8, WALK], 0); mi.pose = 'D3';
    mi.path = [[0.1, -8, WALK], [cap(2), -1.2, FACADE + 3.2]];
    w.useCamera((t) => { const u = ease(t / DUR); return Z(lerp(-4.5, -1.0, u), lerp(WALK, FACADE + 3.2, u), 0.06, 9, 30, lerp(3.2, 2.8, u), lerp(12, 7.5, u)); });
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[cap(2) + 0.05, () => { mi.pose = 'D4'; mi.swap('flip'); mi.heading = 0; }]] };
  },
  // ---- 11 はずかしくない、早く相談（交番の中のいすで、B6） ----
  async s11_police() {
    const w = await town({ poses: ['D3', 'B6'], koban: 0, people: [[-12, -6.0], [10, -5.6]] });
    const PRm = await import('../a/props.js'); PRm.bench(w.H, -0.6, FACADE + 2.9, '#8a6a4a');
    TW.human(w.H, 2.8, FACADE + 2.6, { h: 3.7, coat: '#1f3a6e', legs: '#1f2a44', hair: '#1f2a44' });     // 話を聞く警察官
    const mi = w.minase([-7, WALK], 0); mi.pose = 'D3';
    mi.path = [[0.2, -7, WALK], [2.2, -0.6, FACADE + 3.3]];
    w.useCamera((t) => { const u = ease(t / DUR); return Z(lerp(-3.5, 0.6, u), lerp(WALK, FACADE + 3.0, u), 0.08, 10, 30, lerp(3.4, 2.9, u), lerp(12, 7.2, u)); });
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[2.3, () => { mi.pose = 'B6'; mi.swap('flip'); mi.heading = 0; }]] };
  },
  // ---- 12 しめ：顔のアップ（真剣 → 自信 → こちらを見る） ----
  async s12_face() {
    const w = await room({ poses: ['C5', 'C7', 'C9'] });
    const mi = w.minase([MX, MZ + 1.0], 0); mi.pose = 'C5';
    w.useCamera(shots([
      { from: 0, cam: (u) => Z(MX, MZ + 1.0, 0.08 - 0.05 * u, 3, 14, 3.1, 2.5 - 0.1 * u) },
      { from: cap(2) - 0.1, cam: (u) => Z(MX, MZ + 1.0, -0.04, 3, 14, 3.1, 2.4 - 0.1 * u) },
      { from: cap(3) - 0.1, cam: (u) => Z(MX, MZ + 1.0, 0, 3, 14, 3.15, 2.3 - 0.08 * u) },
    ]));
    return { w, start: () => { mi.stand(); }, actors: [mi],
      cues: [[cap(2) - 0.1, () => { mi.pose = 'C7'; mi.swap('cut'); }], [cap(3) - 0.1, () => { mi.pose = 'C9'; mi.swap('cut'); }]] };
  },
  // ---- 13 最後：最初の画へ（部屋の引き → 電話の寄り） ----
  async s13_loop() {
    const w = await room({ poses: ['M95'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'M95';
    w.useCamera((t) => RIGHT(MX - 0.3 * ease(t / DUR), MZ, 0, 8, 26, 2.7, 9));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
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
