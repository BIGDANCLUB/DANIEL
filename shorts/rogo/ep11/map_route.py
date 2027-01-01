"""第11話の地図。Python 3 + NumPy, OpenCV, Pillow, requests, g++ (x86-64), FFmpeg。
python shorts/rogo/ep11/map_route.py [MAP5_suwa ...] [--seconds 16] [--offline]
"""
import argparse
import ctypes as ct
import json
import math
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2 as cv
import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFont

cv.setNumThreads(2)
ROOT = Path(__file__).resolve().parent
WORK = ROOT.parents[2] / "_work/ep11_map"
CACHE = WORK / "tiles"
IDS = ["MAP1_ichinomiya", "MAP2_five_shrines", "MAP3_sado", "MAP4_near_home", "MAP5_suwa", "MAP6_kyushu"]
DURATION = [13, 15, 15, 13, 15, 13]
SOURCE = "地図：国土地理院（地理院タイル）を加工して作成"
W, H, FPS = 1920, 1080, 30
DEM, PHOTO = "dem_png", "seamlessphoto"


# Web Mercator のズーム、左、上、幅、高さ。手前ほど細かい地図を重ねる。
JAPAN = (7, 107, 44, 11, 12)
AREAS = [
    [JAPAN],
    [(9, 446, 200, 7, 6), (11, 1792, 808, 8, 8), (12, 3586, 1620, 10, 10), (13, 7174, 3251, 10, 7)],
    [(9, 450, 194, 9, 9), (11, 1808, 786, 9, 7), (12, 3619, 1578, 7, 6)],
    [(9, 450, 197, 10, 8), (10, 905, 399, 10, 6)],
    [(11, 1806, 800, 8, 8), (13, 7234, 3211, 9, 9)],
    [(9, 439, 202, 8, 7), (10, 880, 408, 9, 6)],
]


def tiles(area):
    z, x, y, w, h = area
    for b in range(y, y+h):
        for a in range(x, x+w):
            if area == JAPAN:
                lo, hi = [(113,117),(112,117),(112,117),(112,116),(111,115),(110,114),
                          (109,114),(109,114),(109,113),(108,113),(108,113),(107,113)][b-y]
                if not lo <= a <= hi:
                    continue
            yield DEM, z, a, b
            yield PHOTO, z, a, b


def path_for(layer, z, x, y):
    key = Path(layer)/str(z)/str(x)/f"{y}.{'jpg' if layer == PHOTO else 'png'}"
    old = WORK.parent/"ep10_map"/"tiles"/key
    if old.exists() or old.with_suffix(".404").exists():
        return old
    return CACHE/key


def prepare(indices):
    jobs = dict.fromkeys(job for i in indices for area in AREAS[i] for job in tiles(area))
    download_tiles(jobs)


def download_tiles(jobs):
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


# best01/map3d.py の標高復元・多重解像度テクスチャ・三角形描画を使用。
def mosaic(area, layer):
    z, x, y, w, h = area
    pic = np.zeros((h * 256, w * 256, 3), np.uint8)
    valid = np.zeros(pic.shape[:2], np.uint8)
    if layer != PHOTO:
        pic[:, :, 2] = 128
    for k, _, a, b in tiles(area):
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


