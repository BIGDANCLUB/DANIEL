"""Speaks single lines again after a wording fix, and fits each new take to the length of the old one, so no later time in the film moves.
  python3 redo.py <model folder> v5 [more keys]   (then mix.py, se_mix.py, voice/master.sh)"""
import importlib.util, json, os, re, subprocess, sys, tempfile
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); L = HERE + '/lines/'; D = json.load(open(L + 'lines.json')); keys = sys.argv[2:]
sp = importlib.util.spec_from_file_location('script5', HERE + '/script.py'); s5 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s5)
src = open(HERE + '/script.py').read()
for key in keys:
    old = next(l for l in D['lines'] if l['key'] == key); speed = float(D['speed']); text = dict(s5.LINES)[key]; take = None
    for n in range(4):
        with tempfile.TemporaryDirectory() as t:
            code = src.replace("HERE + '/lines'", repr(t)).replace("if __name__ == '__main__':", "LINES = [q for q in LINES if q[0] == %r]\nif __name__ == '__main__':" % key); f = HERE + '/_redo_tmp.py'; open(f, 'w').write(code)
            try: subprocess.run([sys.executable, f, sys.argv[1], '%.4f' % speed, D['voice']], check=True, capture_output=True, text=True)
            except subprocess.CalledProcessError as e: sys.exit(e.stderr[-1500:])
            finally: os.remove(f)
            l = json.load(open(t + '/lines.json'))['lines'][0]; a, sr = sf.read(t + '/' + l['file'])
        print(key, 'speed %.3f' % speed, l['dur'], 'old', old['dur'])
        if take is None or abs(l['dur'] - old['dur']) < abs(take[0]['dur'] - old['dur']): take = (l, a, sr)
        if abs(l['dur'] - old['dur']) < .04: break
        speed *= l['dur'] / old['dur']
    l, a, sr = take; n = int(round(old['dur'] * sr)); import numpy as np
    a = a[:n] if len(a) >= n else np.concatenate([a, np.zeros(n - len(a))]); sf.write(L + old['file'], a, sr); old.update(text=l['text'], phonemes=l['phonemes'])
json.dump(D, open(L + 'lines.json', 'w'), ensure_ascii=False, indent=1)
