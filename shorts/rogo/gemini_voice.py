"""老後の失敗談シリーズ：Gemini TTS で声を作る（API の回数を節約するため、同じ声の文をまとめて読ませて切り分ける）。

- 同じ声の文を台本の順に batch 行ずつまとめ、1回の生成で読ませる
- 文の間の無音で切り分け（../tts_gemini.split_by_pauses）、まとまりごとに1回だけ書き起こして台本と照らす
- うまくいかなければ、そのまとまりを半分に分けて読ませ直す（1行まで）
- 作った声は voice/<key>.wav。文・声・指示が同じなら作り直さない
"""
import difflib, hashlib, json, os, re, sys, wave, io, base64
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tts_gemini as tg  # noqa: E402

ASR = tg.ASR_MODEL


def key(v, say, tone):
    return hashlib.sha1(json.dumps(["gemini", v, say, tone], ensure_ascii=False).encode()).hexdigest()[:12]


def style_of(cfg, who):
    v = cfg["voices"][who]
    return v.get("style", "")


def prompt_for(cfg, who, items):
    """items: [(say, tone)]"""
    st = style_of(cfg, who)
    common = cfg.get("tts_common", "")
    if len(items) == 1:
        say, tone = items[0]
        head = f"{st}\n{common}" + (f"\nこの文の読み方：{tone}" if tone else "")
        return f"{head}\n指示文は読まず、TRANSCRIPT の日本語だけを読み上げること。\n#### TRANSCRIPT\n{say}"
    notes = "\n".join(f"・{i + 1}行目：{t}" for i, (s, t) in enumerate(items) if t)
    head = (f"{st}\n{common}\n" + (f"行ごとの読み方:\n{notes}\n" if notes else "") +
            "TRANSCRIPT は1行が1つの文。行と行の間は、必ず2秒の完全な無音をあけること。行の途中では長い間をあけないこと。\n"
            "この指示文は一切読まず、TRANSCRIPT の日本語だけを、上の行から順番に1回ずつ読み上げること。")
    return head + "\n#### TRANSCRIPT\n" + "\n".join(s for s, _ in items)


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
    r = tg._request(f"models/{ASR}:generateContent", {"contents": [{"parts": [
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
    a, b = tg._norm("".join(says)), tg._norm(heard)
    ok = abs(len(a) - len(b)) <= max(4, len(a) // 8) and difflib.SequenceMatcher(None, a, b).ratio() >= 0.55
    for t in tones:
        for frag in re.split(r"[、。,\s]", t or ""):
            f = tg._norm(frag)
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
    w = np.array([len(tg._norm(t)) + 1 for t in says], float)
    d = np.array([len(trim(p, rate)) / 2 / rate for p in parts])
    r = (d / d.sum()) / (w / w.sum())
    if (r < 0.6).any() or (r > 2.5).any():
        return None
    return parts


def even_rate(parts, rate, says):
    """切り分けた各文の「1文字あたりの秒数」が、まとまりの中で大きくちがわないか。
    ずれて切ると、短すぎる文と長すぎる文が対になって出る（旅ベスト10で13行起きた）。"""
    w = np.array([len(tg._norm(t)) + 1 for t in says], float)
    d = np.array([len(trim(p, rate)) / 2 / rate for p in parts])
    r = (d / w) / np.median(d / w)
    return bool((r > 0.6).all() and (r < 2.5).all())


def gen_group(cfg, who, grp, vdir, depth=0):
    """grp: [(say, tone, out)] を作る。失敗したら半分に分けて作り直す。"""
    v = cfg["voices"][who]
    tc = {"model": cfg.get("tts_model", "gemini-3.8-flash-tts"), "voice": v["gemini"]}
    items = [(s, t) for s, t, _ in grp]
    print(f"{'  ' * depth}[{who}] {len(grp)}行まとめて生成: {grp[0][0][:16]}…", flush=True)
    for attempt in range(2):
        pcm, rate = tg._tts(tc, prompt_for(cfg, who, items))
        says = [s for s, _ in items]
        os.makedirs(os.path.join(vdir, "_raw"), exist_ok=True)
        tg._write(os.path.join(vdir, "_raw", f"{who}_{key(v, says[0], len(says))}.wav"), pcm, rate)
        if len(grp) == 1:
            parts = [pcm] if tg.plausible(pcm, rate, says[0]) else None
        else:
            parts = split_longest(pcm, rate, says) or tg.split_by_pauses(pcm, rate, says)
            if parts is None:
                print(f"{'  ' * depth}  理由: 無音で切り分けられない", flush=True)
            elif not all(tg.plausible(p, rate, s) for p, s in zip(parts, says)):
                print(f"{'  ' * depth}  理由: 長すぎる文がある", flush=True)
                parts = None
            elif len(says) >= 3 and not even_rate(parts, rate, says):
                print(f"{'  ' * depth}  理由: 切れ目がずれている（話す速さが文ごとにばらつく）", flush=True)
                parts = None
        if parts and check_whole(pcm, rate, says, [t for _, t in items]):
            for p, (_, _, out) in zip(parts, grp):
                tg._write(out, trim(p, rate), rate)
            return
        if len(grp) > 1:
            break
        print(f"{'  ' * depth}  作り直します", flush=True)
    if len(grp) == 1:
        tg._write(grp[0][2], trim(pcm, rate), rate)  # 2回だめでも最後のものを使う（あとで聞いて直す）
        print(f"{'  ' * depth}  ※確認が必要: {grp[0][0]}", flush=True)
        return
    h = len(grp) // 2
    print(f"{'  ' * depth}  切り分けに失敗 → 半分ずつ作り直します", flush=True)
    gen_group(cfg, who, grp[:h], vdir, depth + 1)
    gen_group(cfg, who, grp[h:], vdir, depth + 1)


def ensure(cfg, items, vdir, limit_chapters=None):
    """items: 台本順の [(who, say, tone)]。足りない wav を、声ごとにまとめて作る。"""
    os.makedirs(vdir, exist_ok=True)
    batch = int(os.environ.get("TTS_BATCH") or cfg.get("tts_batch", 12))
    todo = {}
    for who, say, tone in items:
        out = os.path.join(vdir, key(cfg["voices"][who], say, tone) + ".wav")
        if os.path.exists(out) or any(o == out for _, _, o in todo.get(who, [])):
            continue
        todo.setdefault(who, []).append((say, tone, out))
    n = sum(len(v) for v in todo.values())
    calls = sum(-(-len(v) // batch) for v in todo.values())
    print(f"作る文 {n} 本 / 生成の回数（目安）{calls} 回", flush=True)
    for who, lst in todo.items():
        k = -(-len(lst) // batch)
        size = -(-len(lst) // k)
        for j in range(0, len(lst), size):
            gen_group(cfg, who, lst[j:j + size], vdir)
