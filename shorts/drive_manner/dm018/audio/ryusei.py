"""解説の声：VOICEVOX 青山龍星（ノーマル＝13。ユーザー「読みは青山龍星にして」・2026-12-28）。早口・読点なし・言い切り。
ryusei.py [速さ] → takes/番号_kaisetsu_ry.wav。アクセントは accent_kana.json。1番と27番は「しかし車がたくさん…」を1回で読んだ声を、音の境目で分ける。"""
import io, json, sys, urllib.parse, urllib.request, wave
import numpy as np
SP = float(sys.argv[1]) if len(sys.argv) > 1 else 1.35; B = 'http://127.0.0.1:50021/'; R = 24000; K = json.load(open('accent_kana.json'))
post = lambda p, d=None: urllib.request.urlopen(urllib.request.Request(B + p, data=json.dumps(d).encode() if d else b'', headers={'Content-Type': 'application/json'}, method='POST'), timeout=60).read()
def say(n):
    q = json.loads(post('audio_query?speaker=13&text=%E3%81%82')); q['accent_phrases'] = json.loads(post('accent_phrases?speaker=13&is_kana=true&text=' + urllib.parse.quote(K[n])))
    q.update(speedScale=SP, intonationScale=1.18, pitchScale=0., volumeScale=1., prePhonemeLength=.02, postPhonemeLength=.03, outputSamplingRate=R, outputStereo=False); q['pauseLength'] = None; q['pauseLengthScale'] = .45
    w = wave.open(io.BytesIO(post('synthesis?speaker=13', q))); return np.frombuffer(w.readframes(10 ** 9), '<i2') / 32768., q
def save(n, x):
    k = 48; x = x.copy(); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    with wave.open(f'takes/{n}_kaisetsu_ry.wav', 'wb') as w: w.setparams((1, 2, R, 0, 'NONE', '')); w.writeframes((x / np.abs(x).max() * .86 * 32767).astype('<i2').tobytes())
    return len(x) / R
tot = 0; beats = 0
for m in json.load(open('lines.json')):
    n = m['n']
    if m['who'] != 'kaisetsu' or n in ('01', '27'): continue
    x, q = say(n); s = save(n, x); b = sum(len(p['moras']) for p in q['accent_phrases']); tot += s; beats += b; print(n, round(s, 2), round(b / s, 1), end=' | ')
x, q = say('99'); c = .02 + sum((o['consonant_length'] or 0) + o['vowel_length'] for o in q['accent_phrases'][0]['moras']) / SP; c = int(c * R); w = x[c - 1200:c + 1200]; e = np.convolve(w * w, np.ones(120) / 120, 'same'); c += int(np.argmin(e[200:-200])) + 200 - 1200     # 「し」と「く」の境目でいちばん静かな所
print('\n01', save('01', x[c:]), '27', save('27', x[:c]), '合計', round(tot + len(x) / R, 2), '拍', round(beats / tot, 1))
