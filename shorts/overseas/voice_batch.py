"""Paws & Plans の声づくりに「まとめて読ませる」部分だけを足す。

今までの仕組み（`doghouse/voice.py`）は置きかえない。
`vo.record(a, b, take)` は段落ごとに Gemini TTS を 1 回よぶ（1 話で 9 回以上）。
`prefill(vo, breaks)` は、その前に、まだ WAV がない段落を最大 12 個まとめて 1 回で読ませ、
段落の間の無音で切り分けて、`vo.record` が使うのと同じファイル名で置く。
`vo.record` は WAV を見つけるので TTS をよばず、いつもの書き起こしの確かめだけをする。

流れ（スキル gemini-tts-batch と同じ。切り方だけ、英語用に強くしてある）:
  12 個ずつまとめる → 切る（まず語の時刻合わせで段落の境目を見つける。だめなら無音で切る）
  → 全体を 1 回書き起こして確かめる → 失敗は半分に分けて作り直す
  （1 個まで分かれたら、今までと同じ「本文だけを渡す」1 回のよび出しになる）
  → 切り分けた段落を 1 つずつ書き起こして確かめ、ずれた段落は消す（vo.record が 1 個で作り直す）

使い方（各話の record.py で、今までの録音の前に 1 行）:
    import voice as vo
    sys.path.insert(0, str(HERE.parent))     # shorts/overseas
    import voice_batch
    voice_batch.prefill(vo, BREAKS)          # take 0 をまとめて作る（vo.align は各話の align にしておく）
    ... 今までどおり vo.record(a, b, take) ...

- まとめる数は環境変数 TTS_BATCH（なければ 12）。TTS_BATCH=1 なら何もしない（今までどおり）。
- 1 日の上限（429 per_day）に当たると、`tts_gemini._request` が SystemExit で止める。作れた分は残る。
  上限の日にくり返し実行しない。
- API キーは環境変数 GEMINI_API_KEY。値は表示しない。
"""

import difflib
import hashlib
import importlib.util
import itertools
import os
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "gemini_tts_batch",
    ROOT / ".claude/skills/gemini-tts-batch/scripts/gemini_tts_batch.py",
)
skill = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(skill)

HEAD = (
    "# AUDIO PROFILE\n"
    "A warm, friendly American narrator for a short animated how-to video about pets.\n"
    "### DIRECTOR'S NOTES\n"
    "Style: natural, light storytelling. The same voice and pace from the first line to the last.\n"
    "Pacing: each line of the transcript is one paragraph. After every line, stop and stay "
    "completely silent for two full seconds before the next line. Inside a line, never pause "
    "for longer than half a second.\n"
    "Speak only the words under TRANSCRIPT, each line exactly once, in order. "
    "Never speak the profile or the notes.\n"
    "#### TRANSCRIPT\n"
)


def path_for(vo, a, b, take=0):
    """`vo.record` と同じ名前。台本か声の設定が変われば名前も変わる。"""
    text = " ".join(l["text"] for l in vo.LINES[a:b])
    key = hashlib.sha1((text + str(vo.TC)).encode()).hexdigest()[:7]
    return vo.WORK / f"{a:02}-{b - 1:02}_{key}_{take}.wav", text


def _seconds(pcm, rate):
    return len(pcm) / 2 / rate


def _plausible(pcm, rate, text, words):
    """語の数にくらべて短すぎ・長すぎる音を弾く（ふつうは 1 語 0.3〜0.45 秒）。"""
    n = len(words(text))
    return n * 0.18 <= _seconds(pcm, rate) <= n * 0.9 + 2.5


