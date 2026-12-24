"""ニュース解説の猫ミーム（横動画 1920x1080）。12/24 ユーザー指定：ニャースインフォの6本と似た構図（分析は research/nyasinfo_20261224.md）。

dopa.py（ドパドパ寸劇）の部品を使い、画面の作りだけ参考に合わせる：
- 猫は左右に大きく・足もとに白い役名札（黒い太字）／字幕は上、話す猫の側に寄せる／左上に場所・日時
- 黒い画面＋白い字（card）で時間を飛ばす／図（pic）は真ん中に出す／BGM は場面ごとに変える
書き出しは4つに分けて同時に進める（render）。
"""
import math
import os
import subprocess
from multiprocessing import Process

import cv2
import numpy as np
from PIL import Image, ImageDraw

import dopa as D
import income_short as I
import render as R
import story_style as T

W, H, FPS = D.W, D.H, D.FPS
CAT_H = 700   # 12/24 参考との比較：猫を大きく・左右に固定
CAPS = {"white": ((255, 255, 255), (0, 0, 0)), "yellow": ((255, 225, 0), (0, 0, 0)), "red": ((230, 20, 20), (255, 255, 255))}
_C = {}
SCALE = {}   # 素材ごとの大きさの調整（体が細い・小さく写る素材を大きく）。台本で決める


def K(bg, cats, spk, text, se=(), fx=None, dur=None, col="white", place=None, pic=None, note=None):
    """1コマ。cats＝[(役名, 素材, x[, 左右反転])]。bg=None は黒い画面。"""
    n = len(text.replace("\n", ""))
    return dict(bg=bg, cats=list(cats), spk=spk, text=text, se=list(se), fx=set(fx or ()), dur=dur or max(1.4, min(3.4, 0.75 + 0.095 * n)),
                col=col, place=place, pic=pic, note=note)


def card(text, se=(), dur=None, col="white", fx=None):
    return K(None, [], None, text, se, fx, dur, col)


def _np(key, make):
    if key not in _C:
        _C[key] = R.to_np(make())
    return _C[key]


