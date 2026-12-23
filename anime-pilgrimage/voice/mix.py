"""Places the narration lines on the timeline, writes the subtitle times for the 3D page, and mixes the sound.
  python3 mix.py   (after voice.py lines)  -> voice/out/voice.wav, voice/out/full.wav, 3d/web/voice.js
All background sounds are synthesised here (sea, wind, crossing bell, train): no recordings, no music from the show."""
import json, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__)); R = 48000; END = 55.4
START = dict(i1=.35, i2=3.8, i3=6.5, intro=11.7, s1a=15.5, s1b=19.2, s2a=27.5, s2b=29.9, s3a=33.6, s3b=36.3, s4a=40.8, s4b=42.4, m1=46.8, m2=48.5, end=51.7)
FLY = [(5.3, 7.2, .9), (8.7, 10.0, .7), (11.2, 12.9, 1), (14.4, 16.4, 1), (22.4, 24.6, .8), (27.2, 29.0, .7), (33.4, 37.0, 1), (40.5, 43.4, 1), (46.4, 48.1, .9), (51.2, 54.5, .7)]   # camera flights
POP = [.05, 3.05, 16.3, 18.8, 23.7, 33.9, 41.0, 51.75]                         # inset and pictures appearing
BELL = [(15.7, 24.2, 1)]; SEA = [(0, .3), (6, .3), (7.5, .8), (10, 1), (11.3, 1), (12.7, .15), (14.5, .15), (16.4, .7), (22.5, .8), (27, .8), (29, .35), (33.4, .1), (41, .1), (43.4, 1), (46.4, .8), (48.4, .6), (51.4, .5), (55.4, .3)]
TRAIN = [(18.4, 26.0, 1.2)]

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
    for s in POP:                                     # a soft airy swish
        x = np.clip((t - s) / .35, 0, 1); out += (.05 * np.sin(np.pi * x) ** 2 * unit(band(900, 5000, 1)))[:, None]
    lev = np.convolve(np.abs(v), np.ones(4800) / 4800, 'same'); duck = .7 * (1 - .65 * np.clip(lev / .04, 0, 1))
    edge = np.minimum(1, np.minimum(t / .15, (END - t) / .5)); out *= (duck * edge)[:, None]
    os.makedirs(HERE + '/out', exist_ok=True)
    peak = np.abs(v[:, None] + out).max(); print('peak', round(float(peak), 2), 'background / voice rms dB', round(20 * np.log10(np.sqrt(np.mean(out ** 2)) / .1), 1))
    sf.write(HERE + '/out/voice.wav', np.stack([v, v], 1), R, subtype='FLOAT'); sf.write(HERE + '/out/full.wav', v[:, None] + out, R, subtype='FLOAT')


if __name__ == '__main__':
    main()
