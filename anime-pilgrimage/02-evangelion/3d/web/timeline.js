// Timeline for "Evangelion in Real Life" (Hakone). Seconds of the finished video, paced to the narration (voice.js).
// Local coordinates: x = east, z = south (metres from the scene origin), heading 0 = looking north, 90 = east.
import { VOICE, SUBS, CAPTIONS, DURATION } from './voice.js';

const CREDIT = 'UNOFFICIAL FAN MAP  ·  DATA: GSI JAPAN, KANAGAWA PREF., PLATEAU (MLIT)';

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

// The pictures below are laid out on a plan of 57 s; CUES ties plan seconds to the spoken words, so the film follows the narration.
const PLAN = 57, at = (k, d = 0) => VOICE[k][0] + d, sub2 = (k, n) => SUBS.filter(q => q[0] > VOICE[k][0] - 0.1)[n][0];
const CUES = [[0, 0], [3.0, at('i2', -0.75)], [5.6, at('h1', -0.15)], [7.0, at('h1', 1.35)], [11.2, at('intro', -0.15)], [12.8, at('intro', 1.05)], [15.4, at('s1a', -0.1)], [16.8, at('s1a', 1.25)], [18.1, at('s1b', 0.75)], [26.8, at('s2a', -0.1)], [28.4, at('s2a', 1.6)],
  [30.7, sub2('s2b', 1) - 0.25], [34.6, at('s3a', -0.1)], [36.3, at('s3a', 1.6)], [41.8, at('s4a', -0.05)], [43.8, at('s4a', 2.1)], [48.4, at('m1', -0.15)], [50.0, at('m1', 1.4)], [53.4, at('end', -0.1)], [PLAN, DURATION]];
