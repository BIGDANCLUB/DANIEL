"""三面図（ref/anime/turnaround.webp）を色で分けて、段（たての px）ごとの はば・奥行き を測る。
人形の体・髪・スカート・ブーツは、この数字に合わせて作る。

座標：三面図の px（tx, ty）。ty=1010 が足のうら、ty=186 が首の付け根。
K_M：1px が何メートルか（身長 1.62m）。"""
import os

import numpy as np

REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref", "anime")
CACHE = os.environ.get("MH_CACHE", "/home/user/mh/cache")
FOOT_TY = 1010
NECK_TY = 186
K_M = 1.62 / (FOOT_TY - 18)
SIDE_NECK_X = 770          # 横向きの絵：首の付け根のまん中
VIEWS = {"front": (90, 500), "side": (600, 930), "back": (1060, 1460)}


def labels():
    from PIL import Image
    im = np.array(Image.open(os.path.join(REF, "turnaround.webp")).convert("RGB")).astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    mx, mn = im.max(-1), im.min(-1)
    bg = mn > 232
    hair = (mx < 95) & (np.abs(r - b) < 25)
    skin = (r > 195) & (g > 150) & (b > 120) & (r > b + 20) & ~bg
    red = (r > 110) & (r > g + 55) & (r > b + 45)
    navy = (b > r + 10) & (b > 40) & (r < 90) & (g < 95) & ~hair
    boot = (r > 50) & (r < 150) & (r > b + 12) & (g < 110) & ~red & ~skin
    lab = np.zeros(r.shape, np.uint8)       # 0 背景, 1 髪, 2 肌, 3 赤, 4 紺, 5 ブーツ, 6 そのほか（線など）
    lab[~bg] = 6
    for i, m in enumerate([hair, skin, red, navy, boot], 1):
        lab[m] = i
    return lab


def _ext(row, mask_vals, x0, x1):
    xs = np.where(np.isin(row[x0:x1], mask_vals))[0]
    if len(xs) == 0:
        return (np.nan, np.nan)
    return (x0 + xs.min(), x0 + xs.max())


def _run(row, cx, ok_vals, x0, x1):
    """cx を含む、ok_vals の連続した区間（線の1〜2px のすき間は無視）。"""
    ok = np.isin(row, ok_vals)
    if not ok[cx]:
        return (np.nan, np.nan)
    l = cx
    while l > x0 and (ok[l - 1] or ok[l - 2] or ok[l - 3]):
        l -= 1
    r = cx
    while r < x1 - 1 and (ok[r + 1] or ok[r + 2] or ok[r + 3]):
        r += 1
    return (l, r)


def measure():
    p = os.path.join(CACHE, "anime_ref.npz")
    if os.path.exists(p):
        z = np.load(p)
        return {k: z[k] for k in z.files}
    lab = labels()
    H = lab.shape[0]
    out = {}
    # まん中：ブーツの左右のはし
    for v in ("front", "back"):
        x0, x1 = VIEWS[v]
        ys = range(930, 1000)
        ls, rs = zip(*[_ext(lab[y], [5], x0, x1) for y in ys])
        out[f"{v}_cx"] = np.array((np.nanmin(ls) + np.nanmax(rs)) / 2)
    for key in ("front_hair", "back_hair", "side_hair", "front_skirt", "side_skirt", "back_skirt", "side_red",
                "front_torso", "side_body", "front_boot", "side_boot", "front_legL", "front_legR", "side_leg"):
        out[key] = np.full((H, 2), np.nan)
    fcx = int(out["front_cx"])
    for y in range(H):
        row = lab[y]
        for v in ("front", "back", "side"):
            x0, x1 = VIEWS[v]
            out[f"{v}_hair"][y] = _ext(row, [1], x0, x1)
            out[f"{v}_skirt"][y] = _ext(row, [4], x0, x1)
        out["side_red"][y] = _ext(row, [3], *VIEWS["side"])
        out["side_body"][y] = _ext(row, [2, 3, 4, 5], *VIEWS["side"])
        out["front_torso"][y] = _run(row, fcx, [2, 3, 4, 5, 6], *VIEWS["front"])
        out["front_boot"][y] = _ext(row, [5], *VIEWS["front"])
        out["side_boot"][y] = _ext(row, [5], *VIEWS["side"])
        out["front_legL"][y] = _ext(row, [2, 5], VIEWS["front"][0], fcx - 3)
        out["front_legR"][y] = _ext(row, [2, 5], fcx + 3, VIEWS["front"][1])
        out["side_leg"][y] = _ext(row, [2, 5], *VIEWS["side"])
    os.makedirs(CACHE, exist_ok=True)
    np.savez(p, **out)
    return out


