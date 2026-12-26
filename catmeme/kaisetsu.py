"""ニュース解説の猫ミーム（横動画 1920x1080）。12/24 ユーザー指定：ニャースインフォの6本と似た構図（分析は research/nyasinfo_20261224.md）。
12/24 ユーザー指定（参考の画面5枚）：ドアップ＋集中線＋筆文字の強調（pop）／実写の写真（photo）／物を役にして3匹（大きさつきの猫）／
国旗の吹き出し（flag・bubble）／総括＝前の場面を小さく見せて下にまとめの一文（recap）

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
from PIL import Image, ImageDraw, ImageFont

import dopa as D
import income_short as I
import render as R
import story_style as T

W, H, FPS = D.W, D.H, D.FPS
CAT_H = 700   # 12/24 参考との比較：猫を大きく・左右に固定
CAPS = {"white": ((255, 255, 255), (0, 0, 0)), "yellow": ((255, 225, 0), (0, 0, 0)), "red": ((230, 20, 20), (255, 255, 255))}
_C = {}
SCALE = {}   # 素材ごとの大きさの調整（体が細い・小さく写る素材を大きく）。台本で決める


def K(bg, cats, spk, text, se=(), fx=None, dur=None, col="white", place=None, pic=None, note=None, **kw):
    """1コマ。cats＝[(役名, 素材, x[, 左右反転[, 大きさ]])]。bg=None は黒い画面。
    kw：pop＝強調の色／bubble＝True で pic を吹き出しとして真ん中に／photo＝True で pic を実写の写真として大きく／recap＝総括で小さく見せる前のコマ"""
    n = len(text.replace("\n", "").replace("[[", "").replace("]]", ""))
    return dict(bg=bg, cats=list(cats), spk=spk, text=text, se=list(se), fx=set(fx or ()), dur=dur or max(1.4, min(3.4, 0.75 + 0.095 * n)),
                col=col, place=place, pic=pic, note=note, **kw)


def card(text, se=(), dur=None, col="white", fx=None):
    return K(None, [], None, text, se, fx, dur, col)


def _np(key, make):
    if key not in _C:
        _C[key] = R.to_np(make())
    return _C[key]


# ---------------- 文字 ----------------
BRUSH = os.path.join(D.HERE, "fonts", "ReggaeOne-Regular.ttf")   # 強調の筆文字（参考の「80兆円って何買うの!?」の形）
HI = (255, 225, 0)
_F, _CMAP = {}, []


def _font(size, brush=False):
    if (size, brush) not in _F:
        _F[(size, brush)] = ImageFont.truetype(BRUSH, size) if brush else T.font(size)
    return _F[(size, brush)]


def _has(text):
    """筆文字のフォントに全部の字があるか（ない字があれば、ふつうの太字で出す）。ない字は「字がない時の印」と同じ形になるので、それで見分ける"""
    f = _font(60, True)
    if not _CMAP:
        _CMAP.append(bytes(f.getmask("\uffff")))
    return all(bytes(f.getmask(c)) != _CMAP[0] for c in set(text) if c not in "\n[] 　")


def text2(text, size, fill, st, st_col, brush=False, max_w=W - 90, hi=HI):
    """字幕。[[…]] の中は黄色（参考の「政府は[[60兆円規模]]で」の形）。max_w をこえたら小さくする。"""
    brush = brush and _has(text)
    rows = []
    for ln in text.split("\n"):
        seg, on = [], False
        for k, part in enumerate(ln.replace("]]", "[[").split("[[")):
            if part:
                seg.append((part, k % 2 == 1))
        rows.append(seg)
    while True:
        f = _font(size, brush)
        ws = [sum(f.getlength(t) for t, _ in seg) for seg in rows]
        if max(ws) + 2 * st <= max_w or size <= 30:
            break
        size, st = int(size * 0.94), max(6, int(st * 0.94))
    lh = int(size * (1.12 if brush else 1.22))
    im = Image.new("RGBA", (int(max(ws)) + 2 * st + 8, lh * len(rows) + 2 * st + int(size * 0.2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for pas in (0, 1):   # 先にふち、あとから中の色（となりの字のふちが重ならない）
        for r, seg in enumerate(rows):
            x = (im.width - ws[r]) / 2
            for t, h in seg:
                if pas == 0:
                    d.text((x, st + r * lh), t, font=f, fill=st_col, stroke_width=st, stroke_fill=st_col)
                else:
                    d.text((x, st + r * lh), t, font=f, fill=hi if h and fill != hi else fill)
                x += f.getlength(t)
    return im.crop(im.getbbox())


def caption(text, size, col, max_w=W - 90, brush=False):
    f, s = CAPS[col]
    st = max(8, size // 7)

    def make():
        t = text2(text, size, f, st, s, brush, max_w - 24)
        if col != "red":
            return t
        # 赤い字（白ふち）は明るい背景や集中線の上で読みにくいので、外に黒いふちを足す
        o = Image.new("RGBA", (t.width + 36, t.height + 36), (0, 0, 0, 0))
        a = np.asarray(t)[..., 3]
        m = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))
        pad = np.zeros((o.height, o.width), np.uint8)
        pad[18:18 + t.height, 18:18 + t.width] = m
        pad = cv2.dilate(pad, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        o.putalpha(Image.fromarray(pad))
        o.alpha_composite(t, (18, 18))
        return o
    return _np(("cap", text, size, col, brush), make)


def tag(role):
    def make():
        t = T.text_img(role, 88, fill=(0, 0, 0), stroke=0)   # 参考の役名札は大きい（54 → 70 → 88）
        b = Image.new("RGBA", (t.width + 56, t.height + 26), (255, 255, 255, 255))
        ImageDraw.Draw(b).rectangle((0, 0, b.width - 1, b.height - 1), outline=(0, 0, 0, 255), width=5)
        b.alpha_composite(t, (28, 13))
        return b
    return _np(("tag", role), make)


def label(text):
    return _np(("lab", text), lambda: T.text_img(text, 42, fill=(255, 255, 255), stroke=6, stroke_col=(0, 0, 0)))


def clampx(x, w):
    return min(max(x, w / 2 + 24), W - w / 2 - 24)


# ---------------- 絵の部品 ----------------
FLAG = {"kr": "\U0001F1F0\U0001F1F7", "jp": "\U0001F1EF\U0001F1F5", "us": "\U0001F1FA\U0001F1F8", "gb": "\U0001F1EC\U0001F1E7", "it": "\U0001F1EE\U0001F1F9", "plane": "\u2708\ufe0f"}


def flag(code, w=420):
    """国旗（絵文字フォント Noto Color Emoji の旗をそのまま使う。自分では描かない）"""
    f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    im = Image.new("RGBA", (170, 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12, 8), FLAG[code], font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


def bubble(inner, tail="r"):
    """白い吹き出し（黒い太いふち）。参考の「国旗を吹き出しで見せる」形。tail＝しっぽの向き（話す猫の側）"""
    w, h = inner.width + 110, inner.height + 90
    im = Image.new("RGBA", (w + 20, h + 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tx = w * (0.74 if tail == "r" else 0.26)
    for grow, col in ((10, (0, 0, 0, 255)), (0, (255, 255, 255, 255))):
        d.rounded_rectangle((10 - grow, 10 - grow, 10 + w + grow, 10 + h + grow), 46 + grow, fill=col)
        d.polygon([(tx - 46 - grow, h), (tx + 46 + grow, h), (tx + (40 if tail == "r" else -40), h + 70 + grow * 1.6)], fill=col)
    im.alpha_composite(inner, (10 + 55, 10 + 45))
    return im


POP = {"purple": (150, 30, 200), "red": (215, 35, 45), "blue": (35, 90, 215), "orange": (240, 140, 0), "green": (30, 150, 80)}


def pop_bg(color, k):
    """強調の背景：色の地＋水玉＋黒い集中線（参考の1枚目の形）。k で線を少し変えてチラチラさせる"""
    key = ("pop", color, k)
    if key not in _C:
        c = np.array(POP[color][::-1], np.float32) / 255
        im = np.empty((H, W, 3), np.float32)
        im[:] = c
        dots = np.zeros((H, W), np.float32)
        for j, y in enumerate(range(20, H + 40, 46)):
            for x in range(-20 + (23 if j % 2 else 0), W + 40, 46):
                cv2.circle(dots, (x, y), 12, 1.0, -1, cv2.LINE_AA)
        im = im * (1 - dots[..., None] * 0.5) + dots[..., None] * 0.5
        rng = np.random.default_rng(40 + k)
        ov = np.zeros((H, W), np.float32)
        cx, cy, far = W / 2, H / 2, math.hypot(W, H)
        for i in range(150):
            a = 2 * math.pi * (i + rng.uniform(-0.4, 0.4)) / 150
            r0 = rng.uniform(0.62, 0.95)
            half = rng.uniform(0.006, 0.016)
            p0 = (cx + math.cos(a) * W / 2 * r0, cy + math.sin(a) * H / 2 * r0 * 1.15)
            pts = np.array([p0, (cx + math.cos(a - half) * far, cy + math.sin(a - half) * far), (cx + math.cos(a + half) * far, cy + math.sin(a + half) * far)], np.int32)
            cv2.fillConvexPoly(ov, pts, 1.0, cv2.LINE_AA)
        _C[key] = im * (1 - ov[..., None] * 0.92)
    return _C[key]


def _pic(b):
    return _np(("pic", id(b["pic"])), lambda: b["pic"])


def frame(b, t, rng):
    fx = b["fx"]
    if b.get("recap") is not None:   # 総括：前の場面を小さく見せて、下にまとめの一文（参考の形）
        out = np.zeros((H, W, 3), np.float32)
        src = b["recap"]
        small = cv2.resize(frame(src, 0.5 + (t % max(0.6, src["dur"] - 0.6)), rng), None, fx=0.72, fy=0.72, interpolation=cv2.INTER_AREA)
        x0 = (W - small.shape[1]) // 2
        out[18:18 + small.shape[0], x0:x0 + small.shape[1]] = small
        c = caption(b["text"], 84, "white", W - 60)
        D.put_np(out, c, W / 2, (18 + small.shape[0] + H) / 2 + 4, 1.0 if t > 0.1 else 0.8 + 0.2 * t / 0.1)
        return out
    if b["bg"] is None:
        out = np.zeros((H, W, 3), np.float32)
        k = min(1.0, t / 0.18)
        c = caption(b["text"], 150 if "big" in fx else 120, b["col"])
        D.put_np(out, c, W / 2, H / 2, 0.9 + 0.1 * k)
        if "shake" in fx and t < 0.4:
            out = np.roll(out, (int(rng.integers(-16, 17)), int(rng.integers(-22, 23))), (0, 1))
        return out
    cats, spk = b["cats"], b["spk"]
    if "pop" in fx:   # 強調：色の地＋水玉＋集中線、話す猫のドアップ、筆文字
        out = pop_bg(b.get("pop") or "purple", int(t / 0.09) % 3).copy()
        role, name = cats[spk][:2]
        two = "\n" in b["text"]
        img, a = D.cat_frame(name, t, (820 if two else 940) * SCALE.get(name, 1.0) ** 0.5)
        I.over(out, img, a, int(W / 2 - a.shape[1] / 2), H - a.shape[0] + 40)
        D.put_np(out, tag(role), W / 2, H - 66)
        c = caption(b["text"], 160 if two else 210, "white", W - 70, brush=True)
        D.put_np(out, c, W / 2, 50 + c[1].shape[0] / 2, 1.0 if t > 0.12 else 0.6 + 0.4 * t / 0.12)
        z = 1.0 + 0.10 * max(0.0, 1 - t / 0.18) ** 2
        out = D.zoom_img(out, z)
        if t < 0.45:
            out = np.roll(out, (int(rng.integers(-18, 19)), int(rng.integers(-24, 25))), (0, 1))
        return out
    out = D.bg_img(b["bg"]).copy()
    if "dark" in fx:
        out *= 0.4
    if "rays" in fx:
        c, a = D.rays(t)
        out = out * (1 - a) + c * a
    photo = b.get("photo")
    pk = 1.0 if t > 0.12 or "still" in fx else 0.7 + 0.3 * t / 0.12
    if photo:   # 実写の写真：真ん中に大きく、猫は両はしに小さめ（参考の2枚目の形）
        D.put_np(out, _pic(b), W / 2, 410 if b.get("memo") else 440, pk)   # メモは少し上に（下に字幕を出すため）
    elif b["pic"] is not None and not b.get("bubble"):
        D.put_np(out, _pic(b), 1240 if cats else W / 2, 610, pk)
    if "up" in fx and spk is not None:
        role, name = cats[spk][:2]
        img, a = D.cat_frame(name, t, 900, flip=len(cats[spk]) > 3 and cats[spk][3])
        I.over(out, img, a, int(W / 2 - a.shape[1] / 2), H - a.shape[0] + 40)
        D.put_np(out, tag(role), W / 2, H - 66)
        x = W / 2
    else:
        order = sorted(range(len(cats)), key=lambda k: (len(cats[k]) > 4 and cats[k][4] or 1.0))   # 小さい（奥の）猫から描く
        for k in order:
            c = cats[k]
            sc = (c[4] if len(c) > 4 else 1.0) * (0.8 if photo else 1.0)
            hop = 26 * abs(math.sin(min(t, 0.36) / 0.36 * math.pi)) if k == spk else 0   # 話す猫が1回はねる
            img, a = D.cat_frame(c[1], t, CAT_H * SCALE.get(c[1], 1.0) * sc, len(c) > 3 and c[3])
            back = 150 if sc < 0.9 and not photo else 0   # 真ん中の奥の猫は少し上に
            I.over(out, img, a, int(c[2] - a.shape[1] / 2), int(H - a.shape[0] + 14 - hop - back))
        for c in cats:
            sc = c[4] if len(c) > 4 else 1.0
            tg = tag(c[0])
            D.put_np(out, tg, clampx(c[2], tg[1].shape[1]), H - 66 - (170 if sc < 0.9 and not photo else 0))
        x = cats[spk][2] if spk is not None else W / 2
    if b.get("bubble"):
        D.put_np(out, _pic(b), W / 2, 640, pk)
    if b["text"]:
        k2 = 1.0 if t > 0.1 or "still" in fx else 0.7 + 0.3 * t / 0.1   # still＝動画の1コマ目は最初から完成した大きさ
        c = caption(b["text"], 170 if "big" in fx else 126, b["col"])
        hh, ww = c[1].shape[:2]
        if "big" in fx:
            D.put_np(out, c, W / 2, H * 0.44 if not cats else 70 + hh / 2, k2)
        elif photo and b.get("memo"):   # メモを出している間のセリフ：メモの下・2匹の間に小さめに（12/26 ユーザー指定：メモの間もしゃべる）
            c = caption(b["text"], 100, b["col"], 1060)
            D.put_np(out, c, W / 2, 946, k2)
        elif photo:
            D.put_np(out, c, W / 2, 700, k2)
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


def remix(beats, out, bgms):
    """音だけ作り直して、書き出しずみの動画にのせ直す（絵は作り直さない）。SEの大きさ・長さだけを直した時に使う。コマの長さを変えた時は使えない"""
    for b in beats:
        for e in b["se"]:
            if e[1].startswith("cat:") and len(e) > 3 and e[3]:
                b["dur"] = max(b["dur"], e[0] + e[3] + 0.05)
        b["dur"] = round(b["dur"] * FPS) / FPS
    durs = [b["dur"] for b in beats]
    starts = [float(x) for x in np.cumsum([0] + durs[:-1])]
    total = float(sum(durs))
    have = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
    assert abs(have - total) < 0.2, f"動画の長さ（{have:.1f}秒）が台本（{total:.1f}秒）とちがう。全部書き出し直すこと"
    wav = out + ".wav"
    tmp = wav + ".bgm"
    bgm_track(starts, total, bgms).tofile(tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(R.SR), "-ac", "2", "-i", tmp, "-c:a", "pcm_f32le", tmp + ".wav"], check=True)
    D.build_audio(beats, starts, total, tmp + ".wav", 0, wav)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{total}", "-movflags", "+faststart", out + ".new.mp4"], check=True)
    os.replace(out + ".new.mp4", out)
    for p in (wav, tmp, tmp + ".wav"):
        os.remove(p)
    print("-> 音だけ直した", out)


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
