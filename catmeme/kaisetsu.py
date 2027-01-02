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
import zlib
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
CAPS = {"white": ((255, 255, 255), (0, 0, 0)), "yellow": ((255, 225, 0), (0, 0, 0)), "red": ((230, 20, 20), (255, 255, 255)),
        "fire": ((235, 28, 22), (255, 255, 255))}   # 怒り：赤い筆文字に細めの白ふち＋外に太い黒ふち（ニャースインフォの怒りの字幕の形）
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


def bigmemo(name, bg, roles, says, se=(), dur=2.7):
    """大きいメモ（make_news_sheets.memo_big・1400x840）を画面のまん中に出す。猫は両はし（12/27 ユーザー指定：メモは大きく・くわしく）。
    name＝"04_kura/memo_collab" のように回の名前から。roles＝(左の役, 右の役)。says＝[(話す猫 0か1, セリフ, (左の猫, 右の猫)[, 音]), …]。
    セリフごとに猫を変える（メモは出したまま）。メモの絵がなければ入れない（返すのはコマのリスト。台本では *bigmemo(…) と書く）"""
    from PIL import Image
    f = os.path.join(D.HERE, "parts", "news", name + ".png")
    if not os.path.exists(f):
        return []
    im = Image.open(f).convert("RGBA")
    # 猫は小さめにして両はしへ（ふつうの大きさだと、メモの字と下の字幕にかぶった・12/27）
    return [K(bg, [(roles[0], lr[0], 135, False, 0.7), (roles[1], lr[1], 1785, False, 0.7)], sp, tx, list(se) if k == 0 else list(rest[:1]), {"dark"} if k == 0 else {"dark", "still"}, dur, pic=im, photo=True, memo=418)
            for k, (sp, tx, lr, *rest) in enumerate(says)]


def _np(key, make):
    if key not in _C:
        _C[key] = R.to_np(make())
    return _C[key]


# ---------------- 文字 ----------------
BRUSH = os.path.join(D.HERE, "fonts", "KaiseiTokumin-ExtraBold.ttf")   # 強調の字。12/26 ユーザー指定「フォントが見にくい」→ 線が細くてすき間の多い Reggae One をやめ、太くて線がはっきりした解星特ミンに変更
HI = (255, 225, 0)
_F, _CMAP = {}, []


FIREF = os.path.join(D.HERE, "fonts", "ReggaeOne-Regular.ttf")   # 怒りの場面の筆文字（12/26 ユーザー指定：参考の炎の画面の字をまねる）。暗い炎の上で使う。brush="fire"
DELA = os.path.join(D.HERE, "fonts", "DelaGothicOne-Regular.ttf")   # 衝撃の太い字（参考の「数億円です」の形）。brush="dela"


def _font(size, brush=False):
    if (size, brush) not in _F:
        _F[(size, brush)] = ImageFont.truetype({"dela": DELA, "fire": FIREF}.get(brush, BRUSH), size) if brush else T.font(size)
    return _F[(size, brush)]


def _has(text, brush=True):
    """筆文字などのフォントに全部の字があるか（ない字があれば、ふつうの太字で出す）。ない字は「字がない時の印」と同じ形になるので、それで見分ける"""
    f = _font(60, brush)
    if brush not in _CMAP2:
        _CMAP2[brush] = bytes(f.getmask("\uffff"))
    return all(bytes(f.getmask(c)) != _CMAP2[brush] for c in set(text) if c not in "\n[] 　")


_CMAP2 = {}
BRUSH_BOLD = 0.02   # 筆文字を太らせる量（字の大きさに対する割合）。細い線が背景にまぎれて読みにくいときに上げる


