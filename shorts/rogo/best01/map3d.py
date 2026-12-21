"""老後の旅 best01 の地理院タイル空撮。python map3d.py [MAP10_nikko ...]
Python 3, NumPy, OpenCV, Pillow, requests, PyAV, g++ (x86-64, SSE4.1, OpenMP)。
--seconds で秒数を指定。省略時は cut_lengths.json の longest_sec を採用する。
画像はフレームごとに直接エンコードし、完成動画から最終コマと確認用の6枚を抽出する。
"""

import argparse
import ctypes as ct
import json
import math
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from copy import copy
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

import av
import cv2 as cv
import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFont

cv.setNumThreads(2)
ROOT = Path(__file__).resolve().parent
WORK = ROOT.parents[2] / "_work/best01_motion"
# 既存のタイルを読み、新規の取得分だけ作業フォルダに置く。
CACHE = WORK / "tiles"
SAVED = ROOT.parents[2] / "_work/best01_map/tiles"
SPOTS = sorted(json.loads((ROOT / "spots.json").read_text()), key=lambda s: -s["rank"])
IDS = ["MAP00_japan", *(s["id"] for s in SPOTS), "MAP00_ending"]
SOURCE = "地図：国土地理院（地理院タイル）を加工して作成"
W, H, FPS = 1920, 1080, 30
DEM, FINE_DEM, PHOTO = "dem_png", "dem5a_png", "seamlessphoto"
ZOOMS = (9, 11, 12, 13, 14, 15, 17, 18)


def xy(lon, lat, z=7):
    return np.array([1 + lon / 180, 1 - math.asinh(math.tan(math.radians(lat))) / math.pi]) * 2 ** (z - 1)


POINTS = np.array([xy(s["lon"], s["lat"]) for s in SPOTS])


def bounds(j, z):
    if z == 7:
        return 107, 44, 11, 12
    size = {9: 4, 11: 4, 12: 4, 13: 5, 14: 6, 15: 5, 17: 11, 18: 9}[z]
    x, y = np.floor(POINTS[j] * 2 ** (z - 7) - size / 2 + 0.5).astype(int)
    return x, y, size, size


def tiles(j, z):
    x, y, w, h = bounds(j, z)
    center = POINTS[j] * 2 ** (z - 7)
    layers = {13: (PHOTO,), 15: (FINE_DEM, PHOTO), 17: (PHOTO,), 18: (PHOTO,)}
    for b in range(y, y + h):
        for a in range(x, x + w):
            if z == 7:  # 列島に沿って、海だけのタイルを省く
                left, right = [
                    (113, 117),
                    (112, 117),
                    (112, 117),
                    (112, 116),
                    (111, 115),
                    (110, 114),
                    (109, 114),
                    (109, 114),
                    (109, 113),
                    (108, 113),
                    (108, 113),
                    (107, 113),
                ][b - 44]
                if not left <= a <= right:
                    continue
            if z >= 17 and np.linalg.norm([a + 0.5, b + 0.5] - center) > (5.65 if z == 17 else 4.65):
                continue
            for layer in layers.get(z, (DEM, PHOTO)):
                if z == 14 and layer == DEM and (a in (x, x + w - 1) or b in (y, y + h - 1)):
                    continue
                yield layer, z, a, b


def path_for(layer, z, x, y):
    key = Path(layer) / str(z) / str(x) / f"{y}.{'png' if layer != PHOTO else 'jpg'}"
    if (SAVED / key).exists() or (SAVED / key).with_suffix(".404").exists():
        return SAVED / key
    return CACHE / key


