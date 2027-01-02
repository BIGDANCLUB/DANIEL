"""ショート163：女がダイエットする時 大体こんな感じ（12/2 ユーザー指定：参考ショート「男がお金を使う時 大体こんな感じ」の型を完璧にまねる）。15.5秒。

python3 catmeme/short_163_diet_onna.py → out/short_163_diet_onna.mp4
- 参考（ほのぼの猫ミーム「男のお金の使い方ってこんな感じww」300万回）の作り（12/2 コマ送りで測った）：
  背景＝リビングのグレーのソファの写真を全面／上に黒い帯＋黄色い2行のタイトル／左に猫（白いふち）／右に品物の写真（ふちなし）／
  品物の上に黄色い値段／猫の上に白い字幕（黒いふち）／品物によって右下に白い名前
  時間：品物4つを約1.3秒ずつ（0〜1.53・〜2.80・〜4.13・〜5.40）同じ猫で「高すぎる！」→
  5.40〜8.53 女の子（「全部奢りでww」）・6.47 で字幕が「彼女を作る余裕なんてない」に変わる →
  8.53〜15.47 ゲーミングPC 30万円：8.53〜11.13 驚く猫（字幕なし）→ 11.13 うっとりの猫「めちゃくちゃ安いじゃん！」→ 13.83「これだけは絶対買うわ！」
  切り替えはすべてカット（つなぎの演出なし）。声なし・明るいコミカルな BGM
- 12/2 ユーザー指定：ラーメン（豚骨）・からあげ・寿司のシャリは拒否、タピオカミルクティーとスタバの新作フラペチーノにはメロメロ。カロリー表示
- カロリーはだいたいの目安（概要欄に注意書き）。オチ：タピオカ＋フラペチーノで豚骨ラーメンと同じくらい
- 写真（backgrounds/shorts_pic/163_diet）：bg_sofa（リビング・グレーのソファ）・p_karaage・p_shari・p_rice・p_ramen・p_tapioca・p_frappe。
  届くまでは仮（手もちの部屋の絵・写真なし）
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
D = os.path.join(HERE, "backgrounds", "shorts_pic", "163_diet")
STAND_BG = os.path.join(HERE, "backgrounds", "jidaraku", "home2", "h01_room_day.png")
YEL, WHITE, BLACK = (255, 224, 0), (255, 255, 255), (0, 0, 0)
TITLE = ([("女性の", (255, 224, 0)), ("ダイエット", (230, 30, 30))], [("あるある", (255, 224, 0))])   # 12/2 ユーザー指定：ダイエットは赤
NO_CAT, BOY_CAT, WOW_CAT, LOVE_CAT = "scream_standing_marmot", "cocky_dj_cat", "confused_i_dont_know_cat", "yell_orange_fat_cat"   # 12/2：うっとり猫は参考と同じ猫   # 12/2 ユーザー指定：怒る→叫ぶマーモット・驚く→戸惑う猫・ほかも変更
NO = "太るでしょ！"
HIT_CAT = "slap_cat_slaps_kitten"   # 12/2 ユーザー指定：彼氏の場面の彼女側は猫が猫を叩く素材   # 参考「高すぎる！」と同じくらい短く
# (始まり秒, 猫, 字幕, 写真, 上の黄色い文字, 右下の名前)　参考と同じ時刻
import render as _R
_L = len(_R.cat_audio("scream_standing_marmot")) / _R.SR   # マーモットの叫び1回分（約1.21秒）
# 12/2 ユーザー指定：マーモットの叫びに合わせて次の品物へ（叫び1回＝品物1つ。参考の約1.3秒とほぼ同じ）。彼氏の場面は叫び3回分（参考 3.13秒）
_T = [0, _L, 2 * _L, 3 * _L, 4 * _L, 5 * _L, 7 * _L]
TL = [
    (_T[0], NO_CAT, NO, "p_karaage", "約450kcal", "からあげ5個"),
    (_T[1], NO_CAT, NO, "p_rice", "約250kcal", "白ごはん1杯"),
    (_T[2], NO_CAT, NO, "p_shari", "約40kcal", "寿司のシャリ1貫"),
    (_T[3], NO_CAT, NO, "p_ramen", "約900kcal", "豚骨ラーメン"),
    (_T[4], HIT_CAT, NO, None, "深夜ラーメン行こww", "彼氏"),
    (_T[5], HIT_CAT, "彼氏と会う\n余裕なんてない", None, "深夜ラーメン行こww", "彼氏"),
    (_T[6], WOW_CAT, None, "p_tapioca_frappe", "約900kcal", "タピオカ＆新作フラペ"),
    (_T[6] + 2.60, LOVE_CAT, "めっちゃ\n映える！！", "p_tapioca_frappe", "約900kcal", "タピオカ＆新作フラペ"),
    (_T[6] + 5.30, LOVE_CAT, "これは\n飲むでしょ！", "p_tapioca_frappe", "約900kcal", "タピオカ＆新作フラペ"),
    (_T[6] + 6.94, LOVE_CAT, "甘くて\nおいしい♥", "p_tapioca_frappe", "約900kcal", "タピオカ＆新作フラペ"),   # 12/2 ユーザー指定：もう1場面
]
END = _T[6] + 8.94
YAPA = 0.55   # うっとり猫の素材で「ヤパーパ」が始まる秒（12/2 Gemini で確認：0.6〜1.8秒）
BGM = os.path.join(HERE, "bgm", "Not_Sure_Not_Care_60s.mp3")
SES = [(_T[6], "anime_conan_hirameki_idea_realize_truth", -2)]   # 12/2 ユーザー指定：コナンは単発   # 12/2 ユーザー指定：驚く所でコナン連打


def text_img(t, size, fill, st=None, align="left"):
    f = I.font(size)
    st = st or max(6, size // 10)
    lines = t.split("\n")
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    ws = [d0.textlength(ln, font=f) for ln in lines]
    lh = int(size * 1.08)
    im = Image.new("RGBA", (int(max(ws)) + st * 2 + 10, lh * len(lines) + st * 2 + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, (ln, w) in enumerate(zip(lines, ws)):
        x = st + (0 if align == "left" else (max(ws) - w) / 2)
        d.text((x, st + i * lh), ln, font=f, fill=fill + (255,), stroke_width=st, stroke_fill=BLACK + (255,))
    return im.crop(im.getbbox())


def fit(im, w, h):
    k = min(w / im.width, h / im.height)
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)


def photo(name):
    for ext in (".png", ".webp", ".jpg"):
        p = os.path.join(D, name + ext)
        if os.path.exists(p):
            im = Image.open(p).convert("RGBA")
            a = np.asarray(im).copy()
            if a[..., 3].min() == 255:   # 白い背景を抜く（参考どおり、ふちなしで置く）
                wh = (a[..., :3].min(2) > 238)
                a[..., 3] = np.where(wh, 0, 255).astype(np.uint8)
                im = Image.fromarray(a).filter(ImageFilter.SMOOTH)
            return im.crop(im.getbbox())
    return None


# 12/2 ユーザー指定：品物ごとに背景を対応するお店にする（絵はユーザーが出力）。品物の写真の名前 → 背景の名前
SHOP_BG = {"p_karaage": "bg_karaage", "p_rice": "bg_teishoku", "p_shari": "bg_sushi", "p_ramen": "bg_ramen",
           None: "bg_night_street", "p_tapioca_frappe": "bg_cafe"}


def base_img(ph=None):
    p = next((os.path.join(D, SHOP_BG.get(ph, "bg_sofa") + e) for e in (".png", ".webp", ".jpg")
              if os.path.exists(os.path.join(D, SHOP_BG.get(ph, "bg_sofa") + e))), None)
    p = p or next((os.path.join(D, "bg_sofa" + e) for e in (".png", ".webp", ".jpg") if os.path.exists(os.path.join(D, "bg_sofa" + e))), None)
    im = Image.open(p or STAND_BG).convert("RGB")
    k = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 230, W, 500), fill=BLACK + (255,))   # 参考：上の黒い帯
    for i, runs in enumerate(TITLE):
        parts = [text_img(t, 112, col, st=6) for t, col in runs]
        line = Image.new("RGBA", (sum(p.width for p in parts), max(p.height for p in parts)), (0, 0, 0, 0))
        x = 0
        for p in parts:
            line.alpha_composite(p, (x, line.height - p.height))
            x += p.width
        if line.width > W - 30:
            line = fit(line, W - 30, 200)
        im.alpha_composite(line, ((W - line.width) // 2, 250 + i * 122))
    return im


def outlined(fr, a, edge=10):
    m = (a > 0.4).astype(np.uint8) * 255
    big = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (edge * 2 + 1, edge * 2 + 1)))
    img = fr.astype(np.float32) / 255
    al = a.astype(np.float32)
    rim = (big > 0).astype(np.float32)
    out = img * al[..., None] + (1 - al[..., None]) * 1.0
    return out, np.maximum(al, rim)


def main(out_path):
    clips = {}
    statics, overs = [], []
    for t0, cat, cap, ph, top, lab in TL:
        im = base_img(ph)
        p = photo(ph) if ph else None
        if p is not None:
            p = fit(p, 400, 480)
            im.alpha_composite(p, (int(760 - p.width / 2), int(1225 - p.height)))   # 12/2 お店のカウンターの上に乗せる
        statics.append(np.asarray(im.convert("RGB"))[:, :, ::-1].astype(np.float32) / 255)
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))   # 文字は猫の上に重ねる
        if cap:
            c = text_img(cap, 112 if "\n" not in cap else 82, WHITE, st=8)   # 参考：1行は大きく・2行は小さめ
            c = fit(c, 560, 260) if c.width > 560 else c
            im.alpha_composite(c, (45, 700 - c.height))
        if top:
            t = text_img(top, 86 if len(top) < 10 else 62, YEL, st=8)
            im.alpha_composite(t, (min(W - t.width - 20, int(790 - t.width / 2)), 715))
        if lab:
            lb = text_img(lab, 84 if len(lab) < 8 else 64, WHITE, st=8)
            im.alpha_composite(lb, (W - lb.width - 15, 1170))
        overs.append(R.to_np(im))
        clips.setdefault(cat, R.Clip(cat))
        if lab == "彼氏":
            clips.setdefault(BOY_CAT, R.Clip(BOY_CAT))
    wav = out_path + ".wav"
    # 12/2 ユーザー指定：BGM なし・マーモットの叫びを入れる（拒否している間 0〜8.53秒、素材の音をそのまま）
    au = R.cat_audio(NO_CAT)
    t_end = TL[4][0]
    ln = int(t_end * R.SR)
    au = np.tile(au, (ln // len(au) + 1, 1))[:ln] if au.ndim == 2 else np.tile(au, ln // len(au) + 1)[:ln]
    fo = int(0.15 * R.SR)
    au[-fo:] *= np.linspace(1, 0, fo)[:, None] if au.ndim == 2 else np.linspace(1, 0, fo)
    lv = R.cat_audio(LOVE_CAT)   # 12/2 ユーザー指定：うっとり猫の声も入れる
    full = np.zeros((int(END * R.SR) + R.SR, 2), np.float32)
    full[:len(au)] += au
    ha = R.cat_audio(BOY_CAT)[int(0.2 * R.SR):]   # 12/2 ユーザー指定：彼氏の場面は DJ 猫の曲を流す（絵と同じ所から）
    j0, j1 = int(TL[4][0] * R.SR), int(TL[6][0] * R.SR)
    ha = np.tile(ha, ((j1 - j0) // len(ha) + 1, 1))[: j1 - j0].copy()
    ha[-int(0.1 * R.SR):] *= np.linspace(1, 0, int(0.1 * R.SR))[:, None]
    full[j0:j1] += ha
    for k7, k8 in ((7, 8), (8, 9), (9, None)):   # 12/2 ユーザー指定：素材（字幕）が変わった直後に声を出す
        i0 = int(TL[k7][0] * R.SR)
        i1 = int((TL[k8][0] if k8 else END) * R.SR)
        seg = lv[int(YAPA * R.SR): int(YAPA * R.SR) + i1 - i0].copy()   # 切り替わった直後から「ヤパーパ」
        fo = min(int(0.08 * R.SR), len(seg))
        seg[-fo:] *= np.linspace(1, 0, fo)[:, None]
        full[i0:i0 + len(seg)] += seg
    au = full
    cat_wav = out_path + ".cat.f32"
    au.astype(np.float32).tofile(cat_wav)
    ins, fl = ["-f", "f32le", "-ar", str(R.SR), "-ac", "2", "-i", cat_wav], [f"[0]apad=whole_dur={END}[b]"]
    for j, (t, se, g) in enumerate(SES):
        f = next(os.path.join(HERE, "se", se + e) for e in (".mp3", ".wav") if os.path.exists(os.path.join(HERE, "se", se + e)))
        ins += ["-i", f]
        fl.append(f"[{j + 1}]volume={g}dB,adelay={int(t * 1000)}|{int(t * 1000)}[s{j}]")   # 12/2 コナン連打を少し遅く
    fl.append("[b]" + "".join(f"[s{j}]" for j in range(len(SES))) + f"amix=inputs={len(SES) + 1}:normalize=0[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[o]", "-t", f"{END}",
                    "-ar", "44100", "-ac", "2", wav], check=True)
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac",
                             "-b:a", "192k", "-t", f"{END}", "-movflags", "+faststart", out_path], stdin=subprocess.PIPE)
    n = int(round(END * FPS))
    starts = [x[0] for x in TL] + [END]
    seg_t0 = {}
    for f in range(n):
        t = f / FPS
        k = max(i for i in range(len(TL)) if starts[i] <= t + 1e-6)
        t0, cat, cap, ph, top, lab = TL[k]
        out = statics[k].copy()
        first = next(i for i in range(k + 1) if all(TL[j][1] == cat for j in range(i, k + 1)))
        if cat == LOVE_CAT:   # うっとり猫は字幕が変わるたびに頭から（声と口をそろえる）
            first = k
        seg_t0.setdefault(first, starts[first])
        lt = t - starts[first]
        for cname, (cx, bottom, h) in ([(cat, (265, 1240, 530))] + ([(BOY_CAT, (760, 1240, 420))] if lab == "彼氏" else [])):
            fr, a = clips[cname].frame(lt + (0.0 if cname == NO_CAT else YAPA if cname == LOVE_CAT else 0.2))   # マーモットは叫びと絵をそろえる
            y0, y1, x0, x1 = I.clip_bbox(cname)
            fr, a = fr[y0:y1, x0:x1], a[y0:y1, x0:x1]
            s = min(h / fr.shape[0], (560 if cname == BOY_CAT else 500) / fr.shape[1])
            w2, h2 = max(1, int(fr.shape[1] * s)), max(1, int(fr.shape[0] * s))
            fr = cv2.resize(fr, (w2, h2), interpolation=cv2.INTER_AREA)
            a = cv2.resize(a.astype(np.float32), (w2, h2), interpolation=cv2.INTER_AREA)
            img, al = outlined(fr, a)
            I.over(out, img, al, int(cx - w2 / 2), int(bottom - h2))
        oi, oa = overs[k]
        I.over(out, oi, oa, 0, 0)
        proc.stdin.write((np.clip(out, 0, 1) * 255).astype(np.uint8).tobytes())
    proc.stdin.close()
    proc.wait()
    os.remove(wav)
    os.remove(cat_wav)
    print("->", out_path)


if __name__ == "__main__":
    main(os.path.join(HERE, "out", "short_163_diet_onna.mp4"))
