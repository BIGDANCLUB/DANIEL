"""ドパドパ寸劇（12/21 ユーザー指定・横動画 1920x1080）。自堕落シリーズとは別の長尺の作り。

- 登場人物はみんな猫ミーム。語りなし、猫のセリフの字幕だけで寸劇をする
- 無音をとにかく削る：1コマ 1〜2.5秒、場面転換とSE だらけ。コナン連打・SE の連打（ペルソナのパリーン→パリパリパリパリーン）
- 背景はこれまでの画像

1コマ（beat）の書き方：
  beat(背景, [(役名, 猫ミーム, x), ...], 話す人の番号, "セリフ", se=[...], fx={...}, dur=秒, col="white"/"yellow"/"red")
  fx：punch（頭でグッと寄る・既定）zoom（ゆっくり寄る）shake（揺れる）rays（集中線）hype（まわりが色で点滅）
      flash（頭で白く光る）whip（横からシュッと入る）up（話す猫のドアップ）big（セリフを画面まん中に特大で）dark（背景を暗く）
  se：[(秒, "SE の名前", dB), ...]。renda("名前", 回数, 間隔, 始め, dB, 切る長さ) で連打。cat("素材") で猫の声
"""
import glob
import math
import os
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw

import income_short as I
import render as R
import story_style as T

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1920, 1080, 30
WHITE, BLACK, YELLOW, RED = (255, 255, 255), (0, 0, 0), (255, 225, 0), (230, 20, 20)
CAPCOL = {"white": (WHITE, BLACK), "yellow": (YELLOW, BLACK), "red": (RED, WHITE),
          "blue": ((120, 205, 255), BLACK), "pink": ((255, 150, 200), BLACK)}   # 12/21 話す人で字幕の色を分ける
ROLECOL = {}   # 役名 → 札の色（台本で決める）
CAT_H, CAT_BOTTOM = 760, 1010
CROP_BOTTOM = {"meow_gray_white_kitten": 34}   # 12/21：下の黒い帯が字幕の横に線のように出たため


def se_path(n):
    p = glob.glob(os.path.join(HERE, "se", n + ".*"))
    if not p:
        raise FileNotFoundError(n)
    return p[0]


def renda(name, n, step, t0=0.0, gain=-6, cut=None, last_full=True):
    """同じ SE を n 回つづけて鳴らす。cut で頭の何秒だけ使う（最後の1回は全部鳴らす）。"""
    out = []
    for k in range(n):
        full = last_full and k == n - 1
        out.append((t0 + k * step, name, gain, None if full else cut))
    return out


def cat(name, t=0.0, gain=-4, ss=0.0, length=None):
    return (t, "cat:" + name, gain, length, ss)


def beat(bg, cats, spk, text, se=(), fx=None, dur=None, col="white", place=None, note=None):
    n = len(text.replace("\n", ""))
    d = dur or max(1.3, min(3.0, 0.6 + 0.1 * n))
    fx = set(fx or ())
    if not fx & {"whip", "flash"}:
        fx.add("punch")
    return dict(bg=bg, cats=list(cats), spk=spk, text=text, se=list(se), fx=fx, dur=d, col=col, place=place, note=note)


# ---------------- 絵 ----------------
_BG, _CLIPS, _BBOX, _TXT, _RAYS = {}, {}, {}, {}, {}


def bg_img(name):
    if name not in _BG:
        p = name if os.path.exists(name) else T.bg_path(name)
        im = Image.open(p).convert("RGB")
        k = max(W / im.width, H / im.height)
        im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
        x0, y0 = (im.width - W) // 2, (im.height - H) // 2
        _BG[name] = np.asarray(im.crop((x0, y0, x0 + W, y0 + H)))[:, :, ::-1].astype(np.float32) / 255
    return _BG[name]


def clip(name):
    if name not in _CLIPS:
        _CLIPS[name] = R.Clip(name)
        _BBOX[name] = I.clip_bbox(name)
    return _CLIPS[name]


