"""ショート168：平成の自分に言っても信じないこと（マクドナルドの値段・12/5 ユーザー指定）。約25秒。

python3 catmeme/short_168_mac_heisei_ref.py → out/short_168_mac_heisei_ref.mp4（12/6 参考どおりの形の版。本番は short_168_mac_heisei.py のいつもの構図）
- 12/5 ユーザー提供の参考（「5年前の自分に言っても信じないこと／やよい軒」）と同じ作り：
  上の黒い帯に白い太字（キーワードは赤）・緑の枠の札（商品名）・左「現在」（青）右「平成」（赤）の見出し・まん中の黒い線・
  見出しのすぐ下に黒い字（白ふち）のセリフ（金額は赤）・猫は大きく下に（右の猫は左に少し重なる）・商品の写真は下のまん中に重ねる
- 流れ：札と左の猫・現在のセリフ（ドン）→ 右の猫・平成のセリフ（ピコン・猫の声）。テンポは速め
- 値段（税込・標準店舗）：現在＝2026年2月25日の価格改定後。平成＝ハンバーガー59円（2002年8月〜）、
  チーズバーガー80円（2000〜02年の平日価格）、ビッグマック280円（1995年）、ポテトS 150円（2013年＝平成25年。12/6 写真がSなのでMから変更・現在220円）、
  てりやきマックバーガー199円（2003年7月まで・現在400円＝公式）、ナゲット5ピース199円（2005年2月まで・現在290円＝公式）
- 写真はユーザーが用意（backgrounds/shorts_pic/168_mac/p_*.png）。無いときは写真なしで出す
"""
import os
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import income_short as I
import render as R

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
D = os.path.join(HERE, "backgrounds", "shorts_pic", "168_mac")
BG = os.path.join(HERE, "backgrounds", "jidaraku", "19_mac", "mc02_seat.png")
BLACK, WHITE = (0, 0, 0), (255, 255, 255)
RED, BLUE, GREEN = (235, 30, 40), (60, 50, 235), (40, 150, 40)

TITLE = ["平成の自分に", "言っても{r}信じないこと"]
HEADS = ("現在", "平成")
ROWS = [   # (札, 左の猫, 現在のセリフ, 右の猫, 平成のセリフ, 写真)
    ("ハンバーガー", "smug_squint_bicolor_cat", "ハンバーガーが\n{r}190円{k}だぜ", "laugh_laughing_dog", "どんな嘘だよ\n今{r}59円{k}だよ？", "p_hamburger"),
    ("チーズバーガー", "stare_lying_tabby_cat", "チーズバーガーが\n{r}240円{k}だぜ", "mock_swinging_cat", "平日なら\n{r}80円{k}だろｗ", "p_cheese"),
    ("てりやきマックバーガー", "think_chin_paw_orange_cat", "てりやきが\n{r}400円{k}だぜ", "yell_orange_fat_cat", "倍じゃんｗ\n{r}199円{k}だろ", "p_teriyaki"),
    ("ナゲット5ピース", "stare_big_eyes_tabby_kitten", "ナゲット5個で\n{r}290円{k}だぜ", "rizz_cat_rizz", "冗談きつい\n{r}199円{k}だよ", "p_nugget"),
    ("ポテトS", "sad_looking_away_tabby", "ポテトSが\n{r}220円{k}だぜ", "surprise_big_pupils_cat", "盛りすぎｗ\n{r}150円{k}だよ？", "p_potato"),
    ("ビッグマック", "huh_huh_cat", "ビッグマックが\n{r}500円{k}だぜ", "eat_pop_cat", "ワンコインｗ\n{r}280円{k}だよ", "p_bigmac"),
    ("ビッグマックセット", "despair_dramatic_kitten", "セットだと\n{r}770円{k}だぜ", "scream_phone_orange_cat", "定食屋\n行くわ{r}（失神）", "p_bigmac_set"),
]
T_L, T_R = 1.5, 2.3   # 左だけの時間・右が出てからの時間（速め）
ROW = T_L + T_R
END = ROW * len(ROWS)

LX, RX = 270, 815      # 左右の中心
LINE_X = 548


def font(size):
    return I.font(size)


