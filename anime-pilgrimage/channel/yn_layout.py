"""Writes yn.html: the thumbnails of film 3 (two posters supplied by the user + our own map of Japan).   python3 yn_layout.py; node art.mjs <folder> yn
The posters (/th/yn/p1x3.png, p2x3.png: 3x enlarged) and the finished pictures are never put in git."""
import json, os, re
D = os.path.dirname(os.path.abspath(__file__)); J = json.loads(re.search(r'JAPAN = (\{.*\});', open(D + '/../03-yourname/3d/web/japan.js').read(), re.S).group(1))
TOKYO, HIDA = J['spot'], [403.0, 294.5]
h = open(D + '/yn.html').read(); h = h[:h.index('</style>')]; h = re.sub(r'\n  \.band .*', '', h).rstrip() + """
  .band { left: 0; right: 0; background: #ffd400; color: #111; text-align: center; white-space: nowrap }
</style>
<!-- written by yn_layout.py -->
"""
def pic(p, x, y, sc, left, top, extra=''):          # source pixel (x, y) of the poster at canvas (left, top)
    w = {'p1': 743, 'p2': 800}[p]; return f'<img src="/th/yn/{p}x3.png" style="position:absolute;max-width:none;height:auto;left:{left - x * sc:.1f}px;top:{top - y * sc:.1f}px;width:{w * sc:.1f}px;filter:saturate(1.12) contrast(1.05);{extra}">'
def hair(x, y, sc, top):                            # his hair, in front of the title panel
    P = [(385, 330), (395, 265), (425, 230), (470, 190), (535, 158), (522, 180), (572, 188), (622, 216), (664, 234), (640, 330)]
    return pic('p1', x, y, sc, 0, top, 'clip-path:polygon(' + ','.join(f'{(a / 3 + 112) * sc:.1f}px {(b / 3 + 230) * sc:.1f}px' for a, b in P) + ')')
class Map:
    def __init__(s, cx, cy, k, x=405, y=290): s.k, s.dx, s.dy = k, cx - x * k, cy - y * k      # map point (x, y) at canvas (cx, cy)
    def at(s, p): return p[0] * s.k + s.dx, p[1] * s.k + s.dy
    def land(s): return f'<path transform="translate({s.dx:.1f} {s.dy:.1f}) scale({s.k})" d="{J["land"]}" fill="#f7f1e1" stroke="#111" stroke-width="{7 / s.k:.2f}" stroke-linejoin="round" paint-order="stroke"/>'
    def pins(s, r=20):
        (a, b), (c, d) = s.at(TOKYO), s.at(HIDA); q = f'M{a:.0f} {b:.0f} Q{(a + c) / 2 + 6:.0f} {min(b, d) - 60:.0f} {c:.0f} {d:.0f}'
        return f'<path d="{q}" fill="none" stroke="#111" stroke-width="22" stroke-linecap="round"/><path d="{q}" fill="none" stroke="#ff3b30" stroke-width="11" stroke-linecap="round"/>' + ''.join(f'<circle cx="{u:.0f}" cy="{v:.0f}" r="{r}" fill="#ff3b30" stroke="#111" stroke-width="8"/>' for u, v in ((a, b), (c, d)))
def svg(body, z=''): return f'<svg style="left:0;top:0;{z}" width="1080" height="1920">{body}</svg>'
def line(p): return f'<path d="{p}" fill="none" stroke="#111" stroke-width="32"/><path d="{p}" fill="none" stroke="#ffd400" stroke-width="15"/>'
def lead(a, b): return f'<path d="M{a[0]:.0f} {a[1]:.0f} L{b[0]:.0f} {b[1]:.0f}" stroke="#111" stroke-width="24" stroke-linecap="round"/><path d="M{a[0]:.0f} {a[1]:.0f} L{b[0]:.0f} {b[1]:.0f}" stroke="#ffd400" stroke-width="10" stroke-linecap="round"/>'
def tag(t, x, y, f=78): return f'<div class="tag w" style="left:{x}px;top:{y}px;transform:translate(-50%,-50%);font-size:{f}px;padding:0 26px 8px">{t}</div>'
PANEL = 'inset:0;background:linear-gradient(#0b3a94,#1a63c8)'; SEA = '#1d6fd1'

