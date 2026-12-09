/*
 紙の部屋（MM-003〜）：水無瀬の一人暮らしの部屋。木の床、うすい桃色の壁紙、窓（外に空と町）、カーテン、
 ベッド（枕・ふとん）、机（ノートパソコン・スタンド・マグカップ）、本棚、時計、カレンダー、植木、ラグ、かばん。
 カメラは +z（手前）から見る。奥の壁は z = WALL。カードは yaw 0 でカメラを向く。
*/
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import * as PR from './props.js';
import * as TW from './town.js';

export const WALL = -6.0;              // 奥の壁
export const BED = { x: -5.0, z: -2.4 };  // ベッドの前のふち（座る所）
export const DESK = { x: 5.6, z: -4.2 };
const R = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
const sh = P2.shade;

/** 床の印刷：木の板、まん中に丸いラグ */
export function roomGround() {
  return ({ g, ppu, X, Z, rnd }) => {
    g.fillStyle = '#eadfc8'; g.fillRect(X(-70), Z(-40), 140 * ppu, 80 * ppu);
    const PL = 1.1;
    for (let z = WALL - 1; z < 14; z += PL) {
      for (let x = -24 + (Math.round(z / PL) % 2) * 1.7; x < 24; x += 3.4) {
        const k = rnd();
        g.fillStyle = k < 0.4 ? '#c99a66' : k < 0.8 ? '#bf8f5c' : '#d4a672';
        g.fillRect(X(x) + 1, Z(z) + 1, 3.4 * ppu - 2, PL * ppu - 2);
        g.fillStyle = P2.rgba('#8a5f34', 0.25);
        for (let j = 0; j < 3; j++) g.fillRect(X(x + rnd() * 3.2), Z(z + rnd() * PL), 0.9 * ppu, 0.03 * ppu);
      }
    }
    // ラグ（丸い、毛の手ざわり）
    g.fillStyle = '#e9c7c4'; g.beginPath(); g.ellipse(X(0.5), Z(0.4), 6.2 * ppu, 3.4 * ppu, 0, 0, 7); g.fill();
    g.fillStyle = '#f4dedb'; g.beginPath(); g.ellipse(X(0.5), Z(0.4), 5.2 * ppu, 2.7 * ppu, 0, 0, 7); g.fill();
    for (let i = 0; i < 900; i++) { const a = rnd() * 7, r = rnd(); g.fillStyle = P2.rgba(rnd() < 0.5 ? '#d9a9a4' : '#fff3f0', 0.5); g.fillRect(X(0.5 + Math.cos(a) * 6 * r), Z(0.4 + Math.sin(a) * 3.3 * r), 0.06 * ppu, 0.06 * ppu); }
  };
}