def _whole_ok(vo, pcm, rate, texts, tag, words):
    """まとまり全体を 1 回だけ書き起こし、台本とくらべる（指示文を読んだ・段落を落とした、を弾く）。"""
    tmp = vo.WORK / f"batch_{tag}.wav"
    skill._write(str(tmp), pcm, rate)
    try:
        heard = vo.hear(tmp)
    except Exception as err:  # 書き起こしが落ちても、あとで vo.record が段落ごとに確かめる
        print("  whole transcript failed, keeping the split:", str(err)[:80], flush=True)
        return True
    tmp.with_suffix(".txt").write_text(heard)
    a, b = words(" ".join(texts)), words(heard)
    changed = sum(
        max(j - i, l - k)
        for op, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
        if op != "equal"
    )
    ok = changed <= max(4, len(a) // 12)
    spoken_notes = {"transcript", "director's", "profile", "narrator"} - set(a)
    if spoken_notes & set(b):
        print("  the notes were read aloud", flush=True)
        ok = False
    if not ok:
        print(f"  whole transcript differs by {changed} of {len(a)} words", flush=True)
    return ok


def cut_by_words(vo, pcm, rate, texts, words):
    """語の時刻合わせ（各話の `vo.align`、PocketSphinx）で段落の境目を見つけて切る。

    無音の長さにたよらない。モデルが「2 秒あける」を守らなくても切れる。
    合わせられなければ None（読んだ語が台本とちがう、など）。
    """
    import numpy as np

    x = np.frombuffer(pcm, "<i2") / 32768
    counts = [len(words(t)) for t in texts]
    try:
        marks = vo.align(x, words(" ".join(texts)))
    except Exception as err:  # 合わなければ assert で落ちる
        print("  word alignment failed:", str(err)[:80] or type(err).__name__, flush=True)
        return None
    win = rate // 100
    frames = len(x) // win
    rms = np.sqrt((x[: frames * win].reshape(frames, win) ** 2).mean(1))
    cuts, n = [], 0
    for k in counts[:-1]:
        n += k
        lo, hi = marks[n - 1][2], marks[n][1]  # 前の段落の最後の語の終わり 〜 次の段落の最初の語の始まり
        if hi - lo < 12:  # 0.12 秒より短いすき間では、声を切ってしまう
            print(f"  gap too short after '{marks[n - 1][0]}' ({(hi - lo) / 100:.2f}s)", flush=True)
            return None
        mid = lo + int(np.argmin(rms[lo:hi]))  # すき間の中で、いちばん静かな所
        cuts.append(mid * win)
    bounds = [0] + cuts + [len(x)]
    return [pcm[bounds[i] * 2 : bounds[i + 1] * 2] for i in range(len(texts))]


def _group(vo, grp, words, depth=0):
    """grp: [(path, text)]。まとめて読ませ、切り分けて確かめる。だめなら半分に分ける。"""
    pad = "  " * depth
    texts = [t for _, t in grp]
    if len(grp) == 1:
        # 今までと同じ：本文だけを渡す。確かめは vo.record にまかせる。
        print(f"{pad}1 paragraph alone: {grp[0][0].name}", flush=True)
        pcm, rate = vo._tts(vo.TC, texts[0])
        assert rate == vo.RATE
        vo._write(str(grp[0][0]), pcm, rate)
        return 1
    print(f"{pad}{len(grp)} paragraphs in one call: {grp[0][0].name} … {grp[-1][0].name}", flush=True)
    pcm, rate = vo._tts(vo.TC, HEAD + "\n".join(texts))
    assert rate == vo.RATE
    how = "word alignment"
    parts = cut_by_words(vo, pcm, rate, texts, words)
    if parts is None:
        how = "silences"
        parts = skill.split_longest(pcm, rate, texts)
    why = None
    if parts is None:
        why = "could not cut the take into paragraphs"
    elif not all(_plausible(p, rate, t, words) for p, t in zip(parts, texts)):
        why = "a part is too short or too long for its text"
    elif not _whole_ok(vo, pcm, rate, texts, grp[0][0].stem, words):
        why = "the whole transcript does not match"
    if why is None:
        kept = finish(vo, parts, rate, grp, pad)
        print(f"{pad}  cut by {how}, kept {kept} of {len(grp)}", flush=True)
        return 1
    print(f"{pad}  failed ({why}) → halves", flush=True)
    h = len(grp) // 2
    return 1 + _group(vo, grp[:h], words, depth + 1) + _group(vo, grp[h:], words, depth + 1)


def finish(vo, parts, rate, grp, pad=""):
    """切り分けた段落を置き、1 つずつ書き起こして台本と同じか確かめる（vo.record と同じ確かめ）。

    合えば書き起こしを残す（vo.record はそれを使い、TTS も書き起こしもよばない）。
    ずれた段落は rejected_ を付けてよけ、vo.record が今までどおり 1 個で作り直す。
    """
    kept = 0
    for p, (path, text) in zip(parts, grp):
        vo._write(str(path), skill.trim(p, rate, keep=0.12), rate)
        try:
            heard = vo.hear(path)
        except Exception as err:
            print(f"{pad}  could not transcribe {path.name}: {str(err)[:60]}", flush=True)
            continue
        diff = vo.check(text, heard)
        if diff:
            print(f"{pad}  {path.name}: differs from the script {diff[:2]} → left for a single take", flush=True)
            path.rename(path.with_name("rejected_" + path.name))
        else:
            path.with_suffix(".txt").write_text(heard)
            kept += 1
    return kept


def prefill(vo, breaks, take=0, batch=None, words=None):
    """まだ WAV がない段落を、まとめて作って置く。よんだ TTS の回数を返す。"""
    if words is None:
        from script import words
    batch = int(os.environ.get("TTS_BATCH") or batch or 12)
    todo = []
    for a, b in itertools.pairwise(breaks):
        path, text = path_for(vo, a, b, take)
        if not path.exists():
            todo.append((path, text))
    if batch <= 1 or len(todo) <= 1:
        return 0
    k = -(-len(todo) // batch)
    size = -(-len(todo) // k)  # まとまりの大きさをそろえる（13 個なら 7 + 6）
    print(f"voice_batch: {len(todo)} paragraphs, about {k} TTS call(s) ({vo.TC['model']})", flush=True)
    calls = 0
    for j in range(0, len(todo), size):
        calls += _group(vo, todo[j : j + size], words)
    print(f"voice_batch: done, {calls} TTS call(s)", flush=True)
    return calls


def seconds_of(path):
    with wave.open(str(path)) as f:
        return f.getnframes() / f.getframerate()