def surface(pic, height, land, meters, scene):
    # 細い尾根と広い斜面の陰影。光源の方角は地図に固定。
    def light(elev, strength):
        dx = cv.Sobel(elev, cv.CV_32F, 1, 0, scale=strength / (8 * meters))
        dy = cv.Sobel(elev, cv.CV_32F, 0, 1, scale=strength / (8 * meters))
        return (0.8 + 0.63 * dx + 0.54 * dy) / np.sqrt(1 + dx*dx + dy*dy)

    shade = np.clip(.48 + .44*light(height, 2.8) +
                    .26*light(cv.GaussianBlur(height, (0, 0), 3.4), 4.5), .42, 1.36)
    b, g, r = cv.split(pic.astype("f"))
    lum = .23*r + .6*g + .17*b
    # 森と平野の色をそろえ、写真の撮影時期の差を抑える。
    green = smooth((g-r+4)/27)
    town = smooth((lum-48)/115) * (1-green*.8) * (1-.88*smooth(height/490))
    detail = lum - cv.GaussianBlur(lum, (0, 0), 2.1)
    value = 0.41*lum + .59*detail
    base = cv.merge((48+value*.93-19*green, 87+value, 70+value-22*green))
    base += town[:, :, None]*np.float32([48, 25, 52])
    if scene == 0:
        base += np.float32([0, 19, 16])
    elif scene == 2:
        # 雪線は標高を基準に、斜面の明暗と植生で少し変える。
        snow = smooth((height + 65*shade - 55*green - 100)/390)
        base = base*.61 + np.float32([88, 47, 28])
        base += (np.float32([246, 241, 231])-base)*snow[:, :, None]
    elif scene == 3:
        base += np.float32([0, 24, 19])
    base *= shade[:, :, None]
    base[:, :, 0] += 28*np.maximum(0, 1.1-shade)
    # 湖も標高が一定の水面から拾う。
    kernel = np.ones((5, 5), np.uint8)
    flat = (cv.dilate(height, kernel) == cv.erode(height, kernel)) & land
    _, labels, stats, _ = cv.connectedComponentsWithStats(flat.astype("uint8"))
    big = stats[:, cv.CC_STAT_AREA] > max(12, 900000/meters**2)
    big[0] = False
    # 干拓地や田畑も平坦なため、低地では水位が既知の湖に限定する。
    lake = big[labels]
    if scene == 4:
        lake &= height == 759
    elif scene == 5:
        lake[:] = False
    elif scene == 1:
        lake &= np.isclose(height, 84.6)
    else:
        lake &= (height > 30) | np.isclose(height, .2) | (height == 0)
    water = (~land).astype("uint8") | cv.dilate(lake.astype("uint8"), kernel)
    depth = cv.distanceTransform(water, cv.DIST_L2, 3)
    shore = np.exp(-depth/10)
    ocean = cv.merge((159+38*shore, 100+83*shore, 15+42*shore))
    if scene == 4:
        # 湖面の細かな光は地図に固定し、カメラに合わせて動かす。
        rng = np.random.default_rng(11)
        rows, cols = height.shape
        glints = sum(cv.resize(rng.standard_normal((rows//sy, cols//sx), dtype="f"),
                              (cols, rows))*a for sy, sx, a in [(2, 12, 5), (6, 35, 4), (42, 97, 3)])
        ocean += (glints+14)[:, :, None]
    alpha = cv.GaussianBlur(water.astype("f"), (3, 3), .52)
    return base + (ocean-base)*alpha[:, :, None]


class Patch:
    def __init__(self, area, parent, scene):
        z, x, y, w, h = area
        self.origin = np.array([x, y]) / 2**(z-7)
        self.scale = 256 * 2**(z-7)
        pic, valid = mosaic(area, PHOTO)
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

        height, land, present = mosaic(area, DEM)
        if parent:
            valid = present & (valid | ~land)
        if not land.any() or not valid.any():
            raise RuntimeError(f"地図タイルが不足しています {area}")
        color = surface(pic, height, land, 32800000/(256*2**z), scene)
        if parent:
            valid[[0, -1], :] = valid[:, [0, -1]] = 0
            mix = smooth((cv.distanceTransform(valid, cv.DIST_L2, 3)-16)/200)
            under = expand(parent.color[:, :, :3])
            color = under + (color-under)*mix[:, :, None]
            if scene == 4:
                height -= 759
            low = expand(parent.height)
            height = low + (height-low)*mix
            land = np.where(mix < .5, expand(parent.land.astype("f")) > .5, land)
        if scene == 4 and not parent:
            height -= 759  # 湖面を基準にする。詳細図も同じ基準で混ぜる。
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
                Color rgb=_mm_setr_ps(159,100,15,255);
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
    constexpr int step=4, cols=(W+step-1)/step+3;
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
                if((p&255)>=153 && ((p>>16)&255)<90){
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


def geo_unit(point):
    # 地上の1mを z7 のタイル単位に変換する。
    return math.cosh(math.pi * (1 - point[1] / 64)) * 128 / 40075017


def length(points):
    return np.r_[0., np.linalg.norm(np.diff(points, axis=0), axis=1).cumsum()]


def interpolate(t, keys):
    """単調な区間を保つ3次補間。折り返しと停車の前後で速度をゼロにする。"""
    x, y = np.asarray(keys, float).T
    delta = np.diff(y)/np.diff(x)
    a, b = delta[:-1], delta[1:]
    slopes = np.r_[0., np.divide(2*a*b, a+b, out=np.zeros_like(a), where=a*b > 0), 0.]
    i = np.clip(np.searchsorted(x, t)-1, 0, len(x)-2)
    h = x[i+1]-x[i]
    u = np.clip((t-x[i])/h, 0., 1.)
    return y[i]+(y[i+1]-y[i])*smooth(u)+h*u*(1-u)*((1-u)*slopes[i]-u*slopes[i+1])


def xy(lon, lat, z=7):
    return np.array([1 + lon / 180, 1 - math.asinh(math.tan(math.radians(lat))) / math.pi]) * 2 ** (z - 1)


# 一の宮巡拝会 https://ichinomiya-junpai.jp/alllist/ と各社の所在地を照合。
# 東経、北緯。全国図は同じ社の複数の社殿を代表点にまとめて北から順に並べる。
SHRINES = {
    "北海道神宮": xy(141.30750, 43.054333),
    "岩木山神社": xy(140.340611, 40.621889),
    "駒形神社": xy(141.138083, 39.136528),
    "鳥海山大物忌神社": xy(139.87889, 39.07500),
    "鹽竈神社": xy(141.013750, 38.318833),
    "度津神社": xy(138.330639, 37.86025),
    "彌彦神社": xy(138.826000, 37.706694),
    "伊佐須美神社": xy(139.8406806, 37.4567750),
    "居多神社": xy(138.2231694, 37.1664389),
    "石都々古和気神社": xy(140.450889, 37.144972),
    "都々古別神社": xy(140.3759167, 37.0320722),
    "都々古別神社(八槻)": xy(140.3921000, 36.9945306),
    "氣多大社": xy(136.7674417, 36.9260083),
    "気多神社(高岡市)": xy(137.044306, 36.800222),
    "日光二荒山神社": xy(139.59639, 36.758417),
    "射水神社": xy(137.021333, 36.748528),
    "雄山神社": xy(137.6179194, 36.5731778),
    "高瀬神社": xy(136.9482500, 36.5718611),
    "宇都宮二荒山神社": xy(139.885694, 36.562694),
    "白山比咩神社": xy(136.6362000, 36.434889),
    "水若酢神社": xy(133.2490389, 36.2802167),
    "一之宮貫前神社": xy(138.857653, 36.255153),
    "由良比女神社": xy(132.987889, 36.092000),
    "飛騨一宮水無神社": xy(137.251861, 36.085306),
    "諏訪大社": xy(138.119469, 35.998158),
    "秩父神社": xy(139.0841278, 35.9976028),
    "鹿島神宮": xy(140.63149, 35.968856),
    "氷川神社": xy(139.6297333, 35.9167500),
    "氷川女體神社": xy(139.693778, 35.88694),
    "香取神宮": xy(140.5286861, 35.8861194),
    "氣比神宮": xy(136.0747000, 35.6549583),
    "浅間神社(笛吹市)": xy(138.6974417, 35.6477583),
    "籠神社": xy(135.1966694, 35.5828139),
    "倭文神社(湯梨浜町)": xy(133.9029667, 35.4903722),
    "出石神社": xy(134.8702861, 35.4819444),
    "宇倍神社": xy(134.26889, 35.48083),
    "若狭彦神社": xy(135.778472, 35.466083),
    "出雲大社": xy(132.685444, 35.401944),
    "寒川神社": xy(139.3833333, 35.3796389),
    "玉前神社": xy(140.3604833, 35.3760972),
    "熊野大社": xy(133.070528, 35.373194),
    "南宮大社": xy(136.525306, 35.360972),
    "鶴岡八幡宮": xy(139.5564361, 35.3260861),
    "真清田神社": xy(136.8020861, 35.3075556),
    "粟鹿神社": xy(134.9048194, 35.3008056),
    "大神神社(一宮市)": xy(136.793250, 35.291528),
    "富士山本宮浅間大社": xy(138.6100028, 35.2274056),
    "物部神社(大田市)": xy(132.513472, 35.15500),
    "三嶋大社": xy(138.9188306, 35.1224056),
    "中山神社": xy(133.994583, 35.100194),
    "伊和神社": xy(134.586472, 35.087528),
    "出雲大神宮": xy(135.5784111, 35.0594056),
    "上賀茂神社": xy(135.75253, 35.05928),
    "下鴨神社": xy(135.7730, 35.03916),
    "建部大社": xy(135.913506, 34.97350),
    "洲崎神社(館山市)": xy(139.7582222, 34.96806),
    "椿大神社": xy(136.45167, 34.96444),
    "安房神社": xy(139.8367361, 34.9224444),
    "都波岐神社・奈加等神社": xy(136.601250, 34.901250),
    "石上布都魂神社": xy(133.97028, 34.851750),
    "砥鹿神社": xy(137.421194, 34.847639),
    "小國神社": xy(137.89917, 34.84750),
    "事任八幡宮": xy(138.075417, 34.798389),
    "敢國神社": xy(136.1639389, 34.7873667),
    "坐摩神社": xy(135.49861, 34.68083),
    "吉備津彦神社": xy(133.863833, 34.6767528),
    "吉備津神社": xy(133.850611, 34.670667),
    "枚岡神社": xy(135.651111, 34.67000),
    "住吉大社": xy(135.492942, 34.612797),
    "吉備津神社(福山市)": xy(133.2710694, 34.5693361),
    "素盞嗚神社(福山市)": xy(133.279333, 34.552667),
    "大鳥大社": xy(135.460750, 34.536861),
    "大神神社": xy(135.853000, 34.528750),
    "伊射波神社": xy(136.874333, 34.472889),
    "海神神社": xy(129.283333, 34.464250),
    "伊弉諾神宮": xy(134.85222, 34.46000),
    "伊雑宮": xy(136.80889, 34.38028),
    "厳島神社": xy(132.3198944, 34.2960222),
    "田村神社(高松市)": xy(134.027278, 34.286528),
    "丹生都比売神社": xy(135.522000, 34.262722),
    "大山祇神社": xy(133.005806, 34.247889),
    "日前神宮・國懸神宮": xy(135.20222, 34.22889),
    "伊太祁曽神社": xy(135.25000, 34.201694),
    "大麻比古神社": xy(134.5025667, 34.1709278),
    "玉祖神社": xy(131.5336528, 34.0577083),
    "住吉神社(下関市)": xy(130.956556, 33.999611),
    "天手長男神社": xy(129.702500, 33.764139),
    "筥崎宮": xy(130.423469, 33.614575),
    "土佐神社": xy(133.5770139, 33.5926222),
    "住吉神社(福岡市)": xy(130.413703, 33.585906),
    "宇佐神宮": xy(131.3773, 33.52349),
    "千栗八幡宮": xy(130.478722, 33.331417),
    "與止日女神社": xy(130.26833, 33.326306),
    "高良大社": xy(130.565889, 33.301611),
    "柞原八幡宮": xy(131.551000, 33.238389),
    "西寒多神社": xy(131.598389, 33.17278),
    "阿蘇神社": xy(131.115972, 32.94778),
    "都農神社": xy(131.558667, 32.263111),
    "新田神社": xy(130.292667, 31.827639),
    "鹿児島神宮": xy(130.737861, 31.7537139),
    "枚聞神社": xy(130.539611, 31.207639),
    "波上宮": xy(127.6713528, 26.2206361),
}


def shrines(names):
    return np.array([SHRINES[name] for name in names.split()])


OMIYA = xy(139.623833, 35.906278)
NIIGATA = xy(139.061889, 37.912028)
RYOTSU = xy(138.4374, 38.0810)
KANSAI = shrines("建部大社 下鴨神社 上賀茂神社 枚岡神社 住吉大社")
KANTO = np.vstack([OMIYA, shrines("秩父神社 一之宮貫前神社 鹿島神宮 香取神宮")])
SUWA = np.array([xy(138.082115, 36.082176), xy(138.09130, 36.07540),
                 SHRINES["諏訪大社"], xy(138.134048, 35.99263)])
KYUSHU = shrines("住吉神社(福岡市) 筥崎宮 高良大社 千栗八幡宮 與止日女神社 宇佐神宮")
SADO = np.array([OMIYA, NIIGATA, RYOTSU, SHRINES["度津神社"]])
PINS = [np.array(list(SHRINES.values())), KANSAI, SADO, KANTO, SUWA, KYUSHU]


def trace(z, x, y, coords):
    """地理院標準地図のタイル左上からの画素座標を z7 にそろえる。"""
    return (np.fromstring(coords, sep=" ").reshape(-1, 2)/256 + (x, y)) / 2**(z-7)


def road(i, coords):
    return np.vstack([KANSAI[i], trace(12, 3589, 1620, coords), KANSAI[i+1]])


# 瀬田の唐橋から国道1号、名神、東大路通。上賀茂からは鴨川沿いに南下し
# 第二京阪・近畿道へ。枚岡から阪神高速東大阪線、環状線、堺線を経て住吉へ。
DRIVE = [
    road(0, """
    1372 717 1366 719 1357 715 1348 708 1338 699 1326 694 1305 689 1294 674
    1285 652 1276 635 1262 618 1245 609 1222 609 1211 612 1195 630 1185 643
    1162 650 1143 654 1125 675 1116 685 1097 687 1052 687 1049 682 1032 680
    1019 663 1008 652 987 643 981 635 982 610 987 600 987 566 987 542
    988 516 996 494 976 494 973 486
    """),
    road(1, "968 477 968 460 965 435 931 435 930 421 916 421 912 416"),
    road(2, """
    909 417 898 417 906 432 909 455 909 478 909 512 908 546 907 583 907 624
    907 659 886 660 873 657 872 682 891 701 894 729 893 749 890 776
    890 826 899 867 903 898 905 930 903 965 902 1026 897 1055 875 1087
    857 1125 826 1179 802 1230 772 1270 747 1308 722 1343 695 1370
    652 1395 611 1426 580 1465 540 1495 506 1515 461 1530 435 1533
    429 1560 430 1603 447 1634 452 1666 454 1690 457 1724 459 1756
    493 1756 526 1754 557 1752 583 1754 586 1785 595 1787 608 1787
    """),
    road(3, """
    606 1786 589 1787 586 1754 560 1752 536 1754 492 1756 450 1756
    387 1754 344 1750 302 1749 244 1748 211 1748 163 1748 156 1759
    154 1786 138 1792 123 1803 123 1819 130 1849 134 1889 142 1920
    140 1962 147 1974 149 1992
    """)
]
# 高崎、上毛高原、越後湯沢、浦佐、長岡、燕三条を通る上越新幹線。
RAIL = np.vstack([OMIYA, trace(10, 906, 395, """
799 1886 793 1860 781 1842 759 1825 742 1796 722 1757 706 1733 677 1708
635 1694 606 1684 575 1679 547 1663 512 1641 475 1609 441 1585 411 1572
382 1564 366 1552 363 1531 349 1499 348 1475 343 1453 326 1412 310 1360
323 1312 334 1250 336 1193 324 1157 305 1124 280 1095 260 1059 232 1015
214 973 208 950 214 905 229 878 261 844 281 811 296 761 312 731
317 707 306 683 272 661 244 640 232 604 235 562 237 526 244 505 253 479
264 448 272 414 285 376 299 346 310 317 328 272 338 233 345 181
358 142 362 112 368 92 375 83
"""), NIIGATA])
# 駅から万代島へは連絡区間。信濃川河口を抜け、姫崎沖で両津湾へ。
PORT = trace(15, 29040, 12647, "442 238")[0]
LINK = np.vstack([NIIGATA, trace(15, 29040, 12647, "415 662 376 559 305 513 387 418 370 392 388 349 422 289"), PORT])
FERRY = np.vstack([PORT, trace(15, 29040, 12647, "460 220 492 177 489 115 470 65 459 0"),
                   trace(13, 7259, 3160, "369 472 381 416 398 349 415 279 451 169 448 141"),
                   trace(11, 1810, 788, "1290 537 1240 526 1190 509 1070 470 952 432 829 391 702 348 628 322 595 315 562 316 533 324 486 340 446 353 421 357 406 356"), RYOTSU])
# 両津港、国道350号、真野湾、羽茂の山道。
ISLAND = np.vstack([RYOTSU, trace(13, 7242, 3157, """
1063 116 1054 97 1028 97 1008 103 984 121 970 137 961 162 936 189 920 221
894 251 877 276 858 304 838 365 818 395 780 417 754 434 722 482 693 522
678 551 653 578 680 628 701 675 669 699 633 703 544 705 492 722 449 736
437 731 430 743 435 746 478 783
516 834 563 861 556 882 559 942 551 982 532 1040 534 1059 523 1083 537 1097 540 1133
507 1135 493 1146 501 1157 526 1153 536 1159 506 1166 498 1185 527 1176
539 1192 529 1215 526 1241 547 1258 540 1284 562 1299 545 1318 544 1347
531 1364 522 1382 493 1408 496 1421 515 1424 520 1442 546 1452 532 1479
519 1500 533 1523 529 1555 511 1581 500 1610 502 1634 490 1650 500 1668
512 1667 526 1698 500 1716
"""), trace(15, 28974, 12654, """
564 69 565 110 579 141 550 162 539 194 507 181 471 210 477 237
443 236 439 260 417 292 438 338 418 411 379 396 351 427 303 471 271 477 281 450
"""), SADO[-1]])

# 時刻、注視点、画面幅(km)、方位、俯角、注視点を置く画素。経路と別に補間する。
CAMERAS = [
    [(0, xy(136,36.3), 4310, -6, 66, 693, 502),
     (12, xy(136,36.3), 4120, -3, 63, 695, 480)],
    [(0, KANSAI[0], 23, -9, 51, 884, 648),
     (3.6, KANSAI[1], 26, -7, 50, 755, 578),
     (5.45, KANSAI[2], 21, -4, 46, 694, 494),
     (7.8, xy(135.745,34.867), 57, 4, 51, 788, 550),
     (9.65, KANSAI[3], 39, 7, 49, 791, 682),
     (12.45, KANSAI[4], 31, 3, 48, 673, 694),
     (14, KANSAI[4], 24, -3, 46, 713, 650)],
    [(0, xy(139.32,36.45), 335, 7, 53, 631, 603),
     (2.2, xy(138.993,37.05), 383, 4, 53, 753, 577),
     (4.45, xy(139.012,37.918), 148, -6, 49, 805, 656),
     (6.15, xy(138.737,38.047), 116, -10, 48, 752, 580),
     (8.0, RYOTSU, 62, -8, 50, 773, 470),
     (10.4, xy(138.348,37.988), 49, -5, 49, 744, 552),
     (13.3, SADO[-1], 29, 5, 46, 751, 660),
     (14, SADO[-1], 28, 6, 45, 753, 658)],
    [(0, OMIYA, 82, -4, 43, 742, 623),
     (6.5, OMIYA, 244, -12, 56, 766, 655),
     (12, OMIYA, 252, -14, 55, 776, 633)],
    [(0, xy(138.086,36.047), 9.9, -36, 31, 678, 625),
     (6.5, xy(138.09,36.047), 12.4, -14, 34, 697, 585),
     (11.4, xy(138.098,36.040), 17.9, -3, 37, 753, 536),
     (14, xy(138.098,36.040), 18.3, 3, 37, 754, 524)],
    [(0, xy(130.447,33.495), 96, -6, 56, 664, 581),
     (4, xy(130.565,33.46), 151, -11, 56, 737, 589),
     (8.6, xy(130.773,33.46), 162, -17, 56, 850, 610),
     (12, xy(130.784,33.46), 166, -19, 54, 852, 606)]
]


class Motion:
    def __init__(self, i):
        self.i = i
        rows = np.array([(t, *p, *args) for t, p, *args in CAMERAS[i]])
        self.camera = [rows[:, [0, k]] for k in range(1, 8)]

    def view(self, t):
        x, y, span, yaw, pitch, self.cx, self.cy = [interpolate(t, keys) for keys in self.camera]
        self.center_xy = np.array([x, y])
        self.yaw, self.pitch = np.radians([yaw, pitch])
        self.meter = geo_unit(self.center_xy)
        self.unit = self.meter * (1.25 + 1.35*smooth(span/75) + 2.8*smooth(span/465))
        self.focal = 1720 + 1060*smooth(span/370)
        self.d = span*1000*self.meter*self.focal/W
        self.wide = .15+.78*smooth(span/370)

    def project(self, pts, heights=0):
        dx, dy = (pts-self.center_xy).T
        sn, cs = math.sin(self.yaw), math.cos(self.yaw)
        si, co = math.sin(self.pitch), math.cos(self.pitch)
        ahead = dx*sn-dy*cs
        z = self.focal/np.maximum(self.d*.08, self.d+ahead*co-heights*si)
        return np.stack([self.cx+(dx*cs+dy*sn)*z, self.cy-(ahead*si+heights*co)*z], axis=-1)


GOLD = (48, 191, 255)
RED = (42, 62, 240)
BLUE = (246, 109, 4)
INK = (49, 30, 10)
WHITE = (251, 253, 255)
@lru_cache(None)
def font(size):
    return ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", size)


@lru_cache(None)
def badge(name):
    size = 56 if len(name) > 7 else 60
    width = int(font(size).getlength(name)) + 58
    im = Image.new("RGBA", (width, 110))
    draw = ImageDraw.Draw(im)
    draw.rounded_rectangle((7, 10, width-6, 106), 19, fill=(1, 12, 32, 115))
    draw.rounded_rectangle((4, 4, width-5, 99), 17, fill="#fffdf6", outline="#102d42", width=4)
    draw.text((width/2, 47), name, font=font(size), fill="#0b1c2b", anchor="mm")
    return cv.cvtColor(np.asarray(im), cv.COLOR_RGBA2BGRA)


@lru_cache(None)
def title(i):
    name = ["全国の一の宮", "1日5社｜レンタカー", "12月｜佐渡へ", "大宮から日帰り",
            "諏訪大社｜4つのお宮", "2日6社｜九州"][i]
    f = font(60)
    w = int(f.getlength(name)) + 142
    im = Image.new("RGBA", (w, 132))
    a = ImageDraw.Draw(im)
    a.rounded_rectangle((5, 9, w-1, 128), 22, fill=(0, 9, 22, 100))
    a.rounded_rectangle((0, 0, w-6, 117), 20, fill="#0b2439", outline="#fce6ac", width=3)
    a.text((108, 54), name, font=f, anchor="lm", fill="#fffcf3")
    # 鳥居
    c = "#ffd16d"
    a.polygon([(20,31),(38,35),(78,35),(96,31),(91,42),(25,42)],c)
    a.rectangle((27,54,89,61),c)
    a.rectangle((55,40,61,56),c)
    for x in (38,78):
        a.line((x,43,x+(4 if x>58 else -4),87),c,9)
    return cv.cvtColor(np.asarray(im), cv.COLOR_RGBA2BGRA)


@lru_cache(None)
def total():
    im = Image.new("RGBA", (725, 190))
    a = ImageDraw.Draw(im)
    a.rounded_rectangle((6, 10, 723, 187), 32, fill=(0, 9, 22, 115))
    a.rounded_rectangle((1, 1, 717, 175), 29, fill="#0b2439", outline="#fce6ac", width=5)
    a.text((164, 86), "およそ", font=font(85), fill="#fffdf6", anchor="mm")
    a.text((427, 79), "100", font=font(138), fill="#ffcf70", anchor="mm")
    a.text((621, 85), "社", font=font(96), fill="#fffdf6", anchor="mm")
    return cv.cvtColor(np.asarray(im), cv.COLOR_RGBA2BGRA)


@lru_cache(None)
def vehicle(boat):
    # 正面から見た車と船。先端の発光点の上を走らせる。
    im = Image.new("RGBA", (216, 192))
    a = ImageDraw.Draw(im)
    navy, gold = "#0a233a", "#ffcb58"
    if boat:
        a.rectangle((98, 3, 118, 47), "#fc5540", navy, 6)
        a.rounded_rectangle((50, 33, 166, 121), 12, "white", navy, 8)
        for x in (64, 96, 128):
            a.rectangle((x, 51, x+24, 77), navy)
        a.polygon([(17,115),(108,83),(199,115),(166,165),(50,165)], gold, navy, 9)
        a.line((108,90,108,161), navy, 7)
        for x in (13, 77, 141):
            a.arc((x, 138, x+64, 179), 0, 180, navy, 16)
            a.arc((x+4, 142, x+60, 175), 0, 180, "white", 8)
    else:
        for x in (33, 142):
            a.rounded_rectangle((x,125,x+40,180),9,navy)
        a.polygon([(20,103),(46,32),(59,24),(157,24),(170,32),(196,103)], gold, navy, 9)
        a.polygon([(49,86),(64,45),(152,45),(167,86)],navy)
        a.rounded_rectangle((13,83,203,158),18,gold,navy,9)
        a.rounded_rectangle((80,126,136,142),6,navy)
        for x in (48,168):
            a.ellipse((x-17,100,x+17,134),"white",navy,5)
    return cv.resize(cv.cvtColor(np.asarray(im), cv.COLOR_RGBA2BGRA),(97,86), interpolation=cv.INTER_AREA)


@lru_cache(None)
def credit():
    im = Image.new("RGBA", (568, 46))
    a = ImageDraw.Draw(im)
    a.rounded_rectangle((0, 0, 567, 45), 11, fill=(3, 24, 39, 193))
    a.text((284, 21), SOURCE, font=font(23), fill="white", anchor="mm")
    return cv.cvtColor(np.asarray(im), cv.COLOR_RGBA2BGRA)


def over(frame, stamp, x, y, opacity=1.):
    x, y = int(round(x)), int(round(y))
    h, w = stamp.shape[:2]
    if x+w <= 0 or y+h <= 0 or x >= W or y >= H:
        return
    part = stamp[max(0, -y):H-y, max(0, -x):W-x]
    area = frame[max(0, y):y+h, max(0, x):x+w]
    alpha = part[:, :, 3:].astype("f")*(opacity/255)
    area[:] = area*(1-alpha) + part[:, :, :3]*alpha


def path(img, points, color, width):
    for p in points:
        if len(p) > 1:
            cv.polylines(img, [np.rint(np.clip(p, -50000, 50000)*16).astype("i")],
                         False, color, width, cv.LINE_AA, 4)


def dot(img, p, r, color):
    cv.circle(img, tuple(np.rint(p*16).astype("i")), int(r*16), color, -1, cv.LINE_AA, 4)


@lru_cache(None)
def flare(color):
    y, x = np.mgrid[-73:74, -73:74]
    im = np.empty((147, 147, 4), np.uint8)
    im[:, :, :3] = color
    im[:, :, 3] = 208*np.exp(-(x*x+y*y)/1350)
    return im


def dashes(pts, spacing):
    # 地図座標で刻む。ズーム中も点線が海面の上を滑らない。
    d = length(pts)
    start = np.arange(0, d[-1], spacing)
    marks = np.stack((start, np.minimum(start+spacing*.46, d[-1])), axis=1)
    return np.stack([np.interp(marks, d, a) for a in pts.T], axis=-1)


def stroke(img, lines, color, width=10):
    path(img, lines, INK, width+9)
    path(img, lines, WHITE, width+5)
    path(img, lines, color, width)


def pin(img, p, size=15):
    for r, color in [(size+3, INK), (size, WHITE), (size-4, RED)]:
        dot(img, p, r, color)


def placard(img, name, base, offset, alpha):
    stamp = badge(name)
    h, w = stamp.shape[:2]
    x, y = base+offset - (w/2, h/2)
    clearance = min(x-25, W-x-w-25, y-25, H-y-h-25, max(1143-x-w, y-568),
                    base[0]-50, base[1]-50, H-50-base[1], W-50-base[0],
                    max(1125-base[0], base[1]-585))
    alpha *= smooth(clearance/38)
    if alpha <= 0:
        return
    left, top = np.minimum(base-24, (x, y)).astype(int)
    right, bottom = np.maximum(base+25, (x+w, y+h)).astype(int)
    area = img[top:bottom, left:right]
    back = area.copy()
    p = base-(left, top)
    link = [np.array([p, p+offset])]
    path(area, link, INK, 9)
    path(area, link, WHITE, 4)
    cv.addWeighted(area, alpha, back, 1-alpha, 0, dst=area)
    over(img, stamp, x, y, alpha)


# 基点、出入りの時刻、札、基点からの差。
LABELS = [
    [],
    [(0,-1,1.76,"①建部大社",245,62), (1,3.27,5.45,"②下鴨神社",108,157),
     (2,5.25,6.97,"③上賀茂神社",-297,22), (3,9.37,11.28,"④枚岡神社",92,141),
     (4,12.15,20,"⑤住吉大社",-30,164)],
    [(0,-1,1.95,"大宮",-196,76), (1,3.72,6.46,"新潟",168,65),
     (2,7.55,11.68,"両津",-186,-92), (3,12.64,20,"度津神社",40,151)],
    [(0,-1,20,"大宮",0,149), (1,4.32,20,"秩父神社",-99,143),
     (2,5.81,20,"貫前神社",206,-52), (3,7.41,20,"鹿島神宮",198,-74),
     (4,8.8,20,"香取神宮",120,136)],
    [(0,6.17,20,"下社春宮",-235,-36), (1,8,20,"下社秋宮",196,-64),
     (2,10.34,20,"上社本宮",-229,-40), (3,12.15,20,"上社前宮",244,-97)],
    [(1,.08,20,"福岡",-108,-113), (4,3.4,20,"佐賀",-62,151), (5,6.92,20,"大分",132,129)]
]

# 各区間での発着時刻。語りの2文目に合わせて、後でこの時間軸を調整する。
LEGS = {
    1: (DRIVE, [(1.05,3.4), (4.22,5.37), (6.12,9.52), (10.33,12.32)]),
    2: ([RAIL, LINK, FERRY, ISLAND], [(.53,3.93), (3.93,4.39), (4.39,7.75), (8.42,12.94)])
}


def partial(pts, fraction):
    if fraction >= 1:
        return pts
    d = length(pts)
    end = fraction*d[-1]
    k = max(1, np.searchsorted(d, end))
    head = [np.interp(end, d, a) for a in pts.T]
    return np.vstack([pts[:k], head])


def progress(u):
    # 中ほどはほぼ等速。出発・到着時だけ速度を落とす。
    u = np.clip(u, 0., 1.)
    a = min(u, 1-u)
    f = (a*a/.32 if a < .16 else a-.08)/.84
    return f if u <= .5 else 1-f


class Shot(Motion):
    def __init__(self, i):
        super().__init__(i)
        self.patches = []
        for area in AREAS[i]:
            self.patches.insert(0, Patch(area, self.patches[0] if self.patches else None, i))
        self.layers = (Layer*len(self.patches))()
        for layer, p in zip(self.layers, self.patches):
            layer.scale = p.scale
            layer.h, layer.w = p.height.shape
            layer.height = p.height.ctypes.data
            layer.pix[:] = [x.ctypes.data for x in p.levels]

    def elevate(self, points):
        height = np.zeros(len(points))
        for p in reversed(self.patches):
            xy = ((points-p.origin)*p.scale-.5).astype("f")
            valid = ((xy >= 1) & (xy < np.array(p.height.shape[::-1])-2)).all(axis=1)
            if valid.any():
                height[valid] = cv.remap(p.height, xy[valid, None], None, cv.INTER_LINEAR).ravel()
        return height*self.unit

    def japan(self, img, t):
        points = self.project(PINS[0])
        # 最初の北海道と最後の沖縄は少し長く点灯を見せる。
        start = np.interp(np.arange(len(points)), [0,1,len(points)-2,len(points)-1], [.08,1.1,4.93,5.42])
        for p, a in zip(points, t-start):
            if a < 0:
                break
            k = smooth(a/.22)
            over(img, flare(RED), *(p-73), k*(.15+.76*(1-smooth((a-.1)/.66))))
        for p, a in zip(points, t-start):
            if a < 0:
                break
            r = smooth(a/.16)*(6.3+6.3*(1-smooth((a-.12)/.51)))
            dot(img, p, r+1.8, WHITE)
            dot(img, p, r, RED)
        over(img, total(), 1090, 700, smooth((t-6.12)/.6))

    def travel(self, img, t):
        routes, times = LEGS[self.i]
        head, boat = self.project(routes[0][0]), 0.
        for j, (pts, (a,b)) in enumerate(zip(routes, times)):
            if t < a:
                break
            line = partial(pts, progress((t-a)/(b-a)))
            h = self.elevate(line)
            if self.i == 2 and j == 2:
                h[:] = 0
            screen = self.project(line, h)
            head = screen[-1]
            if self.i == 2 and j in (1,2):
                # 点線の位相は出港地に固定。
                pieces = dashes(line, self.meter*(900 if j == 1 else 2050))
                dash = self.project(pieces.reshape(-1, 2)).reshape(-1, 2, 2)
                path(img, dash, INK, 13)
                path(img, dash, WHITE, 8)
                if j == 2:
                    boat = smooth((t-a)/.26)*smooth((8.35-t)/.3)
            else:
                stroke(img, [screen], BLUE if self.i == 2 and j == 0 else RED)
        over(img, flare(GOLD), *(head-73))
        for r, c in [(19, INK), (16, WHITE), (11, RED), (6, WHITE)]:
            dot(img, head, r, c)
        return head, boat

    def arcs(self, img, t, bases):
        if self.i == 3:
            times = [(3,4.52), (4.55,6.03), (6.08,7.65), (7.72,9.05)]
            lifts = [45, 55, 52, -70]
        else:
            times = [(.2,.89), (.91,2.03), (2.03,2.66), (2.66,3.65), (3.75,7.12)]
            lifts = [8, 34, -12, 31, -173]
        for j, ((a,b), lift) in enumerate(zip(times, lifts)):
            if t < a:
                break
            p, q = bases[0 if self.i == 3 else j], bases[j+1]
            u = np.linspace(0, smooth((t-a)/(b-a)), 130)[:, None]
            arc = p+(q-p)*u-4*u*(1-u)*[0,lift]
            stroke(img, [arc], GOLD, 7)
            if t < b:
                over(img, flare(GOLD), *(arc[-1]-73))
                dot(img, arc[-1], 11, WHITE)
        for j, p in enumerate(bases):
            if not j or t >= times[j-1][1]:
                pin(img, p, 13 if self.i == 5 else 16)

    def draw_route(self, img, t):
        if self.i == 0:
            self.japan(img, t)
            return
        points = PINS[self.i]
        bases = self.project(points, self.elevate(points))
        if self.i in LEGS:
            head, boat = self.travel(img, t)
        elif self.i in (3,5):
            self.arcs(img, t, bases)
        for j, a, b, name, dx, dy in LABELS[self.i]:
            alpha = smooth((t-a)/.34)*smooth((b-t)/.34)
            if alpha <= 0:
                continue
            p = bases[j]
            placard(img, name, p, (dx, dy), alpha)
            if self.i == 4:
                over(img, flare(RED), *(p-73), alpha*.8)
                pin(img, p, 5+alpha*12)
            elif self.i in LEGS and np.linalg.norm(head-p)>34:
                pin(img, p, 13)
            elif self.i in (3,5):
                pin(img, p, 13 if self.i == 5 else 16)

        if self.i == 1 or (self.i == 2 and boat):
            over(img, vehicle(self.i == 2), *(head-(48,94)), boat or 1.)

    def frame(self, t):
        self.view(t)
        for layer, p in zip(self.layers, self.patches):
            layer.x, layer.y = p.origin-self.center_xy
        bgra = np.empty((H, W, 4), np.uint8)
        renderer()(self.layers, len(self.layers), bgra.ctypes.data, self.d, self.focal,
                   self.yaw, self.pitch, 0, self.unit, self.cx, self.cy, self.wide)
        img = cv.cvtColor(bgra, cv.COLOR_BGRA2BGR)
        self.draw_route(img, t)
        over(img, title(self.i), 43, 40)
        over(img, credit(), 1325, 1008)
        return img


def review(movie, still, n, i):
    info = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(movie)]
    ))
    stream, = info["streams"]
    assert (stream["codec_name"], stream["width"], stream["height"], stream["avg_frame_rate"],
            int(stream["nb_frames"])) == ("h264", W, H, f"{FPS}/1", n)
    # エンコード後の動画から札の出る場面と最後のコマを取り出す。
    times = [[0, 1, 2, 3.25, 4.6, 5.9, 7.5, 13],
             [0, 1.48, 2.72, 3.83, 4.83, 5.75, 6.52, 7.84, 8.54, 9.88, 10.66, 11.55, 12.69, 15],
             [0, 1, 2.58, 3.91, 4.69, 5.63, 6.75, 7.98, 8.91, 10.39, 11.2, 12.3, 13.55, 15],
             [0, 3.5, 4.95, 5.5, 6.6, 7.9, 8.5, 13],
             [0, 3, 6.9, 8.85, 10.9, 11.66, 12.8, 15],
             [0, 1.2, 2.17, 3.7, 4.9, 5.9, 7.6, 13]][i]
    indices = {min(n-1, round(t*n/DURATION[i])) for t in times}
    samples = []
    cap = cv.VideoCapture(str(movie))
    try:
        for k in range(n):
            ok, img = cap.read()
            if not ok:
                raise RuntimeError(f"{movie}: {k} コマ目を読み込めません")
            if k in indices:
                samples.append(cv.resize(img, (544, 306), interpolation=cv.INTER_AREA))
        assert not cap.grab()
        if not cv.imwrite(str(still), img, [cv.IMWRITE_PNG_COMPRESSION, 4]):
            raise OSError(still)
        assert np.array_equal(img, cv.imread(str(still)))
    finally:
        cap.release()
    if len(samples) % 2:
        samples.append(samples[-1])
    for j in range(0, len(samples), 8):
        sheet = np.vstack([np.hstack(samples[k:k+2]) for k in range(j, min(len(samples), j+8), 2)])
        cv.imwrite(str(WORK/f"{IDS[i]}_{1+j//8}.jpg"), sheet, [cv.IMWRITE_JPEG_QUALITY, 95])


