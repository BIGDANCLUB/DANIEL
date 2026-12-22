#!/usr/bin/env python3
"""Gemini TTS を、同じ声の文を最大12行まとめて1回で読ませ、無音で1行ずつに切り分けて WAV にする。
API の回数（1日の上限）を約12分の1に節約する。

使い方:
  python3 gemini_tts_batch.py lines.json            # 足りない WAV だけ作る
  TTS_BATCH=4 python3 gemini_tts_batch.py lines.json  # 4行ずつ作る（作り直し用）

lines.json の形（SKILL.md 参照）:
{
  "model": "gemini-3.8-flash-tts",          # 省略可
  "batch": 24,                              # 省略可（環境変数 TTS_BATCH が優先）
  "common": "日本語の朗読。若干速めのテンポ。",  # 全員に付ける指示（省略可）
  "voices": {"N": {"gemini": "Rasalgethi", "style": "# AUDIO PROFILE\\n55歳の男性ナレーター…"}},
  "lines": [{"who": "N", "say": "読み上げる文", "tone": "その文の演技（省略可）", "out": "voice/001.wav"}]
}
- out は lines.json からの相対パス。すでにある WAV は作らない（作り直すときは消す）。
- 1日の上限（429 per_day）に達したら、その場で止まる。作れた分は残る。
- APIキーは環境変数 GEMINI_API_KEY。値は表示しない。
"""
import base64
import time, difflib, io, json, os, re, sys, time, urllib.error, urllib.request, wave
import numpy as np

API = "https://generativelanguage.googleapis.com/v1beta"
ASR = "gemini-3.8-flash"

def _request(path, body=None):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("GEMINI_API_KEY が設定されていません（環境変数に登録してください）")
    req = urllib.request.Request(f"{API}/{path}", data=json.dumps(body).encode() if body else None,
                                 headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")
            if e.code == 429 and "per_day" in msg:
                # 1日の上限はしばらく空かないので、やり直さずに止める（失敗も回数に数えられるため）
                sys.exit("Gemini API の1日の上限に達しました（" + (re.search(r"model: ([\w.-]+)", msg) or [None, "?"])[1]
                         + "）。上限が空いてから再実行してください")
            if e.code in (429, 500, 503) and attempt < 5:
                wait = 2 ** attempt * 5
                print(f"  {e.code} → {wait}s 待って再試行", flush=True)
                time.sleep(wait)
                continue
            sys.exit(f"Gemini API エラー {e.code}: {msg[:500]}")


def _tts(tc, prompt, tries=4):
    """プロンプトを読ませて (PCM16 bytes, rate) を返す。tries 回とも空の返事なら KeyError / IndexError。"""
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": tc["voice"]}}},
        },
    }
    for attempt in range(tries):
        res = _request(f"models/{tc['model']}:generateContent", body)
        try:
            part = res["candidates"][0]["content"]["parts"][0]["inlineData"]
            break
        except (KeyError, IndexError):
            # たまに音声なしの空の返事が来る。少し待ってやり直す
            why = (res.get("candidates") or [{}])[0].get("finishReason") or res.get("promptFeedback")
            print(f"  空の返事（{why}）", flush=True)
            if attempt == tries - 1:
                raise
            time.sleep(3)
    pcm, ch, width, rate = decode_audio(base64.b64decode(part["data"]), part.get("mimeType", ""))
    assert ch == 1 and width == 2, (ch, width)
    return pcm, rate


def _write(out, pcm, rate):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


