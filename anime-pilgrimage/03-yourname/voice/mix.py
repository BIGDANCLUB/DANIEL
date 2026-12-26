"""Places the narration end to end (short pauses only) and writes 3d/web/voice.js (line and subtitle times) and out/voice.wav. Effects: se_mix.py."""
import json, os, sys
import numpy as np, soundfile as sf
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(1, HERE + '/../../voice')
def load(name, path): sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
LINES = load('script3', HERE + '/script.py').LINES; sys.path.insert(0, HERE + '/../../02-evangelion/voice'); m2 = load('mix2', HERE + '/../../02-evangelion/voice/mix.py'); up, cuts = m2.up, m2.cuts
R = 48000; LEAD = .04; TAIL = .32
GAP = dict(h1=.12, h2=.12, h3=.2, s1a=.24, s1b=.26, s2a=.06, s2b=.26, f1=.26, s3a=.26, s3b=.24, s4a=.22, s4b=.26, end=0)   # pause after each line
info = json.load(open(HERE + '/lines/lines.json')); s = LEAD; HIT = {}; rows, subs, wav = [], [], []
for l, (key, _, cap) in zip(info['lines'], LINES):
    assert l['key'] == key; a, sr = sf.read(f"{HERE}/lines/{l['file']}"); assert sr * 2 == R; a = up(a); a *= .1 / np.sqrt(np.mean(a[np.abs(a) > .02] ** 2))
    if key[0] == 'h':                                              # the hook: a tiny pause before the answer ("Real."), where the stamp lands
        x = dict(h1=.85, h2=.97, h3=1.0)[key]; e = np.convolve(np.abs(a), np.ones(1920) / 1920, 'same'); i, j = int((x - .12) * R), int((x + .12) * R); c = i + int(np.argmin(e[i:j]))
        gap = 0 if key == 'h3' else int(.1 * R); a = np.concatenate([a[:c], np.zeros(gap), a[c:]]); HIT[key] = round(s + (c + gap) / R, 2); parts = cap.split('|')
        subs += [[s, parts[0]], [HIT[key], parts[1]]]; wav.append((s, a)); rows.append((key, s, s + len(a) / R)); s = rows[-1][2] + GAP[key]; continue
    parts = cap.split('|'); new = [p[len(q):] if q and p.startswith(q) else p for p, q in zip(parts, [''] + parts)]; subs += [[s + c, p] for c, p in zip(cuts(a, new), parts)]; wav.append((s, a)); rows.append((key, s, s + len(a) / R)); s = rows[-1][2] + GAP[key]
END = round(s + TAIL, 1); assert END <= 59, END; v = np.zeros(int(END * R))
for s, a in wav: i = int(s * R); v[i:i + len(a)] += a[:len(v) - i]
V = {k: [round(a, 2), round(b, 2)] for k, a, b in rows}; S = [[round(a - .05 if i else 0, 2), round(subs[i + 1][0] - .05, 2) if i + 1 < len(subs) else END, h] for i, (a, h) in enumerate(subs)]
PLAN = dict(s1a=5.0, s1b=11.0, s2a=15.7, s2b=18.9, f1=24.3, s3a=30.7, s3b=37.6, s4a=42.4, s4b=46.6, end=53.8)      # where timeline.js has laid out each line's picture
open(HERE + '/../3d/web/voice.js', 'w').write('// written by voice/mix.py: length, plan seconds against film seconds, start and end of each line, subtitles\nexport const DURATION = %g;\nexport const CUES = %s;\nexport const VOICE = %s;\nexport const CAPTIONS = %s;\nexport const HIT = %s;\n' % (END, json.dumps([[0, 0]] + [[p, V[k][0]] for k, p in PLAN.items()] + [[58, END]]), json.dumps(V), json.dumps(S), json.dumps(HIT)))
for r in S: print('%5.2f %5.2f  %s' % tuple(r))
print(V); print('END', END, ' longest silence', round(max(q[1] - p[2] for p, q in zip(rows, rows[1:])), 2), ' shortest subtitle', round(min(b - a for a, b, _ in S), 2))
os.makedirs(HERE + '/out', exist_ok=True); sf.write(HERE + '/out/voice.wav', np.stack([v, v], 1), R, subtype='FLOAT')
V.update(HIT=HIT); json.dump(V, open(HERE + '/out/voice_times.json', 'w'))
