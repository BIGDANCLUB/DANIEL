"""解説の声：VOICEVOX 青山龍星（13＝ノーマル、**13＝ノーマルを採用**（ユーザー「18話　青山龍星のナレーションをもどして」・2026-12-29）。いま使っている声の正本は takes/flat（このスクリプトで作り直すと少し変わる）。熱血（81・1.25・.06）は takes/B_nekketsu。ユーザー「読みは青山龍星にして」・2026-12-28）。早口・読点なし・言い切り。
ryusei.py [速さ] → takes/番号_kaisetsu_ry.wav。アクセントは accent_kana.json。1番と27番は「しかし車がたくさん…」を1回で読んだ声を、音の境目で分ける。"""
import io, json, sys, urllib.parse, urllib.request, wave
import numpy as np
SP = float(sys.argv[1]) if len(sys.argv) > 1 else 1.23; IN = float(sys.argv[2]) if len(sys.argv) > 2 else 1.18; EM = float(sys.argv[3]) if len(sys.argv) > 3 else 0.; ST = int(sys.argv[4]) if len(sys.argv) > 4 else 13; DB = float(sys.argv[5]) if len(sys.argv) > 5 else 2.5; B = 'http://127.0.0.1:50021/'; R = 24000; K = json.load(open('accent_kana.json'))
# 抑揚（ユーザー「抑揚を上げて」・2026-12-28）：IN＝高低の差の倍率、EM＝強める言葉（accent の何番目の句か）を高くする量
HOT = {'99': [2, 5], '02': [3], '03': [1], '06': [1], '07': [1], '10': [1], '11': [1], '12': [1], '14': [1], '17': [1], '18': [1], '20': [1], '21': [0, 2], '21c': [2], '22': [3], '25': [0, 3], '28': [2]}
post = lambda p, d=None: urllib.request.urlopen(urllib.request.Request(B + p, data=json.dumps(d).encode() if d else b'', headers={'Content-Type': 'application/json'}, method='POST'), timeout=60).read()
def say(n):
    q = json.loads(post('audio_query?speaker=13&text=%E3%81%82')); q['accent_phrases'] = json.loads(post('accent_phrases?speaker=13&is_kana=true&text=' + urllib.parse.quote(K[n])))
    if ST != 13: q['accent_phrases'] = json.loads(post(f'mora_pitch?speaker={ST}', q['accent_phrases']))      # 音の長さはノーマルのまま（映像と合わせる）、高さと声の出し方だけ変える
    for i, p in enumerate(q['accent_phrases']):
        for j, m in enumerate(p['moras']):
            if m['pitch'] > 0: m['pitch'] += (EM * (1 if j < p['accent'] or p['accent'] == len(p['moras']) else .25) if i in HOT.get(n, []) else -.02) - (.05 * (i / max(1, len(q['accent_phrases']) - 1)) if i not in HOT.get(n, []) else 0)
    q.update(speedScale=SP, intonationScale=IN, pitchScale=0., volumeScale=1., prePhonemeLength=.02, postPhonemeLength=.03, outputSamplingRate=R, outputStereo=False); q['pauseLength'] = None; q['pauseLengthScale'] = .45
    w = wave.open(io.BytesIO(post(f'synthesis?speaker={ST}', q))); x = np.frombuffer(w.readframes(10 ** 9), '<i2') / 32768.; g = np.zeros(len(x)); t = .02 / SP      # 強める言葉は、声も少し大きく
    for i, p in enumerate(q['accent_phrases']):
        d = sum((m['consonant_length'] or 0) + m['vowel_length'] for m in p['moras']) / SP; g[int(t * R):int((t + d) * R)] = DB if i in HOT.get(n, []) else -.6; t += d
        if p.get('pause_mora'): t += p['pause_mora']['vowel_length'] * .45 / SP
    k = np.hanning(1200); return x * 10 ** (np.convolve(g, k / k.sum(), 'same') / 20), q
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