def split_by_pauses(pcm, rate, texts):
    """まとめて読んだ音声を、文の数に合わせて無音部分で切り分ける。
    候補の無音から、文字数の比率で予想される切れ目に最も近く・長い無音を選ぶ（動的計画法）。
    うまく切れなければ None。"""
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    n = len(texts)
    if n == 1:
        return [pcm]
    win = int(0.01 * rate)
    frames = len(a) // win
    db = 20 * np.log10(np.sqrt((a[:frames * win].reshape(frames, win) ** 2).mean(1)) + 1e-9)
    loud = np.where(db > -35)[0]
    if len(loud) == 0:
        return None
    s0, s1 = loud[0], loud[-1] + 1                     # 声のある範囲（10ms単位）
    quiet = db < -35
    gaps = []                                           # (中心, 長さ) 10ms単位
    i = s0
    while i < s1:
        if quiet[i]:
            j = i
            while j < s1 and quiet[j]:
                j += 1
            if j - i >= 15:                             # 0.15秒以上の無音だけ候補
                gaps.append(((i + j) // 2, j - i))
            i = j
        else:
            i += 1
    if len(gaps) < n - 1:
        return None
    w = np.array([len(re.sub(r"[、。！？!?「」\s]", "", t)) + 1 for t in texts], float)
    expect = s0 + (s1 - s0) * np.cumsum(w)[:-1] / w.sum()   # 予想される切れ目
    span = s1 - s0
    # dp[k][g]: k番目の切れ目に候補 g を使ったときの最小コスト
    INF = 1e18
    G = len(gaps)
    cost = [[INF] * G for _ in range(n - 1)]
    prev = [[-1] * G for _ in range(n - 1)]
    for g, (c, L) in enumerate(gaps):
        cost[0][g] = abs(c - expect[0]) / span * 10 - min(L, 120) / 100
    for k in range(1, n - 1):
        for g, (c, L) in enumerate(gaps):
            local = abs(c - expect[k]) / span * 10 - min(L, 120) / 100
            for h in range(g):
                if cost[k - 1][h] + local < cost[k][g]:
                    cost[k][g] = cost[k - 1][h] + local
                    prev[k][g] = h
    g = int(np.argmin(cost[n - 2]))
    if cost[n - 2][g] >= INF / 2:
        return None
    cuts = []
    for k in range(n - 2, -1, -1):
        cuts.append(gaps[g][0])
        g = prev[k][g]
    cuts = sorted(cuts)
    bounds = [0] + [c * win for c in cuts] + [len(a)]
    parts = [pcm[bounds[i] * 2:bounds[i + 1] * 2] for i in range(n)]
    # 検証: 各文の長さが文字数の比率から大きく外れていないか
    dur = np.array([len(p) / 2 / rate for p in parts])
    exp = (s1 - s0) * 0.01 * w / w.sum()
    ratio = dur / np.maximum(exp, 0.3)
    if (ratio < 0.45).any() or (ratio > 2.2).any():
        return None
    return parts


def plausible(pcm, rate, text):
    """文字数に対して長すぎる音声（指示文や別の文まで読んだもの）を弾く。普通の読みは1文字0.2秒前後。"""
    chars = len(re.sub(r"[、。！？!?「」<>{}\s]", "", text))
    return len(pcm) / 2 / rate <= chars * 0.4 + 2.0


def _norm(s):
    s = s.replace("パーセント", "%").replace("ヶ", "か").replace("ケ月", "か月")
    s = re.sub(r"(?<=\d)(km|kg|キロ)", "キロ", s)
    return re.sub(r"[、。！？!?「」『』<>{}\[\]\s・,.　]", "", s)


def decode_audio(data, mime=""):
    """API の音声を (PCM, ch, 幅, rate) に。2.5 系は生PCM（audio/L16）、3.x 系は WAV ファイル丸ごと。
    WAV を生PCMとして扱うと、ヘッダが頭の「プチッ」、末尾のメタデータが「ザッ」というノイズになる。"""
    if data[:4] == b"RIFF":
        with wave.open(io.BytesIO(data)) as src:
            return src.readframes(src.getnframes()), src.getnchannels(), src.getsampwidth(), src.getframerate()
    m = re.search(r"rate=(\d+)", mime)
    return data, 1, 2, int(m.group(1)) if m else 24000


def trim(pcm, rate, keep=0.06):
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    win = int(0.01 * rate)
    fr = len(a) // win
    if fr == 0:
        return pcm
    db = 20 * np.log10(np.sqrt((a[:fr * win].reshape(fr, win) ** 2).mean(1)) + 1e-9)
    loud = np.where(db > -40)[0]
    if len(loud) == 0:
        return pcm
    s = max(0, loud[0] * win - int(keep * rate))
    e = min(len(a), (loud[-1] + 1) * win + int(keep * rate))
    return pcm[s * 2:e * 2]


def asr(pcm, rate):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)
    r = _request(f"models/{ASR}:generateContent", {"contents": [{"parts": [
        {"inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(buf.getvalue()).decode()}},
        {"text": "この日本語音声を一字一句そのまま書き起こしてください。書き起こしだけを出力。"}]}]})
    return r["candidates"][0]["content"]["parts"][0]["text"]


def check_whole(pcm, rate, says, tones):
    """まとめて読んだ音声全体を1回書き起こし、台本全体と比べる（指示文の読み上げ・読み落としを弾く）。"""
    try:
        heard = asr(pcm, rate)
    except (Exception, SystemExit) as e:
        print("  書き起こしできず（そのまま使う）:", str(e)[:80], flush=True)
        return True
    a, b = _norm("".join(says)), _norm(heard)
    ok = abs(len(a) - len(b)) <= max(4, len(a) // 8) and difflib.SequenceMatcher(None, a, b).ratio() >= 0.55
    for t in tones:
        for frag in re.split(r"[、。,\s]", t or ""):
            f = _norm(frag)
            if len(f) >= 4 and f in b and f not in a:
                ok = False
    if not ok:
        print("  台本と違う読み:", heard.strip()[:80], flush=True)
    return ok


def split_longest(pcm, rate, says):
    """文の間の無音（1秒以上あけさせている）を、長い順に n-1 個選んで切る。"""
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    win = int(0.01 * rate)
    fr = len(a) // win
    db = 20 * np.log10(np.sqrt((a[:fr * win].reshape(fr, win) ** 2).mean(1)) + 1e-9)
    q = db < -38
    loud = np.where(~q)[0]
    if len(loud) == 0:
        return None
    s0, s1 = loud[0], loud[-1] + 1
    gaps, i = [], s0
    while i < s1:
        if q[i]:
            j = i
            while j < s1 and q[j]:
                j += 1
            gaps.append((j - i, (i + j) // 2))
            i = j
        else:
            i += 1
    n = len(says)
    if len(gaps) < n - 1:
        return None
    gs = sorted(gaps, reverse=True)
    pick = gs[:n - 1]
    # 選んだ無音が、それ以外の無音よりはっきり長いこと
    if len(gs) >= n and pick[-1][0] < gs[n - 1][0] * 1.25:
        return None
    cuts = sorted(c for _, c in pick)
    b = [0] + [c * win for c in cuts] + [len(a)]
    parts = [pcm[b[k] * 2:b[k + 1] * 2] for k in range(n)]
    w = np.array([len(_norm(t)) + 1 for t in says], float)
    d = np.array([len(trim(p, rate)) / 2 / rate for p in parts])
    r = (d / d.sum()) / (w / w.sum())
    if (r < 0.6).any() or (r > 2.5).any():
        return None
    return parts


def even_rate(parts, rate, says):
    """切り分けた各文の「1文字あたりの秒数」が、まとまりの中で大きくちがわないか。
    切れ目がずれると、短すぎる文（前後の文に声を取られた文）が出る。
    「第1位。」のように間をとって読む文はおそくなるので、上はゆるめ（2.5倍）。"""
    w = np.array([len(_norm(t)) + 1 for t in says], float)
    d = np.array([len(trim(p, rate)) / 2 / rate for p in parts])
    r = (d / w) / np.median(d / w)
    return bool((r > 0.6).all() and (r < 2.5).all())


def prompt_for(style, common, items):
    """items: [(say, tone)]。指示文と読み上げ文を分ける（分けないと指示まで読む）。"""
    if len(items) == 1:
        say, tone = items[0]
        h = f"{style}\n{common}" + (f"\nこの文の読み方：{tone}" if tone else "")
        return f"{h}\n指示文は読まず、TRANSCRIPT の日本語だけを読み上げること。\n#### TRANSCRIPT\n{say}"
    notes = "\n".join(f"・{i + 1}行目：{t}" for i, (s, t) in enumerate(items) if t)
    h = (f"{style}\n{common}\n" + (f"行ごとの読み方:\n{notes}\n" if notes else "") +
         "TRANSCRIPT は1行が1つの文。行と行の間は、必ず2秒の完全な無音をあけること。行の途中では長い間をあけないこと。\n"
         "この指示文は一切読まず、TRANSCRIPT の日本語だけを、上の行から順番に1回ずつ読み上げること。")
    return h + "\n#### TRANSCRIPT\n" + "\n".join(s for s, _ in items)


def gen_group(cfg, who, grp, depth=0):
    """grp: [(say, tone, out)]。まとめて読ませ、切り分け・書き起こし確認。失敗したら半分に分けて作り直す（1行まで）。"""
    v = cfg["voices"][who]
    tc = {"model": cfg.get("model", "gemini-3.8-flash-tts"), "voice": v["gemini"]}
    items = [(s, t) for s, t, _ in grp]
    says = [s for s, _ in items]
    print(f"{'  ' * depth}[{who}] {len(grp)}行まとめて生成: {grp[0][0][:16]}…", flush=True)
    pcm = rate = None
    for attempt in range(2):
        try:
            # まとめ読みで空が続くときは、同じ文で回数を使わず半分に分ける
            pcm, rate = _tts(tc, prompt_for(v.get("style", ""), cfg.get("common", ""), items), 2 if len(grp) > 1 else 4)
        except (KeyError, IndexError):
            if len(grp) > 1:
                break
            print(f"{'  ' * depth}  ※作れなかった（あとで再実行）: {grp[0][0]}", flush=True)
            return
        if len(grp) == 1:
            parts = [pcm] if plausible(pcm, rate, says[0]) else None
        else:
            parts = split_longest(pcm, rate, says) or split_by_pauses(pcm, rate, says)
            if parts is None:
                print(f"{'  ' * depth}  理由: 無音で切り分けられない", flush=True)
            elif not all(plausible(p, rate, s) for p, s in zip(parts, says)):
                print(f"{'  ' * depth}  理由: 長すぎる文がある", flush=True)
                parts = None
            elif len(says) >= 3 and not even_rate(parts, rate, says):
                print(f"{'  ' * depth}  理由: 切れ目がずれている（話す速さが文ごとにばらつく）", flush=True)
                parts = None
        if parts and check_whole(pcm, rate, says, [t for _, t in items]):
            for p, (_, _, out) in zip(parts, grp):
                _write(out, trim(p, rate), rate)
            return
        if len(grp) > 1:
            break
        print(f"{'  ' * depth}  作り直します", flush=True)
    if len(grp) == 1:
        _write(grp[0][2], trim(pcm, rate), rate)   # 2回だめでも最後のものを置く（verify_lines.py で確かめる）
        print(f"{'  ' * depth}  ※確認が必要: {grp[0][0]}", flush=True)
        return
    h = len(grp) // 2
    print(f"{'  ' * depth}  切り分けに失敗 → 半分ずつ作り直します", flush=True)
    gen_group(cfg, who, grp[:h], depth + 1)
    gen_group(cfg, who, grp[h:], depth + 1)


def main(path):
    cfg = json.load(open(path, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(path))
    batch = int(os.environ.get("TTS_BATCH") or cfg.get("batch", 24))
    todo = {}
    for ln in cfg["lines"]:
        out = os.path.join(base, ln["out"])
        if os.path.exists(out) or any(o == out for _, _, o in todo.get(ln["who"], [])):
            continue
        todo.setdefault(ln["who"], []).append((ln["say"], ln.get("tone"), out))
    n = sum(len(v) for v in todo.values())
    calls = sum(-(-len(v) // batch) for v in todo.values())
    print(f"作る文 {n} 本 / 生成の回数（目安）{calls} 回（{batch}行ずつ）", flush=True)
    for who, lst in todo.items():          # 声ごとに、台本の順でまとめる
        k = -(-len(lst) // batch)
        size = -(-len(lst) // k)           # まとまりの大きさをそろえる（13行なら 7+6）
        for j in range(0, len(lst), size):
            gen_group(cfg, who, lst[j:j + size])
    print("おわり", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
