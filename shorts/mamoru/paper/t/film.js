/*
 MM-004「紛失防止タグのストーカー」の場面（3話 v10 の型）。紙の部屋・町・車・交番は ../a/ を再利用。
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

/** 紛失防止タグ（小さな白い円盤）＋見つけた時に光る輪 */
function tag(w, x, y, z, s = 1) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.22 * s, 0.22 * s, 0.08 * s, 28), new THREE.MeshLambertMaterial({ color: '#f6f6f2' }));
  const back = new THREE.Mesh(new THREE.CylinderGeometry(0.2 * s, 0.2 * s, 0.02 * s, 28), new THREE.MeshLambertMaterial({ color: '#b8bcc4' }));
  back.position.y = -0.05 * s;
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.34 * s, 0.03 * s, 8, 40), new THREE.MeshBasicMaterial({ color: '#ff5a4a', transparent: true, opacity: 0 }));
  ring.rotation.x = Math.PI / 2;
  g.add(body, back, ring); body.castShadow = true;
  g.position.set(x, y, z); g.rotation.x = 0.35;
  w.H.scene.add(g);
  g.pulse = (t, on) => { const u = (t * 1.4) % 1; ring.scale.setScalar(1 + u * 1.6); ring.material.opacity = on ? 0.85 * (1 - u) : 0; };
  return g;
}
const CAR_X = -3.2;                                          // 止めてある車（前は +x）
const parked = (w, x = CAR_X) => TW.car(w.H, [x, ROAD.far]);

