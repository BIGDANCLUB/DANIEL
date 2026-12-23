"""Places the narration lines on the timeline, writes the subtitle times for the 3D page, and mixes the sound.
  python3 mix.py   (after voice.py lines)  -> voice/out/voice.wav, voice/out/full.wav, 3d/web/voice.js
All background sounds are synthesised here (sea, wind, crossing bell, train): no recordings, no music from the show."""
import json, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__)); R = 48000; END = 45.0
START = dict(hook1=.25, hook2=1.75, intro=3.3, s1a=7.6, s1b=11.0, s2a=17.1, s2b=19.5, s3a=23.2, s3b=25.9, s4a=30.4, s4b=32.0, m1=36.4, m2=38.1, end=41.3)
FLY = [(.1, 1.5, .8), (3.0, 4.5, 1), (7.2, 9.0, 1), (12.3, 13.6, .5), (16.9, 18.6, .7), (23.0, 26.6, 1), (30.1, 33.0, 1), (36.0, 37.7, .9), (41.0, 43.5, .7)]   # camera flights
BELL = [(0.9, 3.3, .8), (8.6, 12.8, 1)]; SEA = [(0, .3), (1.5, 1), (3, 1), (4.5, .15), (7, .15), (9, .9), (16.5, .8), (18.5, .35), (23, .1), (30.5, .1), (33, 1), (36, .8), (38, .6), (41, .5), (45, .3)]
TRAIN = [(1.2, 3.4, .8), (9.0, 13.2, 1)]


def up(a):                                            # 24 kHz -> 48 kHz
    n = len(a); S = np.fft.rfft(a); T = np.zeros(n + 1, complex); T[:len(S)] = S; return np.fft.irfft(T, 2 * n) * 2


def bump(t, a, b, soft=.45):
    x = np.clip((t - a) / (b - a), 0, 1); return np.sin(np.pi * x ** .9) ** (1 / soft / 1.2)


def main():
    info = json.load(open(HERE + '/lines/lines.json')); n = int(END * R); t = np.arange(n) / R; v = np.zeros(n); rows = []
    for l in info['lines']:
        a, sr = sf.read(f"{HERE}/lines/{l['file']}"); assert sr * 2 == R; a = up(a); a *= .1 / np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)); s = START[l['key']]; i = int(s * R); v[i:i + len(a)] += a; rows.append((l['key'], s, s + len(a) / R))
    for p, q in zip(rows, rows[1:]): assert q[1] - p[2] > .15, ('lines too close', p, q)
    for k, a, b in rows: print(f'{k:6s} {a:6.2f} - {b:6.2f}')
    json_rows = {k: [round(a, 2), round(b, 2)] for k, a, b in rows}
    open(HERE + '/../3d/web/voice.js', 'w').write('// written by voice/mix.py: start and end of each narration line, in seconds\nexport const DURATION = %g;\nexport const VOICE = %s;\n' % (END, json.dumps(json_rows)))

    g = np.random.default_rng(7); band = lambda lo, hi, k: sosfilt(butter(k, [lo, hi], 'bandpass', fs=R, output='sos'), g.standard_normal(n))
    unit = lambda a: a / np.sqrt(np.mean(a ** 2))
    out = np.zeros((n, 2))
    env = np.interp(t, *zip(*SEA))
    for c in (0, 1):
        swell = .55 + .45 * np.sin(2 * np.pi * t / 5.3 + c * .9) * np.sin(2 * np.pi * t / 8.1 + 1)
        out[:, c] += .020 * env * unit(band(120, 1500, 2)) * swell + .008 * env * unit(band(1800, 7000, 1)) * swell ** 3
        for a, b, k in FLY: out[:, c] += .030 * k * bump(t, a, b) * unit(band(180, 900, 2)); 
        for a, b, k in TRAIN: out[:, c] += .022 * k * bump(t, a, b) * unit(band(50, 260, 2)) * (1 + .5 * (np.sin(2 * np.pi * 2.6 * t) > .8))
    for a, b, k in BELL:                              # level-crossing bell: two pitches in turn, about 130 strokes a minute
        for j, s in enumerate(np.arange(a, b, .46)):
            x = np.clip(t - s, 0, None); on = (t >= s) & (t < s + .46); f = 740 if j % 2 else 690
            w = np.exp(-x * 6.5) * (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x * 9)) * np.minimum(x / .003, 1) * np.minimum((s + .46 - t) / .01, 1)
            out += (.022 * k * np.sin(np.pi * np.clip((s - a + .46) / (b - a + .46), 0, 1)) ** .5 * w * on)[:, None]
    lev = np.convolve(np.abs(v), np.ones(4800) / 4800, 'same'); duck = .7 * (1 - .65 * np.clip(lev / .04, 0, 1))
    edge = np.minimum(1, np.minimum(t / .15, (END - t) / .5)); out *= (duck * edge)[:, None]
    os.makedirs(HERE + '/out', exist_ok=True)
    peak = np.abs(v[:, None] + out).max(); print('peak', round(float(peak), 2), 'background / voice rms dB', round(20 * np.log10(np.sqrt(np.mean(out ** 2)) / .1), 1))
    sf.write(HERE + '/out/voice.wav', np.stack([v, v], 1), R, subtype='FLOAT'); sf.write(HERE + '/out/full.wav', v[:, None] + out, R, subtype='FLOAT')


if __name__ == '__main__':
    main()
