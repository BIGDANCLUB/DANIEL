// Timeline for "Your Name in Real Life". The camera path lives in one frame for all of Japan (web mercator) and is handed to the region it is over,
// so the long flights are one continuous move. The first seconds (SHOTS) are hard cuts; the end dives onto the stairs, where the film starts again.
// Local coordinates: x = east, z = south (metres from the region's origin), heading 0 = looking north, 90 = east.
import { CAPTIONS, DURATION, CUES, VOICE, HIT } from './voice.js';

const CREDIT = 'UNOFFICIAL FAN MAP  ·  DATA: GSI JAPAN, TOKYO DIGITAL TWIN (POINT CLOUD)';
function pchip(ts, vs) {                          // monotone cubic: smooth, no overshoot
  const n = ts.length, d = [], m = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) d.push((vs[i + 1] - vs[i]) / (ts[i + 1] - ts[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2];              // no easing at the two ends: the film starts and ends at full speed
  for (let i = 1; i < n - 1; i++) if (d[i - 1] * d[i] > 0) { const w1 = 2 * (ts[i + 1] - ts[i]) + (ts[i] - ts[i - 1]), w2 = (ts[i + 1] - ts[i]) + 2 * (ts[i] - ts[i - 1]); m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]); }
  return t => {
    if (t <= ts[0]) return vs[0]; if (t >= ts[n - 1]) return vs[n - 1];
    let i = 0; while (t > ts[i + 1]) i++;
    const h = ts[i + 1] - ts[i], s = (t - ts[i]) / h, s2 = s * s, s3 = s2 * s;
    return (2 * s3 - 3 * s2 + 1) * vs[i] + (s3 - 2 * s2 + s) * h * m[i] + (-2 * s3 + 3 * s2) * vs[i + 1] + (s3 - s2) * h * m[i + 1];
  };
}
const fade = (t, a, b, w = 0.3) => Math.max(0, Math.min(1, (t - a) / w, (b - t) / w)), io = x => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
const C = 40075016.686, norm = (lat, lon) => [(lon + 180) / 360, (1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2];

const PLAN = 58;                                  // the pictures are laid out on a plan of 58 s; CUES ties plan seconds to the spoken words
const toPlan = pchip(CUES.map(c => c[1]), CUES.map(c => c[0])), toFilm = pchip(CUES.map(c => c[0]), CUES.map(c => c[1]));
const SWITCH = [[0, 'yotsuya'], [27.1, 'hida'], [45.95, 'koumi'], [56.75, 'yotsuya']];      // handed over high above the ground, half way

export function buildTimeline({ regions, heightIn }) {
  const O = Object.fromEntries(Object.entries(regions).map(([n, r]) => { const { lat, lon } = r.sc.origin; return [n, { n: norm(lat, lon), K: C * Math.cos(lat * Math.PI / 180) }]; }));
  const G = (n, x, z) => [O[n].n[0] + x / O[n].K, O[n].n[1] + z / O[n].K], L = (n, g) => [(g[0] - O[n].n[0]) * O[n].K, (g[1] - O[n].n[1]) * O[n].K];
  const P = (n, x, z, up = 0) => ({ g: G(n, x, z), y: heightIn(n, x, z) + up }), Y = (n, x, y, z) => ({ g: G(n, x, z), y }), LL = (lat, lon, y) => ({ g: norm(lat, lon), y });
  const between = (a, b, k, y) => ({ g: [mix(a.g[0], b.g[0], k), mix(a.g[1], b.g[1], k)], y });
  const y = 'yotsuya', h = 'hida', q = 'koumi', stairs = Y(y, 78.6, 25.4, 32.9), foot = Y(y, -248, 39, 653), stn = Y(h, 233, 499, 132), town = Y(h, 130, 495, 60), lib = Y(h, -145, 497, -6), lake = Y(q, 0, 1126, -120), top = Y(y, 60, 25, 60);
  // ---- camera keys: [second, region whose metres "dist" is in, target, heading, pitch, dist, fov]
  const keys = [
    [4.6, y, top, 262, 63, 5200, 46],
    [5.3, y, Y(y, 68, 26, 50), 240, 52, 1300, 48],
    [6.1, y, Y(y, 77, 26, 36), 218, 25, 170, 52],
    [6.8, y, stairs, 211.4, 9, 32, 56],
    [8.4, y, stairs, 211.4, 7, 25, 56],
    [9.6, y, Y(y, 74.5, 28.4, 39.5), 212, 14, 28, 56],
    [11.2, y, Y(y, 75, 29, 38), 206, 31, 66, 50],
    [13.2, y, Y(y, 70, 30, 42), 182, 34, 130, 47],
    [15.6, y, Y(y, 40, 32, 90), 172, 28, 250, 46],
    [18.0, y, Y(y, -120, 34, 420), 160, 24, 270, 48],
    [19.7, y, foot, 144, 21, 92, 50],
    [23.2, y, foot, 167, 14, 58, 50],
    [24.6, y, Y(y, -500, 60, 560), 222, 36, 1500, 46],
    [26.1, y, between(foot, stn, .22, 1500), 282, 47, 88000, 44],
    [28.3, h, between(foot, stn, .93, 1500), 291, 50, 92000, 44],
    [29.9, h, Y(h, 170, 520, 80), 297, 37, 7200, 44],
    [31.2, h, town, 300, 25, 1000, 44],
    [32.6, h, stn, 298, 21, 170, 48],
    [36.6, h, stn, 328, 17, 92, 48],
    [38.2, h, lib, 336, 29, 165, 46],
    [41.7, h, lib, 386, 30, 125, 46],
    [42.7, h, Y(h, 200, 600, 0), 388, 44, 3600, 44],
    [45.2, h, between(lib, lake, .42, 1200), 366, 57, 66000, 44],
    [46.9, q, Y(q, 0, 1130, -60), 312, 33, 5200, 44],
    [48.2, q, lake, 284, 17, 920, 44],
    [53.0, q, lake, 236, 11, 540, 44],
    [54.2, q, Y(q, 60, 1160, -120), 240, 30, 5200, 44],
    [55.4, q, between(lake, top, .40, 900), 256, 58, 62000, 44],
    [56.3, y, between(lake, top, .97, 100), 261, 64, 16000, 45],
    [57.0, y, Y(y, 68, 26, 50), 244, 52, 1300, 48],
    [57.6, y, Y(y, 77, 26, 36), 218, 25, 170, 52],
    [58.0, y, stairs, 211.4, 10, 37, 56],
  ];
  const ts = keys.map(k => k[0]), col = f => pchip(ts, keys.map(f));
  // ---- the hook: three hard cuts, each moving from its first frame. [film start, region, from, to, stamp]; from / to: [target, heading, pitch, dist, fov]
  const itomori = Y(h, 5200, 1100, -5200);
  const SHOTS = [
    [0, y, [stairs, 211.4, 10, 37, 56], [stairs, 211.4, 6, 23, 56], ['REAL', 'yes', HIT.h1]],
    [VOICE.h2[0] - .05, h, [stn, 296, 20, 150, 48], [stn, 318, 16, 84, 48], ['REAL', 'yes', HIT.h2]],
    [VOICE.h3[0] - .05, h, [itomori, 34, 33, 13000, 46], [itomori, 78, 20, 3900, 46], ['NOT REAL', 'no', HIT.h3 + .42]],
  ], HOOK = VOICE.s1a[0] - .05, shotAt = film => film < HOOK ? SHOTS.findLastIndex(s => film >= s[0]) : -1;
  const f = { gx: col(k => k[2].g[0]), gy: col(k => k[2].g[1]), y: col(k => k[2].y), heading: col(k => k[3]), pitch: col(k => k[4]), ld: col(k => Math.log(k[5] / O[k[1]].K)), fov: col(k => k[6]) };

  const ja = s => `<span class="ja">${s}</span>`, lab = (n, en, j) => `${n ? `<i>${n}</i>` : ''}${en}${j ? ja(j) : ''}`;
  const scenes = [
    { a: -9, b: 4.4, title: 'YOUR NAME<br><em>in Real Life</em>' },
    { a: 4.4, b: 15.4, num: '1', title: 'The Stairs', place: 'Suga Shrine, Yotsuya, Tokyo' + ja('四谷・須賀神社') },
    { a: 15.7, b: 24.0, num: '2', title: 'The Footbridge', place: 'Shinanomachi Station, Tokyo' + ja('信濃町駅前歩道橋') },
    { a: 24.3, b: 30.4, title: 'Tokyo → Hida', place: 'about 240 km' },
    { a: 30.7, b: 37.4, num: '3', title: 'The Station', place: 'Hida-Furukawa Station, Gifu' + ja('飛騨古川駅') },
    { a: 37.6, b: 42.2, num: '3', title: 'The Library', place: 'Hida City Library, Gifu' + ja('飛騨市図書館') },
    { a: 42.4, b: 46.3, title: 'Itomori' },
    { a: 46.6, b: 53.4, num: '4', title: 'The First Image', place: 'Lake Matsubara, Nagano' + ja('長野県小海町・松原湖') },
    { a: 53.7, b: PLAN + 1, title: 'Which anime<br><em>next?</em>' },
  ];
  const wipe = t => { if (t < 4.95 || t > 7.35) return null; const g = io((t - 5.4) / .8), open = io((t - 5.0) / .3) * (1 - io((t - 7.0) / .3)); return { x: 750, y: 735, r: 285 * open, full: 285, zoom: g, t: t - 5.0 }; };
  const fuji = LL(35.3606, 138.7274, 3776);
  const pins = [
    { id: 's1', a: 10.8, b: 14.8, p: Y(y, 77, 28, 35), html: lab('', 'Suga Shrine stairs', '須賀神社の階段'), stem: 90 },
    { id: 'b1', a: 19.9, b: 23.6, p: Y(y, -248, 41.5, 653), html: lab('', 'Footbridge', '歩道橋'), stem: 110 },
    { id: 'f1', a: 25.5, b: 29.2, p: foot, html: lab('', 'Tokyo', '東京'), stem: 60, small: true }, { id: 'f2', a: 28.05, b: 29.2, p: stn, html: lab('', 'Hida', '飛騨'), stem: 60, small: true }, { id: 'f3', a: 25.9, b: 28.0, p: fuji, html: lab('', 'Mt. Fuji', '富士山'), stem: 40, small: true },
    { id: 'h1', a: 32.6, b: 36.9, p: Y(h, 231, 501, 143), html: lab('', 'Hida-Furukawa Station', '飛騨古川駅'), stem: 110 }, { id: 'h2', a: 38.0, b: 42.0, p: Y(h, -145, 501, -6), html: lab('', 'Hida City Library', '飛騨市図書館'), stem: 100 },
    { id: 'g1', a: 43.2, b: 45.0, p: stn, html: lab('', 'Hida', '飛騨'), stem: 50, small: true }, { id: 'g2', a: 46.4, b: 47.4, p: lake, html: lab('', 'Koumi', '小海町'), stem: 50, small: true },
    { id: 'k1', a: 48.2, b: 53.0, p: Y(q, 40, 1123, -90), html: lab('', 'Lake Matsubara', '松原湖'), stem: 110 },
  ];
  const cards = [];
  const stamp = (film, s) => film >= s[2] ? { text: s[0], cls: s[1], k: film - s[2] } : null;
  function hookFrame(film, i) {
    const [t0, region, a, b, st] = SHOTS[i], t1 = i + 1 < SHOTS.length ? SHOTS[i + 1][0] : HOOK, s = (film - t0) / (t1 - t0), k = 1 - Math.pow(1 - Math.min(1, Math.max(0, s)), 1.6), [ax, az] = L(region, a[0].g), sub = CAPTIONS.findLast(c => film >= c[0]);
    const cam = { region, x: ax, z: az, y: a[0].y, heading: mix(a[1], b[1], k), pitch: mix(a[2], b[2], k), dist: Math.exp(mix(Math.log(a[3]), Math.log(b[3]), k)), fov: mix(a[4], b[4], k) }; cam.clear = cam.dist > 300 ? 25 : cam.dist > 60 ? 8 : 3;
    const pins = i === 2 ? [{ id: 'hq', html: '???', x: ax, y: a[0].y, z: az, stem: 120, alpha: 1 }] : [];
    return { cam, ui: { title: scenes[0].title, alpha: 1 }, sub: sub ? sub[2] : '', pins, cards: [], wipe: null, route: [null, null], trainAt: i === 1 ? 62 - 60 * (1 - k) : null, live: i === 1, stamp: stamp(film, st), credit: CREDIT };
  }
  function frame(film, at = film) {                 // at: the middle of the picture; keeps the motion blur from reaching across a cut
    const i = shotAt(at); if (i >= 0) return hookFrame(film, i); if (film < HOOK) film = HOOK;
    const t = toPlan(film), region = SWITCH.findLast(s => t >= s[0])?.[1] || y, [x, z] = L(region, [f.gx(t), f.gy(t)]), sub = CAPTIONS.find(c => film >= c[0] && film < c[1]);
    const cam = { region, x, z, y: f.y(t), heading: f.heading(t), pitch: f.pitch(t), dist: Math.exp(f.ld(t)) * O[region].K, fov: f.fov(t) }; cam.clear = cam.dist > 300 ? 25 : cam.dist > 60 ? 8 : 3;
    const s = scenes.find(c => t >= c.a && t < c.b), ui = s ? { num: s.num, title: s.title, place: s.place, alpha: fade(t, s.a, s.b, .22) } : {};
    const ps = pins.filter(c => t >= c.a && t < c.b).map(c => { const [px, pz] = L(region, c.p.g); return { id: c.id, html: c.html, x: px, y: c.p.y, z: pz, stem: c.stem, small: c.small, shift: c.shift, alpha: fade(t, c.a, c.b) }; });
    const route = [t > 24.4 && t < 31 ? { head: io((t - 24.9) / 4.4), tail: io((t - 29.3) / 1.4) * .98 } : null, t > 42.2 && t < 48 ? { head: io((t - 42.6) / 4.0), tail: io((t - 46.2) / 1.3) * .98 } : null];
    const trainAt = t > 29.5 && t < 43 ? 62 - 280 * Math.pow(Math.max(0, 1 - (t - 30.2) / 5.2), 2) : null;
    return { cam, ui, sub: sub ? sub[2] : '', pins: ps, cards: [], wipe: wipe(t), route, trainAt, live: trainAt != null && t < 36, stamp: t > 40 && t < 46.35 ? stamp(film, ['NOT REAL', 'no', VOICE.s4a[1] - .85]) : null, credit: CREDIT };
  }
  const legs = n => [[foot, stn, 9000], [stn, lake, 5000]].map(([a, b, hh]) => { const [ax, az] = L(n, a.g), [bx, bz] = L(n, b.g); return { a: [ax, a.y, az], b: [bx, b.y, bz], h: hh }; });
  return { duration: DURATION, frame, cards, legs, stills: [['01_stairs', 8.0], ['02_shrine', 11.4], ['03_footbridge', 21.6], ['04_flight', 27.0], ['05_valley', 30.9], ['06_station', 34.6], ['07_library', 40.0], ['08_flight2', 44.2], ['09_lake', 50.4], ['10_end', 55.6]].map(([n, t]) => [n, +toFilm(t).toFixed(2)]) };
}
