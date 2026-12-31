"""Sound effects from the user's own collection (branch claude/cat-meme-longform, catmeme/se), placed under the final voice.
  python3 se_mix.py <folder with voice.wav>   -> full.wav there (then voice/master.sh <folder>)
The files are read from 04-slamdunk-long/voice/se/ (not in git). Rule of that collection: nothing marked with a warning there,
and nothing named game_ / anime_ / tv_ / meme_ / news_ / store_ / app_."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; v, R = sf.read(D + '/voice.wav'); v = v.mean(1); N = len(v); END = N / R
hits, beds, cache = np.zeros((N, 2)), np.zeros((N, 2)), {}


def load(name):
    assert not name.startswith(('game_', 'anime_', 'tv_', 'meme_', 'news_', 'store_', 'app_')), name
    if name not in cache:
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{HERE}/../../04-slamdunk-long/voice/se/{name}', '-ac', '2', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').reshape(-1, 2).astype(float)
        e = np.sqrt(np.convolve((a ** 2).mean(1), np.ones(2400) / 2400, 'same')); cache[name] = a[max(np.flatnonzero(e > e.max() * .1)[0] - 240, 0):] / e.max()
    return cache[name]


def se(t, name, db=-20, cut=None):                                   # db: loudest moment of the effect; the voice sits near -18
    a = load(name).copy(); a = a[:int(cut * R)] if cut else a; k = min(int(.15 * R), len(a)); a[-k:] *= np.linspace(1, 0, k)[:, None]
    i = int(t * R); a = a[:N - i]; hits[i:i + len(a)] += a * 10 ** (db / 20)


def bed(a, b, name, db, ss=0, fade=.6):
    n = int((b - a) * R); x = load(name)[int(ss * R):][:n].copy(); t = np.arange(len(x)) / R; x *= (np.clip(t / fade, 0, 1) * np.clip((len(x) / R - t) / fade, 0, 1))[:, None]
    i = int(a * R); beds[i:i + len(x)] += x * 10 ** (db / 20)


CAP = json.loads(next(l for l in open(HERE + '/../3d/web/voice.js') if 'CAPTIONS' in l).split(' = ', 1)[1].rstrip().rstrip(';'))
V = json.load(open(HERE + '/out/voice_times.json')); S = lambda k, d=0: V[k][0] + d; E = lambda k, d=0: V[k][1] + d; C = lambda w: next(c[0] for c in CAP if w in c[2])
dash = lambda t, db=-22: se(t, 'dash_super_fast.mp3', db); don = lambda t, db=-20: se(t, 'don_hit.mp3', db); air = lambda t, db=-20: se(t, 'whoosh_shu.wav', db); pin = lambda t, db=-24: se(t, 'kon.mp3', db)
NOT, REAL, JK, WORLD, TODAY, TAKE, VAL, DOWN, BACK, CLIMB, FOR, SHIN, EIGHT, FLY = C('Not a set'), C('real place'), S('o2', -.08), C('all over'), C('actual'), S('o3', -.05), C('valley'), S('o4', -.05), S('o5', -.05), C('230'), S('o6', -.08), C('Shinjuku'), S('o7', -.08), C("Let's fly")
dash(.02, -21); se(.12, 'taiko_dodon_01.mp3', -17); se(.45, 'card_flip.mp3', -23)
for t in (NOT, REAL, JK, WORLD, TODAY, FOR, SHIN, EIGHT): air(t - .16, -20)
don(NOT); se(REAL, 'taiko_dodon_02.mp3', -17, .6); don(JK, -21); don(WORLD, -22); dash(TODAY + .1); don(TODAY, -21)
air(TAKE + .1, -18); don(TAKE + 1.05, -18); se(VAL, 'taiko_dodon_01.mp3', -16); [pin(VAL + d) for d in (.12, .37, .57)]; se(DOWN, 'pikon.mp3', -24)
dash(BACK + .05, -20); don(BACK + .75, -17); air(CLIMB, -19); [pin(CLIMB + .2 + i * .19, -28 + i * .4) for i in range(11)]; se(CLIMB + 2.3, 'shine_kiraan_maou.mp3', -21)
dash(FOR + .1, -23); don(FOR, -22); don(SHIN, -20); don(EIGHT, -20); [pin(EIGHT + .06 + i * .15, -23) for i in range(7)]; se(EIGHT + 1.3, 'pikon.mp3', -22); dash(FLY - .1, -19); se(FLY, 'taiko_dodon_01.mp3', -16)

# ---- the body: a drum on every chapter card, wind on the long flights, a small tick on facts and pins; the voice always leads
def W(k, w):                                                          # when a phrase starts; captions may break inside it, so shorten it until it is found
    q = w.split()
    for n in range(len(q), 0, -1):
        for c in CAP:
            if V[k][0] - .2 <= c[0] <= V[k][1] + .2 and ' '.join(q[:n]).replace("'", '’') in c[2].replace('<b>', '').replace('</b>', '').replace("'", '’'): return c[0]
    raise KeyError((k, w))
CH = [S('a1'), S('b1'), S('c1'), W('d1', 'Stop four'), S('e1'), W('f1', 'Stop six'), W('g1', 'Stop seven'), S('h2')]
for t in CH: air(t - .22, -21); se(t, 'taiko_dodon_01.mp3', -19); se(t + .42, 'card_flip.mp3', -25)
for k in ('v1', 'd1', 'f1', 'g1', 'h1', 'h5', 'z3'): dash(S(k), -23)
se(S('v1', .1), 'taiko_dodon_02.mp3', -20, .6); air(S('v2'), -22); don(S('v4'), -23); air(W('v4', "Today") if any(c[0] >= V['v4'][0] and c[0] < V['v5'][0] and 'Today' in c[2] for c in CAP) else S('v5'), -22)
for k, w, d in (('v2', 'Down', 0), ('v2', 'Walk west', .9), ('v2', 'Go east', .9), ('v3', 'The Shibuya', 0), ('v3', 'The Shibuya', .9), ('a3', 'as many', 0), ('b4', 'and on a clear', .3), ('c1', '34', 0), ('c2', 'The Toyoko', 0), ('d2', 'When', 0), ('d3', 'and a riverside', 0), ('d4', 'So cleaned', 0),
                ('e2', 'It opened', 0), ('e2', 'In Japanese', 0), ('e3', 'of climb', 0), ('e4', 'and you come', 0), ('e5', 'Myth', 0), ('e6', 'It turned', 0), ('f3', 'It looks', 0), ('f4', 'sent', 0), ('g2', 'with around', 0), ('g3', 'They were', .2), ('g4', 'The observation', 0), ('h3', 'His castle', .2), ('h4', 'with rows', 0), ('h5', 'The city', .1), ('r2', "That's", 0)): pin(W(k, w) + d, -25)
for k in ('a2', 'a4', 'a6', 'a7', 'b2', 'b3', 'b5', 'c3', 'c4', 'd5', 'e4', 'e6', 'f3', 'f5', 'g3', 'g5', 'h3', 'h4', 'r3', 'r4', 'r5', 'r6', 'z1', 'z2'): air(S(k, -.12), -26)
se(W('h1', '300'), 'pikon.mp3', -24); se(S('r1', .1), 'taiko_dodon_02.mp3', -20, .6); [pin(S('r1', .8) + (S('r3') - S('r1') - 1.3) * u * .92, -23) for u in (.33, .62, .74, .82)]
se(S('z2', .1), 'pikon.mp3', -23); se(S('z3', .05), 'taiko_dodon_01.mp3', -17); se(S('z3', .9), 'shine_kiraan_maou.mp3', -22)

lev = np.convolve(np.abs(v), np.ones(int(.1 * R)) / int(.1 * R), 'same'); talk = np.clip(lev / .05, 0, 1)[:, None]; end = np.minimum(1, (END - np.arange(N) / R) / .08)[:, None]
out = (hits * (1 - .32 * talk) + beds * (1 - .55 * talk)) * end; db = lambda a: round(20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9), 1)
print('voice', db(v), 'effects', db(out), 'peak', round(float(np.abs(v[:, None] + out).max()), 2)); sf.write(D + '/full.wav', v[:, None] + out, R, subtype='FLOAT')
