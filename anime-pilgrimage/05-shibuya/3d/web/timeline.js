// A guide to the real Shibuya (film 5). The opening: plunge, the crossing, the valley under the city, the tower, forest and Shinjuku, the eight stops.
import { VOICE, CAPTIONS, DURATION } from './voice.js';
import { buildTour } from './tour.js';
const clamp = x => Math.max(0, Math.min(1, x)), io = x => { x = clamp(x); return x * x * (3 - 2 * x); }, fade = (t, a, b, w = .2) => clamp(Math.min((t - a) / w, (b - t) / w));
const S = (k, d = 0) => VOICE[k][0] + d, E = (k, d = 0) => VOICE[k][1] + d, C = w => CAPTIONS.find(c => c[2].includes(w))[0];
// smooth path through the keys: cubic with slopes from the neighbours; distance on a log scale
function path(K, t) {
  const n = K.length; if (t <= K[0][0]) t = K[0][0]; if (t >= K[n - 1][0]) t = K[n - 1][0]; let i = 0; while (i < n - 2 && t > K[i + 1][0]) i++;
  const f = k => [k[1][0], k[1][1], k[1][2], k[2], k[3], Math.log(k[4]), k[5]], P = K.map(f), T = K.map(k => k[0]), h = T[i + 1] - T[i], u = (t - T[i]) / h, u2 = u * u, u3 = u2 * u;
  const sl = (j, c) => j === 0 ? (P[1][c] - P[0][c]) / (T[1] - T[0]) : j === n - 1 ? (P[j][c] - P[j - 1][c]) / (T[j] - T[j - 1]) : (() => { const a = (P[j][c] - P[j - 1][c]) / (T[j] - T[j - 1]), b = (P[j + 1][c] - P[j][c]) / (T[j + 1] - T[j]); return a * b <= 0 ? 0 : 2 * a * b / (a + b); })();
  const v = P[0].map((_, c) => (2 * u3 - 3 * u2 + 1) * P[i][c] + (u3 - 2 * u2 + u) * h * sl(i, c) + (3 * u2 - 2 * u3) * P[i + 1][c] + (u3 - u2) * h * sl(i + 1, c));
  return { x: v[0], y: v[1], z: v[2], heading: v[3], pitch: v[4], dist: Math.exp(v[5]), fov: v[6] };
}
export const STOPS = [[1, 'Scramble Crossing', 0, 0, 12], [2, 'Scramble Square', 155, 124, 232], [3, 'Hikarie', 272, 52, 180], [4, 'Shibuya Stream', 226, 262, 30], [5, 'Dogenzaka', -240, 62, 40], [6, 'Meiji-jingumae', 440, -1040, 40], [7, 'Shinjuku', -960, -3430, 90]];
export function buildTimeline(ctx = {}) {
  const NOT = C('Not a set'), REAL = C('real place'), JK = S('o2', -.08), WORLD = C('all over'), TODAY = C('actual'), TAKE = S('o3', -.05), VAL = C('valley'), DOWN = S('o4', -.05), BACK = S('o5', -.05), CLIMB = C('230'), FOR = S('o6', -.08), SHIN = C('Shinjuku'), EIGHT = S('o7', -.08), FLY = C("Let's fly"), END = S('v1', -.05);
  const tour = buildTour({ VOICE, CAPTIONS, DURATION, path, heightIn: ctx.heightIn || (() => 0) });
  const X = [0, 17, 0], T = [155, 0, 124];
  // [start, keys [second, target, heading, pitch, distance, fov], options]
  const K = [
    [0, [[0, [30, 20, -10], 300, 62, 2600, 42], [.75, X, 322, 48, 520, 44], [NOT, X, 336, 26, 96, 50]], { rush: 1, clock: 6 }],
    [NOT, [[NOT, [6, 21, -12], 20, 9, 60, 58], [REAL, [2, 20, -12], 4, 8, 52, 56]], { clear: 5, clock: 6 }],
    [REAL, [[REAL, [2, 17, -2], 330, 30, 82, 50], [REAL + .9, [0, 17, 0], 346, 40, 120, 48], [JK, [0, 17, 0], 372, 58, 260, 44]], { clock: 6 }],
    [JK, [[JK, [150, 110, 120], 12, 9, 1050, 42], [JK + .8, [150, 130, 120], 44, 8, 660, 42], [WORLD, [155, 150, 120], 84, 7, 470, 42]], { clear: 60 }],
    [WORLD, [[WORLD, [60, 60, 40], 296, 20, 560, 44], [TODAY, [40, 60, 0], 350, 27, 980, 44]], { clear: 60 }],
    [TODAY, [[TODAY, [22, 26, -80], 190, 15, 420, 48], [TODAY + 1.2, [14, 22, -32], 190, 13, 120, 54], [TAKE, [4, 18, -4], 190, 17, 46, 58]], { rush: 1, clock: 2 }],
    [TAKE, [[TAKE, [-10, 30, 10], 20, 34, 1250, 40], [TAKE + 1.2, [-10, 24, 10], 12, 33, 1500, 40], [VAL, [-10, 24, 10], 4, 29, 1420, 40], [DOWN, [-10, 24, 10], -4, 25, 1300, 40], [BACK, [-10, 24, 10], -16, 24, 1220, 40]], {}],
    [BACK, [[BACK, [-10, 24, 10], -16, 24, 1220, 40], [BACK + .7, [60, 70, 60], -4, 14, 900, 42], [CLIMB + .15, [155, 40, 124], 30, 2, 330, 46]], { rush: .7, clear: 20 }],
    [CLIMB + .15, [[CLIMB + .15, [155, 40, 124], 30, -4, 250, 50], [CLIMB + 1.7, [155, 175, 124], 52, 4, 235, 50], [CLIMB + 2.4, [155, 236, 124], 66, 16, 230, 50], [FOR, [150, 236, 120], 74, 25, 330, 48]], { clear: 14 }],
    [FOR, [[FOR, [120, 60, -1200], 338, 16, 900, 46], [SHIN - .5, [-60, 55, -1700], 344, 11, 620, 48], [SHIN, [-160, 70, -2150], 346, 9, 620, 48]], { rush: .4, clear: 26, exp: 1.75 }],
    [SHIN, [[SHIN, [-640, 130, -3400], 62, 9, 1150, 40], [EIGHT, [-700, 135, -3420], 84, 8, 820, 42]], { clear: 60, exp: 1.2 }],
    [EIGHT, [[EIGHT, [70, 75, -120], 350, 21, 1180, 47], [FLY - .15, [70, 75, -150], 358, 20, 1300, 47]], { exp: 1.15 }],
    [FLY - .15, [[FLY - .15, [70, 75, -150], 358, 20, 1300, 47], [FLY + .75, X, 344, 40, 420, 44], [END, X, 338, 24, 100, 50]], { rush: 1, clock: 8 }],
    ...tour.takes,
  ];
  const cuts = [NOT, REAL, JK, WORLD, TODAY, TAKE, FOR, SHIN, EIGHT], soft = tour.cuts;
  const frame = (t, at = t) => {
    let i = K.length - 1; while (i > 0 && at < K[i][0] - 1e-6) i--; const [, keys, o] = K[i], cam = { region: 'shibuya', look: 'night', ...path(keys, t), ...o };
    // the city goes down after "take the buildings away" and comes back on "put the city back"
    const sink = io((t - TAKE - .15) / 1.0), rise = io((t - BACK - .05) / .75), under = Math.max(sink * (1 - rise), t >= END - .5 ? tour.under(t) : 0), city = 1 - under, late = t >= END - .5 ? io((tour.under(t) - .45) / .5) : 0, tint = Math.max(late, io((t - TAKE - .9) / .5) * (1 - io((t - BACK) / .3))), stretch = Math.max(3 * late, 3 * io((t - VAL + .5) / .7) * (1 - io((t - BACK) / .45)));
    const pins = []; const hill = (x, z, en, a, cls) => { if (t > a && t < BACK + .1) pins.push({ x, z, en, a: (t - a) / .14 * (t > BACK - .1 ? 0 : 1), cls: 'hi ' + cls, stem: 70 }); };
    hill(10, 20, '15 m', VAL + .1, 'lo'); hill(-470, 215, '36 m', VAL + .35, 'up'); hill(480, -20, '32 m', VAL + .55, 'up');
    if (t >= EIGHT && t < FLY + .1) STOPS.forEach(([n, en, x, z, up], k) => { const a = EIGHT + .06 + k * .15; if (t > a) pins.push({ n, en, x, z, up, a: (t - a) / .14, stem: [84, 60, 20, 20, 10, 40, 16][k] }); });
    const big = t < NOT ? { html: 'Shibuya', cls: 'huge', k: t + .2 } : t >= NOT && t < REAL ? { html: '<em>Not</em> a set', cls: '', k: t - NOT } : t < JK ? { html: 'A <em>real</em> place', cls: '', k: t - REAL } : t >= VAL && t < BACK ? { html: 'A hidden <em>valley</em>', cls: 'mid sm', k: t - VAL } : t >= FLY && t < END ? { html: "Let's <em>fly</em>", cls: 'mid', k: t - FLY } : null;
    const mt = clamp((t - CLIMB - .15) / 2.1), sub = CAPTIONS.find(c => at >= c[0] && at < c[1]);
    return { t, cam, city, tint, stretch, flow: t > DOWN ? t - DOWN : 0, pins, ui: {}, big: big && big.k > 0 ? big : null,
      note: t > .45 && t < REAL ? { html: 'The real city behind the name<small>known to fans from Jujutsu Kaisen · unofficial guide</small>', cls: t < NOT ? 'low' : '', k: t - .45 } : t >= DOWN - .6 && t < BACK ? { html: 'Height of the ground ×4<small>measured by the Geospatial Information Authority of Japan</small>', cls: 'low', k: t - DOWN + .6 } : t >= EIGHT + 1.3 && t < FLY ? { html: '8 · Sendai<small>300 km north: the last stop</small>', cls: 'top', k: t - EIGHT - 1.3 } : null,
      meter: t > CLIMB + .1 && t < FOR ? { v: 230 * io(mt), a: fade(t, CLIMB + .1, FOR + .2, .15) } : null, guide: t > EIGHT + .1 && t < END ? t - EIGHT - .1 : 0,
      flash: Math.max(0, ...cuts.map(c => t >= c ? .30 * (1 - (t - c) / .1) : 0), ...soft.map(c => t >= c ? .10 * (1 - (t - c) / .1) : 0)), rush: (o.rush || 0) * Math.min(1, (t - K[i][0]) / .1) * clamp(((K[i + 1]?.[0] ?? END) - t) / .3),
      sub: sub ? sub[2] : '', credit: '3D map: Tokyo Metropolitan Government digital twin survey (CC BY 4.0) and GSI data, edited. Windows, lights and people are imagined.',
      ...(t >= END ? tour.extra(t) : {}) };
  };
  return { duration: DURATION, stills: [['start', .3]], frame, cards: [], legs: () => [] };
}
