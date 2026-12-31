#!/usr/bin/env python3
"""字幕・吹き出しの文字がはみ出していないかを、全部の場面で調べる。python3 check_text.py ep10
1周目：1つずつ、文字の画素が線の内側に余白つきで収まっているか（文字だけ別に描いて、白い所と照らす）。
2周目：画面に置いた状態で、画面の外・枠どうしの重なり・顔への重なりがないか。"""
import sys
import numpy as np
import render as R
from PIL import Image, ImageFilter


def inside(kind, text, margin=5):
    fn = R.narr_box if kind == "N" else R.bubble
    im = fn(text)
    shape = Image.fromarray(((np.array(im)[..., 3] > 200) * 255).astype(np.uint8))
    safe = np.array(shape.filter(ImageFilter.MinFilter(2 * margin + 1))) > 0
    keep, R_draw = R.draw_col, []
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    R.draw_col = lambda img, x, y, col, fs, fnt, fill=(20, 20, 20): keep(layer, x, y, col, fs, fnt, fill)
    try:
        fn(text)
    finally:
        R.draw_col = keep
    ink = np.array(layer)[..., 3] > 60
    edge = ink[0].any() or ink[-1].any() or ink[:, 0].any() or ink[:, -1].any()
    return int((ink & ~safe).sum()) + (9999 if edge else 0)


def main(ep):
    tl, cfg, pos, desc, cuts = R.load(ep)
    fb = cfg.get("face_box", 1.0)
    bad1 = bad2 = n = npage = 0
    for c in cuts:
        for it in c["items"]:
            if "text" in it and "who" in it:
                n += 1
                k = inside("N" if it["who"] == "N" else "B", it["text"])
                if k:
                    bad1 += 1
                    print("1周目 はみ出し", c.get("img"), it["text"], k)
        if "slide" in c:
            continue
        els = R.layout(c, pos, fb)
        for end in sorted({e[4] for e in els}):
            pg = [e[:4] for e in els if e[4] == end]
            npage += 1
            k = R.conflicts(pg, c, pos)
            if k > 2500:
                bad2 += 1
                print("2周目", c.get("img"), len(pg), "個", k)
    print(f"文字 {n} 個 / 1周目のはみ出し {bad1} / 2周目の要注意 {bad2} / 場面 {len(cuts)} / ページ {npage}")


if __name__ == "__main__":
    main(sys.argv[1])