const SC = {
  // ---- 0 つかみ：タグを手に驚く（G2 の寄り）。右の空きに通知の画面（合成） ----
  async s00_hook() {
    const w = await room({ poses: ['G2'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'G2';
    w.useCamera((t) => CU(MX, MZ, 3.15, lerp(2.75, 2.35, ease(t / DUR))));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 1 通知：スマホを見て驚く（G1 の寄り）→ 引き（H1、左に通知の画面） ----
  async s01_open() {
    const w = await town({ poses: ['G1', 'H1'], people: [[-14, -5.8], [16, -6.0]] });
    const C = parked(w, -10);      // 車は左のはしに（水無瀬の前をさえぎらない）
    const mi = w.minase([2.6, WALK + 1.0], 0); mi.pose = 'G1';
    const tc = cap(1) - 0.1;
    w.useCamera(shots([
      { from: 0, cam: (u) => CU(2.6, WALK + 1.0, 3.15, 2.5 - 0.1 * u) },
      { from: tc, cam: (u) => RIGHT(2.6, WALK + 1.0, 0.05, 7, 26, 2.7, 8.6 - 0.8 * u) },
    ]));
    return { w, start: () => { mi.stand(); C.update(); }, actors: [mi], cues: [[tc, () => { mi.pose = 'H1'; mi.swap('cut'); }]] };
  },
  // ---- 2 見つける：車の前でしゃがむ（H2）→ バンパーの裏のタグが光る → タグを手に（G2 の寄り） ----
  async s02_find() {
    const w = await town({ poses: ['H2', 'G2'] });
    const C = parked(w);
    const mi = w.minase([CAR_X + 6.2, ROAD.far + 1.6], 0); mi.pose = 'H2';
    const tg = tag(w, CAR_X + 3.15, 0.55, ROAD.far + 0.95);
    const tc = cap(3) - 0.1;
    w.useCamera(shots([
      { from: 0, cam: (u) => Z(lerp(CAR_X + 4.2, CAR_X + 4.6, u), ROAD.far + 1.2, 0.05, 8, 24, 1.6, lerp(8.0, 6.4, u)) },
      { from: tc, cam: (u) => CU(CAR_X + 6.2, ROAD.far + 1.6, 3.15, 2.5 - 0.1 * u) },
    ]));
    return { w, start: () => { mi.stand(); C.update(); }, actors: [mi], step: (t) => tg.pulse(t, t > cap(2) - 0.2 && t < tc),
      cues: [[tc, () => { mi.pose = 'G2'; mi.swap('cut'); tg.visible = false; }]] };
  },
  // ---- 3 事件：町を上から（日付の札は合成で） ----
  async s03_case() {
    const w = await town({ poses: ['H6'], people: [[-14, -5.8], [18, -6.2], [30, -5.4]] });
    const C = parked(w);
    const mi = w.minase([-16, WALK], 0); mi.pose = 'H6';
    mi.path = [[0, -16, WALK], [DUR, -4, WALK]];
    w.useCamera((t) => { const u = ease(t / DUR); return V([lerp(-12, -2, u), 1.5, -5], -0.3 + 0.25 * u, 40 - 6 * u, 46 - 10 * u, [lerp(-14, -5, u), 1.5, WALK]); });
    return { w, start: () => { mi.stand(); C.update(); }, actors: [mi] };
  },
  // ---- 3b 女性はスマホの通知で気づいた（右に H1、左に通知の画面） ----
  async s03b_notice() {
    const w = await town({ poses: ['H1'] });
    const C = parked(w, -10);      // 車は左のはしに（水無瀬の前をさえぎらない）
    const mi = w.minase([2.6, WALK + 1.0], 0); mi.pose = 'H1';
    w.useCamera((t) => RIGHT(2.6, WALK + 1.0, -0.04, 7, 26, 2.7, 8.2 - 0.6 * ease(t / DUR)));
    return { w, start: () => { mi.stand(); C.update(); }, actors: [mi] };
  },
  // ---- 4 その後：こわいメッセージ（G3）→ うしろをふり返る（G4） ----
  async s04_after() {
    const w = await room({ poses: ['G3', 'G4'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'G3';
    const tc = cap(3) - 0.1;
    w.useCamera(shots([
      { from: 0, cam: (u) => CU(MX, MZ, 3.15, 2.5 - 0.1 * u) },
      { from: tc, cam: (u) => CU(MX, MZ, 3.15, 2.4 - 0.1 * u) },
    ]));
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[tc, () => { mi.pose = 'G4'; mi.swap('cut'); }]] };
  },
  // ---- 4b 逮捕：交番の前に影の男2人と警察官 ----
  async s04b_arrest() {
    const w = await town({ poses: [], koban: 0, people: [[-12, -6.0], [10, -5.6]] });
    const m1 = w.man([-1.6, FACADE + 3.4], 0), m2 = w.man([1.4, FACADE + 3.6], 0);
    TW.human(w.H, 3.0, FACADE + 3.0, { h: 3.7, coat: '#1f3a6e', legs: '#1f2a44', hair: '#1f2a44' });
    TW.human(w.H, -3.2, FACADE + 3.0, { h: 3.7, coat: '#1f3a6e', legs: '#1f2a44', hair: '#1f2a44' });
    w.useCamera((t) => PUSH(0.05, 8, 30, [0, FACADE + 4.6, 3.0, 12.5], [0, FACADE + 3.6, 2.8, 10])(ease(t / DUR)));
    return { w, start: () => { m1.stand(); m2.stand(); m1.lean.reset(0.08); m2.lean.reset(0.1); }, actors: [m1, m2] };
  },
  // ---- 6 通知は無視しない・設定でオン（部屋、右に H1、左に設定の画面） ----
  async s06_alert() {
    const w = await room({ poses: ['H1'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'H1';
    w.useCamera((t) => RIGHT(MX, MZ, 0.04, 6, 26, 2.6, 7.6 - 0.6 * ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 6b 今すぐスキャン（部屋、右に H4 タグとスマホ、左にスキャンの画面） ----
  async s06b_scan() {
    const w = await room({ poses: ['H4'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'H4';
    w.useCamera((t) => RIGHT(MX, MZ, -0.04, 6, 26, 2.6, 7.4 - 0.5 * ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 7 車のどこを見るか：ひざをついて、バンパーの裏に手をのばす（H3）。場所に光る輪 ----
  async s07_car() {
    const w = await town({ poses: ['H3'] });
    const C = parked(w);
    const mi = w.minase([CAR_X + 5.5, ROAD.far + 1.6], 0); mi.pose = 'H3';
    const spots = [tag(w, CAR_X + 3.2, 0.6, ROAD.far + 0.95, 0.8), tag(w, CAR_X + 3.35, 1.05, ROAD.far + 0.6, 0.8), tag(w, CAR_X + 0.4, 1.0, ROAD.far + 0.95, 0.8)];
    for (const s of spots) s.children[0].visible = s.children[1].visible = false;      // 輪だけ（「ここを見る」の目印）
    w.useCamera((t) => Z(lerp(CAR_X + 3.9, CAR_X + 4.3, ease(t / DUR)), ROAD.far + 0.6, 0.05, 9, 28, 2.0, lerp(11.5, 10.0, ease(t / DUR))));
    return { w, start: () => { mi.stand(); C.update(); }, actors: [mi],
      step: (t) => { spots[0].pulse(t, t > cap(1) - 0.1); spots[1].pulse(t + 0.3, t > cap(2) - 0.1); spots[2].pulse(t + 0.6, t > cap(3) - 0.1); } };
  },
  // ---- 7b カバンも確かめる（部屋、H5） ----
  async s07b_bag() {
    const w = await room({ poses: ['H5'] });
    const mi = w.minase([MX - 1.2, MZ], 0); mi.pose = 'H5';
    w.useCamera((t) => PUSH(0.06, 7, 26, [MX - 1.6, MZ, 2.8, 9.0], [MX - 1.2, MZ, 2.6, 6.6])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 8 写真を撮って証拠に（G5 の寄り） ----
  async s08_photo() {
    const w = await room({ poses: ['G5'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'G5';
    w.useCamera((t) => CU(MX, MZ, 3.15, 2.55 - 0.15 * ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 8b 袋に入れて交番へ（H7、警察官に差し出す） ----
  async s08b_police() {
    const w = await town({ poses: ['H7'], koban: 0, people: [[-12, -6.0]] });
    TW.human(w.H, 2.9, FACADE + 2.8, { h: 3.7, coat: '#1f3a6e', legs: '#1f2a44', hair: '#1f2a44' });
    const mi = w.minase([-0.6, FACADE + 3.2], 0); mi.pose = 'H7';
    w.useCamera((t) => PUSH(0.05, 8, 28, [0.6, FACADE + 3.2, 2.9, 10.5], [0.8, FACADE + 3.0, 2.8, 8.4])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 9 家に帰らず、人のいるお店へ（H6 で歩く → お店の前） ----
  async s09_home() {
    const w = await town({ poses: ['H6'], store: 0, people: [[-9, -6.0], [9, -5.8]] });
    TW.shoppers(w.H, 0, FACADE + 2.4);
    const mi = w.minase([-9, WALK], 0); mi.pose = 'H6';
    mi.path = [[0.1, -9, WALK], [DUR - 0.3, -2.2, WALK + 0.2]];
    w.useCamera((t) => { const u = ease(t / DUR); return Z(lerp(-5.5, -1.2, u), lerp(WALK, FACADE + 3.0, u), 0.06, 9, 30, lerp(3.2, 3.0, u), lerp(12, 9.5, u)); });
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 10 今いる場所を家族に（G6 の寄り：地図のスマホ） ----
  async s10_share() {
    const w = await room({ poses: ['G6'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'G6';
    w.useCamera((t) => CU(MX, MZ, 3.15, 2.6 - 0.15 * ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 11 「どこにいるか知ってる」→ すぐ警察に相談（交番、H8） ----
  async s11_police() {
    const w = await town({ poses: ['H8'], koban: 0, people: [[-12, -6.0], [10, -5.6]] });
    const PRm = await import('../a/props.js'); PRm.bench(w.H, -3.6, FACADE + 2.9, '#8a6a4a');
    TW.human(w.H, 2.8, FACADE + 2.6, { h: 3.7, coat: '#1f3a6e', legs: '#1f2a44', hair: '#1f2a44' });
    const mi = w.minase([-0.4, FACADE + 3.2], 0); mi.pose = 'H8';
    w.useCamera((t) => PUSH(0.06, 9, 30, [0.4, FACADE + 3.2, 3.0, 11.5], [0.8, FACADE + 3.0, 2.8, 8.2])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi] };
  },
  // ---- 12 しめ：真剣（G7）→ ダメ（G8）→ やさしい笑顔（G9） ----
  async s12_face() {
    const w = await room({ poses: ['G7', 'G9'] });
    const mi = w.minase([MX, MZ + 1.0], 0); mi.pose = 'G7';
    w.useCamera(shots([
      { from: 0, cam: (u) => Z(MX, MZ + 1.0, 0.08 - 0.05 * u, 3, 14, 3.1, 2.5 - 0.1 * u) },
      { from: cap(2) - 0.1, cam: (u) => Z(MX, MZ + 1.0, -0.04, 3, 14, 3.1, 2.4 - 0.1 * u) },
      { from: cap(3) - 0.1, cam: (u) => Z(MX, MZ + 1.0, 0, 3, 14, 3.15, 2.3 - 0.08 * u) },
    ]));
    return { w, start: () => { mi.stand(); }, actors: [mi],
      cues: [[cap(3) - 0.1, () => { mi.pose = 'G9'; mi.swap('cut'); }]] };
  },
  // ---- 13 最後：最初（つかみ）の画へ（G2 の寄り） ----
  async s13_loop() {
    const w = await room({ poses: ['G2'] });
    const mi = w.minase([MX, MZ], 0); mi.pose = 'G2';
    w.useCamera((t) => CU(MX, MZ, 3.2, lerp(2.3, 2.4, ease(t / DUR))));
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
