"""Places the narration end to end (short pauses only) and writes 3d/web/voice.js (line and subtitle times) and out/voice.wav. Effects: se_mix.py."""
import json, os, sys, glob
import numpy as np, soundfile as sf
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(1, HERE + '/../../voice')
def load(name, path): sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
S4 = load('script4', HERE + '/script.py'); LINES = S4.LINES; sys.path.insert(0, HERE + '/../../02-evangelion/voice'); m2 = load('mix2', HERE + '/../../02-evangelion/voice/mix.py'); up, cuts = m2.up, m2.cuts
R = 48000; LEAD = .06; TAIL = 1.6; GAP = .24; BREAK = .42; O1_GAP = 0.4989                      # pause between lines, and before a new stop
info = {l['key']: (l, os.path.dirname(f)) for f in sorted(glob.glob(HERE + '/lines/*/lines.json')) for l in json.load(open(f))['lines']}
s = LEAD; HIT = {}; rows, subs, wav = [], [], []
for n, (key, text) in enumerate(LINES):
    parts = S4.captions(text)
    if key not in ('o1', 'o2', 'o3'):
        l, d = info[key]; assert l['text'] == S4.spoken(text), key; a, sr = sf.read(f"{d}/{l['file']}"); assert sr * 2 == R; a = up(a); a *= .1 / np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)); c = cuts(a, parts)
    if n and key[0] != LINES[n - 1][0][0]: s += BREAK - GAP
    if key in ('o1', 'o2', 'o3'):                                             # the hook: question, a tiny pause, "Real.", where the stamp lands
        a, c = np.zeros(0), []
        for k in range(len(parts)):
            x = up(sf.read(glob.glob(f'{HERE}/hook/*_{key}{k}.wav')[0])[0]); x = x * .1 / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)); a = np.concatenate([a, np.zeros(int(.13 * R) if k else 0)]); c.append(len(a) / R); a = np.concatenate([a, x])
        HIT[key] = round(s + c[-1], 2)
    subs += [[s + t, p] for t, p in zip(c, parts)]; wav.append((s, a)); rows.append((key, s, s + len(a) / R)); s = rows[-1][2] + ({'o1': O1_GAP, 'o2': .45, 'o3': .5}.get(key, GAP))
END = round(s - GAP + TAIL, 1); v = np.zeros(int(END * R))
for s, a in wav: i = int(s * R); v[i:i + len(a)] += a[:len(v) - i]
V = {k: [round(a, 2), round(b, 2)] for k, a, b in rows}; C = [[round(a - .05 if i else 0, 2), round(subs[i + 1][0] - .05, 2) if i + 1 < len(subs) else END, h] for i, (a, h) in enumerate(subs)]
open(HERE + '/../3d/web/voice.js', 'w').write('// written by voice/mix.py: length, start and end of each line, subtitles, the beats of the opening\nexport const DURATION = %g;\nexport const VOICE = %s;\nexport const CAPTIONS = %s;\nexport const HIT = %s;\n' % (END, json.dumps(V), json.dumps(C, ensure_ascii=False), json.dumps(HIT)))
if '-v' in sys.argv:
    for r in C: print('%6.2f %6.2f  %s' % tuple(r))
sh = min(C, key=lambda c: c[1] - c[0]); print(V); print('END', END, ' longest silence', round(max(q[1] - p[2] for p, q in zip(rows, rows[1:])), 2), ' shortest subtitle', round(sh[1] - sh[0], 2), sh[2], ' longest', max(len(c[2]) for c in C))
os.makedirs(HERE + '/out', exist_ok=True); sf.write(HERE + '/out/voice.wav', np.stack([v, v], 1), R, subtype='FLOAT'); json.dump(dict(V, HIT=HIT), open(HERE + '/out/voice_times.json', 'w'))
