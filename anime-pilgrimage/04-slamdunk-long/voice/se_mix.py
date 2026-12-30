"""Sound effects from the user's own collection (branch claude/cat-meme-longform, catmeme/se), placed under the final voice.
  python3 se_mix.py <folder with voice.wav>   -> full.wav there (then voice/master.sh <folder>)
Copy the files named below to voice/se/ first (not in git here). Rule of that collection: nothing marked with a warning there,
and nothing named game_ / anime_ / tv_ / meme_ / news_ / store_ / app_."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; v, R = sf.read(D + '/voice.wav'); v = v.mean(1); N = len(v); END = N / R
hits, beds, cache = np.zeros((N, 2)), np.zeros((N, 2)), {}


def load(name):
    assert not name.startswith(('game_', 'anime_', 'tv_', 'meme_', 'news_', 'store_', 'app_')), name
    if name not in cache:
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{HERE}/se/{name}', '-ac', '2', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').reshape(-1, 2).astype(float)
        e = np.sqrt(np.convolve((a ** 2).mean(1), np.ones(2400) / 2400, 'same')); cache[name] = a[max(np.flatnonzero(e > e.max() * .1)[0] - 240, 0):] / e.max()
    return cache[name]


def se(t, name, db=-20, cut=None):                                   # db: loudest moment of the effect; the voice sits near -18
    a = load(name).copy(); a = a[:int(cut * R)] if cut else a; k = min(int(.15 * R), len(a)); a[-k:] *= np.linspace(1, 0, k)[:, None]
    i = int(t * R); a = a[:N - i]; hits[i:i + len(a)] += a * 10 ** (db / 20)


def bed(a, b, name, db, ss=0, fade=.6):
    n = int((b - a) * R); x = load(name)[int(ss * R):][:n].copy(); t = np.arange(len(x)) / R; x *= (np.clip(t / fade, 0, 1) * np.clip((len(x) / R - t) / fade, 0, 1))[:, None]
    i = int(a * R); beds[i:i + len(x)] += x * 10 ** (db / 20)


CAP = json.loads(next(l for l in open(HERE + '/../3d/web/voice.js') if 'CAPTIONS' in l).split(' = ', 1)[1].rstrip().rstrip(';'))
V = json.load(open(HERE + '/out/voice_times.json')); S = lambda k, d=0: V[k][0] + d; E = lambda k, d=0: V[k][1] + d
dash = lambda t, db=-26: se(t, 'dash_super_fast.mp3', db); pin = lambda t, n='kon.mp3': se(t, n, -23); card = lambda t: se(t, 'card_flip.mp3', -22); fact = lambda t: se(t, 'pikon.mp3', -23); stop = lambda t: se(t, 'taiko_dodon_01.mp3', -19)
trainbed = lambda a, b, db=-27: bed(a, b, 'train_gatan_goton_loop.mp3', db, ss=2, fade=.5); waves = lambda a, b, db=-30, ss=38: bed(a, b, 'ambient_beach_waves.mp3', db, ss=ss, fade=1.0)
# opening: a drum on every cut, a rush of air in every dive, the ten stops ticking in one by one
_t = lambda w, k: next(c[0] for c in CAP if w in c[2] and c[0] > S(k)); L2, L3 = _t('Hiroshima', 'o5'), _t('far north', 'o5'); H = V['HIT']; FANS = _t('story fans', 'o4') - .05
A1, A2, B1, B2, C1, C2, F1, N1 = CAP[1][0] - .06, CAP[2][0] - .08, S('o2', .74), H['o2'] - .14, S('o3', .6), H['o3'] - .14, FANS + 1.62, L3 + 1.1; don = lambda t, db=-21: se(t, 'don_hit.mp3', db); air = lambda t, db=-21: se(t, 'whoosh_shu.wav', db)
trainbed(0, A1, -25); trainbed(A2, S('o2'), -24); don(.02, -20); don(.5, -20)
for t in (A1, S('o2', -.08), S('o3', -.08), S('o4', -.08), S('o5', -.08), S('o6', -.1), E('o6', .3)): air(t - .16, -19)
dash(A1 + .05, -21); dash(B1 - .05, -23); air(C1, -22); don(B1); don(S('o2', .34), -22); don(C1); don(S('o3', .28), -22)
for t in (A2, B2, C2): card(t)
for k in ('o1', 'o2', 'o3'): se(H[k] + (.55 if k == 'o1' else 0), 'taiko_dodon_02.mp3', -16, .6)
waves(S('o3'), S('o5'), -28); don(S('o4', -.05), -19); se(S('o4', .46), 'taiko_dodon_01.mp3', -17); don(S('o4', 1.37), -20); card(FANS); air(FANS + .45, -21); dash(F1, -22); don(F1)
trainbed(S('o5', -.08), L2, -23); don(S('o5', -.05), -20); dash(L2 - .1, -21); don(L2, -19); dash(L3 - .1, -21); don(L3, -19); dash(N1, -22); don(N1, -20)
[se(S('o6', .02) + i * .165, 'kon.mp3', -25 + i * .5) for i in range(10)]; se(S('o6', 1.72), 'taiko_dodon_01.mp3', -17); se(S('o6', 2.1), 'shine_kiraan_maou.mp3', -23); dash(S('o6', 2.2), -23); waves(S('o6', 2.0), E('o6', .4), -27); trainbed(S('o6', 2.1), E('o6'), -28); [card(S('o6', d)) for d in (2.2, 2.65, 3.4)]
dash(E('o6', .25), -21); fact(S('i1', 3.0)); don(S('i1', 1.55), -20)
# Shonan
waves(S('i2'), E('i4')); pin(S('i2', .3)); se(S('i3', .45), 'shine_kiraan_maou.mp3', -22); fact(S('i3', 1.0)); trainbed(E('i4', -2.6), E('i4', .1), -29)
card(S('i2', 3.4)); card(S('i5', .3)); fact(E('i5', -5.2)); dash(E('i7', -.1))
# 1 the crossing, 2 the station and the school
stop(S('a1')); se(S('a2', .5), 'whoosh_shu.wav', -24); trainbed(S('a2', 1.0), S('a3', 1.5), -25); card(S('a2', 1.4)); se(S('a3', 3.3), 'jan.mp3', -23); card(S('a4', .2)); pin(S('a4', 3)); fact(S('a5', 1.6)); se(S('a6', 1.0), 'buzzer_wrong.mp3', -26); pin(E('a6', -2.2), 'pinpon_notice.mp3')
stop(S('b1')); trainbed(S('b1', .3), S('b2', 1.5), -27); pin(S('b1', 1.6)); waves(S('b2'), E('b3')); fact(S('b2', .1)); card(S('b2', 3.8)); se(S('b4', -.1), 'whoosh_shu.wav', -23); pin(S('b4', 2)); se(S('b5', 4.6), 'don_hit.mp3', -22)
# 3 the little train and the sea wall
dash(E('b6', .1)); trainbed(S('d1'), E('d2'), -27); fact(S('d1', 2)); se(E('d1', .1), 'whoosh_shu.wav', -23); waves(S('d3'), E('d5')); dash(S('d3', -.1)); pin(S('d3', .2)); stop(S('d3', 3)); pin(S('d4', .2))
# 4 Akibadai, 5 Hiratsuka
dash(E('d5', .1)); stop(S('e2', -.3)); pin(S('e2', .1)); fact(S('e2', 1.2)); se(S('e3', 3.6), 'pa.mp3', -22); card(S('e3', .2)); card(S('e4', .1)); card(S('e4', 4.8)); se(E('e4', -1.6), 'buzzer_wrong.mp3', -26)
dash(E('e5', .1)); pin(S('g1', 2)); stop(S('g2', -.3)); pin(S('g2', .2)); fact(S('g3', 1)); se(S('g3', 5.2), 'jan.mp3', -24); pin(S('g4', 3)); trainbed(S('g5', 1.5), S('h1'), -26)
# 6 to 8 Hiroshima
se(E('g5', -.9), 'whoosh_shu.wav', -21); dash(E('g5', -.5)); se(S('h1', 2.0), 'taiko_dodon_02.mp3', -18, .6); se(S('h2', -.1), 'whoosh_shu.wav', -22); stop(S('h3')); pin(S('h3', 1.4)); se(E('h3', -1.0), 'cymbal_light_maou.mp3', -25); pin(S('h4', 1.6))
dash(E('h4', .1)); stop(S('k2', -.2)); pin(S('k2', .4)); se(S('k3', 3.6), 'don_hit.mp3', -20); fact(S('k4', .2)); se(E('k4', -1.4), 'question_hatena_maou.mp3', -24); se(S('k5', 2.6), 'buzzer_wrong.mp3', -26)
dash(E('k5', .1)); stop(S('l1', 3.6)); pin(S('l2', -.4)); se(S('l2', 2.6), 'sparkle_kirakira_01.mp3', -25)
# 9 Noshiro
se(E('l3', .2), 'whoosh_shu.wav', -21); dash(S('n1', 1.2)); se(S('n2', -1), 'taiko_dodon_02.mp3', -18, .6); pin(S('n3', .6)); fact(S('n3', 1.8)); se(S('n3', 5.6), 'jan.mp3', -23); pin(S('n4', 6), 'pinpon_notice.mp3')
# 10 Kugenuma, the route, goodbye
se(E('n5', -.1), 'whoosh_shu.wav', -21); dash(S('p1', .2)); stop(S('p2', -.2)); pin(S('p2', .8)); card(S('p2', 1.3)); waves(S('p2'), E('p4', .2), -28); card(S('p3', .1)); se(S('p4', 4.2), 'shine_kiraan_maou.mp3', -23)
dash(E('p4', .1)); [pin(S('q1', .3 + i * .22)) for i in range(6)]; dash(E('q2', .1)); trainbed(S('q4', 2), END, -28); card(S('q4', 2.4)); se(S('end', -.1), 'question_hatena_maou.mp3', -24); se(S('end', 1.6), 'pikon.mp3', -22)

lev = np.convolve(np.abs(v), np.ones(int(.1 * R)) / int(.1 * R), 'same'); talk = np.clip(lev / .05, 0, 1)[:, None]; end = np.minimum(1, (END - np.arange(N) / R) / .08)[:, None]
out = (hits * (1 - .32 * talk) + beds * (1 - .55 * talk)) * end; db = lambda a: round(20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9), 1)
print('voice', db(v), 'effects', db(out), 'peak', round(float(np.abs(v[:, None] + out).max()), 2)); sf.write(D + '/full.wav', v[:, None] + out, R, subtype='FLOAT')
