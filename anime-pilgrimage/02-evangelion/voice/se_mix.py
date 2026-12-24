"""Sound effects from the user's own collection (branch claude/cat-meme-longform, catmeme/se), placed under the final voice.
  python3 se_mix.py <folder with voice.wav>   -> full.wav there (then voice/master.sh <folder>)
Copy the files named below to voice/se/ first (not in git here). Rule of that collection for Shorts: nothing marked with a warning there,
and nothing named game_ / anime_ / tv_ / meme_ / news_ / store_ / app_."""
import os, subprocess, sys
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


# opening
se(0.00, 'taiko_dodon_02.mp3', -17); se(.36, 'pa.mp3', -21); se(2.75, 'whoosh_shu.wav', -19); se(3.55, 'pikon.mp3', -20); se(5.35, 'dash_super_fast.mp3', -20)
# Hakone
bed(6.0, 12.6, 'ambient_beach_waves.mp3', -29, ss=38); se(7.25, 'kon.mp3', -22); se(7.89, 'kon.mp3', -22); se(9.72, 'shine_kiraan_maou.mp3', -18)
# four spots
se(12.05, 'dash_super_fast.mp3', -20)
for t in (13.10, 13.33, 13.56, 13.80): se(t, 'pi.mp3', -23)
# 1 Tokyo-3
se(15.2, 'dash_super_fast.mp3', -20); se(15.75, 'taiko_dodon_01.mp3', -17); se(19.60, 'question_hatena_maou.mp3', -24); se(20.42, 'power_up.mp3', -22); bed(21.3, 26.2, 'rumble_gogogo.mp3', -26, ss=.5, fade=.5)
for t in (21.9, 22.55, 23.2, 23.9): se(t, 'don_hit.mp3', -21)
se(24.75, 'fall_hyuu.mp3', -23, 1.3)
# 2 Yashima
se(25.95, 'dash_super_fast.mp3', -20); se(26.50, 'taiko_dodon_01.mp3', -17); se(27.8, 'kon.mp3', -22); se(29.50, 'aura_02.mp3', -20, 2.05); se(31.52, 'gunshot_bakyuun_maou.mp3', -15); se(31.60, 'doon_movie.mp3', -18, 2.2); se(32.94, 'explosion_chudoon.mp3', -18)
# 3 Owakudani
se(34.75, 'dash_super_fast.mp3', -20); se(35.36, 'taiko_dodon_01.mp3', -17); bed(35.7, 43.1, 'meat_grilling_sizzle.mp3', -33, ss=5, fade=.9); se(37.50, 'pa.mp3', -19); se(39.75, 'run_away_pyuun.mp3', -18); se(41.20, 'chirin.mp3', -23)
# 4 station
se(43.15, 'dash_super_fast.mp3', -20); bed(44.3, 49.7, 'train_gatan_goton_loop.mp3', -25, ss=2, fade=.5); se(43.66, 'taiko_dodon_01.mp3', -17); se(47.14, 'kon.mp3', -22); se(49.60, 'jan.mp3', -18)
# manners, goodbye
se(51.3, 'dash_super_fast.mp3', -20); se(52.99, 'buzzer_wrong.mp3', -22); se(55.15, 'question_hatena_maou.mp3', -20); se(56.95, 'pikon.mp3', -20); se(57.95, 'taiko_don.wav', -20)

lev = np.convolve(np.abs(v), np.ones(int(.1 * R)) / int(.1 * R), 'same'); talk = np.clip(lev / .05, 0, 1)[:, None]; end = np.minimum(1, (END - np.arange(N) / R) / .3)[:, None]
out = (hits * (1 - .32 * talk) + beds * (1 - .55 * talk)) * end; db = lambda a: round(20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9), 1)
print('voice', db(v), 'effects', db(out), 'peak', round(float(np.abs(v[:, None] + out).max()), 2)); sf.write(D + '/full.wav', v[:, None] + out, R, subtype='FLOAT')
