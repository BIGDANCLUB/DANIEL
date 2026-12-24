"""Another voice on the same timing: each line is spoken at the speed that fills the slot in 3d/web/voice.js, so the picture stays valid.
  python3 fit.py <model folder> <voice> <out folder>   -> voice.wav, full.wav (then voice/master.sh <out folder>), subs.json
Needs out/voice.wav and out/full.wav from mix.py (the background is their difference). Without a fourth argument voice.js stays as it is;
  python3 fit.py ... use   -> also writes the shown subtitles (CAPTIONS) to voice.js. SUBS and VOICE keep pacing the camera."""
import json, os, re, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, HERE + '/../../voice')
import mix, script            # mix first: script.py puts the shared voice folder in front
import voice as vo
from kokoro_onnx import Kokoro
from misaki import en
folder, name, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); R = mix.R
vo.SAY = {**script.SAY, **{k: v for k, v in vo.SAY.items() if k in ('Kanagawa', 'Fuji')}}
js = open(HERE + '/../3d/web/voice.js').read(); V, OLD = (json.loads(re.search(r'const %s = (.*);' % k, js)[1]) for k in ('VOICE', 'SUBS'))
tts = Kokoro(folder + '/kokoro.onnx', folder + '/voices.bin'); g2p = en.G2P(trf=False, british=False, fallback=None)
old, _ = sf.read(HERE + '/out/voice.wav'); full, _ = sf.read(HERE + '/out/full.wav'); v = np.zeros(len(old)); subs = []
for key, text, cap in script.LINES:
    s, e = V[key]; want = e - s; ph = g2p(vo.mark(text))[0]; assert '❓' not in ph; sp, best = 1.08, None
    for _ in range(6):
        a = vo.trim(np.asarray(tts.create(ph, voice=name, speed=sp, is_phonemes=True, trim=False)[0], 'f4')); d = len(a) / vo.RATE
        if best is None or abs(d - want) < abs(best[1] - want): best = (a, d, sp)
        if abs(d - want) < .05: break
        sp = float(np.clip(sp * d / want, .8, 1.5))
    a, d, sp = best; a = mix.up(a); a *= .1 / np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)); i = int(s * R); a = a[:len(v) - i]; v[i:i + len(a)] += a
    parts = cap.split('|'); c = [s + x for x in mix.cuts(a, parts)]; o = [q[0] + .05 for q in OLD if s - .1 < q[0] + .05 < e - .1]; subs += [[x, p] for x, p in zip(c, parts)]
    print(f'{key:6} slot {want:5.2f}  voice {d:5.2f}  speed {sp:.2f}  subtitle shift', ' '.join('%+.2f' % (x - y) for x, y in zip(c[1:], o[1:])))
END = len(v) / R; json.dump([[round(a - .05 if i else 0, 2), round(subs[i + 1][0] - .05, 2) if i + 1 < len(subs) else round(END, 1), h] for i, (a, h) in enumerate(subs)], open(out + '/subs.json', 'w'))
if sys.argv[4:] == ['use']:
    p = HERE + '/../3d/web/voice.js'; js = re.sub(r'export const CAPTIONS = .*;', lambda m: 'export const CAPTIONS = ' + open(out + '/subs.json').read() + ';', js); open(p + '.new', 'w').write(js); os.replace(p + '.new', p)
sf.write(out + '/voice.wav', np.stack([v, v], 1), R, subtype='FLOAT'); sf.write(out + '/full.wav', v[:, None] + full - old, R, subtype='FLOAT')