def smooth(a, n=7):
    """nan をとばして、なめらかに。"""
    a = np.array(a, float)
    ok = ~np.isnan(a)
    if ok.sum() < 2:
        return a
    idx = np.arange(len(a))
    b = np.interp(idx, idx[ok], a[ok])
    k = np.ones(n) / n
    b = np.convolve(np.r_[[b[0]] * (n // 2), b, [b[-1]] * (n // 2)], k, "valid")
    b[~ok] = np.nan
    return b


if __name__ == "__main__":
    m = measure()
    print("front_cx", m["front_cx"], "back_cx", m["back_cx"])
    for y in (60, 100, 150, 186, 210, 240, 270, 300, 330, 350, 365, 380, 420, 500, 600, 700, 760, 780, 850, 900, 950, 1000):
        print(y, {k: tuple(np.round(m[k][y], 0)) for k in ("front_hair", "back_hair", "side_hair", "front_torso", "side_red",
                                                            "side_body", "front_skirt", "side_skirt", "front_legL", "side_leg")})


def _runs_ext(row, vals, x0, x1, minrun):
    m = np.isin(row[x0:x1], vals)
    xs = []
    i = 0
    n = len(m)
    while i < n:
        if m[i]:
            j = i
            while j < n and m[j]:
                j += 1
            if j - i >= minrun:
                xs += [i, j - 1]
            i = j
        else:
            i += 1
    return (x0 + min(xs), x0 + max(xs)) if xs else (np.nan, np.nan)


def tables():
    """段ごとの数字（メートル）。キー → (ty の配列, 値の配列…)。
    x は体のまん中から、y は首の付け根のまん中から前が＋。"""
    p = os.path.join(CACHE, "anime_tables.npz")
    if os.path.exists(p):
        z = np.load(p)
        return {k: z[k] for k in z.files}
    lab = labels()
    m = measure()
    fcx, bcx = float(m["front_cx"]), float(m["back_cx"])
    k = K_M
    out = {}

    def col(name, rows, vals, view, minrun, rel, flip=False):
        a = []
        for y in rows:
            l, r = _runs_ext(lab[y], vals, *VIEWS[view], minrun)
            a.append((l, r))
        a = np.array(a, float)
        if flip:     # 横向き：左（小さい x）が前
            out[name] = np.stack([np.array(rows, float), (rel - a[:, 0]) * k, (rel - a[:, 1]) * k], 1)
        else:
            out[name] = np.stack([np.array(rows, float), (rel - a[:, 0]) * k, (a[:, 1] - rel) * k], 1)

    col("hair_back", range(8, 420), [1], "back", 6, bcx)            # 髪：うしろから見た左右のはし
    col("hair_front", range(8, 200), [1], "front", 6, fcx)
    col("hair_side", range(8, 420), [1], "side", 6, SIDE_NECK_X, True)  # 髪：前のはし、うしろのはし
    col("red_front", range(186, 360), [3], "front", 4, fcx)
    col("skirt_front", range(356, 775), [4], "front", 4, fcx)
    col("skirt_side", range(356, 775), [4], "side", 4, SIDE_NECK_X, True)
    col("leg_side", range(770, 1012), [2, 5], "side", 3, SIDE_NECK_X, True)
    os.makedirs(CACHE, exist_ok=True)
    np.savez(p, **out)
    return out


def zimg(ty):
    return (FOOT_TY - np.asarray(ty, float)) * K_M


def at(tab, ty, col=1):
    """表 tab（ty, 値…）から、ty の値（nan をとばして補間）。"""
    t = tab[:, 0]
    v = tab[:, col]
    ok = ~np.isnan(v)
    return float(np.interp(ty, t[ok], v[ok]))
