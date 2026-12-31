// The guided part of film 5: eight real stops, the walking route and good manners. Everything shown is the real city from survey and map data.
import { RIVERS } from './rivers.js';
const clamp = x => Math.max(0, Math.min(1, x)), io = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const OPEN = RIVERS.shibuya.filter(p => p[1] > 230);          // the part that runs in the open, south of the station
export const WALK = [[14, 49], [2, 10], [-40, -6], [-150, -20], [-250, 60], [-330, 120], [-440, 205], [-390, 215], [-290, 195], [-180, 160], [-80, 110], [30, 95], [130, 70], [250, 60], [262, 130], [235, 262], [300, 400], [390, 510], [480, 610]];
const CARD = { a: ['1', 'Scramble Crossing', '渋谷スクランブル交差点'], b: ['2', 'Shibuya Scramble Square', '渋谷スクランブルスクエア'], c: ['3', 'Shibuya Hikarie', '渋谷ヒカリエ'], d: ['4', 'Shibuya Stream', '渋谷ストリーム'], e: ['5', '109 · Dogenzaka · Mark City', '道玄坂'], f: ['6', 'Meiji-jingumae', '明治神宮前〈原宿〉'], g: ['7', 'Shinjuku', '新宿'], h: ['8', 'Sendai', '仙台'] };
export function buildTour({ VOICE, CAPTIONS, DURATION, heightIn, path }) {
  const B = k => VOICE[k][0] - .05, keys = Object.keys(VOICE), nx = k => { const i = keys.indexOf(k); return i + 1 < keys.length ? B(keys[i + 1]) : DURATION; };
  const W = (k, w) => { const c = CAPTIONS.find(c => c[0] >= VOICE[k][0] - .12 && c[0] < VOICE[k][1] && c[2].replace(/<[^>]+>/g, '').includes(w)); if (!c) throw new Error('no words ' + k + ' ' + w); return c[0]; };
  // [region, start, end, keys: [part 0..1, [x, up, z], heading, pitch, distance, fov], options]
  const T = [], S = (a, b, K, o = {}, region = 'shibuya') => T.push([a, b, K, o, region]), X = [0, 3, 0], TW = [155, 0, 124], up = (p, y) => [p[0], y, p[2]];
  // ---- the valley
  const v1b = W('v1', 'bowl'), v3 = B('v3'), v4 = B('v4'), v4b = W('v4', 'most visitors'), v5b = W('v5', 'yet in'), v5c = W('v5', 'train stays'), v6b = W('v6', 'Shibuya is'), v6c = W('v6', "We'll leave");
  S(B('v1'), B('v2'), [[0, X, 338, 26, 120, 50], [.42, [0, 10, 0], 352, 40, 700, 44], [1, [-10, 8, 10], 10, 36, 1500, 40]], { rush: .5, clock: 10 });
  S(B('v2'), v3, [[0, [-10, 8, 10], 14, 32, 1450, 40], [.45, [-190, 14, 110], 40, 26, 1250, 40], [1, [190, 14, 10], -24, 25, 1200, 40]]);
  S(v3, v4b, [[0, [120, 6, -380], 150, 34, 1250, 42], [.5, [120, 6, -60], 172, 32, 1150, 42], [1, [170, 6, 160], 190, 40, 900, 42]]);
  S(v4b, B('v5'), [[0, [60, 6, -160], 196, 22, 330, 48], [1, [150, 6, 60], 176, 30, 260, 48]], { clear: 30 });
  S(B('v5'), v5b, [[0, [200, 20, 50], 292, 24, 620, 42], [1, [200, 20, 50], 306, 20, 420, 44]], { clear: 24 });
  S(v5b, v5c, [[0, [205, 16, 52], 212, 36, 430, 42], [1, [205, 16, 52], 196, 33, 350, 42]], { clear: 24 });
  S(v5c, B('v6'), [[0, [300, 16, 10], 250, 26, 760, 40], [1, [200, 14, 40], 262, 20, 560, 42]], { clear: 24 });
  S(B('v6'), v6b, [[0, [60, 10, 40], 14, 36, 440, 46], [1, X, 2, 44, 240, 48]], { clock: 2 });
  S(v6b, v6c, [[0, X, 336, 38, 150, 50], [.5, X, 344, 34, 140, 50], [1, X, 352, 40, 165, 48]], { clock: 5 });
  S(v6c, B('a1'), [[0, [20, 60, 20], 352, 30, 900, 42], [1, [40, 60, 40], 340, 26, 800, 42]], { clear: 60 });
  // ---- 1 the crossing and Hachiko
  S(B('a1'), B('a2'), [[0, [0, 10, 0], 60, 40, 600, 44], [1, X, 24, 62, 150, 48]], { rush: .7, clock: 2 });
  S(B('a2'), W('a2', 'and people'), [[0, X, 10, 74, 120, 48], [1, X, 30, 66, 105, 48]], { clock: 0 });
  S(W('a2', 'and people'), B('a3'), [[0, [2, 5, -4], 300, 14, 66, 54], [1, [2, 5, -4], 330, 16, 72, 54]], { clear: 6, clock: 2 });
  S(B('a3'), W('a3', 'At the busiest'), [[0, X, 340, 60, 110, 48], [1, X, 352, 66, 130, 48]], { clock: 4 });
  S(W('a3', 'At the busiest'), B('a4'), [[0, [2, 4, -4], 318, 12, 62, 54], [.5, [2, 5, -2], 338, 18, 84, 52], [1, [0, 5, 0], 352, 28, 120, 50]], { clear: 8, clock: 6 });
  S(B('a4'), W('a4', 'then walk'), [[0, X, 120, 52, 190, 46], [1, X, 150, 58, 160, 46]], { clock: 12 });
  S(W('a4', 'then walk'), B('a5'), [[0, [6, 4, -4], 26, 10, 64, 56], [1, [2, 4, -14], 12, 10, 56, 56]], { clear: 6, clock: 14 });
  S(B('a5'), B('a6'), [[0, [10, 4, 36], 150, 44, 150, 46], [1, [14, 3, 47], 176, 32, 84, 48]], { clear: 14, clock: 16 });
  S(B('a6'), B('a7'), [[0, [40, 12, 80], 118, 22, 300, 46], [.6, [40, 12, 80], 146, 20, 250, 46], [1, [60, 12, 90], 160, 24, 300, 46]], { clear: 24 });
  S(B('a7'), W('a7', 'It was melted'), [[0, [14, 3, 47], 200, 36, 96, 48], [1, [14, 3, 47], 226, 40, 104, 48]], { clear: 14, clock: 1 });
  S(W('a7', 'It was melted'), B('a8'), [[0, [0, 8, 20], 20, 40, 230, 44], [1, [0, 8, 20], 36, 44, 210, 44]], { clear: 30, clock: 4 });
  S(B('a8'), B('b1'), [[0, [14, 4, 46], 320, 26, 120, 50], [1, [10, 6, 30], 336, 40, 200, 48]], { clear: 14, clock: 8 });
  // ---- 2 Scramble Square
  S(B('b1'), W('b1', 'about'), [[0, up(TW, 70), 128.7, -12, 200, 58], [1, up(TW, 140), 133, -8, 220, 54]], { rush: .4, clear: 20 });
  S(W('b1', 'about'), B('b2'), [[0, up(TW, 40), 126, 16, 330, 46], [1, up(TW, 215), 150, 16, 360, 46]], { clear: 20 });
  S(B('b2'), W('b2', 'So you'), [[0, [120, 20, 130], 190, 42, 620, 42], [1, [120, 20, 130], 210, 36, 520, 42]], { clear: 40 });
  S(W('b2', 'So you'), B('b3'), [[0, up(TW, 30), 214, 15, 300, 46], [.75, up(TW, 210), 236, 8, 290, 46], [1, up(TW, 232), 244, 20, 260, 46]], { clear: 14 });
  S(B('b3'), W('b3', 'Nothing'), [[0, up(TW, 230), 250, 46, 200, 48], [1, up(TW, 230), 276, 38, 170, 50]], { clear: 30 });
  S(W('b3', 'Nothing'), B('b4'), [[0, up(TW, 236), 280, 9, 250, 52], [1, up(TW, 236), 372, 8, 260, 52]], { clear: 30 });
  S(B('b4'), W('b4', 'Tokyo Tower'), [[0, [0, 0, 0], 336, 54, 300, 46], [1, [0, 0, 0], 342, 60, 330, 40]], { clear: 200, clock: 4 });
  S(W('b4', 'Tokyo Tower'), W('b4', 'and on a clear'), [[0, [900, 190, 150], 88, 7, 820, 46], [1, [960, 190, 150], 94, 6, 800, 44]], { clear: 200 });
  S(W('b4', 'and on a clear'), B('b5'), [[0, up(TW, 238), 243, 7, 420, 42], [1, up(TW, 246), 250, 4, 400, 32]], { clear: 200 });
  S(B('b5'), B('c1'), [[0, up(TW, 190), 262, 10, 560, 42], [1, up(TW, 190), 286, 12, 700, 42]], { clear: 60 });
  // ---- 3 Hikarie
  const HK = [262, 0, 48];
  S(B('c1'), W('c1', '34'), [[0, up(HK, 90), 236, 16, 460, 44], [1, up(HK, 90), 250, 12, 380, 44]], { rush: .5, clear: 30 });
  S(W('c1', '34'), B('c2'), [[0, up(HK, 30), 262, 12, 270, 48], [1, up(HK, 160), 290, 14, 300, 46]], { clear: 18 });
  S(B('c2'), B('c3'), [[0, [210, 10, 60], 300, 40, 520, 42], [.5, [220, 8, 70], 326, 46, 380, 44], [1, [230, 6, 80], 340, 52, 300, 46]], { clear: 40 });
  S(B('c3'), W('c3', 'In a valley'), [[0, [250, 10, 50], 40, 12, 300, 48], [1, [330, 24, 0], 62, 18, 330, 46]], { clear: 24 });
  S(W('c3', 'In a valley'), B('c4'), [[0, [330, 20, 0], 82, 24, 620, 42], [1, [380, 20, -10], 96, 20, 560, 42]], { clear: 40 });
  S(B('c4'), B('d1'), [[0, up(HK, 110), 110, 10, 420, 44], [1, up(HK, 100), 150, 14, 460, 44]], { clear: 40 });
  // ---- 4 Shibuya Stream
  S(B('d1'), W('d1', 'Stop four'), [[0, [190, 10, 150], 158, 40, 900, 42], [1, [260, 10, 330], 152, 30, 620, 44]], { rush: .6, clear: 40 });
  S(W('d1', 'Stop four'), B('d2'), [[0, [226, 70, 262], 128, 14, 430, 46], [1, [226, 80, 262], 146, 12, 380, 46]], { clear: 30 });
  S(B('d2'), W('d2', 'When'), [[0, [300, 14, 400], 330, 36, 640, 42], [1, [340, 14, 470], 338, 32, 600, 42]], { clear: 40 });
  S(W('d2', 'When'), B('d3'), [[0, [370, 10, 490], 322, 26, 420, 46], [1, [300, 10, 390], 326, 28, 420, 46]], { clear: 40 });
  S(B('d3'), W('d3', 'and a riverside'), [[0, up([234, 0, 258], 90), 34, 20, 420, 46], [1, up([234, 0, 258], 90), 52, 24, 400, 46]], { clear: 30 });
  S(W('d3', 'and a riverside'), B('d4'), [[0, [270, 8, 340], 164, 42, 330, 46], [1, [400, 8, 520], 156, 38, 320, 46]], { clear: 34 });
  S(B('d4'), W('d4', 'So cleaned'), [[0, [430, 8, 555], 150, 34, 420, 44], [1, [440, 8, 565], 176, 34, 360, 44]], { clear: 40 });
  S(W('d4', 'So cleaned'), B('d5'), [[0, [420, 6, 540], 206, 36, 280, 46], [1, [330, 6, 430], 232, 36, 290, 46]], { clear: 40 });
  S(B('d5'), B('e1'), [[0, [320, 20, 400], 320, 22, 800, 42], [1, [260, 30, 300], 332, 16, 760, 42]], { clear: 60 });
  // ---- 5 109, Dogenzaka, Mark City
  S(B('e1'), B('e2'), [[0, [60, 14, 60], 288, 32, 900, 42], [.45, [-60, 14, 30], 262, 26, 560, 44], [1, [-140, 14, 0], 246, 24, 340, 46]], { rush: .5, clear: 34 });
  S(B('e2'), W('e2', 'It opened'), [[0, [-158, 24, -8], 270, 9, 170, 52], [1, [-158, 24, -8], 280, 7, 150, 52]], { clear: 10, clock: 2 });
  S(W('e2', 'It opened'), W('e2', 'In Japanese'), [[0, [-158, 24, -8], 296, 24, 260, 46], [1, [-158, 24, -8], 320, 28, 240, 46]], { clear: 20 });
  S(W('e2', 'In Japanese'), W('e2', 'Put them'), [[0, [-158, 20, -8], 250, 34, 200, 46], [1, [-158, 20, -8], 264, 32, 180, 46]], { clear: 20 });
  S(W('e2', 'Put them'), B('e3'), [[0, [-158, 24, -8], 230, 16, 330, 44], [1, [-158, 24, -8], 214, 20, 420, 44]], { clear: 30 });
  S(B('e3'), W('e3', 'of climb'), [[0, [-200, 10, 30], 238, 20, 170, 52], [.5, [-290, 10, 95], 238, 17, 170, 52], [1, [-380, 10, 160], 238, 18, 180, 52]], { rush: .4, clear: 26, clock: 3 });
  S(W('e3', 'of climb'), B('e4'), [[0, [-440, 14, 205], 246, 26, 420, 44], [1, [-440, 14, 205], 272, 24, 380, 44]], { clear: 40 });
  S(B('e4'), W('e4', 'Go in'), [[0, [-220, 30, 150], 330, 34, 640, 42], [1, [-230, 30, 155], 346, 30, 540, 42]], { clear: 40 });
  S(W('e4', 'Go in'), W('e4', 'and you come'), [[0, [-60, 26, 110], 262, 26, 380, 46], [1, [-260, 26, 165], 256, 26, 380, 46]], { clear: 40 });
  S(W('e4', 'and you come'), B('e5'), [[0, [-380, 14, 200], 250, 28, 330, 46], [1, [-440, 12, 215], 262, 24, 280, 46]], { clear: 34 });
  S(B('e5'), B('e6'), [[0, [-20, 24, 95], 110, 30, 460, 44], [1, [20, 20, 90], 126, 28, 330, 46]], { clear: 34 });
  S(B('e6'), W('e6', 'It turned'), [[0, [20, 20, 90], 140, 24, 380, 44], [1, [20, 20, 90], 172, 24, 420, 44]], { clear: 34 });
  S(W('e6', 'It turned'), B('f1'), [[0, [30, 16, 60], 10, 30, 420, 44], [1, [30, 40, 20], 6, 20, 760, 42]], { clear: 40, clock: 4 });
  // ---- 6 Meiji-jingumae and the forest
  const HJ = [440, 0, -1040], SH = [-109, 0, -1876];
  S(B('f1'), W('f1', 'Stop six'), [[0, [120, 30, -200], 8, 24, 1000, 44], [1, [330, 20, -800], 12, 24, 760, 44]], { rush: .7, clear: 50 });
  S(W('f1', 'Stop six'), B('f2'), [[0, up(HJ, 18), 20, 28, 520, 44], [1, up(HJ, 14), 44, 24, 360, 46]], { clear: 34 });
  S(B('f2'), W('f2', 'Cross'), [[0, [470, 12, -1060], 60, 30, 340, 46], [1, [440, 12, -1070], 86, 28, 320, 46]], { clear: 34 });
  S(W('f2', 'Cross'), B('f3'), [[0, [330, 12, -1130], 290, 26, 460, 46], [1, [40, 14, -1420], 312, 22, 460, 46]], { clear: 40, exp: 1.5 });
  S(B('f3'), W('f3', 'It looks'), [[0, [-60, 20, -1650], 330, 28, 1500, 42], [1, [-80, 20, -1750], 344, 24, 1250, 42]], { clear: 60, exp: 1.6 });
  S(W('f3', 'It looks'), B('f4'), [[0, up(SH, 12), 350, 26, 420, 46], [1, up(SH, 12), 368, 22, 340, 46]], { clear: 40, exp: 1.7 });
  S(B('f4'), W('f4', 'Volunteers'), [[0, [-100, 16, -1800], 30, 36, 900, 42], [1, [-100, 16, -1800], 62, 32, 760, 42]], { clear: 50, exp: 1.65 });
  S(W('f4', 'Volunteers'), W('f4', 'choose'), [[0, [-180, 12, -1900], 80, 20, 300, 48], [1, [-140, 12, -1880], 104, 18, 260, 48]], { clear: 34, exp: 1.75 });
  S(W('f4', 'choose'), B('f5'), [[0, [-150, 14, -1850], 120, 30, 460, 44], [1, [-150, 14, -1850], 146, 26, 560, 44]], { clear: 40, exp: 1.65 });
  S(B('f5'), W('f5', 'Keep'), [[0, [-120, 20, -1800], 172, 16, 760, 44], [1, [-60, 40, -1400], 176, 13, 1150, 42]], { clear: 60, exp: 1.5 });
  S(W('f5', 'Keep'), B('g1'), [[0, up(SH, 10), 200, 24, 330, 46], [1, up(SH, 10), 222, 22, 300, 46]], { clear: 40, exp: 1.75 });
  // ---- 7 Shinjuku
  const TC = [-800, 0, -3342], ST = [20, 0, -3380];
  S(B('g1'), W('g1', 'Stop seven'), [[0, [-200, 60, -2300], 340, 18, 900, 46], [1, [-420, 90, -2900], 332, 13, 900, 46]], { rush: .7, clear: 60 });
  S(W('g1', 'Stop seven'), B('g2'), [[0, up(TC, 120), 310, 10, 760, 44], [1, up(TC, 120), 326, 8, 620, 44]], { clear: 60 });
  S(B('g2'), W('g2', 'with around'), [[0, up(ST, 14), 30, 36, 640, 42], [1, up(ST, 14), 52, 32, 520, 42]], { clear: 50 });
  S(W('g2', 'with around'), B('g3'), [[0, up(ST, 14), 200, 34, 420, 46], [1, up(ST, 14), 232, 30, 460, 46]], { clear: 50 });
  S(B('g3'), W('g3', 'They were'), [[0, up(TC, 90), 262, 4, 520, 46], [1, up(TC, 120), 280, 4, 430, 46]], { clear: 40 });
  S(W('g3', 'They were'), B('g4'), [[0, up(TC, 60), 292, -2, 360, 50], [1, up(TC, 225), 330, 14, 400, 46]], { clear: 30 });
  S(B('g4'), W('g4', 'Check'), [[0, up(TC, 205), 20, 4, 330, 48], [1, up(TC, 205), 56, 6, 300, 48]], { clear: 60 });
  S(W('g4', 'Check'), B('g5'), [[0, up(TC, 130), 90, 14, 560, 44], [1, up(TC, 130), 112, 14, 620, 44]], { clear: 60 });
  S(B('g5'), B('h1'), [[0, [-600, 160, -2700], 152, 9, 1100, 44], [.5, [-300, 110, -1900], 160, 10, 1300, 44], [1, [0, 90, -700], 166, 12, 1500, 42]], { clear: 120 });
  // ---- 8 Sendai
  const D = 'sendai', SS = [-40, 0, 20], JZ = [-1050, 0, -640], CA = [-2270, 0, 788], IZ = [-120, 0, -7020];
  S(B('h1'), B('h2'), [[0, [200, 300, 800], 340, 34, 9000, 40], [.55, [-300, 120, 300], 334, 28, 4200, 42], [1, [-200, 40, 100], 322, 24, 1900, 44]], { rush: .4, clear: 200 }, D);
  S(B('h2'), W('h2', 'They call'), [[0, up(SS, 20), 300, 24, 900, 44], [1, up(SS, 20), 316, 20, 720, 44]], { clear: 60 }, D);
  S(W('h2', 'They call'), B('h3'), [[0, [-900, 20, -300], 286, 26, 1500, 42], [1, [-1300, 30, -100], 268, 20, 1500, 42]], { clear: 100 }, D);
  S(B('h3'), W('h3', 'His castle'), [[0, [-1700, 20, 400], 246, 20, 1800, 42], [1, [-2000, 30, 600], 240, 17, 1300, 42]], { clear: 90, exp: 1.2 }, D);
  S(W('h3', 'His castle'), B('h4'), [[0, up(CA, 10), 236, 20, 800, 44], [1, up(CA, 10), 270, 18, 640, 44]], { clear: 60, exp: 1.35 }, D);
  S(B('h4'), W('h4', 'with rows'), [[0, up(JZ, 14), 300, 30, 760, 44], [1, up(JZ, 14), 288, 24, 520, 44]], { clear: 50 }, D);
  S(W('h4', 'with rows'), B('h5'), [[0, [-760, 14, -590], 280, 18, 330, 50], [1, [-1150, 14, -655], 280, 18, 330, 50]], { clear: 40 }, D);
  S(B('h5'), W('h5', 'The city'), [[0, [-100, 30, -5200], 354, 26, 1500, 44], [1, up(IZ, 14), 350, 26, 900, 44]], { rush: .6, clear: 80 }, D);
  S(W('h5', 'The city'), B('h6'), [[0, up(IZ, 12), 330, 32, 560, 44], [1, up(IZ, 12), 300, 28, 440, 44]], { clear: 50 }, D);
  S(B('h6'), B('r1'), [[0, [-60, 12, -6900], 280, 26, 700, 44], [1, [-60, 40, -6900], 250, 18, 1300, 42]], { clear: 70 }, D);
  // ---- the route and good manners
  S(B('r1'), W('r1', 'climb'), [[0, [-120, 8, 90], 356, 54, 1250, 40], [1, [-100, 8, 60], 350, 46, 820, 42]], { clear: 60 });
  S(W('r1', 'climb'), B('r2'), [[0, [-240, 8, 100], 300, 46, 760, 42], [1, [-230, 8, 120], 330, 44, 700, 42]], { clear: 60 });
  S(B('r2'), B('r3'), [[0, [230, 8, 200], 20, 44, 900, 42], [.55, [340, 8, 400], 10, 46, 860, 42], [1, [60, 8, 200], 0, 54, 1650, 40]], { clear: 60 });
  S(B('r3'), W('r3', 'Do the'), [[0, up(TW, 170), 250, 10, 520, 44], [1, up(TW, 170), 272, 12, 600, 44]], { clear: 60 });
  S(W('r3', 'Do the'), B('r4'), [[0, up(SH, 20), 340, 22, 800, 42], [.55, [-400, 60, -2900], 334, 14, 1200, 42], [1, up(TC, 100), 330, 12, 900, 42]], { clear: 60, exp: 1.3 });
  S(B('r4'), W('r4', 'Take'), [[0, X, 330, 40, 130, 50], [1, X, 344, 46, 150, 50]], { clock: 3 });
  S(W('r4', 'Take'), B('r5'), [[0, [3, 4, -8], 14, 11, 64, 54], [1, [2, 4, -12], 26, 11, 58, 54]], { clear: 8, clock: 6 });
  S(B('r5'), W('r5', 'Bins'), [[0, [-90, 8, -50], 300, 40, 380, 44], [1, [-110, 8, -60], 316, 46, 330, 44]], { clear: 40, clock: 2 });
  S(W('r5', 'Bins'), B('r6'), [[0, [40, 10, 20], 200, 34, 330, 44], [1, [30, 10, 20], 220, 38, 300, 44]], { clear: 40, clock: 2 });
  S(B('r6'), B('z1'), [[0, [60, 40, 60], 230, 22, 900, 42], [1, [60, 40, 60], 262, 20, 1050, 42]], { clear: 80 });
  // ---- goodbye
  S(B('z1'), W('z1', 'and a crowd'), [[0, [-10, 14, 10], 340, 30, 1500, 40], [1, [-10, 14, 10], 350, 28, 1350, 40]]);
  S(W('z1', 'and a crowd'), B('z2'), [[0, X, 340, 30, 150, 50], [1, X, 356, 36, 170, 50]], { clock: 5 });
  S(B('z2'), B('z3'), [[0, [70, 70, -60], 350, 24, 1250, 44], [1, [70, 70, -100], 364, 20, 1500, 44]], { exp: 1.1 });
  S(B('z3'), DURATION, [[0, X, 344, 50, 300, 46], [1, X, 330, 26, 110, 50]], { rush: .6, clock: 9 });
  T.sort((a, b) => a[0] - b[0]); T.forEach((q, i) => { const e = i + 1 < T.length ? T[i + 1][0] : DURATION; if (Math.abs(q[1] - e) > .02) throw new Error('gap at ' + q[0].toFixed(2)); });
  const takes = T.map(([a, b, K, o, region]) => [a, K.map(([u, [x, y, z], ...r]) => [a + (b - a) * u, [x, heightIn(region, x, z) + y, z], ...r]), { ...o, region }]);
  // the valley view during the first lines, and once more at the goodbye
  const under = t => { const a = io((t - v1b + .1) / .9) * (1 - io((t - v4b + .2) / .8)), b = io((t - B('z1') - .1) / .6) * (1 - io((t - W('z1', 'and a crowd') + .3) / .3)); return Math.max(a, b); };
  const N = [], note = (a, b, html, cls = 'low') => N.push([a, b, html, cls]);                    // yellow strips: one fact, one small line
  note(W('v3', 'The Shibuya'), v4b, 'Two buried streams<small>course traced from elevation data, approximate</small>'); note(v5b, B('v6'), 'Ginza Line: above the street<small>the subway stays level, the valley drops</small>');
  note(v6b, v6c, 'Why fans come here<small>a major setting in Jujutsu Kaisen · unofficial guide</small>'); note(B('a2') + .3, B('a3'), 'Since 1973<small>all cars stop, everyone crosses</small>'); note(W('a3', 'as many'), B('a4'), 'Up to 3,000 people<small>on one green light, by local estimates</small>');
  note(B('a6') + 1, B('a7'), 'Almost 10 years<small>1925 to 1935</small>'); note(B('a7') + .2, B('a8'), '1934 → 1948<small>the first statue, and today’s</small>'); note(W('b2', 'So you'), B('b3'), 'Right above the station<small>opened November 2019</small>'); note(B('b5'), B('c1'), 'Shibuya Sky: book ahead<small>open-air roof, 229 m</small>');
  note(W('c1', '34'), B('c2'), '34 floors up, 4 down<small>open since 2012</small>'); note(W('c2', 'The Toyoko'), B('c3'), 'Platforms 5 floors below<small>Tokyu Toyoko and Fukutoshin lines</small>'); note(W('d2', 'When'), B('d3'), 'Trains moved below in 2013<small>the old line ran along this strip</small>'); note(W('d3', 'and a riverside'), B('d4'), 'A 600 m riverside walk<small>opened 2018</small>');
  note(W('d4', 'So cleaned'), B('d5'), 'Recycled water<small>brings the river back</small>'); note(W('e2', 'In Japanese'), B('e3'), '10 = to · 9 = kyu<small>to + kyu = Tokyu</small>'); note(W('e3', 'of climb'), B('e4'), '20 m of climb<small>from the station to the top of Dogenzaka</small>'); note(W('e5', 'Myth'), W('e6', 'It turned'), 'Myth of Tomorrow<small>Taro Okamoto · 30 m wide · in the station passage</small>'); note(W('e6', 'It turned'), B('f1'), 'Found 2003, here since 2008');
  note(B('f3') + .3, B('f4'), 'Forest of Meiji Shrine<small>about 70 hectares, planted a century ago</small>'); note(W('f4', 'sent'), B('f5'), '100,000 trees<small>sent from all over Japan</small>'); note(W('f5', 'Keep'), B('g1'), 'Quiet, please<small>a place of prayer</small>'); note(W('g2', 'with around'), B('g3'), '3.5 million people a day<small>2017 count, all lines together</small>'); note(W('g4', 'The observation'), B('g5'), '202 m up, free<small>check the opening days</small>');
  note(W('h2', 'They call'), B('h3'), 'City of Trees<small>building heights here are estimates</small>'); note(W('h3', 'His castle'), B('h4'), 'Castle hill: about 130 m'); note(W('h4', 'with rows'), B('h5'), 'Jozenji Avenue<small>rows of zelkova trees</small>'); note(W('h5', 'The city'), B('h6'), 'Izumi-Chuo Station<small>official manhole covers by the City of Sendai</small>');
  note(W('r2', "That's"), B('r3'), 'About 2.5 km on foot'); note(B('r4') + .2, B('r5'), 'Keep walking<small>photos from the pavement only</small>'); note(B('r5') + .3, W('r5', 'Bins'), 'No street drinking<small>6 p.m. to 5 a.m., all year · check the ward’s notice</small>'); note(W('r5', 'Bins'), B('r6'), 'Take your trash home');
  const P = [], pin = (a, b, x, z, en, o = {}) => P.push([a, b, { x, z, en, ...o }]), hi = (a, b, x, z, en, cls) => pin(a, b, x, z, en, { cls: 'hi ' + cls, stem: 70 });
  hi(W('v2', 'Down'), v3, 10, 20, '15 m', 'lo'); hi(W('v2', 'Walk west') + .9, v3, -470, 215, '36 m', 'up'); hi(W('v2', 'Go east') + .9, v3, 480, -20, '32 m', 'up'); pin(W('v3', 'The Shibuya'), v4b, 226, 262, 'Shibuya River', { stem: 44 }); pin(W('v3', 'The Shibuya') + .9, v4b, -250, -260, 'Udagawa', { stem: 60 }); pin(v5b, v5c, 205, 52, 'Ginza Line station', { up: 18 });
  pin(B('a5') + .3, B('a6'), 14, 49, 'Hachiko', { up: 3, stem: 46 }); pin(W('a7', 'The first') + .2, W('a7', 'It was melted'), 14, 49, 'Hachiko', { up: 3, stem: 46 }); pin(B('a8'), B('b1'), 14, 49, 'Meet here', { up: 3, stem: 46 });
  pin(W('b4', 'The crossing'), W('b4', 'Tokyo Tower'), 0, 0, 'Scramble Crossing', { stem: 60 }); pin(W('b4', 'and on a clear') + .3, B('b5'), -88000, 33200, 'Mount Fuji', { up: 200, stem: 40 }); pin(B('d2'), W('d2', 'When'), 226, 262, 'Shibuya Stream', { up: 70 }); pin(B('d5'), B('e1'), 0, 0, 'Scramble Crossing', { stem: 60, up: 20 });
  pin(W('e2', 'It opened'), W('e2', 'In Japanese'), -158, -8, '109', { up: 44 }); pin(W('e3', 'of climb'), B('e4'), -470, 215, 'Top of the slope · 36 m', { up: 20 }); pin(B('e4') + .2, W('e4', 'Go in'), -230, 155, 'Mark City', { up: 60 }); pin(W('e4', 'and you come'), B('e5'), -440, 215, 'Street level', { up: 6 }); pin(B('e5') + .3, B('e6'), 30, 92, 'Mural', { up: 26 });
  pin(W('f1', 'Stop six') + .4, B('f2'), 440, -1040, 'Meiji-jingumae Sta.', { up: 24 }); pin(W('f2', 'One'), W('f2', 'Cross'), 199, -1188, 'Harajuku Sta.', { up: 14 }); pin(W('f3', 'It looks'), B('f4'), -109, -1876, 'Meiji Shrine', { up: 14 }); pin(B('g2') + .2, W('g2', 'with around'), 20, -3380, 'Shinjuku Station', { up: 30 }); pin(W('g3', 'They were') + .2, B('g4'), -800, -3342, 'Government Building', { up: 245, stem: 14 });
  pin(W('g5', 'the dark') + .1, B('h1'), -109, -1876, 'Forest', { up: 30 }); pin(W('g5', 'the dark') + 1.1, B('h1'), 155, 124, 'Shibuya', { up: 235 }); pin(B('h2') + .2, W('h2', 'They call'), -40, 20, 'Sendai Station', { up: 40 }); pin(W('h3', 'His castle') + .2, B('h4'), -2270, 788, 'Castle site', { up: 14 }); pin(W('h5', 'The city') + .1, B('h6'), -120, -7020, 'Izumi-Chuo Sta.', { up: 22 });
  const rA = B('r1') + .8, rB = B('r3') - .5, RP = [[0, 14, 49, 'Hachiko'], [.33, -440, 205, 'Dogenzaka'], [.62, 30, 95, 'Mural'], [.74, 250, 60, 'Hikarie'], [.82, 235, 262, 'Stream']]; RP.forEach(([u, x, z, en], i) => pin(rA + (rB - rA) * u * .92, i ? B('r3') : rA + (rB - rA) * .5, x, z, en, { up: 24, stem: [56, 56, 40, 100, 24][i] }));
  const chapters = Object.entries(CARD).map(([k, c]) => { const a = k + '1' === 'f1' ? W('f1', 'Stop six') : k === 'g' ? W('g1', 'Stop seven') : k === 'd' ? W('d1', 'Stop four') : k === 'h' ? B('h2') : B(k + '1'); return [a, ({ a: 'b1', b: 'c1', c: 'd1', d: 'e1', e: 'f1', f: 'g1', g: 'h1', h: 'r1' })[k], c]; }).map(([a, n, c]) => [a, B(n), c]);
  const mapA = B('h1'), mapB = B('h2') - .1, rivA = W('v3', 'The Shibuya'), extra = t => {
    const ch = chapters.find(c => t >= c[0] && t < c[1]), n = N.find(q => t >= q[0] && t < q[1] - .05), lines = [];
    if (t > rivA - .1 && t < v4b + .9) { const a = 1 - io((t - v4b) / .8); lines.push({ pts: RIVERS.shibuya, k: io((t - rivA) / 2.2), cls: 'river', a }, { pts: RIVERS.udagawa, k: io((t - rivA - .9) / 1.6), cls: 'river', a }); }
    { const a0 = W('d1', 'and the river') , a1 = B('e1'); if (t > a0 && t < a1) lines.push({ pts: OPEN, k: io((t - a0) / 2.4), cls: 'river', a: 1 }); }
    if (t > rA && t < B('r3')) lines.push({ pts: WALK, k: clamp((t - rA) / (rB - rA)), cls: 'walk', a: 1 });
    const north = t >= mapA && t < B('r1');
    return { ...(north ? { credit: '3D map: GSI elevation, photo and map data, edited. Building heights in Sendai, windows and lights are estimates.' } : {}), stop: ch ? { n: ch[2][0], en: ch[2][1], ja: ch[2][2], k: t - ch[0], big: clamp(1 - (t - ch[0] - 2.4) / .35) } : null, note: n ? { html: n[2], cls: n[3], k: t - n[0] } : null, pins: P.filter(p => t >= p[0] && t < p[1]).map(p => ({ ...p[2], a: (t - p[0]) / .16 })), lines,
      japan: t > mapA && t < mapB ? { k: io((t - mapA - .5) / (W('h1', 'in about') - mapA)), a: clamp(Math.min((t - mapA) / .2, (mapB - t) / .2)), txt: t > W('h1', '300') ? '300 km · about 90 min' : '' } : null,
      guide: t > v6c && t < B('a1') ? t - v6c : t > B('r6') && t < B('z1') ? t - B('r6') : t > B('z2') ? t - B('z2') : 0,
      big: t >= B('z3') ? { html: 'Anime <em>Flyover</em>', cls: 'mid', k: t - B('z3') } : t >= rA - .8 && t < W('r1', 'climb') ? { html: 'How to <em>see it all</em>', cls: 'mid sm', k: t - rA + .8 } : t >= B('z2') && t < B('z3') ? { html: 'Which stop <em>first?</em>', cls: 'mid sm', k: t - B('z2') } : t < v1b && t >= B('v1') ? { html: 'The <em>shape</em> of Shibuya', cls: 'mid sm', k: t - B('v1') } : null };
  };
  return { start: B('v1'), takes, under, extra, cuts: T.map(q => q[0]) };
}