def runs_img(mk, size, st, base=BLACK, scol=WHITE):
    """「ハンバーガーが\n{r}190円{k}だぜ」→ 行ごとに色を切りかえた画像（まん中そろえ）。"""
    cols = dict(r=RED, k=base, w=WHITE, b=BLUE)
    f = font(size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    lines = []
    col = base
    for ln in mk.split("\n"):
        segs = []
        for part in ln.split("{"):
            if "}" in part:
                key, part = part.split("}", 1)
                col = cols[key]
            if part:
                segs.append((part, col))
        lines.append(segs)
    ws = [sum(d0.textlength(t, font=f) for t, _ in segs) for segs in lines]
    lh = int(size * 1.12)
    im = Image.new("RGBA", (int(max(ws)) + st * 2 + 10, lh * len(lines) + st * 2 + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, (segs, w) in enumerate(zip(lines, ws)):
        x = st + (max(ws) - w) / 2
        for t, c in segs:
            d.text((x, st + i * lh), t, font=f, fill=c + (255,), stroke_width=st, stroke_fill=scol + (255,))
            x += d0.textlength(t, font=f)
    return im.crop(im.getbbox())


def fit(im, w, h):
    k = min(w / im.width, h / im.height, 1.0)
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)


def put(base, im, cx, cy):
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def photo(name):
    for ext in (".png", ".webp", ".jpg", ".jpeg"):
        p = os.path.join(D, name + ext)
        if os.path.exists(p):
            im = Image.open(p).convert("RGBA")
            im = fit(im, 470, 430) if im.width > 470 or im.height > 430 else im.resize(
                (int(im.width * min(470 / im.width, 430 / im.height)), int(im.height * min(470 / im.width, 430 / im.height))), Image.LANCZOS)
            fr = Image.new("RGBA", (im.width + 12, im.height + 12), WHITE + (255,))   # 参考：写真は白い細いふち
            fr.alpha_composite(im, (6, 6))
            return fr
    return None


def base_img():
    im = Image.open(BG).convert("RGB")
    k = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H)).filter(ImageFilter.GaussianBlur(2)).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 300), fill=BLACK + (255,))   # 参考：上の黒い帯（白い太字・黒い帯なのでふちは黒）
    for i, mk in enumerate(TITLE):
        t = runs_img(mk, 104, 5, base=WHITE, scol=BLACK)
        t = fit(t, W - 40, 200)
        put(im, t, W / 2, 100 + i * 115)
    return im


def tag_img(t):
    tx = runs_img(t, 96 if len(t) <= 6 else int(96 * 6 / len(t) * 1.15), 0, base=GREEN)
    tx = fit(tx, 600, 140)
    box = Image.new("RGBA", (max(tx.width + 70, 420), tx.height + 50), GREEN + (255,))
    ImageDraw.Draw(box).rectangle((8, 8, box.width - 9, box.height - 9), fill=WHITE + (255,))
    put(box, tx, box.width / 2, box.height / 2)
    return box


def outlined(fr, a, edge=8):
    m = (a > 0.4).astype(np.uint8) * 255
    big = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (edge * 2 + 1, edge * 2 + 1)))
    img = fr.astype(np.float32) / 255
    al = a.astype(np.float32)
    rim = (big > 0).astype(np.float32)
    out = img * al[..., None] + (1 - al[..., None]) * 1.0
    return out, np.maximum(al, rim)


def pop(im, t):
    """ポンと出る（0.12秒で 70%→100%）。"""
    if t >= 0.12:
        return im
    k = 0.7 + 0.3 * t / 0.12
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BILINEAR)