const wallPaint = (P) => {
  const { box } = P;
  P.gradient('#f6e6e0', '#ecd6cf', 0); P.felt(0.7);
  P.marks('dot', { color: '#e3b9b0', alpha: 0.35, size: 0.04, density: 0.5 });
  P.layer(R(box.x0 - 1, 0, box.x1 + 1, 0.5), '#d8c2a6', { lip: 0.6 });          // 幅木
  P.innerShade('#b08a80', { alpha: 0.15 });
};
const skyPaint = (P) => {
  const { box } = P;
  P.gradient('#bfe0f2', '#e8f4f8', 0.5); P.felt(0.5);
  for (const [cx, cy, s] of [[-2.2, 7.8, 1], [1.8, 8.6, 0.8]]) P.layer((gg) => { gg.beginPath(); gg.ellipse(cx, cy, 1.2 * s, 0.45 * s, 0, 0, 7); gg.ellipse(cx + 0.7 * s, cy + 0.25 * s, 0.8 * s, 0.4 * s, 0, 0, 7); gg.fill(); }, '#ffffff', { shadow: 0.2 });
  P.layer((gg) => { for (let i = 0; i < 7; i++) gg.fillRect(box.x0 + i * 1.1, box.y0 + 3.4, 0.9, 1.2 + (i % 3) * 0.8); }, '#b9c7cf', { shadow: 0.2 });   // 遠くの町
};
const frameHoles = [[[-2.9, 4.0], [2.9, 4.0], [2.9, 9.2], [-2.9, 9.2]]];
const framePaint = (P) => { P.gradient('#f7f3ea', '#e9e2d2', 0); P.felt(0.6); P.layer(R(-3.2, 6.45, 3.2, 6.75), '#ece6d8', { lip: 0.5 }); P.layer(R(-0.15, 3.9, 0.15, 9.3), '#ece6d8', { lip: 0.5 }); };
const curtainPaint = (c) => (P) => { const { box } = P; P.gradient(sh(c, 0.08), sh(c, -0.08), 0); P.felt(0.9); P.layer((gg) => { for (let x = box.x0 + 0.3; x < box.x1; x += 0.55) gg.fillRect(x, box.y0, 0.08, box.h); }, sh(c, -0.18), { shadow: 0.3 }); P.innerShade(sh(c, -0.5), { alpha: 0.2 }); };
const bedFrontPaint = (P) => {
  const { box } = P;
  P.layer(R(box.x0, 0, box.x1, 0.9), '#a8784a', { lip: 0.6 });                   // 木の枠
  P.layer(R(box.x0 + 0.1, 0.9, box.x1 - 0.1, 1.55), '#fbf8f2', { lip: 0.5 });    // マットレス
  P.layer((gg) => { gg.beginPath(); gg.moveTo(box.x0 + 1.4, 1.55); gg.lineTo(box.x1 + 0.05, 1.55); gg.lineTo(box.x1 + 0.05, 0.95); gg.quadraticCurveTo(box.x1 - 1.5, 0.8, box.x0 + 1.4, 1.0); gg.closePath(); gg.fill(); }, '#f2a7b5', { lip: 0.6 });  // ふとん
  P.layer((gg) => { for (let i = 0; i < 6; i++) { gg.beginPath(); gg.arc(box.x0 + 2.2 + i * 0.9, 1.25, 0.12, 0, 7); gg.fill(); } }, '#fbe3e8', { shadow: 0 });
  P.layer(R(box.x0, 0, box.x0 + 0.25, 0.35), '#7a5432'); P.layer(R(box.x1 - 0.25, 0, box.x1, 0.35), '#7a5432');
  P.innerShade('#5a3a20', { alpha: 0.2 });
};
const headPaint = (P) => { const { box } = P; P.gradient('#b78656', '#9c6e42', 0); P.felt(0.7); P.layer(R(box.x0 + 0.4, 1.9, box.x1 - 0.4, 2.0), '#8a5f34'); P.innerShade('#5a3a20', { alpha: 0.25 }); };
const pillowPaint = (P) => { P.gradient('#ffffff', '#f1eee8', 0); P.felt(0.5); P.innerShade('#c9c0b0', { alpha: 0.25 }); };
const deskPaint = (P) => {
  const { box } = P;
  P.layer(R(box.x0, 2.3, box.x1, 2.6), '#d6b48a', { lip: 0.8 });                 // 天板
  P.layer(R(box.x0 + 0.2, 0, box.x0 + 0.45, 2.3), '#b8956a'); P.layer(R(box.x1 - 0.45, 0, box.x1 - 0.2, 2.3), '#b8956a');
  P.layer(R(box.x1 - 2.6, 1.3, box.x1 - 0.5, 2.3), '#cfa97c', { lip: 0.6 });      // 引き出し
  P.layer(R(box.x1 - 1.7, 1.75, box.x1 - 1.4, 1.85), '#8a6a44');
  P.innerShade('#6a4a28', { alpha: 0.2 });
};
const laptopPaint = (P) => { const { box } = P; P.fill('#c9ccd2'); P.felt(0.4); P.layer(R(box.x0 + 0.15, box.y0 + 0.2, box.x1 - 0.15, box.y1 - 0.12), '#5a8ab8', { rim: 0.4 }); P.glow((gg) => gg.fillRect(box.x0 + 0.2, box.y0 + 0.25, box.w - 0.4, box.h - 0.4)); };
const lampPaint = (P) => { const { box } = P; P.fill('#f3e7c8'); P.felt(0.5); P.layer(R(-0.06, box.y0, 0.06, box.y0 + 1.0), '#7a7268'); P.layer((gg) => { gg.beginPath(); gg.moveTo(-0.5, box.y0 + 1.0); gg.lineTo(0.5, box.y0 + 1.0); gg.lineTo(0.3, box.y0 + 1.6); gg.lineTo(-0.3, box.y0 + 1.6); gg.closePath(); gg.fill(); }, '#f6d27a', { lip: 0.4 }); P.glow((gg) => { gg.beginPath(); gg.arc(0, box.y0 + 0.95, 0.35, 0, 7); gg.fill(); }); };
const mugPaint = (P) => { P.fill('#e07a6a'); P.felt(0.4); P.innerShade('#8a3a2a', { alpha: 0.3 }); };
const shelfPaint = (P) => {
  const { box } = P;
  P.gradient('#c99e70', '#b08458', 0); P.felt(0.7);
  const cols = ['#d8452f', '#2f7fc0', '#e8b22c', '#3e9a5a', '#8a4f9a', '#f2f0ea', '#e07a6a'];
  for (let r = 0; r < 4; r++) {
    const y = 0.4 + r * 1.45;
    P.layer(R(box.x0 + 0.15, y, box.x1 - 0.15, y + 1.25), '#7a5634');
    P.layer((gg) => { let x = box.x0 + 0.25; let i = r * 3; while (x < box.x1 - 0.5) { const w = 0.22 + ((i * 7) % 5) * 0.05, h = 0.8 + ((i * 3) % 4) * 0.1; gg.fillStyle = cols[i % cols.length]; gg.fillRect(x, y + 0.05, w, h); x += w + 0.04; i++; } }, '#000', { shadow: 0.3 });
  }
  P.innerShade('#5a3a20', { alpha: 0.25 });
};
const calendarPaint = (P) => { const { box } = P; P.fill('#ffffff'); P.felt(0.4); P.layer(R(box.x0, box.y1 - 0.5, box.x1, box.y1), '#e07a6a'); P.layer((gg) => { for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) gg.fillRect(box.x0 + 0.15 + c * 0.28, box.y0 + 0.2 + r * 0.3, 0.18, 0.18); }, '#c9c4bc', { shadow: 0 }); };
const posterPaint = (P) => { const { box } = P; P.fill('#fdf6e8'); P.felt(0.5); P.layer((gg) => { gg.beginPath(); gg.arc((box.x0 + box.x1) / 2, box.y0 + box.h * 0.6, box.w * 0.3, 0, 7); gg.fill(); }, '#f2b8a0'); P.layer(R(box.x0 + 0.3, box.y0 + 0.3, box.x1 - 0.3, box.y0 + 0.55), '#8ab8a8'); };