def cat_frame(name, t, h, flip=False):
    fr, a = clip(name).frame(t)
    y0, y1, x0, x1 = _BBOX[name]
    fr, a = fr[y0:y1, x0:x1], a[y0:y1, x0:x1]
    cb = CROP_BOTTOM.get(name, 0)   # 下に黒い帯がある素材は切る
    if cb:
        fr, a = fr[:-cb], a[:-cb]
    s = h / fr.shape[0]
    w2, h2 = max(1, int(fr.shape[1] * s)), max(1, int(h))
    fr = cv2.resize(fr, (w2, h2), interpolation=cv2.INTER_AREA)
    a = cv2.resize(a.astype(np.float32), (w2, h2), interpolation=cv2.INTER_AREA)
    if flip:
        fr, a = fr[:, ::-1], a[:, ::-1]
    m = (a > 0.4).astype(np.uint8) * 255
    rim = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) > 0
    img = fr.astype(np.float32) / 255 * a[..., None] + (1 - a[..., None])
    return img, np.maximum(a, rim.astype(np.float32))


def txt(text, size, col):
    key = (text, size, col)
    if key not in _TXT:
        f, s = CAPCOL[col]
        _TXT[key] = R.to_np(T.text_img(text, size, fill=f, stroke=max(8, size // 9), stroke_col=s, max_w=W - 120))
    return _TXT[key]


def role_tag(role):
    key = ("tag", role)
    if key not in _TXT:
        t = T.text_img(role, 66, fill=WHITE, stroke=0)   # 12/21 ユーザー指定：名前をもう少し大きく（46 → 66）
        col = ROLECOL.get(role, (40, 40, 40))
        box = Image.new("RGBA", (t.width + 44, t.height + 24), col + (255,))
        ImageDraw.Draw(box).rectangle((3, 3, box.width - 4, box.height - 4), outline=WHITE + (255,), width=4)
        box.alpha_composite(t, (22, 12))
        _TXT[key] = R.to_np(box)
    return _TXT[key]


def small(text):
    key = ("small", text)
    if key not in _TXT:
        _TXT[key] = R.to_np(T.text_img(text, 44, fill=WHITE, stroke=6, stroke_col=BLACK))   # 34 → 44
    return _TXT[key]


def put_np(out, pair, cx, cy, k=1.0):
    img, a = pair
    if k != 1.0:
        img = cv2.resize(img, None, fx=k, fy=k)
        a = cv2.resize(a, None, fx=k, fy=k)
    h, w = a.shape[:2]
    I.over(out, img, a, int(cx - w / 2), int(cy - h / 2))


def rays(t):
    k = int(t / 0.07) % 4
    if k not in _RAYS:
        rng = np.random.default_rng(80 + k)
        ov = np.zeros((H, W), np.float32)
        col = np.zeros((H, W, 3), np.float32)
        cx, cy, Rr = W / 2, H * 0.45, math.hypot(W, H)
        for i in range(90):
            a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / 90
            r0, half = rng.uniform(380, 640), rng.uniform(0.008, 0.022)
            pts = np.array([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a - half) * Rr, cy + math.sin(a - half) * Rr),
                            (cx + math.cos(a + half) * Rr, cy + math.sin(a + half) * Rr)], np.int32)
            cv2.fillConvexPoly(ov, pts, 1.0, cv2.LINE_AA)
            cv2.fillConvexPoly(col, pts, (0.05, 0.5, 1.0) if i % 2 else (1, 1, 1), cv2.LINE_AA)
        _RAYS[k] = (col, ov[..., None] * 0.8)
    return _RAYS[k]


def zoom_img(out, z, cx=W / 2, cy=H / 2):
    if abs(z - 1) < 1e-3:
        return out
    big = cv2.resize(out, None, fx=z, fy=z, interpolation=cv2.INTER_LINEAR)
    x0 = int(min(max(cx * z - W / 2, 0), big.shape[1] - W))
    y0 = int(min(max(cy * z - H / 2, 0), big.shape[0] - H))
    return big[y0:y0 + H, x0:x0 + W]


def frame(b, t, rng):
    fx = b["fx"]
    out = bg_img(b["bg"]).copy()
    if "dark" in fx:
        out *= 0.45
    if "rays" in fx:
        col, al = rays(t)
        out = out * (1 - al) + col * al
    cats = b["cats"]
    if "up" in fx and b["spk"] is not None:   # 話す猫のドアップ
        role, name, x = cats[b["spk"]][:3]
        img, a = cat_frame(name, t, 1050, flip=len(cats[b["spk"]]) > 3 and cats[b["spk"]][3])
        I.over(out, img, a, int(W / 2 - a.shape[1] / 2), H - a.shape[0] + 60)
    else:
        for k, c in enumerate(cats):
            role, name, x = c[:3]
            flip = len(c) > 3 and c[3]
            h = CAT_H * (1.0 + (0.05 * max(0.0, 1 - t / 0.15) if k == b["spk"] else 0.0))
            img, a = cat_frame(name, t, h, flip)
            I.over(out, img, a, int(x - a.shape[1] / 2), int(CAT_BOTTOM - a.shape[0]))
            put_np(out, role_tag(role), x, CAT_BOTTOM - h - 46)
    # セリフ
    if b["text"]:
        k2 = 1.0 if t > 0.1 else 0.6 + 0.4 * t / 0.1
        if "big" in fx:
            put_np(out, txt(b["text"], 200, b["col"]), W / 2, H * 0.42, k2)   # 170 → 200
        else:
            tp = txt(b["text"], 132, b["col"])   # 12/21 ユーザー指定：字幕をもっと大きく（96 → 132）
            cy = H - 40 - tp[1].shape[0] / 2
            put_np(out, tp, W / 2, cy, k2)
            # 12/21 ユーザー指定：字幕の上の名札はいらない（猫の頭の上の名札だけ）
    if b.get("place"):
        put_np(out, small(b["place"]), 40 + small(b["place"])[1].shape[1] / 2, 44)
    if b.get("note"):
        n = small(b["note"])
        put_np(out, n, W - 30 - n[1].shape[1] / 2, 44)
    # 画面の動き
    z = 1.0
    if "punch" in fx:
        z *= 1.0 + 0.10 * max(0.0, 1 - t / 0.16) ** 2
    if "zoom" in fx:
        z *= 1.0 + 0.05 * t / b["dur"]
    if "hype" in fx:
        z *= 1.0 + 0.025 * abs(math.sin(t * 11))
    out = zoom_img(out, z)
    if "shake" in fx and t < 0.45:
        dx, dy = rng.integers(-22, 23), rng.integers(-16, 17)
        out = np.roll(out, (int(dy), int(dx)), (0, 1))
    if "whip" in fx and t < 0.14:
        sh = int(W * (1 - t / 0.14) ** 2)
        out = np.roll(out, sh, 1)
        out = cv2.blur(out, (61, 1))
    if "hype" in fx:
        yy, xx = np.ogrid[:H, :W]
        if not hasattr(frame, "vig"):
            d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
            frame.vig = (np.clip((d - 0.5) / 0.6, 0, 1) ** 1.4)[..., None].astype(np.float32)
        c = np.array([(0.85, 0.25, 1.0), (1.0, 0.9, 0.2), (0.2, 0.95, 1.0)][int(t / 0.1) % 3], np.float32)
        out = out * (1 - frame.vig * 0.6) + c * frame.vig * 0.6
    if "flash" in fx and t < 0.14:
        k = 1 - t / 0.14
        out = out * (1 - k) + k
    return out


# ---------------- 音 ----------------
def build_audio(beats, starts, total, bgm, bgm_gain, wav):
    full = np.zeros((int((total + 1) * R.SR), 2), np.float32)
    if bgm:
        a = R.load_audio(bgm)
        a = a if a.ndim == 2 else np.stack([a, a], 1)
        reps = int(len(full) / len(a)) + 1
        a = np.tile(a, (reps, 1))[:len(full)] * (10 ** (bgm_gain / 20))
        fo = int(1.5 * R.SR)
        a[int(total * R.SR) - fo:int(total * R.SR)] *= np.linspace(1, 0, fo)[:, None]
        a[int(total * R.SR):] = 0
        full += a
    cache = {}
    evs = sorted(((s + e[0], e) for b, s in zip(beats, starts) for e in b["se"]), key=lambda v: v[0])
    # 12/21 ユーザー指定：猫の声は最後まで鳴らす。同じ猫の声が次に鳴る所で前の声を止める（重ならない）
    nxt = {}
    for k, (at, e) in enumerate(evs):
        if e[1].startswith("cat:"):
            for at2, e2 in evs[k + 1:]:
                if e2[1] == e[1]:
                    nxt[k] = at2 - at
                    break
    for k, (at, e) in enumerate(evs):
        if True:
            t, name, gain = 0.0, e[1], e[2]
            s = at
            cut = e[3] if len(e) > 3 else None
            ss = e[4] if len(e) > 4 else 0.0
            if k in nxt and (cut is None or cut > nxt[k]):
                cut = nxt[k]
            if name not in cache:
                if name.startswith("cat:"):
                    x = R.cat_audio(name[4:])
                    x = np.zeros((10, 2), np.float32) if x is None else x
                else:
                    x = R.load_audio(se_path(name))
                cache[name] = x if x.ndim == 2 else np.stack([x, x], 1)
            x = cache[name][int(ss * R.SR):]
            if cut:
                x = x[:int(cut * R.SR)].copy()
                fo = min(int((0.3 if cut >= 0.8 else 0.02) * R.SR), len(x))   # 長めに切る音は、ゆっくり消す（12/25：ぶつ切りに聞こえないように）
                x[-fo:] *= np.linspace(1, 0, fo)[:, None]
            i0 = int((s + t) * R.SR)
            x = x[:max(0, len(full) - i0)] * (10 ** (gain / 20))
            full[i0:i0 + len(x)] += x
    pk = np.abs(full).max()
    if pk > 0.98:
        full *= 0.98 / pk
    full.astype(np.float32).tofile(wav + ".f32")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(R.SR), "-ac", "2", "-i", wav + ".f32", "-t", f"{total}", wav], check=True)
    os.remove(wav + ".f32")


