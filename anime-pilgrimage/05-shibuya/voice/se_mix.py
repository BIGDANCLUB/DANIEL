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

lev = np.convolve(np.abs(v), np.ones(int(.1 * R)) / int(.1 * R), 'same'); talk = np.clip(lev / .05, 0, 1)[:, None]; end = np.minimum(1, (END - np.arange(N) / R) / .08)[:, None]
out = (hits * (1 - .32 * talk) + beds * (1 - .55 * talk)) * end; db = lambda a: round(20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9), 1)
print('voice', db(v), 'effects', db(out), 'peak', round(float(np.abs(v[:, None] + out).max()), 2)); sf.write(D + '/full.wav', v[:, None] + out, R, subtype='FLOAT')
