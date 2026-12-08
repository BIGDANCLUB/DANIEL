/*
 MM-002「先生がくれたカフェオレ」の場面（?scene=s01_open など）。紙の町は ../a/town.js、人物は ../a/world.js。
 方針：性的な接触を思わせる画は使わない（車・飲み物・眠気・逮捕・対策だけ）。
 いまは手元のポーズ（M01〜M112）で仮に作る。表7（M113〜）が届いたら差しかえる。
*/
import * as THREE from 'three';
import { buildWorld, ease, polar } from '../a/world.js';
import * as TW from '../a/town.js';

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
const town = (o = {}) => buildWorld({ town: true, tunnel: false, poses: o.poses || [], store: o.store, koban: o.koban, people: o.people || [] });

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
  // ---- 0 タイトル：上に帯（合成）、水無瀬が指を立てて首をかしげる（疑問のポーズ） ----
  async s00_title() {
    // 帯の下いっぱいに、腰から上の水無瀬（紙の切り絵）：疑問（T01）→ ひらめく（T02）→ 疑問がとけた笑顔（T03）
    const w = await town({ poses: ['T01', 'T02', 'T03'], store: 0, people: [[-6, -6.2], [7, -5.6]] });
    const mi = w.minase([0, FACADE + 3.4], 0); mi.pose = 'T01';
    const tAha = 1.75, tAns = 2.45;
    w.useCamera((t) => Z(0, FACADE + 3.4, 0, 2, 16, 3.03 - 0.02 * ease(t / DUR), 2.48 - 0.05 * ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi],
      cues: [[tAha, () => { mi.pose = 'T02'; mi.swap('cut'); }], [tAns, () => { mi.pose = 'T03'; mi.swap('flip'); }]],
      step: (t) => {
        const u = ease((t - 0.3) / 0.4);
        mi.roll = t < tAha ? (-0.05 * u + Math.sin(t * 2.4) * 0.01 * u) : t < tAns ? 0 : 0.02 * Math.sin((t - tAns) * 9) * Math.exp(-(t - tAns) * 3);
      } };
  },
  // ---- 1 つかみ：運転席の水無瀬の顔のアップ → 影の手から紙コップ →（引いて）車と二人 ----
  async s01_open() {
    const w = await town({ poses: ['M50', 'M49'] });
    const R = rig(w, 0, 'M50'), cp = TW.cup(w.H);
    const X = drive([[0, -2], [DUR, 2]]);
    const t0 = cap(3) - 0.3, t1 = cap(4) + 0.2;
    w.useCamera(shots([
      { from: 0, cam: (u, t) => Z(X(t) + 1.1, ROAD.far, 0, 3, 16, 3.0, 1.7) },
      { from: cap(2) - 0.1, cam: (u, t) => PUSH(0, 6, 16, [X(t) + 0.3, ROAD.far, 2.7, 2.6], [X(t), ROAD.far, 2.4, 6.5])(u) },
    ]));
    return { w, start: () => { R.start(); }, actors: [R.mi, R.m],
      step: (t) => {
        R.C.x = X(t); R.place();
        const u = ease((t - t0) / (t1 - t0));
        const a = [R.m.x + 0.9, 2.2, ROAD.far - 0.4], b = [R.mi.x - 0.35, 2.35, ROAD.far - 0.05];
        cp.position.set(lerp(a[0], b[0], u), lerp(a[1], b[1], u) + Math.sin(u * Math.PI) * 0.15, lerp(a[2], b[2], u));
        cp.visible = t > t0 - 0.4;
      } };
  },
  // ---- 2 眠気：顔のアップ（とろんとした目）、車がふらつく ----
  async s02_drowsy() {
    const w = await town({ poses: ['M63', 'M50'] });
    const R = rig(w, 2, 'M50'), cp = TW.cup(w.H);
    const X = drive([[0, 2], [DUR, 4.5]]);
    w.useCamera((t) => { const u = ease(t / DUR); return Z(X(t) + 1.1, ROAD.far, 0.05 * Math.sin(t * 1.3), 3, 16, lerp(2.9, 2.75, u), lerp(1.9, 1.5, u)); });
    return { w, start: () => { R.start(); }, actors: [R.mi, R.m],
      cues: [[cap(2) - 0.2, () => { R.mi.pose = 'M63'; R.mi.swap('cut'); }]],
      step: (t) => {
        R.C.x = X(t); R.C.roll = Math.sin(t * 2.2) * 0.012 * ease(t / DUR); R.place();
        R.mi.roll = t > cap(2) ? Math.sin(t * 2.0) * 0.05 : 0;
        R.mi.sink.set(IN_CAR + (t > cap(3) ? 0.12 : 0));
        cp.position.set(R.mi.x - 0.5, 2.05, ROAD.far + 0.05);
      } };
  },
  // ---- 3 事件：上から町を走る車（日付の札は合成で） ----
  async s03_case() {
    const w = await town({ poses: ['M49'], people: [[-14, -5.8], [18, -6.2], [30, -5.4]] });
    const R = rig(w, -22, 'M49');
    const X = drive([[0, -22], [DUR, 6]]);
    w.useCamera((t) => { const u = ease(t / DUR), x = X(t); return V([x + 2, 1.5, -2.5], -0.35 + 0.25 * u, 38 - 6 * u, 46 - 10 * u, [x, 1.5, ROAD.far]); });
    return { w, start: () => { R.start(); }, actors: [R.mi, R.m], step: (t) => { R.C.x = X(t); R.place(); } };
  },
  // ---- 4 運転を代わる → 講師の男に寄る（逮捕・否認の札は合成で） ----
  async s04_arrest() {
    const w = await town({ poses: ['M63', 'M49'] });
    const R = rig(w, 4, 'M63');
    const X = drive([[0, 4], [1.2, 8], [DUR, 8]]);
    w.useCamera(shots([
      { from: 0, cam: (u, t) => Z(X(t), ROAD.far, -0.15, 8, 20, 2.2, 7.5) },
      { from: cap(4) - 0.15, cam: PUSH(0.1, 5, 18, [8 + 1.0, ROAD.far, 2.4, 5.5], [8 + 1.1, ROAD.far, 2.55, 2.4]) },
    ]));
    return { w, start: () => { R.start(); R.mi.sink.reset(IN_CAR + 0.12); }, actors: [R.mi, R.m],
      cues: [[cap(3) - 0.3, () => { R.miOff = -0.9; R.mOff = 1.1; }]],      // 席を入れかえる（運転を代わった）
      step: (t) => { R.C.x = X(t); R.place(); R.mi.roll = Math.sin(t * 1.6) * 0.04; } };
  },
  // ---- 6 どうして防げなかったのか：歩道で考える水無瀬に寄る ----
  async s06_why() {
    const w = await town({ poses: ['M38'], people: [[-10, -6.4], [14, -5.2]] });
    const mi = w.minase([0, WALK], 0); mi.pose = 'M38';
    const C = TW.car(w.H, [-9, ROAD.far]);
    w.useCamera((t) => PUSH(0.15, 8, 26, [-2.5, WALK + 1.5, 2.2, 10], [0, WALK, 2.6, 4.6])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); C.update(); }, actors: [mi] };
  },
  // ---- 7 講習えらび：スマホで口コミを見せる（チェックの札は合成で） ----
  async s07_choose() {
    const w = await town({ poses: ['M47', 'M33'], people: [[12, -6.0]] });
    const mi = w.minase([2, WALK], 0); mi.pose = 'M33';
    w.useCamera((t) => PUSH(-0.12, 8, 26, [2, WALK, 2.3, 9], [2, WALK, 2.7, 4.4])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[cap(4) - 0.1, () => { mi.pose = 'M47'; mi.swap('flip'); }]] };
  },
  // ---- 8 飲み物：コンビニの前、紙コップはことわる（○×の札は合成で） ----
  async s08_bottle() {
    const w = await town({ poses: ['M34', 'M33'], store: 0 });
    const mi = w.minase([-1.5, FACADE + 3.4], 0); mi.pose = 'M33';
    const b = TW.bottle(w.H);
    w.useCamera((t) => PUSH(0.1, 8, 28, [0, FACADE + 3.4, 3.2, 12], [-1.5, FACADE + 3.4, 2.4, 5.2])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[cap(2) - 0.1, () => { mi.pose = 'M34'; mi.swap('flip'); }]],
      step: (t) => { b.position.set(-0.3, 2.0 + Math.sin(t * 2) * 0.04, FACADE + 3.9); b.rotation.y = t * 0.6; } };
  },
  // ---- 9 眠気が来たら：車を止めて、お店へ歩く ----
  async s09_stop() {
    const w = await town({ poses: ['M63', 'M23', 'M17'], store: 0 });
    const R = rig(w, -14, 'M63');
    const X = drive([[0, -14], [cap(4) + 0.2, 0], [DUR, 0]]);
    const tOut = cap(5) - 0.2;
    w.useCamera((t) => { const x = Math.min(X(t), 0); return Z(x * 0.6, -3.5, 0.05, 14, 30, 3.0, lerp(10, 9, ease(t / DUR))); });
    return { w, start: () => { R.start(); }, actors: [R.mi, R.m],
      cues: [[tOut, () => { R.inside = false; R.mi.pose = 'M23'; R.mi.sink.reset(0); R.mi.swap('cut'); R.mi.path = [[tOut, 1.6, ROAD.curb - 0.6], [DUR, 0.6, FACADE + 2.6]]; R.mi.autoHeading = true; }]],
      step: (t) => { R.C.x = X(t); R.C.roll = t < cap(4) ? Math.sin(t * 2.6) * 0.012 : 0; R.place(); } };
  },
  // ---- 10 家族に電話 → その車にはもどらない ----
  async s10_call() {
    const w = await town({ poses: ['M102', 'M104', 'M105'], store: 0 });
    const mi = w.minase([1.2, FACADE + 3.0], 0); mi.pose = 'M102';
    const C = TW.car(w.H, [-9, ROAD.far]), m = w.man([-9 - 0.9, ROAD.far - 0.6], Math.PI / 2); m.pose = 'seat';
    w.useCamera((t) => PUSH(0.12, 9, 28, [-3.5, FACADE + 4.6, 2.6, 11], [1.2, FACADE + 3.0, 2.6, 5.0])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); m.stand(); m.sink.reset(MAN_SEAT); C.update(); }, actors: [mi, m],
      cues: [[cap(4) - 0.1, () => { mi.pose = 'M105'; mi.swap('flip'); }]] };
  },
  // ---- 11 すぐ警察へ：交番に向かって歩く → 立つ（札は合成で） ----
  async s11_police() {
    const w = await town({ poses: ['M17', 'M80', 'M23'], koban: 0, people: [[-12, -6.0], [10, -5.6]] });
    const mi = w.minase([-6, WALK], 0); mi.pose = 'M23';
    mi.path = [[0.2, -6, WALK], [2.4, -1.6, FACADE + 3.2]];
    w.useCamera((t) => { const u = ease(t / DUR); return Z(lerp(-3.5, -1.2, u), lerp(WALK, FACADE + 3.0, u), 0.08, 10, 30, lerp(3.4, 2.9, u), lerp(12, 6.4, u)); });
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[2.5, () => { mi.pose = 'M80'; mi.swap('flip'); mi.heading = 0; }]] };
  },
  // ---- 7b 家族に伝える（日時・講師の名前・車のナンバー：札は合成で） ----
  async s07b_share() {
    const w = await town({ poses: ['M95'], people: [[-12, -6.2]] });
    const mi = w.minase([1.5, WALK], 0); mi.pose = 'M95';
    const C = TW.car(w.H, [-6, ROAD.far]);
    w.useCamera((t) => PUSH(0.12, 8, 26, [-1.5, WALK + 1.2, 2.3, 10], [1.5, WALK, 2.7, 4.6])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); C.update(); }, actors: [mi] };
  },
  // ---- 7c 1対1が不安なら、家族や友だちの同乗を聞いてみる（車の横に友だち） ----
  async s07c_ride() {
    const w = await town({ poses: ['M33', 'M66'], people: [[-0.6, ROAD.curb - 1.0, 3.3, true]] });
    const mi = w.minase([1.4, ROAD.curb - 1.0], 0); mi.pose = 'M33';
    const C = TW.car(w.H, [8.5, ROAD.far]);
    w.useCamera((t) => PUSH(-0.1, 12, 26, [2, ROAD.curb - 0.5, 2.4, 10], [0.6, ROAD.curb - 1.0, 2.6, 5.6])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); C.update(); }, actors: [mi], cues: [[cap(3) - 0.1, () => { mi.pose = 'M66'; mi.swap('flip'); }]] };
  },
  // ---- 8b 目をはなした飲み物は、もう飲まない（台の上の紙コップ） ----
  async s08b_eye() {
    const w = await town({ poses: ['M72', 'M34'], store: 0 });
    const mi = w.minase([-1.2, FACADE + 3.4], 0); mi.pose = 'M72';
    const PRm = await import('../a/props.js'); PRm.boxes(w.H, 0.6, FACADE + 4.4, 0);
    const cp = TW.cup(w.H);
    w.useCamera((t) => PUSH(0.08, 8, 28, [0, FACADE + 3.6, 2.6, 10], [-0.6, FACADE + 3.6, 2.2, 5.0])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi],
      cues: [[cap(2) - 0.1, () => { mi.pose = 'M34'; mi.swap('flip'); }]],
      step: () => { cp.position.set(0.6, 1.3, FACADE + 4.4); } };
  },
  // ---- 9b 運転は代わらせない：エンジンを切って、キーを持って降りる ----
  async s09b_key() {
    const w = await town({ poses: ['M97', 'M80'], store: 0 });
    const C = TW.car(w.H, [-3, ROAD.far]), m = w.man([-3 - 0.9, ROAD.far - 0.6], Math.PI / 2); m.pose = 'seat';
    const mi = w.minase([1.6, ROAD.curb - 1.2], 0); mi.pose = 'M97';
    w.useCamera((t) => PUSH(0.1, 9, 28, [-1.5, ROAD.curb, 2.6, 10], [1.4, ROAD.curb - 1.2, 2.5, 5.2])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); m.stand(); m.sink.reset(MAN_SEAT); C.update(); }, actors: [mi, m],
      cues: [[cap(3) - 0.1, () => { mi.pose = 'M80'; mi.swap('flip'); }]] };
  },
  // ---- 10b 帰りは家族の迎えか、タクシー（黄色い車が来る） ----
  async s10b_pickup() {
    const w = await town({ poses: ['M73', 'M29'], store: 0 });
    const mi = w.minase([2.2, FACADE + 3.2], 0); mi.pose = 'M73';
    const C = TW.car(w.H, [-24, ROAD.far], '#e8c33c');
    const X = drive([[0, -24], [cap(2) + 0.3, -1.5], [DUR, -1.5]]);
    w.useCamera((t) => PUSH(0.06, 10, 30, [0, FACADE + 4.6, 2.8, 11.5], [0.8, FACADE + 3.6, 2.6, 8])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[cap(2), () => { mi.pose = 'M29'; mi.swap('flip'); }]],
      step: (t) => { C.x = X(t); C.update(); } };
  },
  // ---- 10c 位置情報を家族と共有（スマホを見せる） ----
  async s10c_gps() {
    const w = await town({ poses: ['M47', 'M75'], people: [[-9, -6.0], [12, -5.5]] });
    const mi = w.minase([0, WALK], 0); mi.pose = 'M47';
    w.useCamera((t) => PUSH(-0.1, 8, 26, [0, WALK, 2.3, 9.5], [0, WALK, 2.7, 4.4])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[cap(4) - 0.1, () => { mi.pose = 'M75'; mi.swap('flip'); }]] };
  },
  // ---- 11b 残った飲み物とコップは、捨てずに警察へ（交番の前、台の上のコップ） ----
  async s11b_cup() {
    const w = await town({ poses: ['M33', 'M80'], koban: 0 });
    const mi = w.minase([-1.6, FACADE + 3.2], 0); mi.pose = 'M33';
    const PRm = await import('../a/props.js'); PRm.boxes(w.H, 0.4, FACADE + 4.0, 0);
    const cp = TW.cup(w.H);
    w.useCamera((t) => PUSH(0.06, 9, 28, [0, FACADE + 3.8, 3.0, 11], [-0.8, FACADE + 3.4, 2.4, 5.2])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi],
      cues: [[cap(3) - 0.1, () => { mi.pose = 'M80'; mi.swap('flip'); }]],
      step: () => { cp.position.set(0.4, 1.3, FACADE + 4.0); } };
  },
  // ---- 11c 友だちがふらついたら、ひとりにしないで、いっしょに助けを呼ぶ ----
  async s11c_friend() {
    const w = await town({ poses: ['M106', 'M100'], store: 0, people: [[-0.4, FACADE + 3.6, 3.3, true]] });
    const mi = w.minase([1.3, FACADE + 3.2], 0); mi.pose = 'M106';
    w.useCamera((t) => PUSH(0.06, 8, 28, [0.4, FACADE + 4.4, 2.6, 10], [0.5, FACADE + 3.4, 2.4, 5.4])(ease(t / DUR)));
    return { w, start: () => { mi.stand(); }, actors: [mi], cues: [[cap(4) - 0.1, () => { mi.pose = 'M100'; mi.swap('flip'); }]],
      step: (t) => { const p = w.people[0]; if (p) p.group.rotation.z = Math.sin(t * 2.4) * 0.09 * Math.min(1, t / 1.0); } };
  },
  // ---- 12 しめ：顔のアップ（真剣 → 自信 → こちらを見る） ----
  async s12_face() {
    const w = await town({ poses: ['M59', 'M64', 'M49'], store: 0 });
    const mi = w.minase([0, WALK + 1.0], 0); mi.pose = 'M59';
    w.useCamera(shots([
      { from: 0, cam: (u) => Z(0, WALK + 1.0, 0.1 - 0.06 * u, 3, 14, 3.0, 1.55 - 0.08 * u) },
      { from: cap(2) - 0.1, cam: (u) => Z(0, WALK + 1.0, -0.05, 3, 14, 3.0, 1.45 - 0.08 * u) },
      { from: cap(3) - 0.1, cam: (u) => Z(0, WALK + 1.0, 0, 3, 14, 3.05, 1.3 - 0.06 * u) },
    ]));
    return { w, start: () => { mi.stand(); }, actors: [mi],
      cues: [[cap(2) - 0.1, () => { mi.pose = 'M64'; mi.swap('cut'); }], [cap(3) - 0.1, () => { mi.pose = 'M49'; mi.swap('cut'); }]] };
  },
  // ---- 13 最後：最初の画へ（車の中、紙コップが近づく） ----
  async s13_loop() {
    const w = await town({ poses: ['M50'] });
    const R = rig(w, -2, 'M50'), cp = TW.cup(w.H);
    const X = drive([[0, -2.4], [DUR, -2]]);
    w.useCamera((t) => PUSH(0, 5, 16, [X(t) + 0.4, ROAD.far, 2.6, 4.2], [X(t) + 1.1, ROAD.far, 3.0, 1.7], 3)(ease(t / DUR)));
    return { w, start: () => { R.start(); }, actors: [R.mi, R.m],
      step: (t) => { R.C.x = X(t); R.place(); const u = ease(t / DUR); cp.position.set(lerp(R.m.x + 0.9, R.mi.x - 0.6, u), 2.25, ROAD.far - 0.3); } };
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
