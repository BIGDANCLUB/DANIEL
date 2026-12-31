"""Places the narration end to end and writes 3d/web/voice.js (line and subtitle times) and out/voice.wav. Effects: se_mix.py."""
import importlib.util, json, os, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
def load(name, path): sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sys.path.insert(1, HERE + '/../../voice'); s5 = load('script5', HERE + '/script.py'); m2 = load('mix2', HERE + '/../../02-evangelion/voice/mix.py'); R = 48000; GAP, TAIL = .2, .9
info = {l['key']: l for l in json.load(open(HERE + '/lines/lines.json'))['lines']}; s = .06; rows, subs, wav = [], [], []
for key, text in s5.LINES:
    l = info[key]; assert l['text'] == s5.spoken(text), key; a, sr = sf.read(HERE + '/lines/' + l['file']); a = m2.up(a); a *= .1 / np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)); p = s5.captions(text)
    subs += [[s + t, q] for t, q in zip(m2.cuts(a, p), p)]; wav.append((s, a)); rows.append((key, s, s + len(a) / R)); s = rows[-1][2] + GAP
END = round(rows[-1][2] + TAIL, 1); v = np.zeros(int(END * R))
for s, a in wav: i = int(s * R); v[i:i + len(a)] += a[:len(v) - i]
V = {k: [round(a, 2), round(b, 2)] for k, a, b in rows}; C = [[round(a - .05 if i else 0, 2), round(subs[i + 1][0] - .05, 2) if i + 1 < len(subs) else END, h] for i, (a, h) in enumerate(subs)]
open(HERE + '/../3d/web/voice.js', 'w').write('// written by voice/mix.py: length, start and end of each line, subtitles\nexport const DURATION = %g;\nexport const VOICE = %s;\nexport const CAPTIONS = %s;\n' % (END, json.dumps(V), json.dumps(C, ensure_ascii=False)))
os.makedirs(HERE + '/out', exist_ok=True); sf.write(HERE + '/out/voice.wav', np.stack([v, v], 1), R, subtype='FLOAT'); json.dump(V, open(HERE + '/out/voice_times.json', 'w'))
for r in C: print('%6.2f %6.2f  %s' % tuple(r))
print(V, 'END', END)