def run(beats, out_path, bgm=None, bgm_gain=-20, preview=None):
    durs = [b["dur"] for b in beats]
    starts = list(np.cumsum([0] + durs[:-1]))
    total = float(sum(durs))
    print(f"{len(beats)}コマ・{total:.1f}秒")
    wav = out_path + ".wav"
    build_audio(beats, starts, total, bgm, bgm_gain, wav)
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac",
                             "-b:a", "192k", "-t", f"{total}", "-movflags", "+faststart", out_path], stdin=subprocess.PIPE)
    rng = np.random.default_rng(3)
    n = int(round(total * FPS))
    k = 0
    for f in range(n):
        t = f / FPS
        while k + 1 < len(beats) and t >= starts[k + 1] - 1e-6:
            k += 1
        out = frame(beats[k], t - starts[k], rng)
        if preview and abs(t - starts[k] - min(0.6, durs[k] / 2)) < 0.5 / FPS:
            os.makedirs(preview, exist_ok=True)
            cv2.imwrite(os.path.join(preview, f"{k:03d}.jpg"), cv2.resize((np.clip(out, 0, 1) * 255).astype(np.uint8), (640, 360)))
        proc.stdin.write((np.clip(out, 0, 1) * 255).astype(np.uint8).tobytes())
        if f % 300 == 0:
            print(f"  {t:.0f}s / {total:.0f}s", flush=True)
    proc.stdin.close()
    proc.wait()
    os.remove(wav)
    print("->", out_path)