def text2(text, size, fill, st, st_col, brush=False, max_w=W - 90, hi=HI):
    """字幕。[[…]] の中は黄色（参考の「政府は[[60兆円規模]]で」の形）。max_w をこえたら小さくする。"""
    brush = brush if brush and _has(text, brush) else False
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
    bw = int(size * BRUSH_BOLD) if brush is True else (max(1, int(size * 0.012)) if brush == "fire" else 0)   # 筆文字だけ、中の色のまま太らせる
    st = st + bw
    im = Image.new("RGBA", (int(max(ws)) + 2 * st + 8, lh * len(rows) + 2 * st + int(size * 0.2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for pas in (0, 1):   # 先にふち、あとから中の色（となりの字のふちが重ならない）
        for r, seg in enumerate(rows):
            x = (im.width - ws[r]) / 2
            for t, h in seg:
                if pas == 0:
                    d.text((x, st + r * lh), t, font=f, fill=st_col, stroke_width=st, stroke_fill=st_col)
                else:
                    cc = hi if h and fill != hi else fill
                    d.text((x, st + r * lh), t, font=f, fill=cc, stroke_width=bw, stroke_fill=cc)
                x += f.getlength(t)
    return im.crop(im.getbbox())


def caption(text, size, col, max_w=W - 90, brush=False):
    f, s = CAPS[col]
    st = max(8, size // 7) if col != "fire" else max(6, size // 13)

    def make():
        t = text2(text, size, f, st, s, brush, max_w - 24)
        if col not in ("red", "fire"):
            return t
        # 赤い字（白ふち）は明るい背景や集中線の上で読みにくいので、外に黒いふちを足す。怒り（fire）は参考の形に合わせて、黒ふちを太く・字を少し右にたおす
        r = max(9, int(size * 0.085)) if col == "fire" else 9
        if col == "fire":
            sh = 0.13
            m2 = np.float32([[1, -sh, sh * t.height], [0, 1, 0]])
            t = Image.fromarray(cv2.warpAffine(np.asarray(t), m2, (t.width + int(sh * t.height) + 2, t.height), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0)))
        pd = r + 9
        o = Image.new("RGBA", (t.width + 2 * pd, t.height + 2 * pd), (0, 0, 0, 0))
        a = np.asarray(t)[..., 3]
        pad = np.zeros((o.height, o.width), np.uint8)
        pad[pd:pd + t.height, pd:pd + t.width] = a
        pad = cv2.dilate(pad, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
        pad = cv2.dilate(pad, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        o.putalpha(Image.fromarray(pad))
        o.alpha_composite(t, (pd, pd))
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


def emoji(ch, w=300):
    """絵文字の絵を小物（無料素材）として使う。Noto Color Emoji（SIL OFL）。例：💸＝羽のはえたお金、✈️、🥤"""
    f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    im = Image.new("RGBA", (190, 150), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12, 8), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((w, max(1, int(im.height * w / im.width))), Image.LANCZOS)


def lines_ov(k):
    """場面の上にかぶせる集中線（参考の「数億円です」の形）。黒と白の線が外から真ん中へ。k で線を変えてチラチラさせる"""
    key = ("lines", k)
    if key not in _C:
        rng = np.random.default_rng(90 + k)
        col = np.zeros((H, W, 3), np.float32)
        al = np.zeros((H, W), np.float32)
        cx, cy, far = W / 2, H / 2, math.hypot(W, H)
        for i in range(190):
            a = 2 * math.pi * (i + rng.uniform(-0.45, 0.45)) / 190
            r0 = rng.uniform(0.6, 1.0)
            half = rng.uniform(0.004, 0.012)
            p0 = (cx + math.cos(a) * W / 2 * r0, cy + math.sin(a) * H / 2 * r0 * 1.2)
            pts = np.array([p0, (cx + math.cos(a - half) * far, cy + math.sin(a - half) * far), (cx + math.cos(a + half) * far, cy + math.sin(a + half) * far)], np.int32)
            v = 1.0 if rng.random() < 0.45 else 0.0
            cv2.fillConvexPoly(col, pts, (v, v, v), cv2.LINE_AA)
            cv2.fillConvexPoly(al, pts, 0.8, cv2.LINE_AA)
        _C[key] = (col, al[..., None])
    return _C[key]


_VID = {}


def bg_frame(path, t):
    """背景。動画ファイル（.mp4 .mov .webm）なら実写の映像として、その時刻のコマを画面いっぱいに出す（くり返し）。絵ならいつもどおり"""
    if not str(path).lower().endswith((".mp4", ".mov", ".webm")):
        return D.bg_img(path).copy()
    v = _VID.get(path)
    if v is None:
        cap = cv2.VideoCapture(path)
        v = _VID[path] = {"cap": cap, "n": max(1, int(cap.get(7))), "fps": cap.get(5) or 30, "at": -1, "last": None}
    i = int(t * v["fps"]) % v["n"]
    if i != v["at"]:
        if i != v["at"] + 1:
            v["cap"].set(1, i)
        ok, f = v["cap"].read()
        if ok:
            k = max(W / f.shape[1], H / f.shape[0])
            f = cv2.resize(f, (int(f.shape[1] * k) + 1, int(f.shape[0] * k) + 1), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
            x0, y0 = (f.shape[1] - W) // 2, (f.shape[0] - H) // 2
            v["last"] = f[y0:y0 + H, x0:x0 + W].astype(np.float32) / 255
        v["at"] = i
    return v["last"].copy() if v["last"] is not None else np.zeros((H, W, 3), np.float32)


def anim(path):
    """動く背景（1/2 ユーザー指定：背景のイラストを MiniMax H3 で動画化）。backgrounds/anim/<絵と同じ名前>.mp4 があればそれを、なければ元の絵を返す。
    動画は tools/make_bg_loop.py で作る（くり返してもつなぎ目が出ないように、終わりを頭に重ねてある）"""
    f = os.path.join(D.HERE, "backgrounds", "anim", os.path.splitext(os.path.basename(path))[0] + ".mp4")
    return f if os.path.exists(f) else path


def _sp_np(im, w, ang=0):
    def make():
        x = im.resize((int(w), max(1, int(im.height * w / im.width))), Image.LANCZOS)
        return x.rotate(ang, resample=Image.BICUBIC, expand=True) if ang else x
    return _np(("sp", id(im), int(w), int(ang)), make)


def draw_sprite(out, s, t):
    """小物を1つ描く。s＝dict(img=絵, x, y, w, mo=動き, vx, vy, amp, ph, wob, t0, head=(猫の素材, 横の位置, 縦の位置, 幅, 上から何割))
    mo：bob＝ふわふわ／fly＝まっすぐ飛ぶ（vx, vy）＋ふわふわ／pop＝ポンと出てからふわふわ／slide＝横からすべりこんで止まる／still＝動かない。t0＝出るまでの秒
    head＝絵の上に猫の頭を貼る（参考の「ドローンに猫の顔」の形）。位置と幅は絵の幅に対する割合"""
    tt = t - s.get("t0", 0.0)
    if tt < 0:
        return
    mo = s.get("mo", "bob")
    w = s["w"]
    x = s["x"] + s.get("vx", 0) * tt
    y = s["y"] + s.get("vy", 0) * tt
    if mo == "slide":   # 画面の外からすべりこんで、決まった場所で止まる（12/31 ユーザー指定「猫をスライドさせて複数登場」）。from＝出てくる場所（なければ近い方の画面の外）
        u = min(1.0, tt / s.get("st", 0.32))
        x0 = s.get("from", -w if s["x"] < W / 2 else W + w)
        x = x0 + (s["x"] - x0) * (1 - (1 - u) ** 3)
    if mo != "still":
        y += s.get("amp", 14) * math.sin(2 * math.pi * (0.9 * tt + s.get("ph", 0)))
    k = 1.0
    if mo == "pop" and tt < 0.28:
        u = tt / 0.28
        k = 1 + 0.28 * math.sin(u * math.pi) * (1 - u) if u > 0.5 else 0.3 + 1.4 * u   # 小さい所から少し行きすぎて戻る
    ang = 0
    if s.get("wob"):
        ang = round(s["wob"] * math.sin(2 * math.pi * (1.3 * tt + s.get("ph", 0))) / 4) * 4
    ang += s.get("ang", 0)
    if s.get("img") is not None:
        D.put_np(out, _sp_np(s["img"], w, ang), x, y, k)
    if s.get("head"):
        name, hx, hy, hw, top = s["head"]
        img, a = D.cat_frame(name, t, 400)
        cut = max(8, int(a.shape[0] * top))
        img, a = img[:cut], a[:cut]
        ww = max(8, int(w * hw * k))
        hh = max(8, int(img.shape[0] * ww / img.shape[1]))
        img = cv2.resize(img, (ww, hh), interpolation=cv2.INTER_AREA)
        a = cv2.resize(a, (ww, hh), interpolation=cv2.INTER_AREA)
        I.over(out, img, a, int(x + w * hx * k - ww / 2), int(y + w * hy * k - hh / 2))


def _pic(b):
    """絵（図・メモ・写真）を1回だけ変換して覚えておく。目印は絵の中身から作る（id だと、見本を作るときに別の絵と番号がかぶって、メモの場所に国旗が出た・12/27）"""
    im = b["pic"]
    u = im.info.get("_uid")
    if u is None:
        u = im.info["_uid"] = (im.size, im.mode, zlib.crc32(im.tobytes()))
    return _np(("pic", u), lambda: im)


def _shift(out, dy, dx):
    """画面をゆらす。はしは、となりの色でうめる（np.roll だと反対側の絵が回りこんで、炎の場面で下に黒い帯が出た・12/26）。"""
    return cv2.warpAffine(out, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)


def frame(b, t, rng):
    fx = b["fx"]
    cnt = b.get("count")   # 数字が動く字幕（12/28 ユーザー指定：最初の30秒は動きを多く）。count＝(書き方, はじめ, おわり, 何秒で)。字幕の {n} の所に入る
    if cnt:
        u = min(1.0, t / cnt[3])
        u = round((1 - (1 - u) ** 2) * 20) / 20
        b = dict(b, text=b["text"].replace("{n}", cnt[0].format(cnt[1] + (cnt[2] - cnt[1]) * u)))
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
        for sp in b.get("sprites") or ():   # 黒い画面にも小物を出せる（？マークなど）
            draw_sprite(out, sp, t)
        c = caption(b["text"], 150 if "big" in fx else 120, b["col"])
        D.put_np(out, c, W / 2, H / 2, 0.9 + 0.1 * k)
        if "shake" in fx and t < 0.4:
            out = _shift(out, int(rng.integers(-16, 17)), int(rng.integers(-22, 23)))
        return out
    cats, spk = b["cats"], b["spk"]
    emo = b.get("emo")   # 感情の背景エフェクト（fx_bg.py）。12/26 ユーザー決定：うれしい ureshii（虹色＋肉球）と、怒り oko（ニャースインフォをまねた赤オレンジのギザギザ＋画面全体のゆれ）の2つだけ
    if "pop" in fx or (emo and emo != "oko"):   # 強調：色の地＋水玉＋集中線（または感情の背景）、話す猫のドアップ、筆文字
        if emo:
            import fx_bg
            out = np.ascontiguousarray(fx_bg.EFFECTS[emo][0](t), np.float32)
        else:
            out = pop_bg(b.get("pop") or "purple", int(t / 0.09) % 3).copy()
        role, name = cats[spk][:2]
        two = "\n" in b["text"]
        img, a = D.cat_frame(name, t, (820 if two else 940) * SCALE.get(name, 1.0) ** 0.5)
        I.over(out, img, a, int(W / 2 - a.shape[1] / 2), H - a.shape[0] + 40)
        D.put_np(out, tag(role), W / 2, H - 66)
        c = caption(b["text"], 160 if two else 210, "white", W - 70, brush=True)
        D.put_np(out, c, W / 2, 50 + c[1].shape[0] / 2, 1.0 if t > 0.12 else 0.6 + 0.4 * t / 0.12)
        if emo:   # うれしい：背景そのものが動くので、画面はゆらさない
            return out
        z = 1.0 + 0.10 * max(0.0, 1 - t / 0.18) ** 2
        out = D.zoom_img(out, z)
        if t < 0.45:
            out = _shift(out, int(rng.integers(-18, 19)), int(rng.integers(-24, 25)))
        return out
    if emo == "oko":   # 怒り：背景だけを「黒い地に下から燃え上がる炎」に変える。猫と名札は、いつもの2匹並びのまま（参考の画面の形）
        import fx_bg
        out = np.ascontiguousarray(fx_bg.fx_oko(t), np.float32)
    else:
        out = bg_frame(b["bg"], t + b.get("bgt", 0.0))   # bgt＝映像の背景を途中の時刻から始める（前のコマのつづきを流す）
    if "dark" in fx:
        out *= 0.4
    sprites = b.get("sprites") or ()
    for sp in sprites:
        if not sp.get("front"):
            draw_sprite(out, sp, t)
    if "rays" in fx:
        c, a = D.rays(t)
        out = out * (1 - a) + c * a
    photo = b.get("photo")
    pk = 1.0 if t > 0.12 or "still" in fx else 0.7 + 0.3 * t / 0.12
    if photo:   # 実写の写真：真ん中に大きく、猫は両はしに小さめ（参考の2枚目の形）
        my = b.get("memo")   # メモは少し上に（下に字幕を出すため）。数字なら、その高さに置く（大きいメモ用・12/27）
        D.put_np(out, _pic(b), W / 2, (410 if my is True else my) if my else 440, pk)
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
            sl = (-1 if c[2] < W / 2 else 1) * 900 * max(0.0, 1 - t / 0.24) ** 2 if "slide" in fx else 0   # slide＝猫が外からすべりこむ（冒頭の動き）
            I.over(out, img, a, int(c[2] - a.shape[1] / 2 + sl), int(H - a.shape[0] + 14 - hop - back))
        for c in cats:
            sc = c[4] if len(c) > 4 else 1.0
            tg = tag(c[0])
            D.put_np(out, tg, clampx(c[2], tg[1].shape[1]), H - 66 - (170 if sc < 0.9 and not photo else 0))
        x = cats[spk][2] if spk is not None else W / 2
    if b.get("bubble"):
        D.put_np(out, _pic(b), W / 2, 640, pk)
    for sp in sprites:
        if sp.get("front"):
            draw_sprite(out, sp, t)
    if "lines" in fx:   # 場面の上に集中線（参考の「数億円です」の形）
        lc, la = lines_ov(int(t / 0.08) % 3)
        out = out * (1 - la) + lc * la
    if b["text"]:
        k2 = 1.0 if t > 0.1 or "still" in fx else 0.7 + 0.3 * t / 0.1   # still＝動画の1コマ目は最初から完成した大きさ
        bf = "fire" if emo == "oko" or (b.get("font") == "brush" and b["col"] == "red") else b.get("font")   # 12/26 ユーザー決定：赤い叫びのセリフは、怒りの場面と同じ筆文字（Reggae One・細めの白ふち＋太い黒ふち・少し右にたおす）にそろえる。 font="brush"＝筆文字／"dela"＝太い字（衝撃の場面。赤い字に白ふちで、上のまん中に大きく）
        c = caption(b["text"], 170 if "big" in fx else 126, b["col"])
        if bf:
            two = "\n" in b["text"]
            c = caption(b["text"], (230 if "big" in fx else 150) if two else (290 if "big" in fx else 190), "fire" if bf == "fire" else b["col"], W - 60, brush=True if bf == "brush" else bf)
        hh, ww = c[1].shape[:2]
        if bf:
            D.put_np(out, c, W / 2, b.get("capy") or (H * 0.40 if "big" in fx and not cats else 40 + hh / 2), k2 * (1.0 if t > 0.2 else 1.25 - 0.25 * t / 0.2))   # 大きめから縮んで決まる。capy＝字の高さを決める（看板を見せたいとき）
        elif "big" in fx:
            D.put_np(out, c, W / 2, b.get("capy") or (H * 0.44 if not cats else 70 + hh / 2), k2)
        elif photo and b.get("memo"):   # メモを出している間のセリフ：メモの下・2匹の間に小さめに（12/26 ユーザー指定：メモの間もしゃべる）
            long = max(0, len(b["cats"][-1][0]) - 4) if b["cats"] else 0   # 右の名札が長いとき（マクドナルド）は、字幕がかからないように少しせまくして左へ寄せる（大きいメモも写真も）
            c = caption(b["text"], 100, b["col"], 900 if (b["memo"] is not True or long) else 1060)
            D.put_np(out, c, W / 2 - long * 85, 946, k2)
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
    if fx & {"rays", "shake", "punch", "lines"}:
        z += 0.08 * max(0.0, 1 - t / 0.16) ** 2
    out = D.zoom_img(out, z)
    if "shake" in fx and t < 0.45:
        out = _shift(out, int(rng.integers(-16, 17)), int(rng.integers(-22, 23)))
    if "whip" in fx and t < 0.14:
        out = cv2.blur(np.roll(out, int(W * (1 - t / 0.14) ** 2), 1), (61, 1))
    if "flash" in fx and t < 0.14:
        k = 1 - t / 0.14
        out = out * (1 - k) + k
    return out


# ---------------- 音 ----------------
# 曲の雰囲気ごとのなかま。曲が終わりそうな時は、同じなかまの別の曲へ移る（1/1 ユーザー指定「BGMが終わりきる前に次のBGMに移行」「同じBGMで不自然にループさせない」）
BGM_GROUPS = [
    ("コミカルに追いかけっこ.mp3", "暴れん坊.mp3", "リコーダー脱力小人の行進.mp3", "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3"),   # 元気・コミカル
    ("なんでしょう？.mp3", "2_23_AM.mp3", "未来を創る君たちへ.mp3"),   # 落ち着いた
    ("神の怒り.mp3",),        # ショック
    ("手紙のさよなら.mp3",),   # 悲しい
]
BGM_LEAD = 3.0   # 曲の終わりの何秒前に次の曲へ移るか
_BGM = {}


def _bgm_load(f):
    """曲を読む（2チャンネル）。終わりの無音をのぞいた長さもいっしょに返す"""
    if f not in _BGM:
        a = R.load_audio(os.path.join(D.HERE, "bgm", f))
        a = a if a.ndim == 2 else np.stack([a, a], 1)
        idx = np.nonzero(np.abs(a).max(1) > 10 ** (-45 / 20))[0]
        _BGM[f] = (a, (idx[-1] / R.SR if len(idx) else 0.0), (idx[0] / R.SR if len(idx) else 0.0))
    return _BGM[f]


def bgm_plan(starts, total, bgms):
    """曲の流し方を決める。[(始まり, 終わり, ファイル, 曲の何秒から, 足すdB, 前の曲から重ねて入るか)]
    ・曲が終わる BGM_LEAD 秒前に、同じなかまの別の曲へ移る（同じ曲を頭からくり返さない）
    ・同じ曲が続けて指定されていたら、頭にもどらず、そのまま続きを流す"""
    palette = []
    for _, f, _, _ in bgms:
        if f and f not in palette:
            palette.append(f)
    group = {f: k for k, g_ in enumerate(BGM_GROUPS) for f in g_}
    played, pos, plays = {}, {}, []

    def room(f, cs):
        return _bgm_load(f)[1] - cs - BGM_LEAD

    def pick(cur, avoid, need):
        c = [f for f in palette if f != cur and f not in avoid]
        same = [f for f in c if group.get(f) == group.get(cur)]
        calm = [f for f in c if group.get(f) in (0, 1)]   # なかまに残りがなければ、元気か落ち着いた曲から（ショック・悲しい曲は、うめ草にしない）
        for cand in (same, calm, c):
            if cand:
                return min(cand, key=lambda f: (played.get(f, 0.0), palette.index(f)))
        return None

    for k, (i, f, ss, g) in enumerate(bgms):
        t0 = starts[i]
        t1 = starts[bgms[k + 1][0]] if k + 1 < len(bgms) else total
        if f is None or t1 - t0 < 0.05:
            continue
        nxt = bgms[k + 1][1] if k + 1 < len(bgms) else None
        t, cs, over = t0, ss, False
        if plays and plays[-1][2] == f and abs(plays[-1][1] - t0) < 1e-6:   # 同じ曲が続く：頭にもどらず続きから
            if t1 - t0 <= room(f, pos[f]):
                p = plays[-1]
                plays[-1] = (p[0], t1, p[2], p[3], p[4], p[5])
                pos[f] += t1 - t0
                played[f] = played.get(f, 0.0) + t1 - t0
                continue
            cs = pos[f]
        used = []
        while True:
            need, rm = t1 - t, room(f, cs)
            if need <= rm:
                plays.append((t, t1, f, cs, g, over))
                pos[f] = cs + need
                played[f] = played.get(f, 0.0) + need
                break
            if rm >= 6.0:   # 終わりの手前まで流してから移る
                plays.append((t, t + rm, f, cs, g, over))
                played[f] = played.get(f, 0.0) + rm
                t += rm
            pos[f] = 0.0
            used.append(f)
            alt = pick(f, used + ([nxt] if nxt else []) + ([plays[-1][2]] if plays else []), t1 - t) or pick(f, used, t1 - t)
            if alt is None:   # 代わりの曲がない時だけ、しかたなく頭から
                plays.append((t, t1, f, 0.0, g, True))
                break
            f, over = alt, True
            cs = pos.get(f, 0.0) if room(f, pos.get(f, 0.0)) >= min(t1 - t, 20.0) else 0.0
    return plays


def bgm_track(starts, total, bgms, target=-27.0):
    """bgms＝[(何コマ目から, ファイル, 曲の何秒から, 足す dB)]。曲ごとに大きさをそろえる。台本の変わり目は 0.4 秒でつなぎ、
    曲が終わりそうで自動で移る所は 1.2 秒かけて重ねてつなぐ（bgm_plan）。同じ曲を頭からくり返すことはしない。"""
    full = np.zeros((int((total + 2) * R.SR), 2), np.float32)
    plays = bgm_plan(starts, total, bgms)
    for k, (t0, t1, f, ss, g, over) in enumerate(plays):
        nxt_over = k + 1 < len(plays) and plays[k + 1][5]
        lead = 1.2 if over else 0.0                    # 自動で移る時は、前の曲の終わりに 1.2 秒かぶせて入る
        a, _, head = _bgm_load(f)
        i0 = int(max(head if over else 0.0, ss - lead) * R.SR)   # 自動で移る時は、曲の頭の無音を飛ばす（谷を作らない）
        n = int((t1 - t0 + lead) * R.SR)
        a = a[i0:i0 + n].copy()
        if len(a) < n:                                   # 念のため（足りない分は無音。くり返さない）
            a = np.concatenate([a, np.zeros((n - len(a), 2), np.float32)])
        a *= 10 ** ((target + g - 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)) / 20)
        fi = int((1.0 if over else 0.1) * R.SR)
        fo = min(int((1.5 if k + 1 == len(plays) else (1.2 if nxt_over else 0.4)) * R.SR), n // 2)
        a[:fi] *= np.linspace(0, 1, fi)[:, None]
        a[-fo:] *= np.linspace(1, 0, fo)[:, None]
        j0 = max(0, int((t0 - lead) * R.SR))
        full[j0:j0 + len(a)] += a[:len(full) - j0]
    return full[:int((total + 1) * R.SR)]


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
    for b, s0 in zip(beats, starts):   # 動く背景（動画）は、コマが変わっても頭にもどさず、動画全体の時刻で流し続ける
        if b["bg"] is not None and str(b["bg"]).lower().endswith((".mp4", ".mov", ".webm")) and "bgt" not in b:
            b["bgt"] = s0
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
