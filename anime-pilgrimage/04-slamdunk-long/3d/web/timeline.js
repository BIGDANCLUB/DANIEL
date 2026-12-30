// Timeline for "The Real Map of Slam Dunk" (16:9). Every picture hangs on a spoken line: S(key) is where line "key" starts, E(key) where it ends.
// The film is a row of takes (hard cuts between them, each one smooth move); the jumps between regions hide behind the full map of Japan.
// Local coordinates: x = east, z = south (metres from the region's origin), heading 0 = looking north, 90 = east.
import { CAPTIONS, DURATION, VOICE, HIT } from './voice.js';
import { AREAS } from './areas.js';

const CREDIT = 'UNOFFICIAL FAN MAP  ·  DATA: GSI JAPAN, KANAGAWA PREFECTURE (AIRBORNE SURVEY)';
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
const clamp = x => Math.max(0, Math.min(1, x)), fade = (t, a, b, w = .3) => Math.max(0, Math.min(1, (t - a) / w, (b - t) / w)), io = x => { x = clamp(x); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
const S = (k, d = 0) => VOICE[k][0] + d, E = (k, d = 0) => VOICE[k][1] + d;

export function buildTimeline({ regions, heightIn, only }) {
  const have = n => regions[n], P = (n, x, z, up = 0) => [x, (have(n) ? heightIn(n, x, z) : 0) + up, z], s = 'shonan', h = 'hiroshima', n = 'noshiro';
  // ---- Shonan
  const X = P(s, 1098.2, 378.6), XE = P(s, 1100.4, 378, 2.4), XU = P(s, 1097, 378.6, 4), stn = P(s, 962, 370, 4), school = P(s, 1200, 162, 6), park = P(s, 1081, 360.6), wall = P(s, 3990, 240, 2), gym = P(s, -4149, -8800, 7), hira = P(s, -13742, -3510, 9), stad = P(s, -13490, -3763, 5);
  const isl = [-915, 40, 960], bay = [-1200, 0, -600], beachA = P(s, -1950, -548), beachB = P(s, -1500, -338), surf = P(s, -1500, -205, 9), town = P(s, -40, 120, 4), cape = P(s, 3216, 960, 8), shichi = P(s, 1900, 640, 3), yui = P(s, 4500, 330, 3);
  // ---- Hiroshima, Noshiro
  const arena = P(h, 5075, 2290, 12), city = P(h, 5250, 2100, 10), castle = P(h, 5445, 1937, 8), ishida = P(h, 5139, -3437, 9), yuki = P(h, -14647, -6069, 6), sch = P(n, -88, -136, 7), nos = P(n, 300, 0, 5), museum = P(n, 383, 0, 5), sea = P(n, -2200, -500, 5);
  // the crossing framed like the photo in 3d/private/photo.jpg: signal on the left, train from the right, the evening sun just over its roof
  const PH0 = P(s, 1101.23, 373.61, 2.1), PH1 = P(s, 1101.03, 374.05, 2.1), DUSK = { look: 'dusk', clear: .5, exp: 1.35 };
  const L2 = CAPTIONS.find(c => /Hiroshima/.test(c[2]) && c[0] > S('o5'))[0], L3 = CAPTIONS.find(c => /far north/.test(c[2]))[0];
  const PHH = P(s, -13733, -3486, 7);               // the square of the Hiratsuka gymnasium, framed like 3d/private/hiratsuka_photo.jpg
  const GYM = P(s, -4138, -8815, 9), SUNR = P(s, -1950, -548, 2), DAWN = { look: 'dawn', clear: 1.2, exp: 1.4, win: 1 };      // framed like akibadai_photo.jpg and kugenuma_sunrise.jpg
  const FANS = CAPTIONS.find(c => /story fans/.test(c[2]))[0] - .05, O6B = S('o6', 2.15), PHF = P(s, 1100, 374, 2);          // FANS: the photo of today's visitors; O6B: from the pair of Hiratsuka to the flight along the coast
  // cuts inside the first lines: A drawing -> dive -> photo, B the gymnasium, C the beach, F the crane shot at the crossing, N the dive on Noshiro
  const A1 = CAPTIONS[1][0] - .06, A2 = CAPTIONS[2][0] - .08, B1 = S('o2', .74), B2 = HIT.o2 - .14, C1 = S('o3', .6), C2 = HIT.o3 - .14, F1 = FANS + 1.62, N1 = L3 + 1.1;
  // ---- takes: [film start, region, keys [film second, target, heading, pitch, distance, fov], options (look: another light, drawn in a run of its own)]
  const T = [
    // the opening: every picture is followed by a fast flight to the same place, then by the photo beside the map
    [0, s, [[0, X, 330, 58, 3400, 40], [A1, X, 318, 56, 3000, 40], [A1 + .5, XU, 236, 40, 420, 42], [A2 - .4, XU, 204, 27, 84, 44], [A2 - .18, XE, 202, 13, 27, 45], [A2, PH0, 212, -3, 9.5, 46]], { ...DUSK, exp: 1.45, clear: 1, rush: 1 }],
    [A2, s, [[A2, PH0, 214, -3, 10.5, 46], [A2 + .5, PH0, 212.3, -3, 8.6, 45], [S('o2'), PH1, 212.3, -3, 8, 44]], { ...DUSK, exp: 1.5, win: 1 }],
    [S('o2', -.08), s, [[S('o2', -.08), GYM, 214, 26, 420, 40], [B1, GYM, 228, 22, 330, 40], [B2, GYM, 300, 5, 118, 42]], { clear: 2, exp: 1.12, rush: 1 }],
    [B2, s, [[B2, GYM, 314, -3, 75.5, 38.5], [B2 + .4, GYM, 314, -3, 73, 38], [S('o3'), GYM, 313.5, -3, 71, 37]], { win: 1, clear: 2, exp: 1.12 }],
    [S('o3', -.08), s, [[S('o3', -.08), P(s, -2050, -250, 5), 118, 5, 900, 44], [C1, P(s, -1960, -200, 5), 122, 4, 700, 44], [C2, P(s, -1500, 150, 5), 136, 2, 420, 42]], { ...DAWN, win: 0, clear: 5, rush: 1 }],
    [C2, s, [[C2, SUNR, 139, 2, 72, 40], [C2 + .4, SUNR, 137.2, 2, 60, 38], [S('o4'), SUNR, 137.5, 2, 55, 37]], DAWN],
    [S('o4', -.08), s, [[S('o4', -.08), P(s, -915, 960, 10), 214, 7, 3000, 40], [S('o4', .5), P(s, -915, 960, 10), 228, 5, 2100, 36], [FANS, P(s, -915, 960, 10), 246, 3.6, 1250, 36]], { ...DUSK, clear: 4 }],
    [FANS, s, [[FANS, PHF, 193, 0, 18, 43], [F1, PHF, 191.5, 0, 14.5, 41]], { win: 1, clear: .5 }],
    [F1, s, [[F1, XE, 197, -3, 13, 46], [F1 + .35, XE, 199, 14, 28, 44], [F1 + .7, XU, 203, 30, 90, 42], [S('o5', -.08), X, 244, 34, 380, 40]], { clear: 1.2, rush: 1 }],
    [S('o5', -.08), s, [[S('o5', -.08), P(s, 1120, 383, 2.6), 271, 4, 25, 50], [L2, P(s, 1034, 385, 3.4), 266, 6, 27, 48]], { ...DUSK, clear: .8, rush: 1 }],
    [L2, h, [[L2, city, 196, 44, 3600, 40], [L2 + .7, arena, 226, 24, 900, 40], [L3, arena, 250, 10, 300, 38]], { ...DUSK, rush: 1 }],
    [L3, n, [[L3, P(n, 1500, -500, 9), 252, 9, 330, 46], [N1, P(n, 760, -330, 9), 250, 9, 300, 46]], { ...DUSK, clear: 18, rush: 1 }],
    [N1, n, [[N1, sch, 200, 34, 2100, 40], [N1 + .6, sch, 232, 20, 560, 40], [S('o6', -.1), sch, 256, 12, 210, 38]], { ...DUSK, rush: 1 }],
    [S('o6', -.1), s, [[S('o6', -.1), P(s, -900, 800, 10), 100, 16, 3200, 40], [O6B, P(s, -500, 600, 10), 84, 12, 2300, 40]], { ...DUSK, clear: 3 }],
    [O6B, s, [[O6B, P(s, 1010, 384, 4), 262, 8, 60, 48], [O6B + 1, P(s, 860, 420, 5), 260, 9, 130, 46], [O6B + 2.1, P(s, 420, 560, 8), 262, 11, 520, 44], [E('o6', .3), P(s, -500, 900, 10), 274, 13, 1500, 42]], { ...DUSK, clear: 3, rush: .8 }],
    [E('o6', .3), s, [[E('o6', .3), P(s, -860, 1000, 20), 338, 24, 1500, 40], [S('i1', .7), [-5000, 0, -3000], 356, 40, 24000, 37], [S('i1', 2), [-5600, 0, -3600], 366, 39, 29000, 36], [E('i1', -.7), [-5300, 0, -3000], 349, 34, 24000, 36], [S('i2', .45), [-860, 0, 1000], 342, 29, 7200, 36], [S('i2', 2.2), [-840, 0, 1080], 322, 22, 2000, 36], [E('i2'), [-770, 0, 1060], 292, 16, 1450, 36], [S('i3', 1.6), surf, 276, 7, 640, 34], [E('i3', .3), surf, 275, 6, 540, 30], [S('i4', 3), beachB, 236, 14, 760, 38], [E('i4', -2.4), [-900, 10, -100], 128, 17, 1500, 38], [E('i4', .2), town, 106, 14, 420, 38]]],
    [S('i5', -.12), s, [[S('i5', -.12), [-420, 8, 330], 84, 16, 1500, 38], [E('i5'), [700, 8, 430], 70, 13, 1350, 38], [E('i6'), [2300, 8, 620], 62, 14, 1500, 38], [E('i7', -2.4), [2100, 0, 300], 96, 24, 3300, 38], [E('i7', .2), [1300, 0, 330], 134, 33, 3000, 38]]],
    [E('i7', .2), s, [[E('i7', .2), [1300, 0, 330], 134, 33, 3000, 38], [S('a1', 1.7), XU, 162, 33, 420, 38], [E('a1', -.1), XU, 184, 29, 100, 40], [S('a2', .7), XE, 198, 11, 25, 42], [S('a2', 1.7), XE, 197, -3.5, 13.6, 42], [E('a2', .1), XE, 203, -3, 11.6, 42], [S('a3', 1.8), XE, 199, 13, 27, 42], [S('a3', 3.6), XU, 199, 27, 84, 40], [E('a3', .1), XU, 214, 31, 150, 38], [S('a4', 3.4), XU, 290, 28, 190, 38], [E('a4'), X, 372, 32, 360, 38], [E('a5', -3), X, 398, 38, 520, 38], [E('a5', .1), X, 412, 33, 330, 38], [S('a6', 2), XU, 424, 21, 110, 38], [E('a6', -1.8), park, 398, 30, 95, 38], [E('a6', .2), park, 384, 34, 150, 38]]],
    [E('a6', .2), s, [[E('a6', .2), stn, 438, 26, 260, 38], [E('b1'), stn, 422, 15, 135, 38], [E('b2', -3), stn, 470, 13, 105, 38], [E('b2', .1), stn, 456, 12, 112, 38], [E('b3', .1), stn, 412, 24, 260, 38], [S('b4', 2.4), school, 352, 27, 330, 38], [E('b4'), school, 374, 24, 260, 38], [S('b5', 4), school, 420, 27, 290, 38], [E('b5', -1), school, 462, 23, 330, 38], [E('b6', .2), school, 480, 28, 420, 38]]],
    [E('b6', .2), s, [[E('b6', .2), P(s, 1130, 378, 3), 70, 20, 190, 38], [E('d1', .1), P(s, 1480, 470, 3), 84, 13, 150, 38]]],
    [E('d1', .1), s, [[E('d1', .1), P(s, 176, 101, 2), 309, 15, 62, 42], [E('d2', .1), P(s, 246, 156, 2), 306, 19, 68, 42]]],
    [E('d2', .1), s, [[E('d2', .1), shichi, 74, 13, 900, 40], [S('d3', 2.6), P(s, 2700, 850, 5), 82, 14, 1000, 40], [E('d3', -1.2), cape, 48, 17, 900, 40], [S('d4', .8), wall, 22, 16, 560, 38], [E('d4', -3), wall, 38, 11, 300, 38], [E('d4'), P(s, 3990, 190, 4), 52, 11, 330, 38], [E('d5', -1), yui, 66, 12, 1000, 38], [E('d5', .2), yui, 50, 20, 2000, 38]]],
    [E('d5', .2), s, [[E('d5', .2), [1200, 10, -600], 318, 30, 5200, 38], [S('e1', 2.6), [-2200, 20, -5200], 322, 31, 3600, 38], [S('e2', .5), gym, 334, 25, 520, 38], [E('e2'), gym, 290, 17, 260, 38], [E('e3', .1), gym, 246, 13, 215, 38], [E('e4', .1), gym, 170, 21, 270, 38], [E('e5', .2), gym, 116, 27, 480, 38]]],
    [E('e5', .2), s, [[E('e5', .2), [-5200, 20, -8200], 238, 27, 3600, 38], [E('g1', -2.6), [-10200, 10, -4900], 254, 27, 4200, 38], [S('g2', .7), hira, 262, 23, 620, 38], [E('g2'), hira, 292, 19, 330, 38], [S('g3', 3), PHH, 392, 7, 120, 44], [S('g3', 5), PHH, 402, 3, 74, 46], [E('g3', .1), PHH, 405, 3, 66, 46], [S('g4', 4), stad, 414, 24, 420, 38], [E('g4', .1), stad, 452, 28, 640, 38], [E('g5', .6), [-14500, 0, -3500], 474, 34, 9000, 38]]],
    [S('h2', -.5), h, [[S('h2', -.5), city, 28, 38, 8200, 38], [E('h2'), city, 14, 28, 2100, 38], [S('h3', 2.2), arena, 8, 29, 520, 38], [E('h3', -3), arena, 42, 24, 300, 38], [E('h3', .1), arena, 78, 20, 260, 38], [S('h4', 2.6), P(h, 5250, 2110, 8), 62, 24, 640, 38], [E('h4', -3), castle, 28, 27, 620, 38], [E('h4', .2), castle, 8, 33, 1300, 38]]],
    [E('h4', .2), h, [[E('h4', .2), city, 356, 31, 2600, 38], [E('k1', .1), P(h, 5200, -900, 20), 354, 25, 3000, 38], [S('k2', 1.8), ishida, 344, 24, 420, 38], [E('k2', .1), ishida, 318, 20, 230, 38], [E('k3', .1), ishida, 230, 20, 215, 38], [S('k4', 5), ishida, 160, 25, 240, 38], [E('k4', .1), ishida, 100, 20, 300, 38], [E('k5', .2), ishida, 72, 27, 620, 38]]],
    [E('k5', .2), h, [[E('k5', .2), P(h, 2000, -3800, 60), 268, 30, 6200, 38], [E('l1', -3.2), P(h, -9500, -5300, 120), 266, 27, 5200, 38], [E('l1', .2), yuki, 276, 25, 900, 38], [E('l2', .1), yuki, 298, 23, 460, 38], [S('l3', 5), yuki, 314, 24, 400, 38], [E('l3', .5), yuki, 326, 30, 820, 38]]],
    [S('n2', -1), n, [[S('n2', -1), nos, 58, 40, 9000, 38], [E('n2', .1), nos, 40, 26, 2600, 38], [S('n3', 1.2), sch, 22, 24, 480, 38], [E('n3', .1), sch, -34, 20, 250, 38], [S('n4', 4.6), sch, -60, 27, 520, 38], [S('n4', 7), museum, -28, 26, 420, 38], [E('n4', .1), museum, 20, 22, 330, 38], [S('n5', 4), P(n, -100, -100, 6), -64, 22, 620, 38], [E('n5', .5), sea, -80, 21, 4600, 38]]],
    [S('p2', -.7), s, [[S('p2', -.7), bay, 196, 34, 9800, 38], [S('p2', 1.6), beachA, 150, 18, 1300, 38], [E('p2', .1), beachA, 136, 12, 760, 38], [E('p3', .1), beachB, 158, 10, 640, 38]]],
    [E('p3', .1), s, [[E('p3', .1), surf, 268, 8, 660, 36], [E('p4', .2), surf, 276, 6, 480, 31]], { ...DUSK, clear: 8 }],
    [E('p4', .2), s, [[E('p4', .2), [-4300, 0, -1500], 352, 50, 22500, 38], [E('q2', .1), [-4300, 0, -1700], 344, 52, 21000, 38], [S('q3', 1.4), XU, 384, 36, 900, 38], [E('q3', .1), XU, 300, 30, 300, 38], [S('q4', 2.6), XU, 214, 29, 130, 38], [E('q4', -1.4), XU, 199, 24, 56, 40], [E('q4', -.2), XE, 199, 7, 20, 41], [E('q4', .5), XE, 199, -4, 14.4, 40]]],
    [E('q4', .3), s, [[E('q4', .3), PH0, 216.5, -3, 8, 42], [DURATION, PH0, 217, -3, 8, 42]], DUSK],                     // ends on the first picture
  ].map(([t0, region, K, o = {}]) => { const ts = K.map(k => k[0]), c = f => pchip(ts, K.map(f)); return { t0, region, o, end: ts[ts.length - 1], f: { x: c(k => k[1][0]), y: c(k => k[1][1]), z: c(k => k[1][2]), heading: c(k => k[2]), pitch: c(k => k[3]), ld: c(k => Math.log(k[4])), fov: c(k => k[5]) } }; });
  const takeAt = t => { let i = T.length - 1; while (i && t < T[i].t0) i--; return T[i]; };

  const ja = s => `<span class="ja">${s}</span>`, lab = (k, en, j) => `${k ? `<i>${k}</i>` : ''}${en}${j ? ja(j) : ''}`;
  const scenes = [
    { a: -9, b: S('o4', -.08), title: 'The real map of <em>Slam Dunk</em>', right: true },
    { a: S('o5', -.05), b: L2, title: 'Shonan', place: 'Kanagawa' + ja('神奈川県') },
    { a: L2, b: L3, title: 'Hiroshima', place: 'Hiroshima City' + ja('広島市') },
    { a: L3, b: S('o6', -.1), title: 'Noshiro', place: 'Akita' + ja('秋田県') },
    { a: S('o6', .02), b: O6B, title: 'Ten <em>real places</em>' },
    { a: O6B, b: E('o6'), title: 'Ten <em>real places</em>', tag: 'MILD SPOILERS: PLACES FROM THE WHOLE STORY, NO ENDINGS' },
    { a: S('i2', .4), b: E('i4'), title: 'Shonan', place: 'Kanagawa, Japan' + ja('神奈川県・湘南') },
    { a: S('i5'), b: E('i7'), title: 'The story' },
    { a: S('a1'), b: E('a6'), num: 1, title: 'The Opening', place: 'Kamakura-Koko-Mae crossing' + ja('鎌倉高校前の踏切') },
    { a: S('b1'), b: E('b3'), num: 2, title: 'The Station', place: 'Kamakura-Koko-Mae Station' + ja('鎌倉高校前駅') },
    { a: S('b4'), b: E('b6'), num: 2, title: 'Ryonan High', place: 'Kamakura High School' + ja('鎌倉高校'), tag: 'FANS SAY' },
    { a: S('d1'), b: E('d2'), title: 'The little train', place: 'Enoden line' + ja('江ノ電') },
    { a: S('d3', 3), b: E('d5'), num: 3, title: 'The Cover', place: 'Sakanoshita sea wall' + ja('坂ノ下の堤防'), tag: 'REPORTED SPOT' },
    { a: S('e2', -.3), b: E('e5'), num: 4, title: 'The Tournament', place: 'Akibadai Gymnasium' + ja('秋葉台文化体育館'), tag: 'REPORTED MODEL' },
    { a: S('g2', -.3), b: E('g4'), num: 5, title: 'The Final League', place: 'Hiratsuka General Gymnasium' + ja('平塚総合体育館'), tag: 'REPORTED SETTING' },
    { a: S('h2'), b: S('h3', -.2), title: 'The Inter-High', place: 'Hiroshima' + ja('広島') },
    { a: S('h3'), b: E('h4'), num: 6, title: 'Opening Ceremony', place: 'Hiroshima Green Arena' + ja('広島グリーンアリーナ') },
    { a: S('k2', -.2), b: E('k5'), num: 7, title: 'Shohoku vs Sannoh', place: 'Ishida Memorial Gymnasium' + ja('石田記念体育館') },
    { a: S('l1', 3.6), b: E('l3'), num: 8, title: 'The Team Inn', place: 'Yuki Onsen, Hiroshima' + ja('湯来温泉'), tag: 'SAID TO BE THE MODEL' },
    { a: S('n2'), b: E('n5'), num: 9, title: 'The Champions', place: 'Noshiro, Akita' + ja('秋田県能代市'), tag: 'REPORTED MODEL' },
    { a: S('p2', -.2), b: E('p4'), num: 10, title: 'The Final Chapter', place: 'Kugenuma Beach' + ja('鵠沼海岸'), tag: 'REPORTED SETTING' },
    { a: S('q1'), b: E('q2'), title: 'One day in <em>Shonan</em>' },
    { a: S('q3'), b: E('q3'), title: 'Be a good fan' },
    { a: S('end', -.1), b: DURATION + 9, title: 'Which anime <em>next?</em>' },
  ];
  const facts = [
    [S('i1', 3.0), S('i2', .1), '~1 hour', 'by train from central Tokyo'],
    [S('i3', 1), E('i3'), '~70 km', 'across the bay to Mount Fuji'],
    [E('i5', -5.2), E('i5', .1), '6.53 million', 'copies: the magazine’s record issue,<br>with Slam Dunk as its opener'],
    [S('a5', 1.6), E('a5'), '~1,300 a day', 'average visitors in a winter count'],
    [S('b2', .1), E('b2', -.3), 'Since 1903', 'first called Nissaka'],
    [S('d1', 2), E('d1'), '10 km', '15 stations, running since 1902'],
    [S('e2', 1.2), E('e2'), '1984', 'architect: Fumihiko Maki'],
    [S('g3', 1), E('g3'), '4 teams', 'only 2 go to the Nationals'],
    [S('k4', .2), S('k4', 7), '2022', 'the movie: The First Slam Dunk'],
    [S('n3', 1.8), E('n3', -2.2), '58 titles', 'national basketball championships'],
  ];
  // whole areas instead of points: the outline runs round, then the area lights up
  const areas = [
    { id: 'shonan', a: S('i1', .6), b: S('i2', .2), r: s, ring: AREAS.shonan, at: [-6200, -4600], big: 1, html: 'Shonan' + ja('湘南') },
    { id: 'shonan_isle', a: S('i1', .6), b: S('i2', .2), r: s, ring: AREAS.enoshima, at: [-830, 1120], html: '' },
    { id: 'enoshima', a: S('i2', .4), b: E('i2', -.1), r: s, ring: AREAS.enoshima, op: .24, at: [-830, 1120], html: 'Enoshima' + ja('江の島') },
  ];
  const pins = [
    { a: S('i3', .4), b: E('i3'), r: s, p: [-69275, 3776, -5634], html: lab('', 'Mount Fuji', '富士山'), stem: 40 },
    { a: S('a4', 3), b: E('a5'), r: s, p: [X[0], X[1] + 5, X[2]], html: lab(1, 'The crossing', '踏切'), stem: 70 },
    { a: E('a6', -2.2), b: E('a6'), r: s, p: park, html: lab('', 'Photo corner', '撮影スポット'), stem: 80 },
    { a: S('b1', 1.6), b: S('b2', 3), r: s, p: [962, stn[1] + 2, 370], html: lab(2, 'The station', '駅'), stem: 80 },
    { a: S('b4', 2), b: S('b5', 5), r: s, p: [school[0], school[1] + 8, school[2]], html: lab('', 'Kamakura High School', '鎌倉高校'), stem: 70 },
    { a: S('d3', .2), b: S('d3', 2.6), r: s, p: shichi, html: lab('', 'Shichirigahama', '七里ヶ浜'), stem: 70, small: true },
    { a: S('d4', .2), b: E('d4', -1), r: s, p: wall, html: lab(3, 'The sea wall', '堤防'), stem: 80 },
    { a: S('e1', .3), b: S('e1', 2.8), r: s, p: P(s, -252, -3217, 20), html: lab('', 'Fujisawa', '藤沢'), stem: 60, small: true },
    { a: S('e2', .1), b: S('e2', 2.6), r: s, p: [gym[0], gym[1] + 20, gym[2]], html: lab(4, 'Akibadai', '秋葉台'), stem: 70 },
    { a: S('g1', 2), b: S('g1', 4.6), r: s, p: P(s, -11300, -2200), html: lab('', 'Sagami River', '相模川'), stem: 60, small: true },
    { a: S('g2', .2), b: S('g2', 3.4), r: s, p: [hira[0], hira[1] + 16, hira[2]], html: lab(5, 'Hiratsuka gym', '平塚総合体育館'), stem: 70 },
    { a: S('g4', 3), b: E('g4'), r: s, p: stad, html: lab('', 'Stadium', '平塚競技場'), stem: 90, small: true },
    { a: S('h3', 1.4), b: E('h3', -2.6), r: h, p: [5060, 32, 2288], html: lab(6, 'Green Arena', 'グリーンアリーナ'), stem: 70 },
    { a: S('h4', 1.6), b: E('h4'), r: h, p: P(h, 5426, 1925, 24), html: lab('', 'Hiroshima Castle', '広島城'), stem: 60, small: true },
    { a: S('k2', .4), b: E('k2'), r: h, p: [5139, 118, -3437], html: lab(7, 'Ishida gym', '石田記念体育館'), stem: 70 },
    { a: S('l2', -.4), b: S('l2', 3), r: h, p: yuki, html: lab(8, 'Yuki Onsen', '湯来温泉'), stem: 90 },
    { a: S('n3', .6), b: E('n3', -2), r: n, p: [-88, 25, -136], html: lab(9, 'The school gym', '旧・能代工業'), stem: 70 },
    { a: S('n4', 6), b: E('n4'), r: n, p: museum, html: lab('', 'Basketball museum', 'バスケミュージアム'), stem: 90 },
    { a: S('p2', .8), b: E('p2'), r: s, p: P(s, -1800, -515, 2), html: lab(10, 'Kugenuma Beach', '鵠沼海岸'), stem: 90 },
    ...[[1, X, 'Crossing'], [2, stn, 'Station'], [3, wall, 'Sea wall'], [4, gym, 'Akibadai'], [5, hira, 'Hiratsuka'], [10, beachA, 'Kugenuma']].map(([k, p, t], i) => ({ a: S('q1', .3 + i * .22), b: E('q2'), r: s, p, html: lab(k, t), stem: [70, 40, 70, 60, 60, 70][i], small: true, down: i === 1 })),
  ].map((p, i) => ({ ...p, id: 'p' + i }));
  // the opening: a picture fills the screen, then shrinks into the right window; the map shows the same place on the left. pics: [picture, label, slides in at]
  const hit = k => HIT[k] + (k === 'o1' ? .55 : 0);
  // a band sweeps over the screen at the big changes; the ten stops pop up one by one
  const bands = [A1, S('o2', -.08), S('o3', -.08), S('o4', -.08), S('o5', -.08), S('o6', -.1), E('o6', .3)], TILE = i => S('o6', .02) + i * .165;
  const cropAt = (c, t) => { const q = c.findLast(v => t >= v[0]) || c[0], u = t - q[0]; return { zoom: q[1] * (1 + .16 * Math.exp(-u / .09)) - .1 * u, org: `${q[2]}% ${q[3]}%` }; };
  const pairs = [
    { a: -1, b: A1, crops: [[0, 1.75, 12, 14], [.5, 1.32, 70, 30]], pics: [['anime', '', 0, '50% 0%']] },
    { a: A2, b: S('o2', -.08), open: A2 + .1, pics: [['photo', 'Real photo', 0]] },
    { a: S('o2', -.08), b: B1, crops: [[S('o2', -.08), 1.7, 66, 4], [S('o2', .34), 1.3, 40, 80]], pics: [['arena', '', 0, '50% 30%']] },
    { a: B2, b: S('o3', -.08), open: B2 + .06, pics: [['akibadai_photo', 'Real photo', 0]] },
    { a: S('o3', -.08), b: C1, crops: [[S('o3', -.08), 1.6, 88, 24], [S('o3', .28), 1.25, 40, 60]], pics: [['beach', '', 0, '50% 60%']] },
    { a: C2, b: S('o4', -.08), open: C2 + .06, pics: [['kugenuma_sunrise', 'Real photo', 0, '45% 50%']] },
    { a: FANS, b: F1, open: FANS + .5, pics: [['crossing_photo', 'Real photo', 0, '50% 62%']] },
  ];
  // pictures the user supplied; w and h in film pixels
  const cards = [
    { id: 'c_scene', pic: 'anime', label: 'Scenes', a: S('o6', 2.2), b: E('o6', .15), x: 1340, y: 60, w: 500, h: 312, tilt: 2 },
    { id: 'c_town', pic: 'station', label: 'Towns', a: S('o6', 2.65), b: E('o6', .15), x: 1390, y: 350, w: 460, h: 312, tilt: -2.5 },
    { id: 'c_visit', pic: 'photo', label: 'Visit', a: S('o6', 3.4), b: E('o6', .15), x: 1330, y: 640, w: 500, h: 312, tilt: 1.5 },
    { id: 'anime', src: '/private/anime.jpg', label: 'Anime', a: S('a2', 1.4), b: S('a3', 2.2), x: 1140, y: 470, w: 700, h: 470, tilt: 1.5 },
    { id: 'photo', src: '/private/photo.jpg', label: 'Today', a: S('a4', .2), b: S('a4', 4.2), x: 1140, y: 440, w: 700, h: 470, tilt: -1.5 },
    { id: 'cover', src: '/private/cover.jpg', label: '', a: S('i5', .3), b: E('i6', .1), x: 110, y: 230, w: 400, h: 596, tilt: -2 },
    { id: 'station', src: '/private/station.jpg', label: 'Today', a: S('b2', 3.8), b: E('b3'), x: 1190, y: 420, w: 640, h: 480, tilt: 1.5 },
    { id: 'enoshima_photo', label: 'Today', a: S('i2', 3.4), b: E('i2', .1), x: 1220, y: 520, w: 620, h: 291, tilt: 1.5 },
    { id: 'akibadai_photo', label: 'Today', a: S('e3', .2), b: E('e3', .1), x: 1210, y: 430, w: 620, h: 460, tilt: 1.5 },
    { id: 'arena', src: '/private/arena.jpg', label: 'Manga', a: S('e4', .1), b: S('e4', 4.7), x: 1150, y: 450, w: 700, h: 465, tilt: -1.5 },
    { id: 'akibadai_inside', label: 'Inside today', a: S('e4', 4.8), b: E('e4', .1), x: 1060, y: 510, w: 790, h: 358, tilt: 1.5 },
    { id: 'kugenuma_sunrise', label: 'Today', a: S('p2', 1.3), b: E('p2', .1), x: 1150, y: 450, w: 700, h: 467, tilt: -1.5 },
    { id: 'hiratsuka_photo', src: '/private/hiratsuka_photo.jpg', label: 'Today', a: S('g3', 5.6), b: E('g3', .1), x: 1250, y: 400, w: 590, h: 443, tilt: 1.5 },
    { id: 'beach', src: '/private/beach.jpg', label: 'Manga', a: S('p3', .1), b: E('p3', -.4), x: 1130, y: 480, w: 720, h: 424, tilt: 1.5 },
    { id: 'highfive', src: '/private/highfive.jpg', label: '', a: S('q4', 2.4), b: E('q4', .1), x: 1150, y: 430, w: 690, h: 496, tilt: -2 },
  ];
  // ---- the full map of Japan: view = [centre x, centre y, height]
  const JV = [392, 285, 420], SV = [455, 318, 90], NV = [466, 185, 110], HV = [292, 343, 110], view = (a, b, k) => [mix(a[0], b[0], k), mix(a[1], b[1], k), Math.exp(mix(Math.log(a[2]), Math.log(b[2]), k))];
  function map(t) {
    let a, b;
    a = E('g5', -.9); b = S('h2', -.1);
    if (t >= a && t < b + .4) { const q = io((t - a - .3) / 2.6); return { t, k: Math.min(io((t - a) / .4), 1 - io((t - b) / .4)), view: view(view(SV, HV, q), [375, 335, 260], Math.sin(Math.PI * q) * .9), hot: { kanagawa: 1, hiroshima: q }, spots: { shonan: 1, hiroshima: io((t - a - 2.2) / .5) }, line: [['shonan', 'hiroshima', q]], note: `${Math.round(650 * q / 10) * 10} km` }; }
    a = E('l3', .2); b = S('n2', -.3);
    if (t >= a && t < b + .4) { const q = io((t - a - .9) / 4.4); return { t, k: Math.min(io((t - a) / .4), 1 - io((t - b) / .4)), view: view(view(HV, NV, q), [390, 265, 330], Math.min(1, Math.sin(Math.PI * q) * 1.1)), hot: { hiroshima: 1, akita: q }, spots: { hiroshima: 1, noshiro: io((t - a - 4.6) / .5) }, line: [['hiroshima', 'noshiro', q]], note: `${Math.round(930 * q / 10) * 10} km` }; }
    a = E('n5', -.1); b = S('p2', -.4);
    if (t >= a && t < b + .4) { const q = io((t - a - .3) / 2.3); return { t, k: Math.min(io((t - a) / .4), 1 - io((t - b) / .4)), view: view(view(NV, SV, q), [440, 255, 230], Math.sin(Math.PI * q) * .8), hot: { akita: 1, kanagawa: q }, spots: { noshiro: 1, shonan: io((t - a - 2) / .5) }, line: [['noshiro', 'shonan', q]] }; }
    return null;
  }
  // where the train is, in metres along the line from the crossing (null: no train)
  const train = t => { const at = (t0, s0, v) => s0 + v * (t - t0);
    if (t < S('o2')) return at(hit('o1'), -29.3, 6.5); if (t < FANS) return null; if (t < S('o5', -.08)) return at(FANS, -33, 6); if (t < S('o6', -.1)) return at(S('o5'), -150, 26); if (t < E('o6', .2)) return at(O6B, -104, 11); if (t > E('q4', .3)) return at(DURATION, -39, 4.5); if (t > S('i4', 6) && t < S('i5')) return at(E('i4'), -880, 11); if (t > S('a1', 1) && t < E('a3', .1)) return at(S('a2', 1.6), -26, t > S('a2') ? 7 : 7);
    if (t > E('a5') && t < S('b1')) return null; if (t >= S('b1') && t < S('b4')) return -138 - 60 * Math.pow(Math.max(0, 1 - (t - S('b1', -2)) / 5), 2); if (t >= E('b6', .2) && t < E('d1', .1)) return at(E('b6', .2), 20, 55);
    if (t >= E('d1', .1) && t < E('d2', .1)) return at(E('d1', .1), -1070, 16); if (t > S('q3', 1)) return at(E('q4', .4), -30, 9); return null; };
  const routes = [[X, stn], [stn, wall], [wall, gym], [gym, hira]];
  function frame(film, at = film) {                 // at: the middle of the picture; keeps the motion blur from reaching across a cut
    const tk = takeAt(at), { f, region } = tk, cam = { region, x: f.x(film), y: f.y(film), z: f.z(film), heading: f.heading(film), pitch: f.pitch(film), dist: Math.exp(f.ld(film)), fov: f.fov(film) }; cam.clear = tk.o.clear ?? (cam.dist > 300 ? 25 : cam.dist > 60 ? 8 : 3); cam.look = tk.o.look; cam.exp = tk.o.exp; if (tk.o.win) { cam.fov = 2 * Math.atan(Math.tan(cam.fov * Math.PI / 360) * 1080 / 670) * 180 / Math.PI; cam.shift = (960 - 487.5) / 1920; cam.shiftY = (540 - 570) / 1080; }
    const u = film - tk.t0; if (at < E('o6', .3) && u >= 0) cam.fov *= 1 + (tk.o.win ? .1 : .28) * Math.exp(-u / .1);          // each cut lands with a snap of the lens
    { const q = ['o1', 'o2', 'o3'].map(k => film - hit(k)).find(v => v >= 0 && v < .5); if (q != null) { cam.heading += .5 * Math.exp(-q / .1) * Math.sin(q * 60); cam.pitch += .35 * Math.exp(-q / .1) * Math.cos(q * 52); } }
    const rush = film < S('i1', 1) && !(pairs.some(c => film >= c.a && film < c.b)) && !(film >= S('o4', -.08) && film < FANS) ? (tk.o.rush || (film > E('o6', .3) ? 1 - io((film - S('i1', .5)) / .5) : 0)) * clamp((film - tk.t0) / .08 + .3) * clamp((tk.end - film) / .25 + .15) : 0, band = bands.map(b => (film - b) / .17).find(q => q > -1 && q < 1);
    const tiles = film >= S('o6', -.1) && film < O6B ? [...Array(10).keys()].map(i => clamp((film - TILE(i)) / .13)) : null;
    const sub = CAPTIONS.find(c => film >= c[0] && film < c[1]), sc = scenes.find(c => film >= c.a && film < c.b), m = map(film), hide = m ? 1 - m.k : 1, ui = sc ? { num: sc.num, title: sc.title, place: sc.place, tag: sc.tag, right: sc.right, alpha: fade(film, sc.a, sc.b, .22) * hide } : {};
    const ps = m && m.k > .6 ? [] : pins.filter(c => c.r === region && film >= c.a && film < c.b).map(c => ({ id: c.id, html: c.html, x: c.p[0], y: c.p[1], z: c.p[2], stem: c.stem, small: c.small, down: c.down, alpha: fade(film, c.a, c.b) }));
    const fc = facts.find(c => film >= c[0] && film < c[1]), k = ['o1', 'o2', 'o3'].findLast(q => film >= hit(q)), stamp = k && film < hit(k) + 1.2 && film < S('o4', -.08) && film < (k === 'o1' ? S('o2', -.08) : k === 'o2' ? S('o3', -.08) : 1e9) ? { text: 'REAL', cls: 'yes', k: film - hit(k), x: 50, y: { o1: 74, o2: 74, o3: 74 }[k] } : null, st = scenes.findLast(c => c.num && film >= c.a), dotsA = film < S('a1') || film > E('p4') ? 0 : (st ? 1 : 0) * hide;
    const cs = cards.filter(c => film >= c.a && film < c.b).map(c => ({ ...c, k: (film - c.a) / (c.b - c.a), in: io((film - c.a) / .3), out: clamp((c.b - film) / .25) }));
    const leg = (a, b, w = 1.4) => film > a && film < b + 1.4 ? { head: io((film - a) / (b - a)), tail: io((film - b) / w) * .98 } : null;
    const route = [null, null, leg(E('d5'), S('e1', 3.4), .8), leg(E('e5'), E('g1', -1.4), .8)];
    const trainAt = region === s ? train(film) : null;
    const pr = pairs.find(c => film >= c.a && film < c.b), cmp = pr ? { k: pr.crops ? 0 : io((film - pr.open) / .3), ...(pr.crops ? cropAt(pr.crops, film) : { zoom: 1.1 - .08 * clamp((film - pr.a) / (pr.b - pr.a)), org: '50% 50%' }), pics: pr.pics.map(([id, label, at, pos]) => ({ id, label, at: pos, k: at ? io((film - at) / .4) : 1 })) } : null;
    const hero = film >= S('o4', -.08) && film < FANS ? { k: film - S('o4', -.08), T: FANS + .3 - S('o4') } : null;
    const mini = film >= S('o5', -.05) && film < S('o6', -.1) ? { a: fade(film, S('o5', -.05), S('o6', -.1), .2), l1: io((film - L2 + .75) / .8), l2: io((film - L3 + .8) / .85) } : null;
    return { t: film, cam, ui, cmp, hero, mini, rush, band: band ?? null, tiles, sub: sub ? sub[2] : '', pins: ps, areas: m && m.k > .6 ? [] : areas.filter(c => c.r === region && film >= c.a && film < c.b).map(c => ({ ...c, draw: io((film - c.a) / .95), fill: io((film - c.a - .55) / .5), alpha: fade(film, c.a - 1, c.b, .35) })), cards: cs, wipe: null, map: m, fact: fc ? { big: fc[2], small: fc[3], alpha: fade(film, fc[0], fc[1], .28) } : null, dots: st?.num || 0, dotsA, route, trainAt, live: trainAt != null && cam.dist < 900, stamp, credit: CREDIT };
  }
  const legs = r => r === s ? routes.map(([a, b], i) => ({ a, b, h: [30, 120, 900, 800][i] })) : [];
  const stills = [['01_hook', 1.9], ['02_hook2', S('o3', -.3)], ['03_hero', S('o4', 2)], ['04_shonan', S('i1', 3)], ['05_enoshima', E('i2', -1)], ['06_fuji', E('i3', -1)], ['07_story', S('i6', 4)], ['08_crossing', S('a2', 1)], ['09_station', S('b2', 2)], ['10_school', E('b4', -1)], ['11_wall', E('d4', -2)], ['12_akibadai', E('e3', -1)], ['13_hiratsuka', E('g2', -.5)], ['14_arena', E('h3', -2)], ['15_ishida', S('k3', 3)], ['16_yuki', S('l3', 2)], ['17_noshiro', E('n3', -2)], ['18_beach', E('p2', -.5)], ['19_route', S('q2', 4)]].map(([k, t]) => [k, +t.toFixed(2)]);
  return { duration: DURATION, frame, cards, legs, stills, ja: '' };
}
