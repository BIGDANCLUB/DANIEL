"""声を決める（19・20話から）：scan.json の高低が合う物だけを Gemini に聞かせ、演技・読み・聞き取りやすさで1本に決める。
dmXXX/audio で：python3 ../../choose_accent.py [番号...] → choice.json（番号: [録音, 高低, 演技…]）"""
import base64, difflib, io, json, os, re, sys, urllib.request, wave, glob
from concurrent.futures import ThreadPoolExecutor as TP
sys.path.insert(0, '.'); from polish import load, tight, R
from accent import KANA
T = {m['n']: m for m in json.load(open('lines.json'))}; TONE = {}
for f in sorted(glob.glob('emo_y*.json')):
    for l in json.load(open(f))['lines']: TONE[l['out'].split('/')[1][:2]] = l['tone']
S = [r for r in json.load(open('scan.json')) if r[0].startswith('takes/') and '/old_' not in r[0] and r[1] > -5]; N = sys.argv[1:] or sorted(KANA); C = json.load(open('choice.json')) if os.path.exists('choice.json') else {}
H = str.maketrans('ァアィイゥウェエォオカガキギクグケゲコゴサザシジスズセゼソゾタダチヂッツヅテデトドナニヌネノハバパヒビピフブプヘベペホボポマミムメモャヤュユョヨラリルレロワヲンー', 'ぁあぃいぅうぇえぉおかがきぎくぐけげこごさざしじすずせぜそぞただちぢっつづてでとどなにぬねのはばぱひびぴふぶぷへべぺほぼぽまみむめもゃやゅゆょよらりるれろわをんー')
def norm(k): k = re.sub('[^ぁ-ん]', '', str(k).translate(H)).replace('を', 'お').replace('は', 'わ').replace('へ', 'え'); return re.sub('[っぁぃぅぇぉ]', '', re.sub('(?<=[おこそとのほもよろごぞどぼぽょうくすつぬふむゆるぐずづぶぷゅ])[うお]', '', k))
def hear(r):
    f = r[0]; n = f.split('/')[1][:2]; x = tight(load(f), .10); b = io.BytesIO(); w = wave.open(b, 'wb'); w.setparams((1, 2, R, 0, 'NONE', '')); w.writeframes((x / abs(x).max() * .9 * 32767).astype('<i2').tobytes()); w.close()
    q = f"""コメディのショートアニメの1セリフ：「{T[n]['text']}」 場面：{TONE.get(n, '')}
きびしく採点し、JSONだけ返す：{{"kana": 聞こえたとおりのひらがな, "emo": 感情が出ているか0-10（棒読みは3以下）, "fit": 場面に合うか0-10, "clear": 聞き取りやすさ0-10, "rise": 質問でない文なのに語尾が不自然に上がる true/false, "bad": 気になる所を短く}}"""
    a = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent", data=json.dumps({"contents": [{"parts": [{"text": q}, {"inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(b.getvalue()).decode()}}]}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    for _ in range(3):
        try: d = json.loads(json.load(urllib.request.urlopen(a, timeout=40))["candidates"][0]["content"]["parts"][0]["text"]); return r, (d[0] if isinstance(d, list) else d), round(len(x) / R, 2)
        except Exception as e: y = str(e)[:50]
    return r, None, 0
top = []
for n in N: Z = sorted([r for r in S if r[0].split('/')[1][:2] == n], key=lambda r: -(r[1] + .6 * r[2])); top += Z[:9]
with TP(24) as e: G = list(e.map(hear, top))
for n in N:
    O = []
    for r, d, s in G:
        if r[0].split('/')[1][:2] != n or not d: continue
        m = difflib.SequenceMatcher(None, norm(d.get('kana')), norm(KANA[n])).ratio(); f = lambda k: float(d.get(k) or 0); acc = min(.92, r[1]) + .6 * min(.92, r[2]); q = str(T[n]['text']).rstrip().endswith('？'); O.append((3.2 * acc + .32 * f('emo') + .18 * f('fit') + .14 * f('clear') - 6 * max(0, .9 - m) - (1.0 if d.get('rise') and not q else 0), r, d, s, round(m, 2)))
    O.sort(key=lambda o: -o[0]); print(n, T[n]['text'], KANA[n])
    for v, r, d, s, m in O[:3]: print('  ', r[0].split('_')[-1][:-4], round(v, 1), '高低', r[1], r[2], '演技', d['emo'], d['fit'], d['clear'], '上' if d.get('rise') else '', s, 'よみ', m, d['kana'], '|', str(d.get('bad'))[:40])
    if O: C[n] = [O[0][1][0].split('/')[1][:-4], O[0][1][1], O[0][1][2], O[0][2]['emo'], O[0][3]]
json.dump(C, open('choice.json', 'w'), ensure_ascii=False, indent=0)
