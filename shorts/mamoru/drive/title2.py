"""冒頭タイトル（短い版）：最初から帯、⚠はふわっと点滅、下に水無瀬（腰から上・紙の切り絵）：疑問 → 笑顔、
顔の左右にキーワードの小物（カプセル薬）、背景は本編の場面をうっすら透かす。読み上げが終わったらすぐ本編へ。
usage: python3 title2.py <背景の画像> <out.mp4> [speaker] [設定.json]
設定.json：{"case": 事件名, "q1": "どうすれば", "q2": 問い, "call": 読み上げ, "props": "capsule"|"police", "cards": ["T01","T03"]}"""
import json
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import title as T  # noqa: E402

W, H, FPS, SR = T.W, T.H, T.FPS, T.SR
CUT = os.path.join(HERE, "..", "paper", "cut")
PAPER = (243, 234, 214)
INK = (96, 62, 34)


def paper_card(png, height):
    """切り抜いた絵を、紙の切り絵に：クリーム色の紙のふち＋茶色の細い線＋紙の手ざわり。"""
    im = Image.open(png).convert("RGBA")
    k = height / im.height
    im = im.resize((int(im.width * k), int(height)), Image.LANCZOS)
    a = im.getchannel("A")
    pad = 30
    big = Image.new("L", (im.width + pad * 2, im.height + pad), 0)
    big.paste(a, (pad, pad))
    rim = big.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 110 else 0)
    line = rim.filter(ImageFilter.MaxFilter(5))
    card = Image.new("RGBA", big.size, (0, 0, 0, 0))
    card.paste((*INK, 255), (0, 0), line)
    rng = np.random.default_rng(3)
    tex = (rng.random((big.size[1], big.size[0])) * 18 - 9).astype(np.int16)
    pc = np.clip(np.array(PAPER, np.int16)[None, None, :] + tex[:, :, None], 0, 255).astype(np.uint8)
    card.paste(Image.fromarray(pc, "RGB").convert("RGBA"), (0, 0), rim)
    card.alpha_composite(im, (pad, pad))
    return card