def caption(text, size, col, max_w=W - 90):
    f, s = CAPS[col]
    st = max(8, size // 7)   # 参考との比較：ふちを太く

    def make():
        t = T.text_img(text, size, fill=f, stroke=st, stroke_col=s, max_w=max_w - 24)
        if col != "red":
            return t
        # 赤い字（白ふち）は明るい背景や集中線の上で読みにくいので、外に黒いふちを足す（12/24 Fable 分析3周目）
        k = t.height / T.text_img(text, size, fill=f, stroke=st, stroke_col=s).height
        o = T.text_img(text, max(10, int(size * k)), fill=(0, 0, 0), stroke=int((st + 9) * k), stroke_col=(0, 0, 0))
        o.alpha_composite(t, ((o.width - t.width) // 2, (o.height - t.height) // 2))
        return o
    return _np(("cap", text, size, col), make)


def tag(role):
    def make():
        t = T.text_img(role, 70, fill=(0, 0, 0), stroke=0)   # 参考との比較：役名札を大きく（54 → 70）
        b = Image.new("RGBA", (t.width + 48, t.height + 22), (255, 255, 255, 255))
        ImageDraw.Draw(b).rectangle((0, 0, b.width - 1, b.height - 1), outline=(0, 0, 0, 255), width=4)
        b.alpha_composite(t, (24, 11))
        return b
    return _np(("tag", role), make)


def label(text):
    return _np(("lab", text), lambda: T.text_img(text, 42, fill=(255, 255, 255), stroke=6, stroke_col=(0, 0, 0)))


def clampx(x, w):
    return min(max(x, w / 2 + 30), W - w / 2 - 30)


def frame(b, t, rng):
    fx = b["fx"]
    if b["bg"] is None:
        out = np.zeros((H, W, 3), np.float32)
        k = min(1.0, t / 0.18)
        c = caption(b["text"], 150 if "big" in fx else 120, b["col"])
        D.put_np(out, c, W / 2, H / 2, 0.9 + 0.1 * k)
        if "shake" in fx and t < 0.4:
            out = np.roll(out, (int(rng.integers(-16, 17)), int(rng.integers(-22, 23))), (0, 1))
        return out
    out = D.bg_img(b["bg"]).copy()
    if "dark" in fx:
        out *= 0.4
    if "rays" in fx:
        c, a = D.rays(t)
        out = out * (1 - a) + c * a
    cats, spk = b["cats"], b["spk"]
    if b["pic"]:
        D.put_np(out, _np(("pic", id(b["pic"])), lambda: b["pic"]), 1240 if cats else W / 2, 610, 1.0 if t > 0.12 or "still" in fx else 0.7 + 0.3 * t / 0.12)
    if "up" in fx and spk is not None:
        role, name = cats[spk][:2]
        img, a = D.cat_frame(name, t, 900, flip=len(cats[spk]) > 3 and cats[spk][3])
        I.over(out, img, a, int(W / 2 - a.shape[1] / 2), H - a.shape[0] + 40)
        D.put_np(out, tag(role), W / 2, H - 58)
        x = W / 2
    else:
        for k, c in enumerate(cats):
            hop = 26 * abs(math.sin(min(t, 0.36) / 0.36 * math.pi)) if k == spk else 0   # 話す猫が1回はねる
            img, a = D.cat_frame(c[1], t, CAT_H * SCALE.get(c[1], 1.0), len(c) > 3 and c[3])
            I.over(out, img, a, int(c[2] - a.shape[1] / 2), int(H - a.shape[0] + 14 - hop))
        for c in cats:
            tg = tag(c[0])
            D.put_np(out, tg, clampx(c[2], tg[1].shape[1]), H - 58)
        x = cats[spk][2] if spk is not None else W / 2
    if b["text"]:
        k2 = 1.0 if t > 0.1 or "still" in fx else 0.7 + 0.3 * t / 0.1   # still＝動画の1コマ目は最初から完成した大きさ
        c = caption(b["text"], 170 if "big" in fx else 126, b["col"])
        hh, ww = c[1].shape[:2]
        if "big" in fx:
            D.put_np(out, c, W / 2, H * 0.44 if not cats else 70 + hh / 2, k2)
        else:
            D.put_np(out, c, clampx(x, ww), (96 if b["place"] or b["note"] else 60) + hh / 2, k2)
    if b["place"]:
        p = label(b["place"])
        D.put_np(out, p, 30 + p[1].shape[1] / 2, 40)
    if b["note"]:
        p = label(b["note"])
        D.put_np(out, p, W - 30 - p[1].shape[1] / 2, 40)
    z = 1.0
    if "zoom" in fx:
        z += 0.05 * t / b["dur"]
    if fx & {"rays", "shake", "punch"}:
        z += 0.08 * max(0.0, 1 - t / 0.16) ** 2
    out = D.zoom_img(out, z)
    if "shake" in fx and t < 0.45:
        out = np.roll(out, (int(rng.integers(-16, 17)), int(rng.integers(-22, 23))), (0, 1))
    if "whip" in fx and t < 0.14:
        out = cv2.blur(np.roll(out, int(W * (1 - t / 0.14) ** 2), 1), (61, 1))
    if "flash" in fx and t < 0.14:
        k = 1 - t / 0.14
        out = out * (1 - k) + k
    return out


# ---------------- 音 ----------------
def bgm_track(starts, total, bgms, target=-27.0):
    """bgms＝[(何コマ目から, ファイル, 曲の何秒から, 足す dB)]。曲ごとに大きさをそろえ、変わり目は 0.4 秒でつなぐ。"""
    full = np.zeros((int((total + 1) * R.SR), 2), np.float32)
    for k, (i, f, ss, g) in enumerate(bgms):
        t0 = starts[i]
        t1 = starts[bgms[k + 1][0]] if k + 1 < len(bgms) else total
        if f is None:
            continue
        a = R.load_audio(os.path.join(D.HERE, "bgm", f))
        a = a if a.ndim == 2 else np.stack([a, a], 1)
        a = a[int(ss * R.SR):]
        n = int((t1 - t0) * R.SR)
        a = np.tile(a, (int(n / len(a)) + 1, 1))[:n].copy()
        a *= 10 ** ((target + g - 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)) / 20)
        fo = min(int((1.5 if k + 1 == len(bgms) else 0.4) * R.SR), n // 2)
        a[:int(0.1 * R.SR)] *= np.linspace(0, 1, int(0.1 * R.SR))[:, None]
        a[-fo:] *= np.linspace(1, 0, fo)[:, None]
        i0 = int(t0 * R.SR)
        full[i0:i0 + n] += a
    return full


def _part(beats, starts, f0, f1, path, seed):
    cv2.setNumThreads(1)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-threads", "1", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    rng = np.random.default_rng(seed)
    k = 0
    for f in range(f0, f1):
        t = f / FPS
        while k + 1 < len(beats) and t >= starts[k + 1] - 1e-6:
            k += 1
        p.stdin.write((np.clip(frame(beats[k], t - starts[k], rng), 0, 1) * 255).astype(np.uint8).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit(1)


def run(beats, out, bgms, jobs=4):
    for b in beats:   # 猫の声は終わるまで次へ行かない（12/22 ユーザー指定）
        for e in b["se"]:
            if e[1].startswith("cat:") and len(e) > 3 and e[3]:
                b["dur"] = max(b["dur"], e[0] + e[3] + 0.05)
        b["dur"] = round(b["dur"] * FPS) / FPS
    durs = [b["dur"] for b in beats]
    starts = [float(x) for x in np.cumsum([0] + durs[:-1])]
    total = float(sum(durs))
    print(f"{len(beats)}コマ・{total:.1f}秒", flush=True)
    wav = out + ".wav"
    tmp = wav + ".bgm"
    base = bgm_track(starts, total, bgms)
    base.tofile(tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(R.SR), "-ac", "2", "-i", tmp, "-c:a", "pcm_f32le", tmp + ".wav"], check=True)
    D.build_audio(beats, starts, total, tmp + ".wav", 0, wav)
    n = int(round(total * FPS))
    cuts = [round(s * FPS) for s in starts]
    edges = [0] + [min(cuts, key=lambda c: abs(c - n * j / jobs)) for j in range(1, jobs)] + [n]
    parts = [f"{out}.p{j}.mp4" for j in range(jobs)]
    ps = [Process(target=_part, args=(beats, starts, edges[j], edges[j + 1], parts[j], j)) for j in range(jobs)]
    [p.start() for p in ps]
    [p.join() for p in ps]
    assert all(p.exitcode == 0 for p in ps), "書き出し失敗"
    lst = out + ".txt"
    open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-t", f"{total}", "-movflags", "+faststart", out], check=True)
    for p in parts + [lst, wav, tmp, tmp + ".wav"]:
        os.remove(p)
    print("->", out)


def sheet(beats, out, cols=8):
    """全コマの見本（1枚の絵）。書き出す前の確認用。"""
    from multiprocessing import Pool
    with Pool(4) as p:
        ims = p.map(_thumb, beats)
    h = 180 * ((len(ims) + cols - 1) // cols)
    o = np.zeros((h, 320 * cols, 3), np.uint8)
    for k, im in enumerate(ims):
        o[(k // cols) * 180:(k // cols) * 180 + 180, (k % cols) * 320:(k % cols) * 320 + 320] = im
    cv2.imwrite(out, o)


def _thumb(b):
    cv2.setNumThreads(1)
    return cv2.resize((np.clip(frame(b, min(0.6, b["dur"] / 2), np.random.default_rng(0)), 0, 1) * 255).astype(np.uint8), (320, 180), interpolation=cv2.INTER_AREA)