def prepare(indices):
    jobs = dict.fromkeys(tiles(0, 7))
    for j in indices:
        for z in ZOOMS:
            jobs.update(dict.fromkeys(tiles(j, z)))
    paths = [path_for(*job) for job in jobs]
    CACHE.mkdir(parents=True, exist_ok=True)
    paths = [p for p in paths if not p.exists() and not p.with_suffix(".404").exists()]
    if not paths:
        return
    lock = threading.Lock()
    last, used = 0.0, sum(p.stat().st_size for p in CACHE.rglob("*") if p.is_file())
    local = threading.local()

    def download(p):
        nonlocal last, used
        if not hasattr(local, "client"):
            local.client = requests.Session()
        p.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(3):
            with lock:
                time.sleep(max(0.0, last + 0.255 - time.monotonic()))
                last = time.monotonic()
            try:
                r = local.client.get(
                    "https://cyberjapandata.gsi.go.jp/xyz/" + p.relative_to(CACHE).as_posix(), timeout=20
                )
                if r.status_code == 404:
                    p.with_suffix(".404").touch()
                    return
                r.raise_for_status()
                if cv.imdecode(np.frombuffer(r.content, np.uint8), 1).shape != (256, 256, 3):
                    raise ValueError("unexpected dimensions")
                with lock:
                    used += len(r.content)
                    if used > 390_000_000:
                        raise OSError("tile budget")
                tmp = p.with_suffix(".part")
                tmp.write_bytes(r.content)
                tmp.replace(p)
                return
            except (requests.RequestException, AttributeError, ValueError) as e:
                if attempt == 2:
                    print("unavailable", p, e, flush=True)
                    return
                time.sleep(2**attempt)

    print(len(paths), "tiles", flush=True)
    with ThreadPoolExecutor(6) as pool:
        for n, _ in enumerate(pool.map(download, paths), 1):
            if n % 50 == 0 or n == len(paths):
                print(n, "/", len(paths), used // 1000000, "MB", flush=True)


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def mosaic(j, z, layer):
    x, y, w, h = bounds(j, z)
    pic = np.zeros((h * 256, w * 256, 3), np.uint8)
    valid = np.zeros(pic.shape[:2], np.uint8)
    if layer != PHOTO:
        pic[:, :, 2] = 128
    for k, _, a, b in tiles(j, z):
        if layer != k:
            continue
        p = path_for(k, z, a, b)
        if p.exists():
            target = np.s_[(b - y) * 256 : (b - y + 1) * 256, (a - x) * 256 : (a - x + 1) * 256]
            pic[target] = cv.imread(str(p))
            valid[target] = 1
    if layer == PHOTO:
        return pic, valid
    # OpenCV の読み込み順は BGR。符号付き24ビットの標高は cm 単位。
    raw = pic[:, :, 2].astype(np.int32) * 65536 + pic[:, :, 1].astype(np.int32) * 256 + pic[:, :, 0]
    land = raw != 2**23
    raw[raw > 2**23] -= 2**24
    raw[~land] = 0
    return raw.astype("f") * 0.01, land, valid


def shade(pic, height, land, meters, z, lakes):
    # 地形の法線による陰影と、大きな尾根の陰影を重ねる。
    def light(elev, strength):
        dx = cv.Sobel(elev, cv.CV_32F, 1, 0, scale=strength / (8 * meters))
        dy = cv.Sobel(elev, cv.CV_32F, 0, 1, scale=strength / (8 * meters))
        return (0.86 + 0.62 * dx + 0.48 * dy) / np.sqrt(1 + dx * dx + dy * dy)

    slope = light(height, 2.6)
    broad = light(cv.GaussianBlur(height, (0, 0), 3.5), 4.5)
    shade = np.clip(0.47 + 0.52 * slope + 0.24 * broad, 0.48, 1.36)
    B, G, R = cv.split(pic.astype("f"))
    # 雲・白抜けを軽減し、暗い衛星写真の中間調を持ち上げる
    lum = 0.24 * R + 0.6 * G + 0.16 * B
    green = smooth((G - R + 6) / 40)
    hills = smooth(height / 350)
    mask = smooth((lum - 145) / 85) * hills
    gain = (1.24 if z == 7 else 1.06) + 0.19 * green
    base = cv.merge((B * 0.77 + 6, G * 0.99 + 5, R * 0.87 + G * 0.21 + 5))
    base *= (gain * (1 - 0.23 * smooth((lum - 70) / 115)))[:, :, None]
    fallback = cv.merge((60 + height * 0.012, 117 + height * 0.007, 80 + height * 0.014))
    mask = np.maximum(mask, (lum < 3).astype("f"))
    base += (fallback - base) * mask[:, :, None]
    if z > 7:
        # 明暗や季節が違う撮影範囲をまたぐときの色の段差を減らす。
        mean = cv.blur(cv.resize(base, (60, 60), interpolation=cv.INTER_AREA), (5, 5))
        local = cv.resize(mean, (base.shape[1], base.shape[0]), interpolation=cv.INTER_CUBIC)
        target = cv.merge((74 + 40 * (1 - green), 116 + 20 * (1 - green), 86 + 48 * (1 - green)))
        base += (target - local) * (0.27 if z >= 12 else 0.48)
    base *= shade[:, :, None]
    base[:, :, 0] += 23 * np.maximum(0, 1.15 - shade)
    # 海岸線は写真の撮影範囲に依存させず、標高の有効域から求める。
    depth = cv.distanceTransform((~land).astype("uint8"), cv.DIST_L2, 3)
    shallows = np.exp(-depth / (6 if z == 7 else 15))
    ocean = cv.merge((154 + 41 * shallows, 94 + 88 * shallows, 18 + 46 * shallows))
    if z >= 11:
        base += (np.float32([150, 108, 34]) - base) * lakes[:, :, None] * 0.93
        rng = np.random.default_rng(z)
        rows, cols = land.shape
        grain = sum(
            cv.resize(rng.standard_normal((rows // sy, cols // sx), dtype="f"), (cols, rows)) * a
            for sy, sx, a in [(5, 17, 2.8), (53, 68, 3.7), (2, 6, 2.2)]
        )
        ocean += grain[:, :, None]
    alpha = cv.GaussianBlur(land.astype("f"), (3, 3), 0.55)
    return ocean + (base - ocean) * alpha[:, :, None]


def town_color(pic, valid, j, z):
    """道・屋根・樹冠の明暗を残す。山用の雲の除去や湖の塗りつぶしは行わない。"""
    if SPOTS[j]["id"] == "MAP08_ise":
        # 内宮の森を横切る、撮影日が異なる写真の色の段差をならす。
        # 地物の輪郭をぼかさず、境の南北で測った平均色の差だけを補正。
        row = {15: 651, 17: 1323, 18: 854}[z]
        offset = (np.arange(len(pic), dtype="f") - row) / 2 ** (z - 17)
        adjust = (0.5 - smooth((offset + 5) / 10)) * (1 - smooth(abs(offset) / 340))
        pic = np.clip(pic + adjust[:, None, None] * np.float32([16, 9, 21]), 0, 255).astype("uint8")
    y, cr, cb = cv.split(cv.cvtColor(pic, cv.COLOR_BGR2YCrCb))
    # 海上など、写真の欠けた範囲は一段広い地図を見せる。
    blank = cv.morphologyEx((y < 5).astype("uint8"), cv.MORPH_OPEN, np.ones((9, 9), "uint8"))
    valid[blank != 0] = 0
    local = cv.createCLAHE(1.6, (18, 18)).apply(y)
    y = cv.addWeighted(y, 0.68, local, 0.38, 4)
    if SPOTS[j]["id"] == "MAP01_kanazawa":
        # 霞んだ兼六園の池と園路を見分けやすくする。
        y = cv.addWeighted(y, 1.17, y, 0, -26)
    y = cv.addWeighted(y, 1.42, cv.GaussianBlur(y, (5, 5), 1.1), -0.42, 0)
    bgr = cv.cvtColor(cv.merge((y, cr, cb)), cv.COLOR_YCrCb2BGR)
    return cv.addWeighted(bgr, 1.24, cv.cvtColor(y, cv.COLOR_GRAY2BGR), -0.24, 0)


class Patch:
    """周囲の低倍率画像と境界をぼかし、距離に応じて使う縮小画像も準備する。"""

    def __init__(self, j, z, parent):
        x, y, w, h = bounds(j, z)
        self.origin = np.array([x, y]) / 2 ** (z - 7)
        self.scale = 256 * 2 ** (z - 7)
        pic, valid = mosaic(j, z, PHOTO)
        if parent:
            rel = (self.origin - parent.origin) * parent.scale
            r = parent.scale / self.scale
            matrix = np.array([[r, 0.0, rel[0] + (r - 1) * 0.5], [0.0, r, rel[1] + (r - 1) * 0.5]])

            def expand(arr):
                return cv.warpAffine(
                    arr,
                    matrix,
                    (256 * w, 256 * h),
                    flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP,
                    borderMode=cv.BORDER_REPLICATE,
                )

        if z <= 12:
            height, land, present = mosaic(j, z, DEM)
            if parent:
                valid = present & (valid | ~land)
        else:
            height, land = expand(parent.height), expand(parent.land.astype("f")) > 0.5
            if z in (14, 15):
                # 5m メッシュに空白があれば、そこだけ z14 の標高を使う。
                fine, measured, _ = mosaic(j, z, FINE_DEM if z == 15 else DEM)
                measured[[0, -1], :] = measured[:, [0, -1]] = False
                weight = smooth(cv.distanceTransform(measured.astype("uint8"), cv.DIST_L2, 3) / 22)
                height += (fine - height) * weight
                land |= measured
                if z == 15:
                    height = cv.GaussianBlur(height, (5, 5), 0.9)
        meters = 40075017 * math.cos(math.radians(SPOTS[j]["lat"] if parent else 36)) / (256 * 2**z)
        # 広く平らな湖面。田畑や建物の平面を拾わないよう、詳細段でも同じ輪郭を使う。
        if z in (11, 12):
            kernel = np.ones((7, 7), np.uint8)
            flat = (cv.dilate(height, kernel) == cv.erode(height, kernel)) & land
            _, labels, stats, _ = cv.connectedComponentsWithStats(flat.astype("uint8"))
            big = stats[:, cv.CC_STAT_AREA] > (300 if z == 11 else 1100)
            big[0] = False
            water = cv.dilate(big[labels].astype("uint8"), kernel)
            self.lakes = cv.GaussianBlur(water.astype("f"), (5, 5), 1.0)
        else:
            self.lakes = expand(parent.lakes) if 12 < z <= 14 else None
        if z == 14 and SPOTS[j]["id"] == "MAP01_kanazawa":
            # 金沢は z14 も同じ青みのある写真。広い範囲で町と色を合わせる。
            color = town_color(pic, valid, j, z).astype("f")
        elif z >= 15:
            color = town_color(pic, valid, j, z)
        else:
            color = shade(pic, height, land, meters, z, self.lakes)
        if parent:
            valid[[0, -1], :] = valid[:, [0, -1]] = 0
            edge = cv.distanceTransform(valid, cv.DIST_L2, 3)
            mix = smooth((edge - 10) / (230 if z >= 15 else 145))
            if z == 9:
                u, v = (POINTS[j] - self.origin) * self.scale
                yy, xx = np.ogrid[: h * 256, : w * 256]
                mix *= smooth((515 - np.hypot(xx - u, yy - v)) / 320)
                self.coverage = mix
            under = expand(parent.color[:, :, :3])
            if z >= 15:
                # 外縁だけ色温度と明るさをそろえ、中心は元の空中写真を生かす。
                if z == 15 and SPOTS[j]["id"] == "MAP01_kanazawa":
                    u, v = (POINTS[j] - self.origin) * self.scale
                    yy, xx = np.ogrid[: h * 256, : w * 256]
                    mix *= smooth((620 - np.hypot(xx - u, yy - v)) / 420)
                if SPOTS[j]["id"] == "MAP06_ibusuki":
                    # 指宿では沖合で海面写真が矩形に切り替わる。堤防と浜を残して沖を広域図につなぐ。
                    offshore = cv.distanceTransform((~land).astype("uint8"), cv.DIST_L2, 5) * meters
                    mix *= 1 - smooth((offshore - 65) / 230)
                delta = cv.resize(under.astype("f") - color, (56, 56), interpolation=cv.INTER_AREA)
                correction = cv.GaussianBlur(delta, (0, 0), 1.6)
                color = color + cv.resize(correction, (256 * w, 256 * h)) * (1 - mix[:, :, None])
            if z == 14:
                # 空中写真と衛星写真の色を合わせつつ、細部は残す。
                u, v = (POINTS[j] - self.origin) * self.scale
                yy, xx = np.ogrid[: h * 256, : w * 256]
                mix *= smooth((820 - np.hypot(xx - u, yy - v)) / 520)
                delta = cv.resize(under - color, (64, 64), interpolation=cv.INTER_AREA)
                correction = cv.GaussianBlur(delta, (0, 0), 1.7)
                color += cv.resize(correction, (256 * w, 256 * h)) * (0.74 - 0.40 * mix[:, :, None])
            color = under + (color - under) * mix[:, :, None]
            if z <= 12:
                low = expand(parent.height)
                height = low + (height - low) * mix
                land = np.where(mix < 0.5, expand(parent.land.astype("f")) > 0.5, land)
        self.height = np.ascontiguousarray(height, dtype="f")
        self.land = land
        self.color = cv.cvtColor(np.clip(color, 0, 255).astype("uint8"), cv.COLOR_BGR2BGRA)
        self.levels = [self.color]
        for _ in range(3):
            self.levels.append(cv.pyrDown(self.levels[-1]))
        if parent:
            # 最高縮小率では低倍率の地図につなぐ。
            for m, a in ((2, 0.16), (3, 1.0)):
                dst = self.levels[m]
                level = max(0, m + int(math.log2(r)))
                factor = r * 2 ** (m - level)
                offset = rel / 2**level + (factor - 1) / 2
                transform = np.array([[factor, 0, offset[0]], [0, factor, offset[1]]])
                low = cv.warpAffine(parent.levels[level], transform, (dst.shape[1], dst.shape[0]),
                                    flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP, borderMode=cv.BORDER_REPLICATE)
                self.levels[m] = cv.addWeighted(dst, 1 - a, low, a, 0)


@lru_cache(1)
def japan():
    return Patch(0, 7, None)


@lru_cache(2)
def region(j):
    layers = [japan()]
    for z in ZOOMS:
        if z >= 17 and not any(path_for(*job).exists() for job in tiles(j, z)):
            continue
        layers.append(Patch(j, z, layers[-1]))
    return layers[1:][::-1]


# GPU がない環境用の透視投影。各フレームのカメラ座標で標高を標本化して
# 三角形を作り、奥から手前へ描く。テクスチャの縮小率は距離で補間する。
RASTER = r"""
#include <algorithm>
#include <cmath>
#include <vector>
#include <cstdint>
#include <immintrin.h>
using namespace std;
constexpr int W=1920, H=1080;
struct Layer {
    float x, y, scale;
    int w,h;
    float *height;
    uint32_t *pix[4];
    bool has(float a, float b, float margin) const {
        float u=(a-x)*scale, v=(b-y)*scale;
        return u>=margin && u<w-margin && v>=margin && v<h-margin;
    }
    float elevation(float a, float b) const {
        float u=(a-x)*scale-.5f, v=(b-y)*scale-.5f;
        int i=int(u), j=int(v);
        const float *p=height+j*w+i;
        u-=i; v-=j;
        return (1-v)*(p[0]+u*(p[1]-p[0]))+v*(p[w]+u*(p[w+1]-p[w]));
    }
};
struct V { float x,y,u,v,d; };
using Color = __m128;
inline Color pixel(uint32_t p) {
    return _mm_cvtepi32_ps(_mm_cvtepu8_epi32(_mm_cvtsi32_si128(p)));
}
inline uint32_t pack(Color v) {
    auto p=_mm_cvtps_epi32(v);
    p=_mm_packs_epi32(p,p);
    return _mm_cvtsi128_si32(_mm_packus_epi16(p,p));
}
inline Color sample(const uint32_t *p, int w, float x, float y) {
    int i=int(x),j=int(y);
    p+=j*w+i;
    Color a=pixel(p[0]), b=pixel(p[1]), c=pixel(p[w]), d=pixel(p[w+1]);
    a+=(b-a)*(x-i); c+=(d-c)*(x-i);
    return a+(c-a)*(y-j);
}
struct Scene {
    Layer *layers;
    int count;
    uint32_t *out;
    float dist, f, wide;
    float elev(float x,float y) {
        float value=0, weight=1;
        for(int n=0;n<count;n++){
            const Layer& l=layers[n];
            float ratio=l.scale*dist/f;
            if((ratio>=7 && n<count-1) || !l.has(x,y,1))continue;
            float fade=n<count-1 ? clamp((ratio-4)/3,0.f,1.f) : 0;
            value+=weight*(1-fade)*l.elevation(x,y);
            if(!fade)break;
            weight*=fade;
        }
        return value;
    }
    void triangle(V a,V b,V c,int top,int bot) {
        float det=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
        if(det<1e-5f)return;
        if(a.y>b.y) swap(a,b);
        if(b.y>c.y) swap(b,c);
        if(a.y>b.y) swap(a,b);
        int y0=max(top,int(ceilf(a.y))),y1=min(bot,int(ceilf(c.y)));
        if(y1<=y0)return;
        float u0=min({a.u,b.u,c.u}),u1=max({a.u,b.u,c.u});
        float v0=min({a.v,b.v,c.v}),v1=max({a.v,b.v,c.v});
        float depth=(a.d+b.d+c.d)/3;
        float ratio=depth/dist, footprint=depth/f*max(1.f,ratio*.92f);
        const Layer* l=nullptr;
        for(int n=0;n<count;n++){
            const auto& t=layers[n];
            if(t.scale*footprint>7.95f && n<count-1) continue;
            if(t.has(u0,v0,9) && t.has(u1,v1,9)){l=&t;break;}
        }
        float lod=l?clamp(log2f(footprint*l->scale),0.f,2.999f):0.f;
        int m=int(lod);
        float blend=lod-m;
        float s=l?l->scale/(1<<m):0;
        int stride=l?l->w>>m:0;
        float fade=clamp((ratio-.64f)*(.35f-.20f*wide),0.f,1.f);
        fade=fade*fade*(3-2*fade);
        float fog=1-(1-fade)*(.99f-.035f*wide);
        Color haze=_mm_setr_ps(246,231,209,255)*fog;
        auto along=[](const V& p,const V& q,float y){
            float k=(y-p.y)/(q.y-p.y);
            return V{p.x+(q.x-p.x)*k, y, p.u+(q.u-p.u)*k,p.v+(q.v-p.v)*k,0};
        };
        for(int y=y0;y<y1;y++){
            V p=along(a,c,y), q=y<b.y?along(a,b,y):along(b,c,y);
            if(p.x>q.x)swap(p,q);
            int x0=max(0,int(ceilf(p.x))),x1=min(W,int(ceilf(q.x)));
            if(x1<=x0)continue;
            float step=s/(q.x-p.x);
            float du=(q.u-p.u)*step,dv=(q.v-p.v)*step;
            float u=l?(p.u-l->x)*s+du*(x0-p.x)-.5f:0;
            float v=l?(p.v-l->y)*s+dv*(x0-p.x)-.5f:0;
            auto dst=out+y*W;
            for(int x=x0;x<x1;x++,u+=du,v+=dv){
                Color rgb=_mm_setr_ps(154,94,18,255);
                if(l){
                    rgb=sample(l->pix[m],stride,u,v);
                    if(blend>.01f){
                        Color next=sample(l->pix[m+1],stride>>1,u*.5f-.25f,v*.5f-.25f);
                        rgb+=(next-rgb)*blend;
                    }
                }
                dst[x]=pack(rgb*(1-fog)+haze);
            }
        }
    }
};
extern "C" void render(Layer *layers,int count,uint32_t *out,float D,float focal,
                       float yaw,float pitch,float ground,float unit,float cx,float cy,float wide) {
    Scene scene{layers,count,out,D,focal,wide};
    float si=sinf(pitch),co=cosf(pitch),sn=sinf(yaw),cs=cosf(yaw);
    float alt=D*si+ground, horizon=cy-focal*si/co;
    // 水面の投影を基準に奥行き方向の刻みを変え、各頂点を実際の標高へ持ち上げる。
    constexpr int step=5, cols=(W+step-1)/step+3;
    vector<V> mesh;
    mesh.reserve(cols*420);
    float farZ=D*(4.1f+5.8f*wide);
    float start=horizon+focal*alt/(co*farZ);
    for(float y=max(-10.f,start);y<H+14+min(1800.f,6.f*unit*1000*focal/D);y+=step){
        float z=focal*alt/(co*(y-horizon)), forward=(z-D-ground*si)/co;
        for(int i=0;i<cols;i++){
            float right=((i-1)*step-cx)*z/focal;
            float u=cs*right+sn*forward,v=sn*right-cs*forward;
            float h=unit*scene.elev(u,v);
            float d=max(D*.05f,z-h*si);
            mesh.push_back({cx+right*focal/d,cy-focal*(forward*si+(h-ground)*co)/d,u,v,d});
        }
    }
    int rows=mesh.size()/cols;
    #pragma omp parallel for num_threads(3) schedule(dynamic)
    for(int chunk=0;chunk<9;chunk++){
        int top=chunk*120,bot=top+120;
        for(int y=top;y<bot;y++){
            float k=clamp((horizon-y+56)/245,0.f,1.f);
            auto sky=pack(_mm_setr_ps(246-9*k,231-48*k,209-113*k,255));
            fill(out+y*W,out+(y+1)*W,sky);
        }
        for(int row=1;row<rows;row++){
            const V* p=&mesh[(row-1)*cols];
            if(p[0].y<top && row*step+max(-10.f,start)<top)continue;
            for(int i=0;i<cols-1;i++,p++){
                V a=p[0],b=p[1],c=p[cols+1],d=p[cols];
                if(max({a.y,b.y,c.y,d.y})<top || min({a.y,b.y,c.y,d.y})>=bot)continue;
                scene.triangle(a,b,c,top,bot);
                scene.triangle(a,c,d,top,bot);
            }
        }
        // 淡い海面の反射。手前ほど濃い青にする。
        for(int y=top;y<bot;y++){
            float v=float(y)/H;
            for(int x=0;x<W;x++){
                auto &p=out[y*W+x];
                if((p&0xffffff)==0x125e9a || ((p&255)>=153 && ((p>>16)&255)<90)){
                    float u=float(x)/W;
                    float t=clamp((90.f-((p>>16)&255))*.02f,0.f,1.f);
                    float light=(.6f-v)*61 + (1-u)*13;
                    p=pack(pixel(p)+_mm_setr_ps(.77f,1,.27f,0)*(light*t));
                }
            }
        }
    }
}
"""


class Layer(ct.Structure):
    _fields_ = [(k, ct.c_float) for k in ("x", "y", "scale")] + [
        ("w", ct.c_int),
        ("h", ct.c_int),
        ("height", ct.c_void_p),
        ("pix", ct.c_void_p * 4),
    ]


@lru_cache(1)
def renderer():
    with TemporaryDirectory(dir=WORK) as tmp:
        lib = str(Path(tmp) / "map.so")
        subprocess.run(
            [
                "g++",
                "-x",
                "c++",
                "-std=c++17",
                "-O3",
                "-march=native",
                "-ffast-math",
                "-shared",
                "-fPIC",
                "-fopenmp",
                "-",
                "-o",
                lib,
            ],
            input=RASTER.encode(),
            check=True,
        )
        draw = ct.CDLL(lib).render
        draw.argtypes = [ct.POINTER(Layer), ct.c_int, ct.c_void_p] + [ct.c_float] * 9
        draw.restype = None
        return draw


def mix(a, b, k):
    return a + (b - a) * k


def geo_unit(point):
    # 地上の1mを z7 のタイル単位に変換する。
    return math.cosh(math.pi * (1 - point[1] / 64)) * 128 / 40075017


# 町に入る方角と回り込む角度。神橋・港・堀・駅前などがピンの奥に来るようにする。
ORBIT = [
    (130, 35), (-112, 32), (-62, 30), (-48, 31), (5, 33),
    (-155, 35), (136, 35), (-43, 34), (-55, 46), (-86, 32),
]


def landing(j, k=1.0):
    start, arc = ORBIT[j]
    p = POINTS[j]
    return p, mix(1090, 765, k) * geo_unit(p), start + arc * k, mix(42, 39, k)


def national(k):
    return np.array([111.5, 50.9]), 25.2 - 1.65 * k, -21 + 7 * k, 54 - 6 * k


def cruise(t, ramp=0.20):
    """短尺の上昇と降下は、始めと終わりに加減速し、中央の最高速を抑える。"""
    u = min(1., max(0., t))
    a = min(u, 1-u)
    v = (a*a/(2*ramp) if a < ramp else a-ramp/2) / (1-ramp)
    return v if u <= 0.5 else 1-v


def camera(i, t):
    """注視地点・斜距離・方位・俯角。各カットの終点を次の始点とする。"""
    if i == 0:
        return national(smooth(t))
    if i == 11:
        p, d, yaw, angle = landing(9)
        q, e, b, c = national(0.55)
        u = cruise(t / 0.83, 0.16)
        return (
            mix(p, q, smooth((t - 0.50) / 0.33)),
            d * (e / d) ** u,
            mix(yaw, b, u),
            mix(angle, c, u) + 10 * math.sin(math.pi * u),
        )
    p, d, yaw, angle = national(1) if i == 1 else landing(i - 2)
    # 最後の約半分は地上約730〜480m。速度をつないで、ゆっくりピンの周囲を回る。
    # 箱根から軽井沢は方位の変化も大きい。上空と低空の両方で急旋回を避ける。
    k = cruise((t - 0.51) / 0.49) if i == 8 else smooth((t - 0.47) / 0.53)
    q, e, b, c = landing(i - 1, k)
    arc = ORBIT[i - 1][1] * k
    b = yaw + (b - arc - yaw + 180) % 360 - 180
    rise = smooth(t / 0.235)
    fly = smooth((t - 0.175) / 0.16)
    drop = smooth((t - 0.27) / 0.26)
    turn = smooth(t / 0.48)
    if i == 8:
        rise, fly, drop = cruise(t / 0.25), smooth((t - 0.18) / 0.17), cruise((t - 0.28) / 0.28)
        turn = cruise(t / 0.54)
    if i == 1:
        fly = smooth(t / 0.27)
        drop = smooth(t / 0.53)
    apex = d if i == 1 else np.linalg.norm(p - q) * 1.35 + 0.34
    distance = d * (apex / d) ** rise * (e / apex) ** drop
    tilt = mix(mix(angle, 61, rise), c, drop)
    return mix(p, q, fly), distance, mix(yaw, b, turn) + arc, tilt


def font(size, weight="Bold"):
    return ImageFont.truetype(f"/usr/share/fonts/opentype/noto/NotoSansCJK-{weight}.ttc", size)


@lru_cache(12)
def plaque(i):
    if i == 0:
        im = Image.new("RGBA", (540, 48))
        draw = ImageDraw.Draw(im)
        draw.text(
            (533, 21),
            SOURCE,
            font=font(22, "Medium"),
            anchor="rm",
            fill="white",
            stroke_width=3,
            stroke_fill=(9, 31, 46, 200),
        )
    else:
        s = SPOTS[i - 1]
        rank = f"第{s['rank']}位"
        name, pref = s["name"], f"（{s['pref']}）"
        rf, nf, pf = font(42), font(55), font(34, "Medium")
        edge = int(rf.getlength(rank)) + 66
        pos = edge + 29 + int(nf.getlength(name))
        w = pos + int(pf.getlength(pref)) + 34
        im = Image.new("RGBA", (w + 20, 148))
        draw = ImageDraw.Draw(im)
        draw.rounded_rectangle((10, 15, w + 8, 134), 12, fill=(4, 20, 30, 105))
        draw.rounded_rectangle((5, 9, w + 4, 128), 11, fill=(255, 252, 240, 251))
        draw.rounded_rectangle((5, 9, edge, 128), 11, fill="#b63327")
        draw.rectangle((edge - 12, 9, edge, 128), fill="#b63327")
        draw.rectangle((edge, 9, edge + 4, 128), fill="#e3b96f")
        draw.text((edge // 2 + 3, 65), rank, font=rf, anchor="mm", fill="white")
        draw.text((edge + 29, 64), name, font=nf, anchor="lm", fill="#102f44")
        draw.text((pos, 69), pref, font=pf, anchor="lm", fill="#345067")
    return np.array(im)[:, :, [2, 1, 0, 3]].copy()


def over(frame, stamp, x, y, opacity=1.0):
    area = frame[y : y + stamp.shape[0], x : x + stamp.shape[1]]
    alpha = stamp[:, :, 3:].astype("f") * (opacity / 255)
    area[:, :, :3] = area[:, :, :3] * (1 - alpha) + stamp[:, :, :3] * alpha


@lru_cache(32)
def light(size, column, length=175):
    # 遠景は点、到着時は赤い光柱。足元の楕円は地表の目印。
    w, h = (80, 245) if column else (38, 38)
    y, x = np.indices((h + w, 2 * w), dtype="f")
    x -= w
    y -= h
    out = np.zeros((*x.shape, 4), dtype="f")

    def paint(a, bgr):
        a = np.clip(a, 0, 1)[:, :, None]
        out[:, :, :3] = out[:, :, :3] * (1 - a) + a * np.float32(bgr)
        out[:, :, 3:] = out[:, :, 3:] * (1 - a) + a

    if column:
        r = np.hypot(x, y * 2.8)
        paint(np.exp(-((r / 46) ** 2)) * 0.55, (26, 60, 252))
        paint((2 - abs(r - 48)) * 0.45, (155, 227, 255))
        paint((3 - abs(r - 32)) * 0.6, (220, 252, 255))
        paint(23 - r, (32, 53, 238))
        paint(16 - r, (109, 225, 255))
        beam = np.hypot(x, np.maximum(0, np.maximum(y, -length - y)))
        paint(0.75 * np.exp(-((beam / 19) ** 2)), (22, 57, 255))
        paint(8 - beam, (18, 30, 208))
        paint(6 - abs(beam), (42, 83, 255))
        paint(2.5 - abs(x + 1.8) - np.maximum(0, np.maximum(y, -length - y)), (161, 219, 255))
        r = np.hypot(x, y + length)
        paint(0.55 * np.exp(-((r / 38) ** 2)), (30, 112, 255))
        paint(26 - r, (15, 38, 102))
        paint(24 - r, (249, 254, 255))
        paint(20 - r, (30, 49, 225))
        paint(9 - r, (228, 249, 255))
    else:
        r = np.hypot(x, y)
        paint(0.9 * np.exp(-((r / (16 + size)) ** 2)), (15, 135, 255))
        paint(12 - r, (20, 54, 173))
        paint(10 - r, (57, 201, 255))
        paint(6 + size * 0.3 - r, (245, 255, 255))
    out[:, :, :3] /= np.maximum(0.0001, out[:, :, 3:])
    out[:, :, 3] *= 255
    return np.clip(out, 0, 255).astype("uint8"), w, h


def decorate(frame, i, t, point, d, yaw, pitch, g, unit, cx, cy, focal):
    if i in (0, 11) or (i == 1 and t < 0.045):
        alpha = 1 if not i else (1 - smooth(t / 0.045) if i == 1 else smooth((t - 0.74) / 0.09))
        if alpha:
            for j, p in enumerate(POINTS):
                x, y = p - point
                forward = x * math.sin(yaw) - y * math.cos(yaw)
                right = x * math.cos(yaw) + y * math.sin(yaw)
                h = overview_height(j) * unit - g
                m = focal / (d + forward * math.cos(pitch) - h * math.sin(pitch))
                a, b = cx + right * m, cy - (forward * math.sin(pitch) + h * math.cos(pitch)) * m
                # 結びは最後のコマで10点が同時に最も明るくなる。
                phase = t * 3 - j * 0.05 if i == 0 else (t - 1) * 2
                glow, w, r = light(round(4 + 4 * math.cos(2 * math.pi * phase)), False)
                if w < a < W * 0.7 - 10 and r < b < H - w:
                    mat = np.float32([[1, 0, a - int(a)], [0, 1, b - int(b)]])
                    stamp = cv.warpAffine(glow, mat, (w * 2, w * 2))
                    over(frame, stamp, int(a) - w, int(b) - r, alpha * smooth((W * 0.7 - 10 - a) / 24))
    if 1 <= i <= 10:
        alpha = smooth((t - 0.38) / 0.10)
        if alpha:
            # 指宿は長い列車案内の字幕に先端が隠れる。地表の位置は保つ。
            glow, w, r = light(0, True, length=125 if IDS[i] == "MAP06_ibusuki" else 175)
            over(frame, glow, round(cx) - w, round(cy) - r, alpha)
        # 全経路で目的地の真上に到着し、ピンが点灯した後に順位札を出す。
        if t > 0.50:
            over(frame, plaque(i), 93, 858, smooth((t - 0.50) / 0.06))
    over(frame, plaque(0), W - 638, 978)


@lru_cache(10)
def overview_height(j):
    base = japan()
    x, y = np.int32((POINTS[j] - base.origin) * base.scale)
    return float(base.height[y, x])


def join_regions(first, second):
    """箱根と軽井沢のように広域図が重なる場合、手前の地図の端まで隣の地図を延ばす。"""
    dx, dy = np.rint((second.origin - first.origin) * first.scale).astype(int)
    h, w = first.height.shape
    if abs(dx) >= w or abs(dy) >= h:
        return first

    def window(x, y, step):
        return np.s_[
            max(y, 0) // step : (h + min(y, 0)) // step, max(x, 0) // step : (w + min(x, 0)) // step
        ]

    a, b = window(dx, dy, 1), window(-dx, -dy, 1)
    take = second.coverage[b] > first.coverage[a]
    joined = copy(first)
    joined.height = first.height.copy()
    np.copyto(joined.height[a], second.height[b], where=take)
    joined.levels = []
    for m, (left, right) in enumerate(zip(first.levels, second.levels)):
        dst = left.copy()
        step = 2**m
        mask = take[::step, ::step, None]
        np.copyto(dst[window(dx, dy, step)], right[window(-dx, -dy, step)], where=mask)
        joined.levels.append(dst)
    joined.color = joined.levels[0]
    return joined


class Shot:
    def __init__(self, i):
        self.i = i
        indices = [j for j in (i - 2, i - 1) if 0 <= j < 10]
        self.patches = sorted([p for j in indices for p in region(j)], key=lambda p: -p.scale) + [japan()]
        if len(indices) == 2:
            self.patches[-3] = join_regions(self.patches[-3], self.patches[-2])
        self.layers = (Layer * len(self.patches))()
        for l, p in zip(self.layers, self.patches):
            l.scale = p.scale
            l.h, l.w = p.height.shape
            l.height = p.height.ctypes.data
            l.pix[:] = [x.ctypes.data for x in p.levels]

    def altitude(self, point):
        for p in self.patches:
            x, y = (point - p.origin) * p.scale - 0.5
            if 1 < x < p.height.shape[1] - 2 and 1 < y < p.height.shape[0] - 2:
                return float(cv.getRectSubPix(p.height, (1, 1), (float(x), float(y)))[0, 0])
        return 0.0

    def frame(self, t):
        point, d, yaw, pitch = camera(self.i, t)
        for l, p in zip(self.layers, self.patches):
            l.x, l.y = p.origin - point
        meters = d / geo_unit(point)
        unit = geo_unit(point) * mix(1.07, 2.12, smooth((meters - 1300) / 11500))
        wide = smooth((math.log(d) + 1) / 4.0)
        g = self.altitude(point) * unit * (1 - smooth((d - 0.085) / 0.19))
        yaw, pitch = map(math.radians, (yaw, pitch))
        focal = mix(1510, 3420, wide)
        cx, cy = mix(810, 830, wide), mix(615, 570, wide)
        near = 1 - smooth((meters - 1100) / 4100)
        cx, cy = mix(cx, 760, near), mix(cy, 670, near)
        frame = np.empty((H, W, 4), np.uint8)
        renderer()(
            self.layers, len(self.layers), frame.ctypes.data, d, focal, yaw, pitch, g, unit, cx, cy, wide
        )
        decorate(frame, self.i, t, point, d, yaw, pitch, g, unit, cx, cy, focal)
        return frame


def frames(i, seconds):
    cuts = ROOT / "cut_lengths.json"
    if seconds is None:
        seconds = 25 if i == 0 else 10 if i == 11 else 14
        if cuts.exists():
            entry = json.loads(cuts.read_text()).get(IDS[i])
            if entry:
                seconds = float(entry["longest_sec"])
    if not 0 < seconds:
        raise ValueError("秒数は正の値を指定してください")
    return max(2, round(min(seconds, 30) * FPS))


def review(path, n, still, name):
    samples = []
    with av.open(str(path)) as movie:
        stream = movie.streams.video[0]
        assert (
            stream.frames,
            stream.width,
            stream.height,
            stream.average_rate,
            stream.codec_context.name,
            len(movie.streams),
        ) == (n, W, H, FPS, "h264", 1)
        stream.thread_type = "AUTO"
        times = (0, 0.24, 0.44, 0.56, 0.78, 1) if name != "MAP00_ending" else (0, 0.27, 0.47, 0.6, 0.7, 1)
        check = {round((n - 1) * k) for k in times}
        for idx, frame in enumerate(movie.decode(stream)):
            if idx in check:
                img = frame.to_ndarray(format="bgr24")
                samples.append(cv.resize(img, (448, 252), interpolation=cv.INTER_AREA))
        assert idx + 1 == n
        if not cv.imwrite(str(still), img, [cv.IMWRITE_PNG_COMPRESSION, 4]):
            raise OSError(still)
    if len(samples) == 6:
        sheet = np.vstack([np.hstack(samples[:3]), np.hstack(samples[3:])])
        if not cv.imwrite(str(WORK / f"{name}.jpg"), sheet, [1, 95]):
            raise OSError(name)


def encode(i, seconds=None):
    start = time.monotonic()
    name, n = IDS[i], frames(i, seconds)
    print(name, n, "frames", flush=True)
    shot = Shot(i)
    with TemporaryDirectory(dir=WORK) as tmp:
        path, still = Path(tmp) / "clip.mp4", Path(tmp) / "last.png"
        with av.open(
            str(path), "w", options={"movflags": "+faststart", "movie_timescale": "15360"}
        ) as movie:
            v = movie.add_stream("libx264", rate=FPS)
            v.width, v.height, v.pix_fmt = W, H, "yuv420p"
            rate = min(15500, int(77000 / (n / FPS + 0.5)))
            v.options = {
                "preset": "veryfast",
                "crf": "18",
                "threads": "3",
                "g": "300",
                "maxrate": f"{rate}k",
                "bufsize": f"{rate // 2}k",
            }
            for k in range(n):
                pixels = shot.frame(k / (n - 1))
                yuv = cv.cvtColor(pixels, cv.COLOR_BGRA2YUV_I420)
                frame = av.VideoFrame.from_ndarray(yuv, format="yuv420p")
                frame.pts = k
                movie.mux(v.encode(frame))
            movie.mux(v.encode())
        size = path.stat().st_size
        if size > 10_000_000:
            raise ValueError(f"{name} {size} bytes")
        review(path, n, still, name)
        path.replace(ROOT / "clips" / f"{name}.mp4")
        still.replace(WORK / f"{name}.png")
        print(name, n, size, f"{time.monotonic() - start:.1f}s", flush=True)


def preview():
    # 語りの尺を変更して一部だけ再作成したときも、最新の最終コマから並べる。
    paths = [WORK / f"{name}.png" for name in [*IDS[1:-1], IDS[0], IDS[-1]]]
    if not all(p.exists() for p in paths):
        return
    sheet = np.full((6 * 360 + 7 * 8, 2 * 640 + 3 * 8, 3), (45, 28, 15), np.uint8)
    for i, path in enumerate(paths):
        x, y = 8 + i % 2 * 648, 8 + i // 2 * 368
        tile = cv.resize(cv.imread(str(path)), (640, 360), interpolation=cv.INTER_AREA)
        if i >= len(SPOTS):
            title = "冒頭　日本全国" if i == len(SPOTS) else "結び　金沢から全国へ"
            label = Image.new("RGBA", (240, 40))
            ImageDraw.Draw(label).text((0, 0), title, font=font(19), fill="white")
            over(tile, np.asarray(label), 28, 19)
        sheet[y : y + 360, x : x + 640] = tile
    if not cv.imwrite(str(WORK / "preview_detail.jpg"), sheet, [cv.IMWRITE_JPEG_QUALITY, 95]):
        raise OSError("一覧を保存できませんでした")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="*", help="例 MAP10_nikko MAP09_hakodate")
    parser.add_argument("--seconds", type=float, help="尺を上書き（最大30秒）")
    parser.add_argument("--offline", action="store_true", help="取得済みのタイルだけを使う")
    args = parser.parse_args()
    for name in args.ids:
        if name not in IDS:
            parser.error(f"不明なID {name}")
    indices = [IDS.index(s) for s in args.ids or IDS]
    for path in [WORK, ROOT / "clips"]:
        path.mkdir(parents=True, exist_ok=True)
    if not args.offline:
        prepare(sorted({j for i in indices for j in (i - 2, i - 1) if 0 <= j < 10}))
    if not path_for(DEM, 7, 113, 49).exists():
        raise RuntimeError("全国の標高タイルが不足しています")
    for i in indices:
        encode(i, args.seconds)
    preview()


if __name__ == "__main__":
    main()
