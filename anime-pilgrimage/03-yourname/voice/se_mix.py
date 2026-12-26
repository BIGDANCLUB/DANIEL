"""Sound effects from the user's own collection (branch claude/cat-meme-longform, catmeme/se), placed under the final voice.
  python3 se_mix.py <folder with voice.wav>   -> full.wav there (then voice/master.sh <folder>)
Copy the files named below to voice/se/ first (not in git here). Rule of that collection for Shorts: nothing marked with a warning there,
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


V = json.load(open(HERE + '/out/voice_times.json')); at = lambda k, d=0: V[k][0] + d; dash = lambda t: se(t, 'dash_super_fast.mp3', -25)       # quiet: it runs under the first words of a line
drum = lambda t: se(t, 'taiko_dodon_01.mp3', -18)
# the hook: a hit on every stamp, a swish on every cut
H = V['HIT']; se(H['h1'], 'taiko_dodon_02.mp3', -17, .6); se(at('h2', -.12), 'whoosh_shu.wav', -21); se(H['h2'], 'taiko_dodon_02.mp3', -17, .6); se(at('h3', -.12), 'whoosh_shu.wav', -21); se(H['h3'] + .42, 'buzzer_wrong.mp3', -23)
# the map of Japan over the dive, 1 the stairs
dash(at('s1a', -.15)); se(at('s1a', 1.0), 'pikon.mp3', -22); se(at('s1a', 2.0), 'don_hit.mp3', -21); se(at('s1a', 4.1), 'shine_kiraan_maou.mp3', -21); se(at('s1b', .1), 'kon.mp3', -22); se(at('s1b', 2.7), 'chirin.mp3', -23)
# 2 the footbridge
dash(at('s2a', -.5)); se(at('s2a', 1.75), 'pi.mp3', -23); drum(at('s2b')); se(at('s2b', 1.05), 'kon.mp3', -22)
# Tokyo -> Hida
dash(at('f1', -.25)); se(at('f1', 1.75), 'power_up.mp3', -24); se(at('f1', 3.9), 'shine_kira_01.mp3', -23)
# 3 the station and the library
dash(at('s3a', -.7)); drum(at('s3a')); bed(at('s3a', .5), at('s3b', -.1), 'train_gatan_goton_loop.mp3', -26, ss=2, fade=.5); se(at('s3a', 2.0), 'kon.mp3', -22); se(at('s3b', -.22), 'whoosh_shu.wav', -23); se(at('s3b', 2.15), 'page_turn_01.mp3', -19); se(at('s3b', 4.7), 'chirin.mp3', -22)
# the fictional town, 4 the lake
dash(at('s4a', -.25)); se(V['s4a'][1] - .85, 'buzzer_wrong.mp3', -23); drum(at('s4b')); bed(at('s4b', .4), at('end', .3), 'ambient_beach_waves.mp3', -29, ss=38, fade=.9); se(at('s4b', 1.6), 'kon.mp3', -22); se(at('s4b', 5.9), 'shine_kiraan_maou.mp3', -20)
# goodbye: runs on into the dive onto the stairs
dash(at('end', -.5)); se(at('end', 1.35), 'question_hatena_maou.mp3', -24); se(at('end', 2.0), 'pikon.mp3', -21)

lev = np.convolve(np.abs(v), np.ones(int(.1 * R)) / int(.1 * R), 'same'); talk = np.clip(lev / .05, 0, 1)[:, None]; end = np.minimum(1, (END - np.arange(N) / R) / .08)[:, None]
out = (hits * (1 - .32 * talk) + beds * (1 - .55 * talk)) * end; db = lambda a: round(20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9), 1)
print('voice', db(v), 'effects', db(out), 'peak', round(float(np.abs(v[:, None] + out).max()), 2)); sf.write(D + '/full.wav', v[:, None] + out, R, subtype='FLOAT')