# A: the stairs poster above, the whole of Japan below
sc, x, y, top = 2.9, 181, 300, 350; m = Map(560, 1570, 1.34, 400, 290)
t, hd = m.at(TOKYO), m.at(HIDA)
h += f"""<div class="art v" id="yn_A" style="background:{SEA}">{pic('p1', x, y, sc, 0, top)}
  <div style="{PANEL};clip-path:polygon(0 0,100% 0,100% 342px,0 382px)"></div>
  <div style="inset:0;background:linear-gradient({SEA} 1150px,#0d4aa6);clip-path:polygon(0 1200px,100% 1140px,100% 100%,0 100%)"></div>
  {svg(m.land(), 'clip-path:polygon(0 1200px,100% 1140px,100% 100%,0 100%)')}
  {svg(line('M-10 382 L1090 342') + line('M-10 1200 L1090 1140') + lead(t, (850, 1690)) + lead(hd, (250, 1490)) + m.pins())}
  {hair(x, y, sc, top)}{tag('Tokyo', 870, 1710, 92)}{tag('Hida', 220, 1480, 92)}
  <div class="h" style="left:0;right:0;text-align:center;top:64px;font-size:230px"><span class="y">Your Name</span></div>
  <div class="st" style="left:44px;top:1080px;transform:rotate(-3deg);font-size:120px;padding:0 36px 12px">In real life</div></div>
"""
# B: Japan fills the picture, the two characters sit in circles tied to their pins
m = Map(520, 1150, 2.05, 415, 290); t, hd = m.at(TOKYO), m.at(HIDA); R = 250
def ring(p, sx, sy, r, cx, cy): k = (R - 36) / r; return f'<div class="ring" style="left:{cx - R}px;top:{cy - R}px;width:{2 * R}px;height:{2 * R}px"><div style="position:relative">{pic(p, sx - r, sy - r, k, 0, 0)}</div></div>'
h += f"""<div class="art v" id="yn_B" style="background:linear-gradient({SEA},#0d4aa6)">{svg(m.land())}
  <div style="inset:0;background:linear-gradient(#0b3a94 200px,#0b3a9400 620px)"></div>
  {svg(lead(t, (790, 1500)) + lead(hd, (290, 840)) + m.pins(24))}
  {ring('p2', 588, 672, 78, 290, 840)}{ring('p2', 236, 636, 78, 790, 1500)}{tag('Hida', 290, 1090, 92)}{tag('Tokyo', 790, 1750, 92)}
  <div class="h" style="left:0;right:0;text-align:center;top:80px;font-size:210px">Where is<br><span class="y">Your Name?</span></div></div>
"""
# C: the stairs poster large, Japan in the round window the film uses
sc, x, y, top = 2.9, 181, 300, 560; m = Map(735, 1535, .88, 385, 290); t, hd = m.at(TOKYO), m.at(HIDA)
h += f"""<div class="art v" id="yn_C" style="background:#0b3a94">{pic('p1', x, y, sc, 0, top)}
  <div style="{PANEL};clip-path:polygon(0 0,100% 0,100% 552px,0 592px)"></div>
  <div style="left:0;right:0;bottom:0;height:366px;background:linear-gradient(#1a63c8,#0b3a94);border-top:16px solid #111"></div>
  {svg(line('M-10 592 L1090 552'))}{hair(x, y, sc, top)}
  {svg(f'<circle cx="745" cy="1540" r="318" fill="#111"/><circle cx="745" cy="1540" r="306" fill="#ffd400"/><circle cx="745" cy="1540" r="288" fill="#111"/><clipPath id="cc"><circle cx="745" cy="1540" r="280"/></clipPath><g clip-path="url(#cc)"><rect width="1080" height="1920" fill="{SEA}"/>{m.land()}</g><circle cx="{t[0]:.0f}" cy="{t[1]:.0f}" r="24" fill="#ff3b30" stroke="#111" stroke-width="9"/>')}
  {tag('Tokyo, Japan', 745, 1832, 80)}
  <div class="st" style="left:44px;top:1560px;transform:rotate(-7deg);font-size:190px;padding:0 34px 14px">Real</div>
  <div class="h" style="left:0;right:0;text-align:center;top:70px;font-size:188px">The stairs in<br><span class="y" style="font-size:216px">Your Name</span></div></div>
"""
open(D + '/yn.html', 'w').write(h)
