// Timeline for "Slam Dunk in Real Life". Camera, titles and pins are written in draft seconds (0-56); WARP maps the
// finished video (45 s, paced to the narration in voice.js) onto them. Subtitles follow the narration directly.
// Local coordinates: x = east, z = south (metres from the scene origin), heading 0 = looking north, 90 = east.

import { VOICE, DURATION } from './voice.js';

const CREDIT = 'UNOFFICIAL FAN MAP  ·  DATA: GSI JAPAN, KANAGAWA PREF.';

// monotone cubic (PCHIP) through (t, v) keys: smooth, no overshoot
function pchip(ts, vs) {
  const n = ts.length, d = [], m = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) d.push((vs[i + 1] - vs[i]) / (ts[i + 1] - ts[i]));
  for (let i = 1; i < n - 1; i++) {
    if (d[i - 1] * d[i] > 0) {
      const w1 = 2 * (ts[i + 1] - ts[i]) + (ts[i] - ts[i - 1]), w2 = (ts[i + 1] - ts[i]) + 2 * (ts[i] - ts[i - 1]);
      m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]);
    }
  }
  return t => {
    if (t <= ts[0]) return vs[0];
    if (t >= ts[n - 1]) return vs[n - 1];
    let i = 0; while (t > ts[i + 1]) i++;
    const h = ts[i + 1] - ts[i], s = (t - ts[i]) / h, s2 = s * s, s3 = s2 * s;
    return (2 * s3 - 3 * s2 + 1) * vs[i] + (s3 - 2 * s2 + s) * h * m[i] + (-2 * s3 + 3 * s2) * vs[i + 1] + (s3 - s2) * h * m[i + 1];
  };
}
const fade = (t, a, b, w = 0.35) => Math.max(0, Math.min(1, (t - a) / w, (b - t) / w));

// [video second, draft second]
const WARP = [[0, 0], [1.5, 1.6], [2.8, 3.0], [3.3, 3.55], [4.5, 4.8], [7.0, 7.5], [8.4, 9.0], [9.3, 10.0], [10.4, 11.3], [11.3, 12.3], [12.0, 13.05], [12.5, 13.5], [13.7, 14.6], [15.9, 17.4], [16.8, 19.0],
  [18.5, 21.0], [20.7, 24.4], [22.8, 28.0], [24.8, 30.3], [26.6, 32.4], [28.2, 35.2], [30.0, 38.0], [31.4, 39.6], [32.8, 41.2], [36.0, 46.8], [37.6, 48.6], [40.7, 52.0], [42.2, 53.6], [DURATION, 56]];
const draft = pchip(WARP.map(k => k[0]), WARP.map(k => k[1]));
const video = d => { let a = 0, b = DURATION; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (draft(m) < d) a = m; else b = m; } return +((a + b) / 2).toFixed(2); };