const toPlan = pchip(CUES.map(c => c[1]), CUES.map(c => c[0])), toFilm = pchip(CUES.map(c => c[0]), CUES.map(c => c[1]));
const CITY = [18.1, 34.9];                      // the fictional city is up between these times
const SHOT = 30.7;                              // the light leaves Mt. Futago
export function buildTimeline(sc, { groundHeight }) {
  const site = Object.fromEntries(sc.sites.map(s => [s.key, s])), P = (x, z, up = 0) => ({ x, z, y: groundHeight(x, z) + up }), A = (x, y, z) => ({ x, y, z });
  const all = A(2100, 700, 1500), town = A(-2200, 720, -2950), peak = P(site.futago.x, site.futago.z, 0), stn = A(6676, 99, 768);
  const wide = A(-1500, 800, 800);
  // ---- camera keys: [second, target, heading, pitch, dist, fov]
  const keys = [
    [0.0, wide, 316, 27, 12500, 44],
    [5.6, A(-1900, 800, 1300), 312, 22, 8800, 44],
    [7.0, A(-1950, 742, 3650), 304, 4.5, 1750, 42],
    [11.2, A(-2350, 742, 3400), 303, 3.4, 1650, 42],
    [12.8, all, 360, 58, 25500],
    [15.4, all, 360, 57, 25000],
    [16.8, A(-2250, 640, -3050), 538, 14.5, 2680, 44],
    [19.4, A(-2250, 650, -3000), 540, 14.0, 2600, 44],
    [22.6, A(-2200, 730, -2950), 596, 15, 2450, 42],
    [25.2, A(-2200, 770, -2900), 646, 9, 2600, 40],
    [26.8, A(-2200, 780, -2900), 651, 7.5, 2550, 40],
    [28.4, peak, 690, 13, 900, 44],
    [30.4, peak, 691, 10, 520, 46],
    [31.2, A(1500, 1160, 3400), 691, 11, 760, 48],
    [33.4, A(-500, 1300, 500), 694, 24, 9200, 44],
    [34.6, A(-600, 1250, 200), 696, 25, 9400, 44],
    [35.4, A(-690, 1230, -260), 662, 19, 2300, 50],
    [36.3, A(-730, 1150, -420), 658, 13.5, 580, 56],
    [38.4, A(-740, 1098, -480), 653, 10, 470, 56],
    [41.8, A(-744, 1019, -607), 645, 4, 300, 54],
    [42.05, A(-420, 1130, -560), 656, 11, 520, 52],
    [42.7, A(4600, 700, 250), 728, 26, 3300, 46],
    [43.8, A(6560, 104, 850), 770, 24, 430, 44],
    [45.6, stn, 766, 21, 215, 46],
    [48.4, stn, 716, 24, 205, 46],
    [49.1, A(4709, 900, 1768), 694, 21, 2300, 44],
    [50.0, A(1500, 1070, 3400), 662, 6, 2700, 42],
    [53.4, A(1500, 1070, 3400), 657, 5.5, 2600, 42],
    [PLAN, wide, 676, 27, 12500, 44],
  ];
  const ts = keys.map(k => k[0]), col = g => pchip(ts, keys.map(g)), f = { x: col(k => k[1].x), y: col(k => k[1].y), z: col(k => k[1].z), heading: col(k => k[2]), pitch: col(k => k[3]), ld: col(k => Math.log(k[4])), fov: col(k => k[5] || 42) };

  const ja = s => `<span class="ja">${s}</span>`;
  const scenes = [
    { a: -1, b: 6.2, title: 'EVANGELION<br><em>in Real Life</em>' },
    { a: 6.4, b: 11.7, title: 'Hakone', place: 'Kanagawa, Japan' + ja('神奈川県・箱根') },
    { a: 11.9, b: 15.8, title: 'Four<br><em>Spots</em>' },
    { a: 16.0, b: 18.3, num: '1', title: 'Tokyo-3', place: 'Sengokuhara' + ja('仙石原'), tag: 'REAL LIFE', cont: 1 },
    { a: 18.3, b: 27.0, num: '1', title: 'Tokyo-3', place: 'Sengokuhara' + ja('仙石原'), tag: 'IN THE ANIME', cont: -2 },
    { a: 27.2, b: 35.0, num: '2', title: 'Operation Yashima', place: 'Mt. Futago' + ja('下二子山') },
    { a: 35.2, b: 42.0, num: '3', title: 'Shinji runs away', place: 'Owakudani' + ja('大涌谷'), tag: 'REPORTED SETTING' },
    { a: 42.2, b: 49.0, num: '4', title: 'The Station', place: 'Hakone-Yumoto Station' + ja('箱根湯本駅'), tag: 'REBUILT SINCE' },
    { a: 49.2, b: 53.8, title: 'Be a good fan', place: 'Mt. Futago is off limits' + ja('下二子山は入山禁止') },
    { a: 54.0, b: PLAN, title: 'Which anime<br><em>next?</em>' },
  ];
  const io = x => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
  const wipe = T => { if (T > 6.3) return null; const g = io((T - 3.0) / 1.3), open = io(T / 0.45) * (1 - io((T - 5.8) / 0.42)); return { x: mix(700, 540, g), y: mix(905, 880, g), r: mix(300, 395, g) * open, zoom: io((T - 3.1) / 1.5), t: T }; };
  // photos supplied by the user (3d/private, not in git) and our own graphic (power.js); a and b are seconds of the finished film
  const cards = [
    { id: 'lake', a: 9.72, b: 12.15, h: 600, label: 'Lake Ashi' },
    { id: 'power', a: 29.5, b: 31.52, y: 520, h: 822, label: "All of Japan's power", draw: true },
    { id: 'owakudani', a: 37.5, b: 39.75, h: 625, label: 'Owakudani' },
    { id: 'station', a: 49.6, b: 51.42, h: 600, label: 'Today' },
  ].map(c => ({ x: 90, y: 660, w: 900, ...c }));
  const lab = (n, en, j) => `${n ? `<i>${n}</i>` : ''}${en}${j ? ja(j) : ''}`;
  const pins = [
    { id: 'l1', a: 7.4, b: toPlan(9.72), p: A(-2150, 724, 3500), html: lab('', 'Lake Ashi', '芦ノ湖'), stem: 90, shift: 120 }, { id: 'l2', a: 7.9, b: 11.4, p: A(-27512, 3770, -13435), html: lab('', 'Mt. Fuji', '富士山'), stem: 80 },
    { id: 'o1', a: 12.7, b: 15.5, p: P(-2200, -2950), html: lab('1', 'Tokyo-3'), stem: 110, small: true }, { id: 'o2', a: 13.0, b: 15.5, p: peak, html: lab('2', 'Operation Yashima'), stem: 70, down: true, small: true, shift: -30 },
    { id: 'o3', a: 13.3, b: 15.5, p: P(-735, -395), html: lab('3', 'Shinji runs away'), stem: 60, small: true, shift: 170 }, { id: 'o4', a: 13.6, b: 15.5, p: P(6690, 748), html: lab('4', 'The Station'), stem: 80, small: true, shift: -70 },
    { id: 't2', a: 24.4, b: 26.9, p: A(-27512, 3770, -13435), html: lab('', 'Mt. Fuji', '富士山'), stem: 24, shift: 70 },
    { id: 'y1', a: 28.4, b: toPlan(29.6), p: { ...peak, y: peak.y + 10 }, html: lab('', 'Sniper position', '下二子山'), stem: 130 }, { id: 'y2', a: 32.9, b: 34.9, p: A(-2200, 960, -2950), html: lab('', 'Tokyo-3'), stem: 70, small: true }, { id: 'y3', a: 32.9, b: 34.9, p: peak, html: lab('', '7.6 km away'), stem: 70, small: true, shift: -60 },
    { id: 'w1', a: 39.4, b: 41.8, p: A(-27512, 3770, -13435), html: lab('', 'Mt. Fuji', '富士山'), stem: 24, shift: 60 },
    { id: 's1', a: 45.2, b: toPlan(49.7), p: A(6690, 109, 748), html: lab('', 'Hakone-Yumoto Station', '箱根湯本駅'), stem: 110 }, { id: 'm1', a: 50.2, b: 53.6, p: peak, html: lab('', 'No entry', '入山禁止'), stem: 110 },
  ];
  function frame(film) {
    const t = toPlan(film), sub = CAPTIONS.find(q => film >= q[0] && film < q[1]);
    const cam = { x: f.x(t), y: f.y(t), z: f.z(t), heading: f.heading(t), pitch: f.pitch(t), dist: Math.exp(f.ld(t)), fov: f.fov(t) }; cam.clear = cam.dist > 300 ? 25 : 14;
    if (t > 16.2 && t < 27.4) cam.shadow = 900; const s = scenes.find(q => t >= q.a && t < q.b), alpha = !s ? 1 : fade(t, s.cont < 0 ? -1 : s.a, s.cont === 1 ? 999 : s.b, 0.25);
    const ui = s ? { num: s.num, title: s.title, place: s.place, tag: s.tag, alpha } : {};
    const ps = pins.filter(q => t >= q.a && t < q.b).map(q => ({ id: q.id, html: q.html, x: q.p.x, y: q.p.y, z: q.p.z, stem: q.stem, small: q.small, down: q.down, shift: q.shift, alpha: fade(t, q.a, q.b, 0.3) }));
    const cs = cards.filter(c => film > c.a && film < c.b).map(c => ({ ...c, in: io((film - c.a) / 0.2), out: io((c.b - film) / 0.2), k: (film - c.a) / (c.b - c.a) }));
    const city = t > CITY[0] && t < CITY[1] ? t - CITY[0] : 0, beam = t > SHOT && t < 35.0 ? { head: Math.min(1, (t - SHOT) / 1.5), alpha: fade(t, SHOT, 35.0, 0.25) } : null, ring = t > 50 && t < 53.7 ? { x: peak.x, y: peak.y, z: peak.z, r: 380 + 14 * Math.sin(t * 5), alpha: fade(t, 50, 53.7, 0.3) } : null;
    const train = t > 42.2 && t < 49.4 ? -62 - 250 * Math.pow(Math.max(0, 1 - (t - 42.2) / 5.8), 2) : null;      // metres from the station, slowing down
    return { cam, ui, sub: sub ? sub[2] : '', pins: ps, cards: cs, wipe: wipe(t), city, beam, ring, trainAt: train, live: t > 34.4 && t < 49.6, credit: CREDIT };
  }
  return { duration: DURATION, frame, cards, stills: [['00_top', 1.6], ['01_lake_ashi', 10.4], ['02_overview', 14.6], ['03_sengokuhara', 17.6], ['04_tokyo3_rising', 21.4], ['05_tokyo3_fuji', 26.0], ['06_yashima', 30.2], ['07_light', 34.0], ['08_owakudani', 39.4], ['09_station', 46.6], ['10_manners', 51.6]].map(([n, t]) => [n, +toFilm(t).toFixed(2)]) };
}