def capsule(angle, scale=1.0, c1=(214, 52, 52), c2=(250, 248, 240)):
    """カプセル薬（紙の小物）：半分が赤・半分が白、茶色のふち、光。"""
    w, h = int(190 * scale), int(78 * scale)
    m = 14
    im = Image.new("RGBA", (w + m * 2, h + m * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((m - 6, m - 6, m + w + 6, m + h + 6), (h + 12) // 2, fill=(*PAPER, 255), outline=(*INK, 255), width=4)   # 紙のふち
    d.rounded_rectangle((m, m, m + w, m + h), h // 2, fill=(*c2, 255), outline=(60, 40, 30, 255), width=3)
    half = Image.new("L", im.size, 0)
    ImageDraw.Draw(half).rounded_rectangle((m, m, m + w, m + h), h // 2, fill=255)
    left = Image.new("L", im.size, 0)
    ImageDraw.Draw(left).rectangle((0, 0, m + w // 2, im.height), fill=255)
    im.paste((*c1, 255), (0, 0), Image.fromarray(np.minimum(np.asarray(half), np.asarray(left))))
    d.line((m + w // 2, m + 3, m + w // 2, m + h - 3), fill=(60, 40, 30, 255), width=3)
    d.rounded_rectangle((m + h // 3, m + h // 5, m + w - h // 3, m + h // 3), h // 10, fill=(255, 255, 255, 150))   # 光
    d.rounded_rectangle((m, m, m + w, m + h), h // 2, outline=(60, 40, 30, 255), width=3)
    return im.rotate(angle, resample=Image.BICUBIC, expand=True)


CHIRIN = os.path.join(HERE, "..", "sfx", "chirin.mp3")    # ユーザー提供の「チリン」


def chirin():
    if not os.path.exists(CHIRIN):
        return T.chime()
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", CHIRIN, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    return x / (np.abs(x).max() + 1e-9) * 0.5


def _font(size):
    from PIL import ImageFont
    f = ImageFont.truetype(os.path.join(HERE, "..", "..", "fonts", "NotoSansJP[wght].ttf"), size)
    try:
        f.set_variation_by_axes([900])
    except Exception:
        pass
    return f


def _paper_rim(im, r=10):
    """小物に紙のふち（クリーム色＋茶色の細い線）をつける。"""
    a = im.getchannel("A")
    pad = r + 4
    big = Image.new("L", (im.width + pad * 2, im.height + pad * 2), 0)
    big.paste(a, (pad, pad))
    rim = big.filter(ImageFilter.MaxFilter(r * 2 + 1)).point(lambda v: 255 if v > 100 else 0)
    line = rim.filter(ImageFilter.MaxFilter(5))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    out.paste((*INK, 255), (0, 0), line)
    out.paste((*PAPER, 255), (0, 0), rim)
    out.alpha_composite(im, (pad, pad))
    return out


def prop_phone(angle, scale=1.0):
    """着信中のスマホ（紙の小物）。"""
    w, h = int(150 * scale), int(270 * scale)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), int(26 * scale), fill=(30, 32, 38, 255))
    d.rounded_rectangle((8 * scale, 8 * scale, w - 8 * scale, h - 8 * scale), int(20 * scale), fill=(48, 64, 104, 255))
    cx = w // 2
    d.ellipse((cx - 30 * scale, 60 * scale, cx + 30 * scale, 120 * scale), fill=(160, 166, 180, 255))
    d.text((cx, 90 * scale), "?", font=_font(int(44 * scale)), fill=(255, 255, 255, 255), anchor="mm")
    d.rectangle((cx - 44 * scale, 140 * scale, cx + 44 * scale, 150 * scale), fill=(255, 255, 255, 220))
    d.ellipse((cx - 50 * scale, 200 * scale, cx - 14 * scale, 236 * scale), fill=(226, 60, 60, 255))
    d.ellipse((cx + 14 * scale, 200 * scale, cx + 50 * scale, 236 * scale), fill=(60, 190, 90, 255))
    return _paper_rim(im).rotate(angle, resample=Image.BICUBIC, expand=True)


def prop_badge(angle, scale=1.0):
    """警察手帳のような黒い手帳（金の記章）。"""
    w, h = int(170 * scale), int(210 * scale)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), int(12 * scale), fill=(40, 26, 20, 255), outline=(14, 10, 8, 255), width=3)
    cx = w // 2
    d.ellipse((cx - 46 * scale, 30 * scale, cx + 46 * scale, 122 * scale), fill=(214, 176, 64, 255))
    d.regular_polygon((cx, 76 * scale, 34 * scale), 5, fill=(168, 128, 40, 255))
    d.rectangle((24 * scale, 148 * scale, w - 24 * scale, 158 * scale), fill=(214, 176, 64, 220))
    d.rectangle((24 * scale, 172 * scale, w - 60 * scale, 180 * scale), fill=(214, 176, 64, 170))
    return _paper_rim(im).rotate(angle, resample=Image.BICUBIC, expand=True)


def prop_warrant(angle, scale=1.0):
    """逮捕状のような紙（ニセ物）：白い紙に黒い字と赤い印。"""
    w, h = int(190 * scale), int(250 * scale)
    im = Image.new("RGBA", (w, h), (250, 248, 240, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), outline=(150, 150, 150, 255), width=2)
    d.text((w // 2, 42 * scale), "逮捕状", font=_font(int(40 * scale)), fill=(20, 20, 24, 255), anchor="mm")
    for k in range(6):
        d.rectangle((24 * scale, (88 + 22 * k) * scale, (w - 24 - 18 * (k % 2)) * scale, (95 + 22 * k) * scale), fill=(120, 120, 124, 255))
    d.ellipse((w - 74 * scale, h - 64 * scale, w - 24 * scale, h - 14 * scale), outline=(210, 40, 40, 255), width=max(2, int(5 * scale)))
    return _paper_rim(im).rotate(angle, resample=Image.BICUBIC, expand=True)


def background(src):
    """本編の場面をうっすら：明るく白っぽく、少しぼかす。"""
    im = Image.open(src).convert("RGB").resize((W, H))
    im = T.grade(im).filter(ImageFilter.GaussianBlur(3))
    a = np.asarray(im).astype(np.float32)
    a = a * 0.45 + 255 * 0.55
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")


def shadowed(g, card, x, y, sq=1.0, rot=0.0):
    """紙の切り絵を置く（影つき）。sq：横のつぶれ（めくり）。"""
    c = card
    if sq < 0.999:
        c = c.resize((max(2, int(c.width * sq)), c.height))
    if abs(rot) > 1e-3:
        c = c.rotate(rot, resample=Image.BICUBIC, expand=True, center=(c.width / 2, c.height))
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0))
    sh.paste((40, 24, 10, 120), (0, 0), c.getchannel("A").filter(ImageFilter.GaussianBlur(10)))
    g.alpha_composite(sh, (int(x - c.width / 2 + 14), int(y - c.height + 18)))
    g.alpha_composite(c, (int(x - c.width / 2), int(y - c.height)))



def _items_banner(g, t, appear=None):
    """一人暮らしアイテム用の冒頭の帯：クリーム色の紙（下のふちは波形に切った紙）、コーラル色の札、
    見出し2行（こげ茶／コーラルの丸ゴシック、白いふち）。注意の帯（黄色と黒）は使わない。"""
    import math as _m
    from PIL import ImageFont as _IF
    fpath = os.path.join(HERE, "..", "..", "fonts", "MPLUSRounded1c-ExtraBold.ttf")
    F_ = lambda n: _IF.truetype(fpath, n)
    Y1 = T.BAND_Y1
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    wave_ = [(x, Y1 - 18 + 14 * _m.sin(x / 38.0)) for x in range(0, W + 8, 8)]
    sh = Image.new("RGBA", g.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(0, 0), (W, 0)] + [(x, y + 14) for x, y in wave_[::-1]], fill=(70, 40, 20, 110))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d.polygon([(0, 0), (W, 0)] + wave_[::-1], fill=(248, 238, 218, 246))
    rng = np.random.default_rng(11)
    for _ in range(70):                                              # うすい水玉
        x, y = rng.uniform(0, W), rng.uniform(20, Y1 - 50)
        r = rng.uniform(6, 14)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 196, 160, 90))
    d.line(wave_, fill=(190, 140, 100, 255), width=4)
    # 札：「冬のズボラ便利アイテム」
    fs_ = getattr(T, "CASE_MAX", 84)                       # 札の字の大きさ（設定.json の case_max / case_pad で大きくできる）
    pad_ = getattr(T, "CASE_PAD", 50)
    while F_(fs_).getlength(T.CASE) > W - 70 - 2 * pad_:
        fs_ -= 2
    f = F_(fs_)
    name = T.CASE
    tw = f.getlength(name)
    cy = max(132, 48 + fs_ * 0.82)
    d.rounded_rectangle((W / 2 - tw / 2 - pad_, cy - fs_ * 0.82, W / 2 + tw / 2 + pad_, cy + fs_ * 0.82), int(fs_ * 0.82), fill=(232, 115, 90, 255), outline=(255, 255, 255, 255), width=6)
    d.text((W / 2, cy), name, font=f, fill=(255, 255, 255, 255), anchor="mm")
    # 見出し2行（少し大きく出て、もとの大きさに）
    for k, (s_, y, col) in enumerate(((T.Q1, 330, (92, 58, 34)), (T.Q2, 525, (226, 72, 58)))):
        uk = ((appear - 0.05 - 0.12 * k) / 0.18) if appear is not None else (t - 0.4 - 0.15 * k) / 0.22
        if uk <= 0:
            continue
        small = (T.Q1_SMALL if k == 0 else "") or ""      # 1行目の終わりの「の」などを小さく（そのぶん本体を大きく）
        if small and s_.endswith(small):
            s_ = s_[: -len(small)]
        size = 170
        while F_(size).getlength(s_) + F_(int(size * 0.5)).getlength(small) > W - 60:
            size -= 4
        sc = 1.0 + 0.2 * max(0.0, 1 - uk) if uk < 1 else 1.0
        ff = F_(int(size * sc))
        fsm = F_(int(size * 0.5 * sc))
        wbig, wsm = ff.getlength(s_), (fsm.getlength(small) if small else 0)
        x0 = W / 2 - (wbig + wsm) / 2
        hl = Image.new("RGBA", g.size, (0, 0, 0, 0))
        dh = ImageDraw.Draw(hl)
        dl = ImageDraw.Draw(lay)
        for (tx, fnt, xx, yy) in ((s_, ff, x0, y), (small, fsm, x0 + wbig, y + size * 0.22)):
            if not tx:
                continue
            dh.text((xx + 4, yy + 7), tx, font=fnt, fill=(80, 40, 20, 120), anchor="lm", stroke_width=14, stroke_fill=(80, 40, 20, 120))
        lay.alpha_composite(hl.filter(ImageFilter.GaussianBlur(5)))
        for (tx, fnt, xx, yy) in ((s_, ff, x0, y), (small, fsm, x0 + wbig, y + size * 0.22)):
            if tx:
                dl.text((xx, yy), tx, font=fnt, fill=(*col, 255), anchor="lm", stroke_width=12, stroke_fill=(255, 255, 255, 255))
    g.alpha_composite(lay)

def main(bg_src, out):
    speaker = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    T.SPEAKER = speaker
    cfg = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
    T.CASE = cfg.get("case", T.CASE)
    T.Q1, T.Q2 = cfg.get("q1", T.Q1), cfg.get("q2", T.Q2)
    T.CALL = cfg.get("call", T.CALL)
    hk = cfg.get("hook")                     # つかみ：1コマ目から事件のいちばん強い画＋強い一言（字は1行10字まで）
    xh = None
    TH = 0.0
    if hk:
        q = (T.CALL, T.Q1, T.Q2)
        if hk.get("call_parts"):            # 一言を分けて読む（最初の「えっ！」はふつうの速さで、はっきり）
            segs = []
            for part in hk["call_parts"]:
                txt, sp = part[0], part[1]
                spk = part[2] if len(part) > 2 else T.SPEAKER      # 声のスタイル（同じ四国めたん）を一言だけ変えられる
                aq = json.loads(T.post("/audio_query", None, {"text": txt, "speaker": spk}))
                aq.update(speedScale=sp, pitchScale=0.0, intonationScale=1.3, prePhonemeLength=0.02, postPhonemeLength=0.04, outputSamplingRate=SR, outputStereo=False)
                if not segs and hk.get("first_vowel"):      # 最初の「え」を長く・少し高く（短いと効果音に埋もれる）
                    m0 = aq["accent_phrases"][0]["moras"][0]
                    m0["vowel_length"] = hk["first_vowel"]
                    m0["pitch"] = m0.get("pitch", 5.8) + 0.35
                import io as _io
                with wave.open(_io.BytesIO(T.post("/synthesis", aq, {"speaker": spk}))) as w_:
                    segs.append(np.frombuffer(w_.readframes(w_.getnframes()), np.int16).astype(np.float32) / 32768)
            xh = np.concatenate([segs[0], np.zeros(int(0.03 * SR), np.float32)] + segs[1:])
        else:
            T.CALL = hk["call"]
            xh = T.voice()
        T.CALL = q[0]
        TH = hk.get("voice_at", 0.2 if hk.get("style") == "scene" else 0.05) + len(xh) / SR + 0.12
        if hk.get("style") != "card":
            hfr = sorted(f for f in os.listdir(hk["dir"]) if f.startswith("f_") and f.endswith(".png"))
            hfr = [f for f in hfr if hk["f0"] <= int(f[2:6]) <= hk["f1"]] or hfr
    x = T.voice()
    v0 = TH + 0.08
    vend = v0 + len(x) / SR
    dur = vend + cfg.get("tail", 0.45)       # 言い終わったら、すぐ本編へ
    n = int(round(dur * FPS))
    bg = background(bg_src)
    top = T.BAND_Y1 - 20
    hgt = H - top + 40                       # 帯の下いっぱい（腰は画面の下で切れる）
    hgt = int(hgt * cfg.get("card_scale", 1.0))   # 水無瀬の大きさ（1より小さいと、頭が帯の下に見える）
    ck = cfg.get("cards", ["T01", "T03"])
    cards = {"Q": paper_card(os.path.join(CUT, f"{ck[0]}.png"), hgt), "A": paper_card(os.path.join(CUT, f"{ck[1]}.png"), hgt)}
    if cfg.get("band") == "items":            # 一人暮らしアイテム：注意のしまをやめ、紙のやさしい色のしま・★に
        def _stripes(d, y0, y1, phase=0.0, k=1.0):
            d.rectangle((0, y0, W, y1), fill=(246, 236, 214, 255))
            x = -92 + phase
            while x < W + 92:
                d.polygon([(x, y1), (x + 46, y0), (x + 92, y0), (x + 46, y1)], fill=(int(236 * k), int(140 * k), int(80 * k), 255))
                x += 92
        def _star(d, cx, cy, r, on=1.0):
            import math as _m
            pts = [(cx + (r if i % 2 == 0 else r * 0.45) * _m.sin(i * _m.pi / 5), cy - (r if i % 2 == 0 else r * 0.45) * _m.cos(i * _m.pi / 5)) for i in range(10)]
            d.polygon(pts, fill=(255, 214, 80, int(255 * on)), outline=(20, 16, 10, int(255 * on)))
        T.hazard, T.caution_tri = _stripes, _star
        T.banner = _items_banner              # 帯そのものも、紙のやさしい見た目に（黄色と黒の帯はやめる）
        T.BAND_Y1 = cfg.get("band_h", 700)
        T.Q1_SMALL = cfg.get("q1_small", "")
        T.CASE_MAX, T.CASE_PAD = cfg.get("case_max", 84), cfg.get("case_pad", 50)     # 帯を太く（その分、下の水無瀬は小さくなる）
    if cfg.get("props") == "items":            # 紹介する商品の紙の小物（shop.py）
        import importlib.util as _iu
        _sp = _iu.spec_from_file_location("shop", cfg["props_module"])
        _SH = _iu.module_from_spec(_sp); sys.path.insert(0, os.path.dirname(cfg["props_module"])); _sp.loader.exec_module(_SH)
        def _sz(im, h, rot=0):
            im = im.resize((int(im.width * h / im.height), int(h)), Image.LANCZOS)
            return im.rotate(rot, resample=Image.BICUBIC, expand=True)
        caps = [(_sz(_SH.prop_dakimakura(0).rotate(90, expand=True), 150, -10), 160, 900, 0.0), (_sz(_SH.prop_pocket(0), 170, 12), 150, 1210, 1.3),
                (_sz(_SH.prop_hub(0, "22℃", True), 190, 10), 920, 900, 0.7), (_sz(_SH.prop_xr(0), 120, -14), 940, 1200, 2.1)]
    elif cfg.get("props") == "police":
        caps = [(prop_phone(-14, 1.0), 165, 860, 0.0), (prop_badge(16, 0.8), 130, 1160, 1.3),
                (prop_warrant(12, 0.95), 915, 860, 0.7), (prop_phone(-20, 0.7), 965, 1150, 2.1)]
    elif cfg.get("props") == "none":           # 絵の中にグッズが描いてある時は、浮かぶ小物を出さない
        caps = []
    else:
        caps = [(capsule(-28, 0.95), 175, 860, 0.0), (capsule(22, 0.7, (52, 120, 214)), 120, 1130, 1.3),
                (capsule(18, 0.9, (226, 168, 40)), 905, 820, 0.7), (capsule(-35, 0.7), 960, 1090, 2.1)]
    tmp = out + "_frames"
    os.makedirs(tmp, exist_ok=True)
    tswap = v0 + (vend - v0) * 0.55             # 解決の顔：読み上げの半ばすぎ（「飲まされない」のあたり）で
    for i in range(n):
        t = i / FPS
        if hk and t < TH and hk.get("style") == "card":
            # つかみ（一人暮らしアイテム）：紙の部屋で、困っている水無瀬の絵が大きく、ぶるっとふるえる。まん中より上に短い一言
            g = bg.copy()
            z = 1.0 + 0.05 * t / TH
            zz = g.resize((int(W * z), int(H * z)))
            g = zz.crop(((zz.width - W) // 2, (zz.height - H) // 2, (zz.width - W) // 2 + W, (zz.height - H) // 2 + H))
            if "hcard" not in cards:
                cards["hcard"] = paper_card(os.path.join(CUT, f"{hk['card']}.png"), int(H * hk.get("card_h", 0.62)))
            sh = 7 * np.sin(t * 70) * np.exp(-((t % 0.5) * 4))          # 寒くて、ぶるぶる
            shadowed(g, cards["hcard"], W / 2 + sh, H + 40, 1.0, 0.4 * np.sin(t * 55))
            u = (t - hk.get("text_at", 0.04)) / 0.14
            if u > 0:
                sc = 1.0 + 0.3 * max(0.0, 1 - u) if u < 1 else 1.0
                lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
                tx = hk["text"] if isinstance(hk["text"], list) else [hk["text"]]
                cols = hk.get("text_cols", [(80, 150, 225), (210, 56, 49)])
                for k_, s_ in enumerate(tx):
                    size = hk.get("text_size", 190)
                    while T.head_width(s_, int(size * 1.35)) > W - 80:
                        size -= 4
                    T.heavy(lay, W / 2 + (6 * np.sin(t * 60) if k_ == 0 else 0), hk.get("text_y", 330) + k_ * 210, s_, int(size * sc), cols[k_ % len(cols)], seed=3 + k_)
                g.alpha_composite(lay)
            g.convert("RGB").save(os.path.join(tmp, f"c_{i:04d}.jpg"), quality=93)
            continue
        if hk and t < TH:
            # つかみの画：場面のコマを順に流し、少しずつ寄る。帯の見出しは強い一言
            f = hfr[min(len(hfr) - 1, int(t / TH * len(hfr)))]
            im = T.grade(Image.open(os.path.join(hk["dir"], f)).convert("RGB").resize((W, H)))
            z0, z1 = hk.get("zoom", (1.0, 1.06))
            z = z0 + (z1 - z0) * t / TH
            zi = im.resize((int(W * z), int(H * z)))
            oy = int((zi.height - H) * hk.get("oy", 1 / 3))
            g = zi.crop(((zi.width - W) // 2, oy, (zi.width - W) // 2 + W, oy + H)).convert("RGBA")
            if hk.get("style") == "scene":
                # Gemini の指摘：ポスター風をやめ、動く場面から。帯は出さず、まん中に短く大きな一言をドン
                import importlib.util
                spec = importlib.util.spec_from_file_location("phone", os.path.join(HERE, "..", "police", "phone.py"))
                PH = importlib.util.module_from_spec(spec); spec.loader.exec_module(PH)
                sw, sh_ = PH.screen_size()
                card = PH.phone_card(PH.scr_incoming(sw, sh_, t, "080-●●●●-●●●●"))
                sc_ = hk.get("phone_scale", 1.0)
                card = card.resize((int(card.width / PH.S * sc_), int(card.height / PH.S * sc_)), Image.LANCZOS)
                sh_k = 6 * np.sin(t * 60) * (t < 0.6)                     # 鳴った瞬間、スマホがふるえる
                px_, py_ = hk.get("phone_at", (40, 430))
                g.alpha_composite(card.rotate(-3 + sh_k * 0.3, resample=Image.BICUBIC, expand=True), (px_ + int(sh_k), py_))
                u = (t - hk.get("text_at", 0.12)) / 0.16
                if u > 0:
                    sc = 1.0 + 0.35 * max(0.0, 1 - u) if u < 1 else 1.0
                    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
                    tx = hk["text"] if isinstance(hk["text"], list) else [hk["text"]]
                    for k_, (s_, col) in enumerate(zip(tx, ((239, 221, 83), (210, 56, 49)) if len(tx) > 1 else ((210, 56, 49),))):
                        size = 200
                        while T.head_width(s_, int(size * 1.35)) > W - 80:
                            size -= 4
                        T.heavy(lay, W / 2, hk.get("text_y", 1060) + k_ * 200, s_, int(size * sc), col, seed=3 + k_)
                    g.alpha_composite(lay)
                g.convert("RGB").save(os.path.join(tmp, f"c_{i:04d}.jpg"), quality=93)
                continue
            if hk.get("phone"):
                import importlib.util
                spec = importlib.util.spec_from_file_location("phone", os.path.join(HERE, "..", "police", "phone.py"))
                PH = importlib.util.module_from_spec(spec); spec.loader.exec_module(PH)
                sw, sh_ = PH.screen_size()
                card = PH.phone_card(PH.scr_video(sw, sh_, 2.0 + t)).resize(((PH.PW + 60), (PH.PH + 60)), Image.LANCZOS)
                card = card.rotate(-4, resample=Image.BICUBIC, expand=True)
                g.alpha_composite(card, (20, 700))
            T.Q1, T.Q2 = hk["lines"]
            T.banner(g, 2.0 + t, appear=t)
            T.Q1, T.Q2 = cfg.get("q1", "どうすれば"), cfg.get("q2", T.Q2)
            g.convert("RGB").save(os.path.join(tmp, f"c_{i:04d}.jpg"), quality=93)
            continue
        g = bg.copy()
        zoom = 1 + 0.03 * t / dur                     # 背景はゆっくり寄る
        if zoom > 1:
            z = g.resize((int(W * zoom), int(H * zoom)))
            g = z.crop(((z.width - W) // 2, (z.height - H) // 2, (z.width - W) // 2 + W, (z.height - H) // 2 + H))
        # 小物：ふわふわ浮く（水無瀬のうしろ側から少し前に）
        for c, cx, cy, ph in caps:
            g.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2 + 14 * np.sin(t * 3 + ph))))
        # 水無瀬：疑問（T01）→ 笑顔（T03）。切りかえは紙をめくるように横につぶれて、はずむ
        key = "Q" if t < tswap else "A"
        sq, rot, lift = 1.0, -1.6 * np.sin(min(1, t / 0.4) * np.pi / 2), 0
        same = ck[0] == ck[1]                 # 同じ絵なら、めくらない
        if abs(t - tswap) < 0.09 and not same:
            sq = max(0.05, abs(t - tswap) / 0.09)
        if t >= tswap and not same:
            e = t - tswap
            rot = 1.2 * np.sin(e * 14) * np.exp(-e * 5)
            lift = -26 * np.sin(min(np.pi, e * 9)) * (e < 0.35)
        shadowed(g, cards[key], W / 2, H + 40 + lift, sq, rot)
        T.banner(g, 2.0 + t, appear=t - TH)
        g.convert("RGB").save(os.path.join(tmp, f"c_{i:04d}.jpg"), quality=93)
    Image.open(os.path.join(tmp, f"c_{n - 1:04d}.jpg")).save(os.path.splitext(out)[0] + ".png")
    a = np.zeros(int(dur * SR))
    ch = chirin()
    c0 = int(TH * SR)                          # チリン：つかみのあと、タイトルが出る時に
    a[c0:c0 + len(ch)] += ch[:len(a) - c0]
    if hk and hk.get("sfx"):                   # 0.0秒：ユーザーの素材フォルダの効果音（アニメ・ゲーム由来は使わない）
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(HERE, "..", "sfx", hk["sfx"]), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
        se = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        se = se / (np.abs(se).max() + 1e-9) * hk.get("sfx_vol", 0.8)
        s0_ = int(hk.get("sfx_at", 0.0) * SR)
        m_ = min(len(se), int(TH * SR) - s0_)
        se = se[:m_] * np.minimum(1, (m_ - np.arange(m_)) / (0.25 * SR))     # タイトルの前に、なめらかに消す
        if hk.get("sfx_duck"):                # 最初の一音の間だけ効果音を下げ、そのあと元の音量へ
            dv, dl = hk["sfx_duck"]
            tt_ = (np.arange(m_) + s0_) / SR
            se = se * np.where(tt_ < dl, dv, np.minimum(1.0, dv + (1 - dv) * (tt_ - dl) / 0.15))
        a[s0_:s0_ + m_] += se
    elif hk and hk.get("style") == "scene":       # 0.0秒：スマホのバイブ＋着信音で指を止める
        tt = np.arange(int(1.2 * SR)) / SR
        rg = np.zeros_like(tt)
        for k_ in range(3):
            for j_, f_ in enumerate((988, 784)):
                a0_ = k_ * 0.4 + j_ * 0.12
                m_ = (tt >= a0_) & (tt < a0_ + 0.11)
                rg[m_] += np.sin(2 * np.pi * f_ * (tt[m_] - a0_)) * np.exp(-(tt[m_] - a0_) / 0.06) * 0.35
        rng_ = np.random.default_rng(7)
        buzz = np.convolve(rng_.standard_normal(len(tt)), np.ones(200) / 200, "same") * 6 * (np.sin(2 * np.pi * 1.6 * tt) > -0.2)
        rg = (rg + buzz * 0.5) * np.minimum(1, (1.2 - tt) / 0.15)
        a[:len(rg)] += rg[:len(a)] * 0.8
    if xh is not None and hk.get("first_boost"):     # 最初の一音（「え、」）が効果音に埋もれないように、そこだけ大きく
        fb, fl = hk["first_boost"]
        n_ = int(fl * SR)
        g_ = np.ones(len(xh), np.float32)
        g_[:n_] = fb
        g_[n_:n_ + int(0.05 * SR)] = np.linspace(fb, 1, len(g_[n_:n_ + int(0.05 * SR)]))
        xh = xh * g_ * hk.get("voice_gain", 1.0)
    if xh is not None:
        h0 = int(hk.get("voice_at", 0.2 if hk.get("style") == "scene" else 0.05) * SR)
        a[h0:h0 + len(xh)] += xh[:len(a) - h0] * 1.1
    s0 = int(v0 * SR)
    a[s0:s0 + len(x)] += x[: len(a) - s0]
    if os.environ.get("MIX_DEBUG"):           # 確かめ用：声だけ・効果音だけの音を保存
        np.save(os.environ["MIX_DEBUG"], np.stack([a, np.zeros_like(a)]))
    if cfg.get("loudness"):                    # 本編（compose.py：-14 LUFS）と声の大きさをそろえる
        sys.path.insert(0, os.path.join(HERE, "..", "..", "howto"))
        import hcompose as HC
        HC.SR = SR                              # タイトルの音は 24kHz
        a = HC.loudness_to(HC.limiter(a.astype(np.float64)), cfg["loudness"])
        a = np.clip(a, -0.98, 0.98)
    else:
        a = a / (np.abs(a).max() + 1e-9) * 0.85
    wp = out + ".wav"
    with wave.open(wp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "c_%04d.jpg"), "-i", wp,
                    "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print("wrote", out, f"{dur:.2f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