const circlePts = (r, cy) => { const p = []; for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2; p.push([Math.cos(a) * r, cy + Math.sin(a) * r]); } return p; };
const wallClockPaint = (P) => {
  const { box } = P; const cx = (box.x0 + box.x1) / 2, cy = (box.y0 + box.y1) / 2, r = box.w / 2;
  P.fill('#f4ead6'); P.felt(0.5);
  P.layer((gg) => { gg.lineWidth = 0.12; gg.beginPath(); gg.arc(cx, cy, r - 0.08, 0, 7); gg.stroke(); }, '#c98a5a', { shadow: 0.3 });
  P.layer((gg) => { for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; gg.fillRect(cx + Math.cos(a) * r * 0.75 - 0.03, cy + Math.sin(a) * r * 0.75 - 0.03, 0.06, 0.06); } gg.lineWidth = 0.07; gg.beginPath(); gg.moveTo(cx, cy); gg.lineTo(cx + r * 0.45, cy + r * 0.15); gg.moveTo(cx, cy); gg.lineTo(cx - r * 0.1, cy + r * 0.6); gg.stroke(); }, '#3a2a22', { shadow: 0.2 });
};

/** 部屋の家具。put(x, z, r, h, fn) は「カメラと人物をさえぎらなければ置く」 */
export function roomDress(H, put, opts = {}) {
  const out = [];
  out.push(H.popup(R(-6.5, 0, 6.5, 12), skyPaint, { x: 0.5, z: WALL - 0.7, yaw: 0, res: 0.6 }));                       // 窓の外
  out.push(H.popup(R(-22, 0, 22, 11), wallPaint, { x: 0, z: WALL, yaw: 0, res: 0.6, holes: [[[-2.4, 4.0], [3.4, 4.0], [3.4, 9.2], [-2.4, 9.2]]] }));
  out.push(H.popup(R(-3.2, 3.7, 3.2, 9.5), framePaint, { x: 0.5, z: WALL + 0.05, yaw: 0, holes: frameHoles, res: 0.9 }));
  out.push(H.popup(R(-1.0, 3.2, 1.0, 9.8), curtainPaint('#f0a8b8'), { x: -3.3, z: WALL + 0.25, yaw: 0, res: 0.8 }));
  out.push(H.popup(R(-1.0, 3.2, 1.0, 9.8), curtainPaint('#f0a8b8'), { x: 4.3, z: WALL + 0.25, yaw: 0, res: 0.8 }));
  out.push(H.popup(R(-1.0, 4.4, 1.0, 6.2), calendarPaint, { x: 8.4, z: WALL + 0.1, yaw: 0 }));
  out.push(H.popup(R(-1.3, 4.2, 1.3, 7.4), posterPaint, { x: -9.0, z: WALL + 0.1, yaw: 0 }));
  // ベッド：頭の板（壁ぎわ）、枕、手前の枠とふとん
  out.push(H.popup(R(-3.6, 0, 3.6, 3.2), headPaint, { x: BED.x, z: WALL + 0.4, yaw: 0, res: 0.8 }));
  out.push(H.popup([[-1.3, 1.5], [1.3, 1.5], [1.5, 2.1], [1.2, 2.5], [-1.2, 2.5], [-1.5, 2.1]], pillowPaint, { x: BED.x - 1.6, z: WALL + 0.8, yaw: 0 }));
  out.push(H.popup(R(-3.6, 0, 3.6, 1.6), bedFrontPaint, { x: BED.x, z: BED.z - 0.3, yaw: 0, res: 1.0 }));
  // 机：天板と脚、ノートパソコン、スタンド、マグカップ
  out.push(H.popup(R(-2.6, 0, 2.6, 2.6), deskPaint, { x: DESK.x, z: DESK.z, yaw: 0, res: 1.0 }));
  out.push(H.popup(R(-0.9, 2.6, 0.9, 3.7), laptopPaint, { x: DESK.x - 0.6, z: DESK.z - 0.4, yaw: 0 }));
  out.push(H.popup(R(-0.5, 2.6, 0.5, 4.3), lampPaint, { x: DESK.x + 1.7, z: DESK.z - 0.5, yaw: 0 }));
  out.push(H.popup(R(-0.22, 2.6, 0.22, 3.05), mugPaint, { x: DESK.x + 0.8, z: DESK.z - 0.15, yaw: 0 }));
  out.push(H.popup(R(-1.6, 0, 1.6, 6.2), shelfPaint, { x: 10.4, z: WALL + 0.6, yaw: 0, res: 0.9 }));
  put(-11.0, WALL + 1.6, 0.8, 3, () => PR.plant(H, -11.0, WALL + 1.6));
  put(-1.6, BED.z + 0.6, 0.6, 1.6, () => PR.bag(H, -1.6, BED.z + 0.6, '#d08a9a'));
  put(12.6, WALL + 2.0, 0.8, 1.2, () => PR.boxes(H, 12.6, WALL + 2.0, 0.2));
  out.push(H.popup(circlePts(0.75, 8.6), wallClockPaint, { x: -6.2, z: WALL + 0.1, yaw: 0 }));        // 壁かけ時計
  return out;
}

/** 部屋に来た家族（家族に話す場面）：父・母（紙の人） */
export function familyInRoom(H, x, z) {
  return [TW.human(H, x, z, { h: 3.7, coat: '#4b6fa8', legs: '#2e3440' }), TW.human(H, x + 1.5, z + 0.2, { h: 3.4, coat: '#d68aa0', legs: '#5a4a60', hair: '#4a2a1a' })];
}
