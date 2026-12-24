"""Sound effects for the film, all synthesised here (no recordings, nothing from the show), mixed under the final voice.
  python3 sfx.py <folder with voice.wav>   -> full.wav there (then voice/master.sh <folder>). Times are seconds of the finished film."""
import sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
D = sys.argv[1]; v, R = sf.read(D + '/voice.wav'); v = v.mean(1); N = len(v); T = np.arange(N) / R; END = N / R
g = np.random.default_rng(11); out = np.zeros((N, 2)); TAU = 2 * np.pi
unit = lambda a: a / (np.sqrt(np.mean(a ** 2)) + 1e-12)
flt = lambda a, lo, hi, k=2: sosfilt(butter(k, [lo, hi], 'bandpass', fs=R, output='sos'), a)
noise = lambda n, lo, hi, k=2: unit(flt(g.standard_normal(n), lo, hi, k))
ease = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))


def put(t, a, vol, pan=0.0):
    a = np.atleast_2d(a.T).T; a = np.repeat(a, 2, 1) if a.shape[1] == 1 else a
    i = int(t * R); a = a[:max(N - i, 0)]; out[i:i + len(a)] += vol * a * np.array([1 - max(pan, 0), 1 + min(pan, 0)])


def bed(a, b, lo, hi, vol, wob=(6, .3), k=2, fi=.6, fo=.6):          # a steady sound with soft ends
    n = int((b - a) * R); t = np.arange(n) / R; e = ease(t / fi) * ease((n / R - t) / fo)
    put(a, np.stack([noise(n, lo, hi, k) * (1 - wob[1] + wob[1] * np.sin(TAU * t / wob[0] + c)) * e for c in (0, 1.3)], 1), vol)


def whoosh(a, b, vol=.1, lo=250, hi=2600):                           # the flights: air that swells, brightens and falls
    n = int((b - a) * R); x = np.arange(n) / n; e = np.sin(np.pi * x ** .8) ** 2; h = np.sin(np.pi * x) ** 2
    s = [(noise(n, lo * .5, lo * 2) * (1 - .5 * h) + noise(n, lo * 2, hi) * .8 * h) * e for _ in (0, 1)]
    put(a, np.stack([s[0] * (1.2 - .7 * x), s[1] * (.5 + .7 * x)], 1), vol)


def pop(t, f=880, vol=.09, pan=0):                                   # a pin or label
    x = np.arange(int(.22 * R)) / R; put(t, (np.sin(TAU * (f * x + 60 * (1 - np.exp(-x * 60)) / 60)) + .35 * np.sin(TAU * 2 * f * x)) * np.exp(-x * 24) * np.minimum(x / .003, 1), vol, pan)


def shutter(t, vol=.13):                                             # a photo
    for d, a, dec in ((0, 1, 90), (.065, .8, 70)): x = np.arange(int(.09 * R)) / R; put(t + d, noise(len(x), 1200, 9000, 1) * np.exp(-x * dec) * a + .5 * np.sin(TAU * 210 * x) * np.exp(-x * 60) * a, vol)


def boom(t, vol=.3, f0=90, f1=34, dec=2.6, L=2.0):
    x = np.arange(int(L * R)) / R; f = f1 + (f0 - f1) * np.exp(-x * 9); a = np.sin(TAU * np.cumsum(f) / R); put(t, (a + .35 * noise(len(x), 40, 400)) * np.exp(-x * dec) * np.minimum(x / .004, 1), vol)


def thud(t, vol, pan): x = np.arange(int(.35 * R)) / R; put(t, np.sin(TAU * (70 * x + 2 * (1 - np.exp(-x * 40)))) * np.exp(-x * 13) + .35 * noise(len(x), 500, 3000) * np.exp(-x * 45), vol, pan)


def bird(t, vol, pan):
    for j in range(g.integers(2, 5)): x = np.arange(int(.09 * R)) / R; f = 3300 + 500 * g.random(); put(t + j * .13, np.sin(TAU * (f * x + 14 * np.sin(TAU * 11 * x))) * np.sin(np.pi * x / .09) ** 2, vol, pan)


