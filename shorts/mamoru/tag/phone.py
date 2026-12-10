"""MM-004：左に出すスマホの画面（3話の police/phone.py の部品を再利用）。
通知（不明なタグ）・設定（アラートをオン）・スキャン。"""
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("police_phone", os.path.join(HERE, "..", "police", "phone.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)                 # 3話のスマホ部品（名前がぶつからないように別名で読む）
S, font, back, ease = P.S, P.font, P.back, P.ease


def _wall(d, sw, sh):
    for y in range(0, sh, 4):
        u = y / sh
        d.rectangle((0, y, sw, y + 4), fill=(int(70 + 30 * u), int(96 + 20 * u), int(140 - 10 * u), 255))


def scr_alert(sw, sh, lt):
    """ロック画面に「持ち主不明のタグが近くにあります」の通知。"""
    im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _wall(d, sw, sh)
    d.text((sw // 2, 150 * S), "9:41", font=font(84, 300), fill=(255, 255, 255, 240), anchor="mm")
    d.text((sw // 2, 222 * S), "12月10日 水曜日", font=font(22, 600), fill=(255, 255, 255, 220), anchor="mm")
    u = back(min(1.0, lt / 0.3))
    y0 = int(262 * S + (1 - u) * -120 * S)
    d.rounded_rectangle((22 * S, y0, sw - 22 * S, y0 + 170 * S), 26 * S, fill=(250, 250, 252, 240))
    d.ellipse((42 * S, y0 + 26 * S, 92 * S, y0 + 76 * S), fill=(255, 255, 255, 255), outline=(150, 156, 168, 255), width=3 * S)
    d.ellipse((58 * S, y0 + 42 * S, 76 * S, y0 + 60 * S), fill=(190, 196, 206, 255))
    d.text((108 * S, y0 + 40 * S), "注意", font=font(20, 700), fill=(120, 124, 134, 255), anchor="lm")
    d.text((42 * S, y0 + 98 * S), "持ち主不明のタグが", font=font(27, 900), fill=(20, 20, 24, 255), anchor="lm")
    d.text((42 * S, y0 + 138 * S), "近くにあります", font=font(27, 900), fill=(20, 20, 24, 255), anchor="lm")
    ph = (lt * 1.3) % 1                       # 鳴っている輪
    cx, cy = sw // 2, sh - 120 * S
    for k in range(3):
        pk = (ph + k / 3) % 1
        r = 30 * S + pk * 70 * S
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 120, 110, int(200 * (1 - pk))), width=4 * S)
    d.ellipse((cx - 36 * S, cy - 36 * S, cx + 36 * S, cy + 36 * S), fill=(255, 255, 255, 255), outline=(150, 156, 168, 255), width=3 * S)
    d.ellipse((cx - 14 * S, cy - 14 * S, cx + 14 * S, cy + 14 * S), fill=(190, 196, 206, 255))
    return im


def scr_settings(sw, sh, lt, on_t):
    """設定：安全とプライバシー ＞ 不明なトラッカーのアラート（on_t でオンになる）。"""
    im = Image.new("RGBA", (sw, sh), (242, 242, 247, 255))
    d = ImageDraw.Draw(im)
    d.text((28 * S, 22 * S), "9:41", font=font(20, 700), fill=(40, 40, 44, 255), anchor="lm")
    d.text((30 * S, 90 * S), "< 安全", font=font(22, 600), fill=(30, 110, 230, 255), anchor="lm")
    d.text((30 * S, 150 * S), "不明なトラッカー", font=font(34, 900), fill=(20, 20, 24, 255), anchor="lm")
    rows = [("不明なトラッカー", "のアラート", True), ("今すぐスキャン", "", False)]
    y = 210 * S
    for k, (a, b, tog) in enumerate(rows):
        d.rounded_rectangle((20 * S, y, sw - 20 * S, y + 110 * S), 18 * S, fill=(255, 255, 255, 255))
        d.text((40 * S, y + (38 if b else 55) * S), a, font=font(20, 800), fill=(20, 20, 24, 255), anchor="lm")
        if b:
            d.text((40 * S, y + 74 * S), b, font=font(20, 800), fill=(20, 20, 24, 255), anchor="lm")
        if tog:
            u = ease((lt - on_t) / 0.25) if lt >= on_t else 0.0
            x1 = sw - 44 * S
            col = (int(200 - 148 * u), int(200 - 1 * u), int(205 - 105 * u), 255)
            d.rounded_rectangle((x1 - 96 * S, y + 32 * S, x1, y + 80 * S), 24 * S, fill=col)
            kx = x1 - 72 * S + u * 48 * S
            d.ellipse((kx - 21 * S, y + 35 * S, kx + 21 * S, y + 77 * S), fill=(255, 255, 255, 255))
            if u > 0.9:
                d.text((sw // 2, y + 150 * S), "オンになりました", font=font(24, 900), fill=(52, 160, 80, 255), anchor="mm")
        else:
            d.text((sw - 44 * S, y + 55 * S), ">", font=font(28, 700), fill=(170, 170, 176, 255), anchor="rm")
        y += 200 * S
    return im


def scr_scan(sw, sh, lt, found_t):
    """今すぐスキャン：レーダーが回り、found_t で「タグが見つかりました」。"""
    im = Image.new("RGBA", (sw, sh), (20, 26, 40, 255))
    d = ImageDraw.Draw(im)
    d.text((28 * S, 22 * S), "9:41", font=font(20, 700), fill=(240, 240, 240, 255), anchor="lm")
    d.text((sw // 2, 90 * S), "今すぐスキャン", font=font(30, 900), fill=(255, 255, 255, 255), anchor="mm")
    cx, cy, R = sw // 2, 360 * S, 170 * S
    for k in range(1, 4):
        r = R * k / 3
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(70, 160, 120, 160), width=3 * S)
    ang = lt * 3.2
    d.line((cx, cy, cx + R * math.cos(ang), cy + R * math.sin(ang)), fill=(120, 230, 160, 255), width=5 * S)
    if lt >= found_t:
        u = back(min(1.0, (lt - found_t) / 0.25))
        bx, by = cx + 80 * S, cy - 60 * S
        r = 22 * S * u
        d.ellipse((bx - r, by - r, bx + r, by + r), fill=(255, 90, 80, 255))
        d.rounded_rectangle((30 * S, sh - 250 * S, sw - 30 * S, sh - 150 * S), 20 * S, fill=(255, 255, 255, 245))
        d.text((sw // 2, sh - 200 * S), "タグが見つかりました", font=font(23, 900), fill=(210, 40, 40, 255), anchor="mm")
    else:
        d.text((sw // 2, sh - 200 * S), "さがしています…", font=font(26, 700), fill=(200, 210, 220, 255), anchor="mm")
    return im


def scene_cfg(ST, cap_t):
    return {
        "s01_open": (cap_t("s01_open", 1) + 0.05, lambda lt, sw, sh: scr_alert(sw, sh, lt), [], None),
        "s03b_notice": (ST["s03b_notice"] + 0.15, lambda lt, sw, sh: scr_alert(sw, sh, lt + 2), [], None),
        "s06_alert": (ST["s06_alert"] + 0.15, lambda lt, sw, sh, e=cap_t("s06_alert", 4) - (ST["s06_alert"] + 0.15): scr_settings(sw, sh, lt, e), [], None),
        "s06b_scan": (ST["s06b_scan"] + 0.15, lambda lt, sw, sh, e=cap_t("s06b_scan", 3) - (ST["s06b_scan"] + 0.15): scr_scan(sw, sh, lt, e), [], None),
    }


_CFG = None


def overlay(g, scene, t, ST, cap_t):
    global _CFG
    if _CFG is None:
        P._CFG = scene_cfg(ST, cap_t)
        _CFG = True
    P.overlay(g, scene, t, ST, cap_t)