def main(out_path):
    bg = base_img()
    heads = (runs_img("{b}" + HEADS[0], 120, 7, base=BLUE), runs_img("{r}" + HEADS[1], 120, 7, base=RED))
    rows = []
    for tag, lc, lt, rc, rt, ph in ROWS:
        rows.append(dict(tag=tag_img(tag), lc=lc, rc=rc, lt=fit(runs_img(lt, 80, 8), 520, 250), rt=fit(runs_img(rt, 80, 8), 520, 250),
                         ph=photo(ph)))
    clips = {}
    for r in rows:
        for c in (r["lc"], r["rc"]):
            clips.setdefault(c, R.Clip(c))

    # 音：段のはじめにドン（最後の2段は爆発）・右が出たらピコン＋右の猫の声
    full = np.zeros((int(END * R.SR) + R.SR, 2), np.float32)
    ses = []
    for k, r in enumerate(rows):
        t0 = k * ROW
        ses.append((t0, "explosion_chudoon" if k >= len(rows) - 2 else "don_hit", -4))
        ses.append((t0 + T_L, "pikon", -3))
        au = R.cat_audio(r["rc"])
        if au is not None:
            seg = au[: int(T_R * R.SR)].copy()
            if seg.ndim == 1:
                seg = np.stack([seg, seg], 1)
            fo = min(int(0.08 * R.SR), len(seg))
            seg[-fo:] *= np.linspace(1, 0, fo)[:, None]
            i0 = int((t0 + T_L) * R.SR)
            full[i0:i0 + len(seg)] += seg * 0.8
    wav, cat_wav = out_path + ".wav", out_path + ".cat.f32"
    full.astype(np.float32).tofile(cat_wav)
    ins, fl = ["-f", "f32le", "-ar", str(R.SR), "-ac", "2", "-i", cat_wav], [f"[0]apad=whole_dur={END}[b]"]
    for j, (t, se, g) in enumerate(ses):
        f = next(os.path.join(HERE, "se", se + e) for e in (".mp3", ".wav") if os.path.exists(os.path.join(HERE, "se", se + e)))
        ins += ["-i", f]
        fl.append(f"[{j + 1}]volume={g}dB,adelay={int(t * 1000)}|{int(t * 1000)}[s{j}]")
    fl.append("[b]" + "".join(f"[s{j}]" for j in range(len(ses))) + f"amix=inputs={len(ses) + 1}:normalize=0[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[o]", "-t", f"{END}",
                    "-ar", "44100", "-ac", "2", wav], check=True)

    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac",
                             "-b:a", "192k", "-t", f"{END}", "-movflags", "+faststart", out_path], stdin=subprocess.PIPE)
    n = int(round(END * FPS))
    cache = {}
    for f in range(n):
        t = f / FPS
        k = min(int(t // ROW), len(rows) - 1)
        r = rows[k]
        lt = t - k * ROW
        right = lt >= T_L
        key = (k, right)
        if key not in cache:   # 動かない部分（背景・札・見出し・線）
            im = bg.copy()
            put(im, r["tag"], W / 2, 410)
            put(im, heads[0], LX, 585)
            put(im, heads[1], RX, 585)
            ImageDraw.Draw(im).rectangle((LINE_X - 7, 650, LINE_X + 7, 1120), fill=BLACK + (255,))
            cache = {key: np.asarray(im.convert("RGB"))[:, :, ::-1].astype(np.float32) / 255}
        out = cache[key].copy()
        # 猫：左は大きく左下・右は少し小さく右下（左に少し重なる）
        for cname, cx, bottom, hh, ww, tt in ((r["lc"], 265, 1600, 760, 520, lt),) + (((r["rc"], 790, 1560, 640, 560, lt - T_L),) if right else ()):
            fr, a = clips[cname].frame(max(0.0, tt))
            y0, y1, x0, x1 = I.clip_bbox(cname)
            fr, a = fr[y0:y1, x0:x1], a[y0:y1, x0:x1]
            s = min(hh / fr.shape[0], ww / fr.shape[1]) * (0.85 + 0.15 * min(1.0, tt / 0.12))
            w2, h2 = max(1, int(fr.shape[1] * s)), max(1, int(fr.shape[0] * s))
            fr = cv2.resize(fr, (w2, h2), interpolation=cv2.INTER_AREA)
            a = cv2.resize(a.astype(np.float32), (w2, h2), interpolation=cv2.INTER_AREA)
            img, al = outlined(fr, a)
            I.over(out, img, al, int(min(max(cx - w2 / 2, 0), W - w2)), int(bottom - h2))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))   # セリフと写真は猫の手前
        put(ov, pop(r["lt"], lt), LX, 700 + r["lt"].height / 2 - 40)
        if right:
            put(ov, pop(r["rt"], lt - T_L), RX, 700 + r["rt"].height / 2 - 40)
        if r["ph"] is not None:
            put(ov, pop(r["ph"], lt), W / 2, 1450)
        oi, oa = R.to_np(ov)
        I.over(out, oi, oa, 0, 0)
        proc.stdin.write((np.clip(out, 0, 1) * 255).astype(np.uint8).tobytes())
    proc.stdin.close()
    proc.wait()
    os.remove(wav)
    os.remove(cat_wav)
    print("->", out_path, f"({END:.1f}s)")


if __name__ == "__main__":
    main(os.path.join(HERE, "out", "short_168_mac_heisei_ref.mp4"))