export function buildTimeline(sc, { groundHeight, enoden }) {
  const site = Object.fromEntries(sc.sites.map(s => [s.key, s]));
  const P = (x, z, up = 0) => ({ x, z, y: groundHeight(x, z) + up });
  const X = P(1098.2, 378.6);                    // Kamakura-Koko-Mae No.1 crossing (rail x road, from GSI vector data)
  const school = P(site.school.x - 25, site.school.z + 10);
  const gym = P(site.gym.x, site.gym.z), gymU = P(site.gym.x + 5, site.gym.z + 20, 6);
  const XU = P(X.x - 1, X.z, 4), XR = P(X.x - 3.2, X.z - 6.6, 2.3);   // XR: seen from the slope, at about eye level above the road
  const beachA = P(-1950, -548), beachB = P(-1500, -338);   // along the Kugenuma shoreline, west -> east
  const beachPin = P(-1800, -515);
  const park = P(X.x - 17, X.z - 18);             // open plot north-west of the crossing, read from the aerial photo; that it is the park is inferred
  const mid = P(-1500, -4300);

  // ---- camera keys: [t, target, heading, pitch, dist, fov]
  const keys = [
    [0.0, X, 180, 88, 5200],
    [1.6, XR, 185, 18, 82, 47],
    [3.0, XR, 186, 6, 35, 50],
    [3.6, XU, 183, 32, 230, 46],
    [4.8, mid, 180, 52, 34000],
    [7.4, mid, 180, 51, 33000],
    [9.0, XU, 104, 40, 330, 44],
    [10.0, XU, 97, 15, 88, 44],
    [11.3, XU, 138, 37, 128, 44],
    [12.3, XR, 184, 13, 58, 47],
    [12.7, XR, 185, 11, 54, 47],
    [13.05, XR, 186, 24, 92, 47],
    [13.5, XU, 188, 27, 200, 46],
    [14.6, X, 212, 17, 420, 46],
    [17.4, X, 261, 13, 740, 50],
    [18.9, X, 267, 12.5, 760, 50],
    [21.0, P((X.x + school.x) / 2, (X.z + school.z) / 2), 330, 24, 560],
    [24.0, school, 378, 30, 500],
    [28.0, school, 392, 32, 480],
    [30.3, P(-1500, -4300), 345, 42, 4200],
    [32.4, gymU, 338, 26, 330],
    [35.2, gymU, 300, 19, 270],
    [38.0, gymU, 262, 22, 320],
    [39.6, P(-2500, -3500), 150, 36, 3600],
    [41.2, beachA, 118, 16, 680],
    [46.8, beachB, 150, 11, 720],
    [48.6, park, 62, 40, 170],
    [52.0, park, 38, 38, 135],
    [53.6, X, 120, 60, 1500],
    [56.0, X, 180, 88, 5200],
  ];
  const ts = keys.map(k => k[0]);
  const f = {
    x: pchip(ts, keys.map(k => k[1].x)), y: pchip(ts, keys.map(k => k[1].y)), z: pchip(ts, keys.map(k => k[1].z)),
    heading: pchip(ts, keys.map(k => k[2])), pitch: pchip(ts, keys.map(k => k[3])), ld: pchip(ts, keys.map(k => Math.log(k[4]))), fov: pchip(ts, keys.map(k => k[5] || 42)),
  };
  const sX = enoden.nearest(X.x, X.z);

  // ---- scenes (top block)
  const scenes = [
    { a: 3.0, b: 8.0, title: 'SLAM DUNK<br><em>in Real Life</em>' },
    { a: 8.0, b: 19.0, num: '1', title: 'The Opening', place: 'Kamakura-Koko-Mae crossing<span class="ja">鎌倉高校前の踏切</span>' },
    { a: 19.0, b: 28.0, num: '2', title: 'Ryonan High', place: 'Kamakura High School<span class="ja">鎌倉高校</span>', tag: 'FANS SAY' },
    { a: 28.0, b: 38.0, num: '3', title: 'The Game Arena', place: 'Akibadai Gymnasium<span class="ja">秋葉台文化体育館</span>', tag: 'REPORTED MODEL' },
    { a: 38.0, b: 47.0, num: '4', title: 'The Final Chapter', place: 'Kugenuma Beach<span class="ja">鵠沼海岸</span>', tag: 'REPORTED SETTING' },
    { a: 47.0, b: 52.0, title: 'Be a good fan', place: 'Koshigoe Rakko Park<span class="ja">腰越ラッコ公園</span>' },
    { a: 52.0, b: 56.0, title: 'Which anime<br><em>next?</em>' },
  ];
  // ---- subtitles: on screen while the line is spoken, plus a moment to finish reading
  const text = {
    hook1: 'You know <b>this crossing.</b>',
    hook2: "It's <b>real.</b>",
    intro: '<b>Four</b> Slam Dunk spots,<br>one coastline near Tokyo.',
    s1a: 'Spot one: the crossing<br>from the <b>anime opening.</b>',
    s1b: '<b>Kamakura-Koko-Mae,</b><br>on the Enoden line.',
    s2a: 'Up the hill is<br><b>Kamakura High School.</b>',
    s2b: "Fans say it's the model<br>for <b>Ryonan High.</b>",
    s3a: 'Inland,<br><b>Akibadai Gymnasium:</b>',
    s3b: 'said to be the model<br>for a <b>game venue.</b>',
    s4a: 'And <b>Kugenuma Beach,</b>',
    s4b: "said to be the setting of<br>the manga's <b>final chapter.</b>",
    m1: 'Please <b>stay off the road.</b>',
    m2: 'Use the <b>photo spot</b><br>in the park next door.',
    end: 'Which anime should we<br><b>map next?</b>',
  };
  const spoken = Object.entries(VOICE), subs = spoken.map(([k, [a, b]], i) => [Math.max(0, a - 0.1), Math.min(b + 1.1, i + 1 < spoken.length ? spoken[i + 1][1][0] - 0.1 : DURATION), text[k]]);
  // ---- pins
  const lab = (n, en, ja) => `${n ? `<i>${n}</i>` : ''}${en}${ja ? `<span class="ja">${ja}</span>` : ''}`;
  const pins = [
    { id: 'o1', a: 4.6, b: 7.35, p: X, html: lab('1', 'The Opening'), stem: 170, shift: -40, small: true },
    { id: 'o2', a: 5.0, b: 7.35, p: school, html: lab('2', 'Ryonan High'), stem: 46, shift: -110, down: true, small: true },
    { id: 'o3', a: 5.4, b: 7.35, p: gym, html: lab('3', 'The Game Arena'), stem: 70, shift: -60, small: true },
    { id: 'o4', a: 5.8, b: 7.35, p: beachPin, html: lab('4', 'The Final Chapter'), stem: 60, shift: 150, small: true },
    { id: 's1', a: 9.4, b: 18.9, p: X, html: lab('', 'The crossing', '鎌倉高校前1号踏切'), stem: 150 },
    { id: 's2', a: 23.0, b: 27.9, p: school, up: 16, html: lab('', 'Kamakura High School', '県立鎌倉高校'), stem: 130 },
    { id: 's3', a: 33.0, b: 37.9, p: gym, up: 22, html: lab('', 'Akibadai Gymnasium', '秋葉台文化体育館'), stem: 130 },
    { id: 's4', a: 41.6, b: 46.9, p: P(-1640, -446), html: lab('', 'Kugenuma Beach', '鵠沼海岸'), stem: 150 },
    { id: 's5', a: 48.8, b: 51.9, p: park, html: lab('', 'Photo spot', '撮影コーナー'), stem: 150 },
  ];

  function frame(T) {
    const t = draft(T);
    const cam = { x: f.x(t), y: f.y(t), z: f.z(t), heading: f.heading(t), pitch: f.pitch(t), dist: Math.exp(f.ld(t)), fov: f.fov(t) };
    const s = scenes.find(q => t >= q.a && t < q.b);
    const ui = s ? { num: s.num, title: s.title, place: s.place, tag: s.tag, big: s.big, alpha: fade(t, s.a, s.b, 0.25) } : {};
    const sub = subs.find(q => T >= q[0] && T < q[1]);
    const ps = pins.filter(q => t >= q.a && t < q.b).map(q => ({ id: q.id, html: q.html, x: q.p.x, y: q.p.y + (q.up || 0), z: q.p.z, stem: q.stem, small: q.small, down: q.down, shift: q.shift, alpha: fade(t, q.a, q.b, 0.3) }));
    // trains: one through the crossing in the hook, one the other way in scene 1
    let train = null;
    if (t < 4.2) train = sX + (T - 2.35) * 11;
    else if (t > 8.5 && t < 19) train = sX - (T - 11.2) * 10;
    else if (t > 52.5) train = sX + (T - 44.2) * 11;
    const rail = Math.max(fade(t, 3.6, 8.6, 0.5), fade(t, 14.0, 22, 0.7) * 0.9, fade(t, 28.5, 32.5, 0.5), fade(t, 38.5, 48.2, 0.6) * 0.9);
    const ring = t >= 48.6 && t < 52 ? { x: park.x, y: park.y, z: park.z, r: 17 + 1.2 * Math.sin(T * 5), alpha: fade(t, 48.6, 52, 0.3) } : null;
    return { cam, ui, sub: sub ? sub[2] : '', pins: ps, train, rail, ring, credit: CREDIT };
  }
  return {
    duration: DURATION, frame,
    stills: [['00_top', 0.25], ['01_hook', 2.5], ['02_overview', 6.6], ['03_opening_sea', 11.6], ['04_opening_enoshima', 18.5],
             ['05_ryonan', 26.0], ['06_arena', 35.0], ['07_final_chapter', 44.0], ['08_manners', 50.3], ['09_outro', 54.4]].map(([n, d]) => [n, video(d)]),
  };
}