def timing(i, seconds):
    # 台本の2文目が始まる時刻と、対応する描画上の時刻を結ぶ。
    # 尺の指定があるときも相対的な発話位置は維持する。
    lengths = ROOT/"cut_lengths.json"
    cuts = json.loads(lengths.read_text()) if lengths.exists() else {}
    item = cuts.get(IDS[i], {})
    duration = float(item["longest_sec"])+.9 if "longest_sec" in item else DURATION[i]
    n = max(2, round((duration if seconds is None else seconds)*FPS))
    moving = n-min(FPS, n//4)
    end = DURATION[i]-1
    real, virtual = [0., 1.], [0., end]
    timeline = ROOT/"timeline.json"
    second = [8.1, 6.12, 7.75, 9.7, 6.17, None][i]
    if timeline.exists() and second is not None:
        for cut in json.loads(timeline.read_text())["cuts"]:
            if cut["img"] != IDS[i]:
                continue
            speech = [it["t"] for it in cut["items"] if "t" in it and "who" in it]
            if len(speech) > 1:
                before = cut["start"]
                span = duration-1 if "longest_sec" in item else cut["end"]-before
                mark = (speech[1]-before)/span
                if 0 < mark < 1:
                    real.insert(1, mark)
                    virtual.insert(1, second)
            break
    # 折れ点を約0.2秒でならし、カメラの速度をつなぐ。
    times = np.interp(np.linspace(0, 1, moving), real, virtual)
    if len(real)>2:
        width = min(6, moving//10)
        if width:
            mid = cv.GaussianBlur(times.reshape(1, -1), (width*2+1, 1), width/2).ravel()
            times[width:-width] = mid[width:-width]
    return n, times


def encode(i, seconds):
    start = time.monotonic()
    n, times = timing(i, seconds)
    print(IDS[i], n, "frames", flush=True)
    shot = Shot(i)
    with TemporaryDirectory(dir=WORK) as tmp:
        path, still = Path(tmp)/"clip.mp4", Path(tmp)/"last.png"
        cmd = ["ffmpeg", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p",
               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0", "-an", "-vcodec", "libx264",
               "-preset", "veryfast", "-crf", "17", "-threads", "3", "-movflags", "+faststart", str(path)]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
            for k in range(n):
                if k < len(times):
                    t = times[k]
                    yuv = cv.cvtColor(shot.frame(t), cv.COLOR_BGR2YUV_I420)
                encoder.stdin.write(yuv)
            encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError("動画を書き出せませんでした")
        review(path, still, n, i)
        path.replace(ROOT/"clips"/f"{IDS[i]}.mp4")
        still.replace(ROOT/"images"/f"{IDS[i]}.png")
    print(IDS[i], f"{time.monotonic()-start:.1f}s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="*", help="省略時は6本とも作成")
    parser.add_argument("--seconds", type=float, help="指定した動画の長さ（秒）")
    parser.add_argument("--offline", action="store_true", help="保存済みの地図だけを使う")
    args = parser.parse_args()
    if args.seconds is not None and (not math.isfinite(args.seconds) or args.seconds <= 0):
        parser.error("秒数は正の値を指定してください")
    for name in args.ids:
        if name not in IDS:
            parser.error(f"不明なID {name}")
    indices = [IDS.index(name) for name in args.ids or IDS]
    for folder in [WORK, ROOT/"clips", ROOT/"images"]:
        folder.mkdir(parents=True, exist_ok=True)
    if not args.offline:
        prepare(indices)
    for i in indices:
        for area in AREAS[i]:
            for job in tiles(area):
                p = path_for(*job)
                if not p.exists() and not p.with_suffix(".404").exists():
                    raise RuntimeError(f"地図が足りません。再取得してください {p}")
        encode(i, args.seconds)


if __name__ == "__main__":
    main()
