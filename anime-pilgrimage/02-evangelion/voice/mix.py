"""Places the narration end to end (short pauses only), writes 3d/web/voice.js (line and subtitle times), and mixes the sound.
All background sounds are synthesised here: no recordings, no music from the show."""
import json, os, re, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, HERE + '/../../voice')
from script import LINES
import importlib.util
sp = importlib.util.spec_from_file_location('mix1', HERE + '/../../voice/mix.py'); m1 = importlib.util.module_from_spec(sp); sp.loader.exec_module(m1); up, bump = m1.up, m1.bump
R = 48000; LEAD = .3; TAIL = .55
GAP = dict(i1=.14, i2=.26, h1=.24, intro=.26, s1a=.18, s1b=.28, s2a=.04, s2b=.28, s3a=.16, s3b=.28, s4a=.18, s4b=.28, m1=.28, end=0)   # pause after each line


def cuts(a, parts):
    """start of each subtitle inside a line: share of the letters, moved to the quietest moment nearby"""
    w = np.array([len(re.sub(r'<[^>]+>|\s', '', p)) for p in parts], float); c = np.cumsum(w)[:-1] / w.sum() * len(a) / R
    e = np.convolve(np.abs(a), np.ones(3840) / 3840, 'same'); out = [0.0]
    for x in c:
        i, j = int((x - .55) * R), int((x + .55) * R); k = np.arange(max(i, 0), min(j, len(a))); out.append(float(k[np.argmin(e[k] + .004 * np.abs(k / R - x))] / R))
    return out


def main():
    info = json.load(open(HERE + '/lines/lines.json')); s = LEAD; rows, subs, wav = [], [], []
    for l, (key, _, cap) in zip(info['lines'], LINES):
        assert l['key'] == key; a, sr = sf.read(f"{HERE}/lines/{l['file']}"); assert sr * 2 == R; a = up(a); a *= .1 / np.sqrt(np.mean(a[np.abs(a) > .02] ** 2))
        parts = cap.split('|'); subs += [[s + c, p] for c, p in zip(cuts(a, parts), parts)]; wav.append((s, a)); rows.append((key, s, s + len(a) / R)); s = rows[-1][2] + GAP[key]
    END = round(s + TAIL, 1); assert END <= 59, END; n = int(END * R); t = np.arange(n) / R; v = np.zeros(n)
    for s, a in wav: v[int(s * R):int(s * R) + len(a)] += a
    V = {k: [round(a, 2), round(b, 2)] for k, a, b in rows}; S = [[round(a - .05 if i else 0, 2), round(subs[i + 1][0] - .05, 2) if i + 1 < len(subs) else END, h] for i, (a, h) in enumerate(subs)]
    open(HERE + '/../3d/web/voice.js', 'w').write('// written by voice/mix.py: start and end of each narration line and of each subtitle, in seconds\nexport const DURATION = %g;\nexport const VOICE = %s;\nexport const SUBS = %s;\nexport const CAPTIONS = SUBS;\n' % (END, json.dumps(V), json.dumps(S)))
    for r in S: print('%5.2f %5.2f  %s' % tuple(r))
    print('END', END, ' longest silence', round(max(q[1] - p[2] for p, q in zip(rows, rows[1:])), 2))
    part = lambda key, k: next(i for i, r in enumerate(S) if r[0] >= V[key][0] - .06) + k
    g = np.random.default_rng(7); band = lambda lo, hi, k: sosfilt(butter(k, [lo, hi], 'bandpass', fs=R, output='sos'), g.standard_normal(n)); unit = lambda a: a / np.sqrt(np.mean(a ** 2)); out = np.zeros((n, 2)); b0 = lambda k: V[k][0]
    fly = [(b0('h1') - .3, b0('h1') + 1.6), (b0('intro') - .2, b0('intro') + 1.2), (b0('s1a') - .2, b0('s1a') + 1.4), (b0('s2a') - .1, b0('s2a') + 1.9), (b0('s3a') - .2, b0('s3a') + 1.9), (b0('s4a') - .1, b0('s4a') + 2.2), (b0('m1') - .2, b0('m1') + 1.6), (b0('end') - .1, END - .3)]
    city = b0('s1b') + .9; shot = S[part('s2b', 1)][0] - .2; wind = np.interp(t, [0, b0('h1'), b0('s2a'), b0('s2a') + 2, b0('s3a'), END], [.5, .7, .5, 1, .7, .6]); steam = np.interp(t, [b0('s3a') + .8, b0('s3a') + 2, b0('s4a'), b0('s4a') + .8], [0, 1, 1, 0]); water = np.interp(t, [b0('h1') + .5, b0('h1') + 1.8, b0('intro') - .3, b0('intro') + .6], [0, 1, 1, 0]); train = bump(t, b0('s4a') + 1.2, b0('m1') + .3)
    for c in (0, 1):
        slow = .7 + .3 * np.sin(2 * np.pi * t / 6.1 + c); out[:, c] += .014 * wind * slow * unit(band(150, 700, 2)) + .016 * water * (.6 + .4 * np.sin(2 * np.pi * t / 3.3 + c)) * unit(band(300, 2500, 1)) + .013 * steam * unit(band(1500, 7000, 1)) + .020 * train * unit(band(50, 260, 2)) * (1 + .5 * (np.sin(2 * np.pi * 2.6 * t) > .8))
        for a, b in fly: out[:, c] += .030 * bump(t, a, b) * unit(band(180, 900, 2))
        out[:, c] += .045 * bump(t, city - .2, city + 3.6) * unit(band(35, 140, 2))                    # the city rising
        for j in range(7): x = np.clip(t - city - .5 - j * .42, 0, None); out[:, c] += .05 * (x > 0) * np.exp(-x * 14) * np.sin(2 * np.pi * 62 * x)
    x = np.clip(t - shot, 0, None); on = x > 0; f = 900 * np.exp(-x * 2.2) + 110; ph = 2 * np.pi * np.cumsum(f) / R
    out += (.05 * on * np.minimum(x / .02, 1) * np.exp(-x * 1.7) * (np.sin(ph) + .5 * np.sin(2.01 * ph)) + .05 * on * np.exp(-x * 1.6) * unit(band(60, 1800, 1)))[:, None]     # the light
    for s in (.05, b0('i2') - .6): x = np.clip((t - s) / .35, 0, 1); out += (.05 * np.sin(np.pi * x) ** 2 * unit(band(900, 5000, 1)))[:, None]
    lev = np.convolve(np.abs(v), np.ones(4800) / 4800, 'same'); duck = .7 * (1 - .62 * np.clip(lev / .04, 0, 1)); out *= (duck * np.minimum(1, np.minimum(t / .15, (END - t) / .5)))[:, None]
    os.makedirs(HERE + '/out', exist_ok=True); print('peak', round(float(np.abs(v[:, None] + out).max()), 2), 'background / voice rms dB', round(20 * np.log10(np.sqrt(np.mean(out ** 2)) / .1), 1))
    sf.write(HERE + '/out/voice.wav', np.stack([v, v], 1), R, subtype='FLOAT'); sf.write(HERE + '/out/full.wav', v[:, None] + out, R, subtype='FLOAT')


if __name__ == '__main__': main()
