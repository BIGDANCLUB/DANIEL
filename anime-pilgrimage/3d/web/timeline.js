// Timeline for "Slam Dunk in Real Life". Everything is in seconds of the finished video, paced to the narration (voice.js).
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

export function buildTimeline(sc, { groundHeight, enoden }) {
  const site = Object.fromEntries(sc.sites.map(s => [s.key, s]));
  const P = (x, z, up = 0) => ({ x, z, y: groundHeight(x, z) + up });
  const X = P(1098.2, 378.6);                    // Kamakura-Koko-Mae No.1 crossing (rail x road, from GSI vector data)
  const school = P(site.school.x - 25, site.school.z + 10);
  const gym = P(site.gym.x, site.gym.z), gymU = P(site.gym.x + 5, site.gym.z + 20, 6);
  const XU = P(X.x - 1, X.z, 4), XE = P(X.x + 2.2, X.z - 0.6, 2.4);   // XE: eye level on the slope side, the angle of the anime scene and of the photo
  const bay = P(-1500, -1500), island = P(-915, 900, 40), surf = P(-1500, -300, 5), surf2 = P(-1570, -315, 5);
  const beachA = P(-1950, -548), beachB = P(-1500, -338);   // along the Kugenuma shoreline, west -> east
  const beachPin = P(-1800, -515);
  const park = P(X.x - 17, X.z - 18);             // open plot north-west of the crossing, read from the aerial photo; that it is the park is inferred
  const mid = P(-1500, -4300);

  // ---- camera keys: [second, target, heading, pitch, dist, fov]
  const keys = [
    [0.0, bay, 300, 34, 12000, 44],
    [5.4, P(-1400, -1200), 296, 30, 8600, 44],
    [7.0, island, 286, 10, 1750, 40],
    [8.6, island, 281, 9, 1400, 40],
    [9.8, surf, 272, 7, 430, 46],
    [11.3, surf2, 269, 7, 400, 46],
    [12.7, mid, 180, 52, 34000],
    [14.5, mid, 180, 51, 33000],
    [15.6, XU, 192, 46, 420, 46],
    [16.4, XE, 199, -4, 12.6, 66],
    [21.4, XE, 202, -4, 11.6, 66],
    [22.4, XE, 201, 0, 12.4, 66],
    [22.85, XE, 196, 16, 30, 60],
    [23.5, XU, 197, 27, 200, 46],
    [24.5, X, 214, 17, 420, 46],
    [26.2, X, 260, 13, 740, 50],
    [27.2, X, 267, 12.5, 760, 50],
    [28.9, P((X.x + school.x) / 2, (X.z + school.z) / 2), 330, 24, 560],
    [30.9, school, 378, 30, 500],
    [33.2, school, 392, 32, 480],
    [35.2, P(-1500, -4300), 345, 42, 4200],
    [37.0, gymU, 338, 26, 330],
    [38.6, gymU, 300, 19, 270],
    [40.4, gymU, 262, 22, 320],
    [41.8, P(-2500, -3500), 150, 36, 3600],
    [43.2, beachA, 118, 16, 680],
    [46.4, beachB, 150, 11, 720],
    [48.0, park, 62, 40, 170],
    [51.1, park, 38, 38, 135],
    [52.6, X, 6, 45, 1500],
    [DURATION, bay, -60, 34, 12000, 44],
  ];
  const ts = keys.map(k => k[0]);
  const f = {
    x: pchip(ts, keys.map(k => k[1].x)), y: pchip(ts, keys.map(k => k[1].y)), z: pchip(ts, keys.map(k => k[1].z)),
    heading: pchip(ts, keys.map(k => k[2])), pitch: pchip(ts, keys.map(k => k[3])), ld: pchip(ts, keys.map(k => Math.log(k[4]))), fov: pchip(ts, keys.map(k => k[5] || 42)),
  };
  const sX = enoden.nearest(X.x, X.z);

  // ---- scenes (top block)
  const scenes = [
    { a: -1, b: 6.2, title: 'SLAM DUNK<br><em>in Real Life</em>' },
    { a: 6.4, b: 11.6, title: 'Shonan', place: 'Kanagawa, Japan<span class="ja">神奈川県・湘南</span>' },
    { a: 11.8, b: 15.2, title: 'Four<br><em>Spots</em>' },
    { a: 15.4, b: 21.5, num: '1', title: 'The Opening', cont: 1 },
    { a: 21.5, b: 27.2, num: '1', title: 'The Opening', place: 'Kamakura-Koko-Mae crossing<span class="ja">鎌倉高校前の踏切</span>', cont: -1 },
    { a: 27.2, b: 33.2, num: '2', title: 'Ryonan High', place: 'Kamakura High School<span class="ja">鎌倉高校</span>', tag: 'FANS SAY' },
    { a: 33.2, b: 40.4, num: '3', title: 'The Game Arena', place: 'Akibadai Gymnasium<span class="ja">秋葉台文化体育館</span>', tag: 'REPORTED MODEL' },
    { a: 40.4, b: 46.6, num: '4', title: 'The Final Chapter', place: 'Kugenuma Beach<span class="ja">鵠沼海岸</span>', tag: 'REPORTED SETTING' },
    { a: 46.6, b: 51.1, title: 'Be a good fan', place: 'Koshigoe Rakko Park<span class="ja">腰越ラッコ公園</span>' },
    { a: 51.1, b: DURATION, title: 'Which anime<br><em>next?</em>' },
  ];
  // ---- the opening inset: Japan, then Kanagawa
  const io = x => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
  const wipe = T => {
    if (T > 6.3) return null; const g = io((T - 3.0) / 1.3), open = io((T - 0.0) / 0.45) * (1 - io((T - 5.8) / 0.42));
    return { x: mix(765, 540, g), y: mix(905, 880, g), r: mix(275, 395, g) * open, zoom: io((T - 3.1) / 1.5), t: T };
  };
  // ---- pictures supplied by the user (3d/private, not in git): [file, from, to, left, top, width, height, label, credit]
  const cards = [
    { id: 'cover', a: -1, b: 3.35, x: 58, y: 612, w: 400, h: 600, credit: '© Takehiko Inoue', tilt: -3 },
    { id: 'anime', a: 16.3, b: 18.95, x: 90, y: 318, w: 900, h: 604, label: 'Anime', credit: '© Takehiko Inoue, Toei Animation' },
    { id: 'photo', a: 18.75, b: 21.35, x: 90, y: 318, w: 900, h: 604, label: 'Real life' },
    { id: 'station', a: 23.7, b: 26.9, x: 135, y: 1030, w: 640, h: 480, label: 'The station' },
    { id: 'arena', a: 33.9, b: 37.35, x: 90, y: 520, w: 900, h: 598, label: 'Manga', credit: '© Takehiko Inoue' },
    { id: 'beach', a: 41.0, b: 44.2, x: 90, y: 520, w: 900, h: 536, label: 'Manga', credit: '© Takehiko Inoue' },
    { id: 'highfive', a: 51.75, b: 55.2, x: 90, y: 500, w: 900, h: 647, credit: '© Takehiko Inoue' },
  ];
  // ---- subtitles: on screen while the line is spoken, plus a moment to finish reading
  const text = {
    i1: 'The real-life inspiration<br>for <b>Slam Dunk</b> is right here:',
    i2: '<b>Shonan,</b><br>in Kanagawa, Japan.',
    i3: 'Shonan is famous for<br>surfing, beaches, and<br><b>this view of Mt. Fuji.</b>',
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
    { id: 'i1', a: 7.0, b: 8.9, p: P(-915, 1087, 60), html: lab('', 'Enoshima', '江の島'), stem: 120, shift: 130 },
    { id: 'i2', a: 9.2, b: 11.3, p: P(-69300, -5600), html: lab('', 'Mt. Fuji', '富士山'), stem: 90 },
    { id: 'o1', a: 12.5, b: 14.6, p: X, html: lab('1', 'The Opening'), stem: 170, shift: -40, small: true },
    { id: 'o2', a: 12.8, b: 14.6, p: school, html: lab('2', 'Ryonan High'), stem: 46, shift: -110, down: true, small: true },
    { id: 'o3', a: 13.1, b: 14.6, p: gym, html: lab('3', 'The Game Arena'), stem: 70, shift: -60, small: true },
    { id: 'o4', a: 13.4, b: 14.6, p: beachPin, html: lab('4', 'The Final Chapter'), stem: 60, shift: 150, small: true },
    { id: 's1', a: 23.1, b: 27.0, p: X, html: lab('', 'The crossing', '鎌倉高校前1号踏切'), stem: 150 },
    { id: 's2', a: 30.2, b: 33.1, p: school, up: 16, html: lab('', 'Kamakura High School', '県立鎌倉高校'), stem: 130 },
    { id: 's3', a: 37.5, b: 40.3, p: gym, up: 22, html: lab('', 'Akibadai Gymnasium', '秋葉台文化体育館'), stem: 130 },
    { id: 's4', a: 44.2, b: 46.5, p: P(-1640, -446), html: lab('', 'Kugenuma Beach', '鵠沼海岸'), stem: 150 },
    { id: 's5', a: 48.2, b: 51.0, p: park, html: lab('', 'Photo spot', '撮影コーナー'), stem: 150 },
  ];

  function frame(t) {
    const cam = { x: f.x(t), y: f.y(t), z: f.z(t), heading: f.heading(t), pitch: f.pitch(t), dist: Math.exp(f.ld(t)), fov: f.fov(t) };
    cam.clear = cam.dist > 200 ? 12 : 1.4 + 3.6 * io((cam.dist - 20) / 40);                  // lowest height of the camera above the ground
    const s = scenes.find(q => t >= q.a && t < q.b);
    const ui = s ? { num: s.num, title: s.title, place: s.place, tag: s.tag, alpha: fade(t, s.cont === -1 ? -1 : s.a, s.cont === 1 ? 999 : s.b, 0.25), late: s.cont === -1 ? fade(t, s.a, 999, 0.25) : 1 } : {};
    const sub = subs.find(q => t >= q[0] && t < q[1]);
    const ps = pins.filter(q => t >= q.a && t < q.b).map(q => ({ id: q.id, html: q.html, x: q.p.x, y: q.p.y + (q.up || 0), z: q.p.z, stem: q.stem, small: q.small, down: q.down, shift: q.shift, alpha: fade(t, q.a, q.b, 0.3) }));
    const cs = cards.filter(c => t > c.a && t < c.b).map(c => ({ ...c, in: io((t - c.a) / 0.32), out: io((c.b - t) / 0.28), k: (t - c.a) / (c.b - c.a) }));
    // trains (centre of the four cars along the line): one enters the crossing while the photo is up, one far below at the end
    let train = null;
    if (t > 15.2 && t < 27.4) train = sX - 31 + (t - 19.3) * 9;
    else if (t > 51.6) train = sX - 60 + (t - 51.6) * 11;
    const rail = Math.max(fade(t, 12.0, 15.2, 0.4), fade(t, 24.2, 29.6, 0.6) * 0.9, fade(t, 33.7, 37, 0.4), fade(t, 40.8, 47.6, 0.6) * 0.9);
    const ring = t >= 48.0 && t < 51.1 ? { x: park.x, y: park.y, z: park.z, r: 17 + 1.2 * Math.sin(t * 5), alpha: fade(t, 48.0, 51.1, 0.3) } : null;
    return { cam, ui, sub: sub ? sub[2] : '', pins: ps, cards: cs, wipe: wipe(t), train, rail, ring, credit: CREDIT };
  }
  return {
    duration: DURATION, frame, cards,
    stills: [['00_top', 1.6], ['01_shonan', 10.6], ['02_overview', 14.1], ['03_anime', 17.8], ['04_photo', 20.4], ['05_opening_enoshima', 26.8],
             ['06_ryonan', 31.8], ['07_arena', 38.6], ['08_final_chapter', 45.0], ['09_manners', 49.6], ['10_outro', 53.0]],
  };
}
