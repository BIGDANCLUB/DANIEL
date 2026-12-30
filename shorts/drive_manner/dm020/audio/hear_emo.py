"""感情の入った録音を選ぶ：間をつめた音を Gemini に聞かせ、演技・アクセント・発音を採点。 hear_emo.py → emo_scores.json（番号を渡すとその分だけ）"""
import base64, glob, io, json, os, sys, urllib.request, wave, numpy as np
from concurrent.futures import ThreadPoolExecutor as TP
from polish import load, tight, R
T = {l['out'].split('/')[1][:2]: l for f in sorted(glob.glob('emo_*.json')) if f not in ('emo_stats.json', 'emo_scores.json') for l in json.load(open(f))['lines']}; OUT = 'emo_scores.json'; J = json.load(open(OUT)) if os.path.exists(OUT) else {}
def hear(f):
    n = f.split('/')[1][:2]; l = T[n]; x = tight(load(f), .14); b = io.BytesIO(); w = wave.open(b, 'wb'); w.setparams((1, 2, R, 0, 'NONE', '')); w.writeframes((x / abs(x).max() * .9 * 32767).astype('<i2').tobytes()); w.close()
    q = f"""アニメのショート動画の1セリフです。台本：「{l['say']}」 演技の指示：{l['tone']}
きびしく採点し、JSONだけ返す：{{"kana": 聞こえたとおりのひらがな, "emo": 感情・抑揚の豊かさ0-10（棒読み・読み上げ調は4以下）, "fit": 指示の場面に合う演技か0-10, "acc": 標準語アクセントの正しさ0-10, "clear": 聞き取りやすさ0-10, "end": 語尾の高さ "上がる"/"下がる"/"平ら", "bad": 気になる所を短く}}"""
    r = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent", data=json.dumps({"contents": [{"parts": [{"text": q}, {"inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(b.getvalue()).decode()}}]}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    for _ in range(3):
        try: d = json.loads(json.load(urllib.request.urlopen(r, timeout=40))["candidates"][0]["content"]["parts"][0]["text"]); d = d[0] if isinstance(d, list) else d; return f, {**d, 'sec': round(len(x) / R, 2)}
        except Exception as e: y = str(e)[:60]
    return f, {'err': y}
F = [f for f in sorted(glob.glob('takes/*_e[a-z]?.wav')) if (len(sys.argv) < 2 or f.split('/')[1][:2] in sys.argv[1:]) and ('emo' not in J.get(f, {}))]
with TP(24) as e:
    for f, d in e.map(hear, F): J[f] = d
json.dump(J, open(OUT, 'w'), ensure_ascii=False, indent=0); v = lambda d: float(d.get('emo') or 0) * 1.1 + float(d.get('fit') or 0) + float(d.get('acc') or 0) * 1.1 + float(d.get('clear') or 0) * .8
for n in sorted(T):
    if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
    O = sorted([(v(d), f, d) for f, d in J.items() if f.split('/')[1][:2] == n and 'emo' in d], key=lambda o: -o[0]); print(n, T[n]['say'])
    for s, f, d in O[:4]: print('  ', f.split('_')[-1][:-4], round(s, 1), 'emo', d['emo'], 'fit', d['fit'], 'acc', d['acc'], 'clr', d['clear'], d['end'], d['sec'], '|', d['kana'], '|', str(d.get('bad'))[:50])