# opening: Japan, then Kanagawa, then Hakone
boom(.02, .20); whoosh(0, .8, .10); pop(.35, 700); whoosh(2.7, 4.5, .10); pop(4.35, 990, .10); whoosh(5.0, 6.9, .14)
# Lake Ashi
bed(6.0, 12.6, 250, 1800, .035, (3.1, .55), 1); bed(6.0, 12.6, 60, 260, .025, (4.3, .5)); pop(7.25, 780); pop(7.89, 990); shutter(9.72)
# four spots
whoosh(12.0, 13.7, .13)
for t, f in ((13.1, 660), (13.33, 784), (13.56, 880), (13.8, 1047)): pop(t, f, .10)
# Tokyo-3: quiet valley, then the city rises
whoosh(15.1, 16.9, .13); bed(16.4, 20.6, 200, 900, .014)
for t, p in ((17.1, -.5), (18.2, .5), (18.9, -.2), (19.7, .4)): bird(t, .035, p)
n = int(1.5 * R); x = np.arange(n) / R; put(20.55, np.sin(TAU * (180 * x + 150 * x ** 2)) * np.sin(np.pi * x / 1.5) ** 2 + .5 * noise(n, 400, 2400) * np.sin(np.pi * x / 1.5) ** 2, .05)     # the ring opens
bed(21.6, 26.3, 32, 130, .13, (1.7, .2), 2, .8, 1.2); bed(21.8, 25.4, 250, 1100, .022, (.31, .6), 2, .6, 1.0)
for j, t in enumerate(np.arange(21.95, 25.2, .27)): thud(t + .05 * g.random(), .13 * (1 - .06 * j), (-.6, .4, -.1, .6)[j % 4])
# over the mountains, power flows in, one shot
whoosh(25.9, 28.1, .15); bed(27.6, 29.6, 200, 900, .018); pop(27.8, 780)
n = int(2.1 * R); x = np.arange(n) / R; u = x / 2.1; f = 70 * 2 ** (3.1 * u ** 1.4); ph = TAU * np.cumsum(f) / R
put(29.45, (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3.01 * ph)) * (.25 + .75 * u) * np.minimum(x / .1, 1) * np.minimum((2.1 - x) / .03, 1), .055)
for t in 29.6 + 1.85 * np.sort(g.random(26)) ** .6: x = np.arange(int(.03 * R)) / R; put(t, noise(len(x), 2500, 11000, 1) * np.exp(-x * 160), .07, g.uniform(-.7, .7))
boom(31.55, .36, 160, 32, 1.7, 2.8); x = np.arange(int(1.7 * R)) / R; f = 2600 * np.exp(-x * 3.2) + 130; ph = TAU * np.cumsum(f) / R
put(31.55, (np.sin(ph) + .5 * np.sin(1.503 * ph)) * np.exp(-x * 2.4) * np.minimum(x / .003, 1), .085); put(31.55, noise(len(x), 300, 7000, 1) * np.exp(-x * 4.5), .13); boom(32.94, .22, 60, 30, 2.4)
pop(33.46, 880, .06); whoosh(34.6, 36.6, .14)
# Owakudani: steam, bubbling mud, ropeway
bed(35.6, 43.4, 1200, 7500, .034, (2.3, .35), 1, 1.2, .8); bed(35.6, 43.4, 90, 380, .028, (1.9, .4), 2, 1.2, .8)
for t in np.sort(g.uniform(36.4, 42.6, 34)): x = np.arange(int(.09 * R)) / R; f = g.uniform(150, 320); put(t, np.sin(TAU * (f * x + 900 * x ** 2)) * np.exp(-x * 38) * np.minimum(x / .006, 1), .06, g.uniform(-.6, .6))
shutter(37.5); pop(40.27, 880, .06); n = int(2.6 * R); x = np.arange(n) / R; put(40.6, (np.sin(TAU * 98 * x) + .5 * np.sin(TAU * 196.6 * x)) * ease(x / .6) * ease((2.6 - x) / .6), .022)
# down to the station: train on the rails, chime, photo
whoosh(42.9, 45.4, .15); bed(44.9, 51.5, 60, 320, .040, (2.7, .2), 2, .9, .7); gap = .36; t = 45.0
while t < 49.3:
    for d in (0, .085): x = np.arange(int(.07 * R)) / R; put(t + d, noise(len(x), 250, 2600) * np.exp(-x * 70) + .7 * np.sin(TAU * 95 * x) * np.exp(-x * 45), .075, .25)
    t += gap; gap *= 1.055
for t, f in ((47.15, 784), (47.5, 659)): x = np.arange(int(1.2 * R)) / R; put(t, sum(a * np.sin(TAU * f * m * x) for m, a in ((1, 1), (2, .4), (3, .15))) * np.exp(-x * 3.2) * np.minimum(x / .005, 1), .045)
pop(47.14, 780, .06); shutter(49.6)
# manners and goodbye
whoosh(51.1, 53.0, .14); bed(52.4, END, 200, 900, .020)
for d in (0, .16): x = np.arange(int(.13 * R)) / R; put(53.1 + d, (np.sign(np.sin(TAU * 220 * x)) * .5 + np.sin(TAU * 220 * x)) * np.sin(np.pi * x / .13) ** .5, .035)
for t, p in ((54.0, .4), (54.7, -.4)): bird(t, .03, p)
whoosh(55.0, 57.0, .13)
for t, f in ((56.95, 784), (57.1, 988), (57.25, 1175)): pop(t, f, .08)
boom(58.0, .12, 80, 40, 4, .7)

lev = np.convolve(np.abs(v), np.ones(int(.08 * R)) / int(.08 * R), 'same'); lev = np.convolve(lev, np.ones(int(.12 * R)) / int(.12 * R), 'same')
duck = 1 - .62 * np.clip(lev / .05, 0, 1); out *= (duck * np.minimum(1, (END - T) / .35))[:, None]; out = np.tanh(out / .5) * .5
db = lambda a: 20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9); print('voice', round(db(v), 1), 'effects', round(db(out), 1), 'peak', round(float(np.abs(v[:, None] + out).max()), 2))
print('effects per 2 s:', [int(round(db(out[int(t * R):int((t + 2) * R)]))) for t in range(0, int(END), 2)])
sf.write(D + '/full.wav', v[:, None] + out, R, subtype='FLOAT')
