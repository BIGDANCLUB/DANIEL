"""録り直しの選び方（14〜16話から）。dmXXX/audio で実行：python3 ../../sel2.py [番号...] → sel2.json・s2.json
高低（accfix）＋速さ（1秒に何拍か。間は除く。5〜7.2が目安）で上位4本 → Gemini に聞かせて、発音・アクセント・自然さで1本に決める。"""
import base64, glob, json, os, re, sys, urllib.request
sys.path.insert(0, '.'); from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np
from accent import KANA
from accfix import load, tight, score, R
T = {m['n']: m for m in json.load(open('.l99.json'))}
OLD = {m['n']: m for m in json.load(open('old1228/lines.json'))} if os.path.exists('old1228/lines.json') else {}
def pool(n):       # 新しい録音と、台本も人も変わっていない時は前の録音も
    f = sorted(glob.glob(f'takes/{n}_{T[n]["who"]}_r*.wav')); o = OLD.get(n)
    if o and o['text'] == T[n]['text'] and o['who'] == T[n]['who']: f += sorted(glob.glob(f'takes/{n}_{T[n]["who"]}_n[pq]*.wav') + glob.glob(f'takes/{n}_{T[n]["who"]}_sp*.wav'))
    return f
def norm(k):       # 読みの見くらべ用（のばす音・小さい字・助詞のちがいを消す）
    k = re.sub(r'[^ぁ-んー]', '', k); k = re.sub(r'ー+|[ぁぃぅぇぉっ]', '', k).translate(str.maketrans('はをへゎ', 'わおえわ')); D = dict(zip('おこそとのほもよろごぞどぼぽょ', 'う' * 15)); o = ''
    for c in k:
        if o and (c == o[-1] and c in 'あいうえお' or c == 'う' and (o[-1] in D or o[-1] in 'うくすつぬふむゆるぐずづぶぷゅ') or c in 'おあいえ' and o[-1] in {'お': 'おこそとのほもよろごぞどぼぽょ', 'あ': 'あかさたなまやらわがざだばぱゃ', 'い': '', 'え': 'えけせてねめれげぜでべぺ'}[c]): continue
        o += c
    return o
YOMI = {l.split('|')[0]: l.split('|')[1] for l in open('../film/edit.py').read().replace('27|しかし|','99|しかしくるまがたくさんならべばそれわもうじゅうたいです|').split('CUES = """')[1].split('"""')[0].strip().splitlines()}
def beats(k): return len(re.sub(r'[^ァ-ヴー]', '', re.sub('[ァィゥェォャュョ]', '', k)))
def one(f):
    n = os.path.basename(f).split('_')[0]
    try:
        y = load(f); x = tight(y, .02) if tight.__code__.co_argcount > 1 else tight(y); p, c, r, _ = score(tight(y), n); return n, f, round(p, 2), round(c, 2), round(beats(KANA[n]) / (len(x) / R), 1), round(len(x) / R, 2)
    except Exception as e: return n, f, -9, -9, 99, 0
wav = lambda f: {"inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(open(f, 'rb').read()).decode()}}
def hear(a):
    n, f, *_ = a; q = [{"text": f"セリフ「{T[n]['text']}」のつもりの録音です。標準語（東京）の話者として、とても厳しく聞いてください。"}, wav(f), {"text": 'JSONだけで：{"kana":"聞こえたとおりのひらがな（推測で直さない）","acc":0-10（単語アクセントとイントネーションの自然さ）,"clear":0-10（一音ずつはっきり聞き取れるか。早口や、つぶれた音は減点）,"nat":0-10（人の声としての自然さ）,"emo":0-10,"bad":"おかしい所があれば短く"}'}]
    r = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent", data=json.dumps({"contents": [{"parts": q}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    for _ in range(3):
        try: d = json.loads(json.load(urllib.request.urlopen(r, timeout=30))["candidates"][0]["content"]["parts"][0]["text"]); return a, (d[0] if isinstance(d, list) else d)
        except Exception as e: y = str(e)[:50]
    return a, dict(kana='ERR ' + y, acc=0, clear=0, nat=0, emo=0)
if __name__ == '__main__':
    N = sys.argv[1:] or sorted(KANA); from accfix import reference; [reference(n) for n in N]; F = [f for n in N for f in pool(n)]
    with ProcessPoolExecutor(4) as ex: S = list(ex.map(one, F, chunksize=4))
    fit = lambda s: s[2] + s[3] - .5 * max(0, s[4] - 7.2) - .3 * max(0, 4.0 - s[4]); top = [a for n in N for a in sorted([s for s in S if s[0] == n], key=lambda s: -fit(s))[:5]]
    with ThreadPoolExecutor(16) as ex: H = list(ex.map(hear, top))
    s2 = json.load(open('s2.json')) if len(sys.argv) > 1 and os.path.exists('s2.json') else {}; J = json.load(open('sel2.json')) if len(sys.argv) > 1 and os.path.exists('sel2.json') else {}
    for n in N:
        WEAK = globals().setdefault('WEAK', []); O = sorted([(fit(a) - (0 if norm(d.get('kana') or '') == norm(YOMI[n.lstrip('0')]) else 1.5) + .35 * (float(d.get('acc') or 0) + float(d.get('clear') or 0)) + .15 * float(d.get('nat') or 0), a, d) for a, d in H if a[0] == n], key=lambda o: -o[0])
        if not O: print(n, T[n]['text'], 'まだ'); continue
        b = O[0][2]; (float(b.get('acc') or 0) < 8 or float(b.get('clear') or 0) < 8 or norm(b.get('kana') or '') != norm(YOMI[n.lstrip('0')])) and WEAK.append(n); s2[n] = O[0][1][1].split('_')[-1][:-4]; J[n] = [[o[1][1].split('_')[-1][:-4], *o[1][2:], o[2]] for o in O]; print(n, T[n]['text'])
        for q, a, d in O[:3]: print(f"   {a[1].split('_')[-1][:-4]} 高低{a[2]:+.2f}/{a[3]:+.2f} 速さ{a[4]} {a[5]}s | {d.get('kana')} | {d.get('acc')} {d.get('clear')} {d.get('nat')} {str(d.get('bad') or '')[:46]}")
    json.dump(J, open('sel2.json', 'w'), ensure_ascii=False, indent=1); json.dump(s2, open('s2.json', 'w'), indent=0)
    print('弱い', *globals().get('WEAK', []))
