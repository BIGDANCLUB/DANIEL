"""第10話の移動地図。Python 3 + NumPy, OpenCV, Pillow, requests, g++, FFmpeg。
python shorts/rogo/ep10/map_route.py [MAP2_izumo_taxi ...] [--seconds 14] [--offline]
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
WORK = ROOT.parents[2] / "_work/ep10_map"
CACHE = WORK / "tiles"
IDS = ["MAP1_route_go", "MAP2_izumo_taxi", "MAP3_ichibata", "MAP4_flight_home"]
DURATION = [22, 14, 12, 11]
SOURCE = "地図：国土地理院（地理院タイル）を加工して作成"
W, H, FPS = 1920, 1080, 30
DEM, PHOTO = "dem_png", "seamlessphoto"

# 地域ごとの (ズーム、左、上、幅、高さ)。詳細図は広域図の上に重ねる。
JAPAN = (8, 219, 94, 12, 10)
RAIL = (9, 443, 200, 14, 6)
WEST = (10, 887, 402, 8, 7)
LAKE = (11, 1776, 806, 8, 5)
LOCAL = (13, 7113, 3230, 13, 7)
IZUMO = (15, 28464, 12936, 8, 6)
TAMA = (15, 28487, 12929, 8, 7)
TAISHA = (15, 28458, 12932, 7, 6)
AREAS = [[JAPAN, RAIL, WEST, LAKE, LOCAL, IZUMO],
         [WEST, LAKE, LOCAL, TAMA], [WEST, LAKE, LOCAL, TAISHA], [JAPAN, RAIL]]


def tiles(area):
    z, x, y, w, h = area
    for b in range(y, y+h):
        for a in range(x, x+w):
            if z == 15:
                yield PHOTO, z, a, b
            else:
                yield DEM, z, a, b
                yield PHOTO, z, a, b


def path_for(layer, z, x, y):
    return CACHE / layer / str(z) / str(x) / f"{y}.{'jpg' if layer == PHOTO else 'png'}"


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


def surface(pic, height, land, meters, night):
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
    if night:
        # 町では明るい屋根を拾い、平野全体が白く光らないようにする。
        near = smooth((140-meters)/115)
        local = cv.GaussianBlur(lum, (0, 0), 2.5)
        lamps = town**1.6 * (1-near*.77)
        lamps += near*town*smooth((lum-local+8)/74)*.65
        spread = cv.GaussianBlur(lamps, (0, 0), 4.0)
        base = cv.merge((64+lum*.29, 30+lum*.21, 8+lum*.13)) * shade[:, :, None]
        base += lamps[:, :, None]*np.float32([30, 137, 194])
        base += spread[:, :, None]*np.float32([40, 47, 70])
    else:
        detail = lum - cv.GaussianBlur(lum, (0, 0), 2.1)
        value = 0.41*lum + .59*detail
        base = cv.merge((48+value*.93-19*green, 87+value, 70+value-22*green))
        base += town[:, :, None]*np.float32([48, 25, 52])
        base *= shade[:, :, None]
        base[:, :, 0] += 28*np.maximum(0, 1.1-shade)
    # 宍道湖など、陸地上に含まれる平坦な水面も検出。
    kernel = np.ones((5, 5), np.uint8)
    flat = (cv.dilate(height, kernel) == cv.erode(height, kernel)) & land
    _, labels, stats, _ = cv.connectedComponentsWithStats(flat.astype("uint8"))
    big = stats[:, cv.CC_STAT_AREA] > max(12, 900000/meters**2)
    big[0] = False
    water = (~land).astype("uint8") | cv.dilate(big[labels].astype("uint8"), kernel)
    depth = cv.distanceTransform(water, cv.DIST_L2, 3)
    shore = np.exp(-depth/10)
    if night:
        ocean = cv.merge((55+54*shore, 21+40*shore, 3+6*shore))
    else:
        ocean = cv.merge((159+38*shore, 100+83*shore, 15+42*shore))
    alpha = cv.GaussianBlur(water.astype("f"), (3, 3), .52)
    return base + (ocean-base)*alpha[:, :, None]


class Patch:
    def __init__(self, area, parent, night):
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

        if z <= 13:
            height, land, present = mosaic(area, DEM)
            if parent:
                valid = present & (valid | ~land)
        else:
            height, land = expand(parent.height), expand(parent.land.astype("f")) > .5
        if not land.any() or not valid.any():
            raise RuntimeError(f"地図タイルが不足しています {area}")
        color = surface(pic, height, land, 32800000/(256*2**z), night)
        if parent:
            valid[[0, -1], :] = valid[:, [0, -1]] = 0
            mix = smooth((cv.distanceTransform(valid, cv.DIST_L2, 3)-16)/200)
            under = expand(parent.color[:, :, :3])
            color = under + (color-under)*mix[:, :, None]
            low = expand(parent.height)
            height = low + (height-low)*mix
            land = np.where(mix < .5, expand(parent.land.astype("f")) > .5, land)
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
    float dist, f, wide; bool night;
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
        Color haze=(night?_mm_setr_ps(125,64,23,255):_mm_setr_ps(246,231,209,255))*fog;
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
                Color rgb=night?_mm_setr_ps(55,21,3,255):_mm_setr_ps(159,100,15,255);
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
    Scene scene{layers,count,out,D,focal,abs(wide),wide<0}; wide=abs(wide);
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
                if(!scene.night && (p&255)>=153 && ((p>>16)&255)<90){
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


# 地理院の標準地図で線路・道路をたどった点。各図の左上を基準にした
# Web Mercator の画素座標を、前作と共通の z7 タイル座標に戻す。
def trace(z, x, y, coords):
    return (np.fromstring(coords, sep=" ").reshape(-1, 2)/256 + (x, y)) / 2**(z-7)


def east(s):
    return trace(10, 892, 403, s)


def west(s):
    return trace(11, 1780, 807, s)


def local(s):
    return trace(13, 7115, 3231, s)


# 東京、横浜、熱海、静岡、浜松、豊橋、名古屋、岐阜、米原、京都、大阪、姫路、岡山
TOKAIDO = east("""
4495 59 4491 71 4485 89 4479 106 4462 126 4451 144 4439 166 4424 183
4413 213 4396 229 4390 251 4373 258 4350 282 4339 304 4320 323 4302 347
4254 365 4192 369 4163 389 4124 394 4093 403 4062 409 4041 432 4038 456
4035 491 4025 503 4007 531 3993 547 3986 558 3961 564 3929 559 3900 552
3880 551 3852 557 3815 554 3799 540 3765 530 3729 535 3698 537 3670 543
3658 547 3654 558 3637 562 3614 571 3595 608 3580 621 3567 626 3546 649
3532 657 3516 677 3492 692 3471 709 3450 738 3447 765 3430 781 3416 792
3381 807 3346 837 3305 848 3268 867 3231 863 3202 875 3183 882 3154 891
3121 916 3097 924 3075 925 3053 918 3024 927 3001 940 2973 939 2951 946
2923 945 2899 937 2868 933 2852 925 2824 916 2793 909 2767 890 2753 853
2725 838 2691 831 2667 831 2642 816 2612 800 2572 738 2551 724 2529 694
2495 672 2474 649 2440 633 2431 611 2410 601 2404 566 2394 515 2387 485
2368 465 2351 415 2347 386 2331 366 2295 360 2258 361 2242 347 2205 350
2180 357 2167 381 2155 393 2109 411 2081 431 2054 435 2020 476 1989 472
1963 486 1945 502 1928 522 1899 545 1878 557 1841 569 1810 587 1779 605
1755 635 1722 657 1695 661 1663 657 1631 671 1610 677 1597 688 1576 679
1555 690 1546 713 1525 748 1511 771 1491 792 1465 803 1445 817 1434 838
1409 861 1399 879 1393 902 1381 914 1385 931 1361 918 1349 900 1318 897
1290 896 1265 899 1237 906 1205 915 1182 923 1153 945 1138 954 1120 975
1096 983 1068 972 1042 978 1013 973 992 962 961 938 926 911 889 881
865 860 837 842 826 824 793 817 751 810 713 817 681 815 646 823 627 826
601 839 568 853 530 859 499 874 472 877 447 882 425 888 402 898 376 908
357 919 326 927 298 941 263 948 249 951 236 963
""")
# 倉敷で伯備線に入り、新見・根雨・伯耆大山を経由、米子から山陰本線。
HAKUBI = west("""
1466 1687 1435 1689 1400 1692 1360 1705 1331 1727 1308 1741 1294 1764
1273 1783 1254 1784 1229 1769 1217 1745 1225 1718 1231 1693 1229 1657
1220 1637 1204 1613 1191 1601 1163 1591 1140 1581 1117 1569 1100 1540
1082 1523 1051 1505 1040 1478 1042 1460 1058 1449 1053 1420 1058 1396
1037 1379 1016 1358 1005 1336 986 1327 972 1306 954 1271 932 1253
923 1227 905 1207 888 1188 866 1171 852 1154 846 1116 837 1099 805 1086
783 1084 758 1060 738 1049 735 1028 712 1004 700 968 690 953 686 912
671 884 645 867 638 847 644 810 628 781 636 747 660 735 686 734 706 720
723 696 745 689 763 665 789 652 816 645 835 617 861 589 850 545 821 512
800 491 788 461 765 435 751 414 741 387 734 359 733 327 738 304 714 315
685 314 666 308 649 323 631 345 593 351 579 346 559 318 531 314 493 315
461 306 429 309 404 303 382 315 367 316 354 306 342 278 316 276 299 266
275 254 251 250
""")
SANIN = local("""
2264 256 2244 269 2222 289 2214 317 2212 343 2200 361 2172 385 2146 404
2124 427 2092 438 2069 450 2040 450 2019 455 1987 467 1960 478 1948 478
1930 474 1911 478 1860 473 1832 475 1818 483 1803 508 1786 519 1755 531
1724 530 1678 524 1650 537 1629 543 1587 551 1542 560 1518 577 1499 582
1467 603 1450 606 1426 599 1416 604 1398 631 1369 655 1337 664 1308 673
1282 683 1258 696 1226 700 1202 707 1175 724 1143 735 1100 750 1059 761
1037 766 998 786 953 805 934 808 918 792 898 774 877 771 846 776 818 779
797 786 783 800 754 832 722 882 700 909 658 921 600 935 553 956 523 965 501 969
""")
# 駅北口から大社へ。国道431号、県道、国道9号で湖の南へ回り、玉湯川沿いへ。
TO_SHRINE = local("""
501 969 497 943 486 921 472 921 446 927 418 937 409 925 398 916 389 895
374 876 358 862 346 858 305 854 261 842 253 836 244 802 235 788 166 787
145 794 134 773 126 762 100 761 94 749 90 714 90 706
""")
TO_SPA = local("""
98 710 135 711 164 712 187 717 217 714 259 713 306 717 355 726 381 729
410 722 446 719 481 716 498 715 505 690 529 683 551 675 568 666 595 667
626 659 657 647 684 636 704 631 728 609 748 587 779 550 801 523 828 504
840 515 822 557 844 598 852 634 868 689 884 755
907 755 937 746 984 732 1028 720 1051 713 1081 722 1110 731 1141 722
1176 706 1224 701 1258 696 1286 681 1300 674 1343 657 1361 638 1384 608
1416 605 1426 598 1450 605 1465 604 1485 590 1505 581 1524 573 1543 559
1593 549 1644 537 1658 533 1674 518 1698 524 1739 518 1764 521 1802 502
1816 474 1834 468 1860 471 1908 478 1939 468 1963 461 1966 478 1968 510
1971 520 1970 542 1975 553 1977 572 1980 580 1973 599 1971 607
""")
TO_JR = local("1973 599 1980 580 1977 572 1975 553 1970 542 1971 520 1968 510 1967 480 1960 478")
TRANSFER = local("2295 236 2265 237 2220 236 2219 202 2196 210 2183 210")
ICHIBATA = local("""
2164 219 2144 224 2130 218 2110 194 2093 185 2080 163 2048 158 2000 143
1953 139 1927 134 1892 136 1851 109 1833 106 1803 114 1780 124 1757 113
1724 118 1684 135 1645 152 1621 156 1588 155 1558 169 1535 171 1504 181
1483 196 1471 209 1434 218 1401 227 1381 242 1350 253 1321 249 1291 251
1252 248 1229 254 1196 263 1166 275 1150 289 1139 297 1114 314 1096 325
1073 330 1053 348 1029 370 1004 381 958 399 924 413 921 427 889 450
870 472 845 487 814 503 776 538 754 569 736 591 704 629 682 657 647 690
608 734 588 752 566 758 484 756 443 756 389 763 295 768 218 767 157 755 98 738
""")
AIRPORTS = np.vstack([local("1276 590"), east("4505 176")])


def length(points):
    return np.r_[0., np.linalg.norm(np.diff(points, axis=0), axis=1).cumsum()]


OUTWARD = np.vstack([TOKAIDO, HAKUBI, SANIN])
JR = np.vstack([SANIN[13::-1], west("251 250")])
ROUTES = [OUTWARD, np.vstack([TO_SHRINE, TO_SPA]),
          np.vstack([TO_SPA[-1], TO_JR, JR, TRANSFER, ICHIBATA]), AIRPORTS]
# 時刻、通過点の順。駅間の進み方は距離で補間する。
TIMES = [
    [(0, TOKAIDO[0]), (1.0, east("4390 251")), (2.45, east("3492 692")),
     (4, east("2394 515")), (5.65, east("1385 931")), (7.2, TOKAIDO[-1]),
     (9, west("1058 1449")), (10.2, west("846 1116")),
     (12.8, west("649 323")), (15.8, west("251 250")), (18.3, local("1343 657")),
     (20.6, SANIN[-1])],
    [(0, TO_SHRINE[0]), (3.55, TO_SHRINE[-1]), (4.05, TO_SHRINE[-1]),
     (7.55, local("884 755")), (9.1, local("1384 608")), (11.42, local("1963 461")),
     (12.8, TO_SPA[-1])],
    [(0, TO_SPA[-1]), (1.05, TO_JR[-1]), (2.85, JR[-1]), (3.22, JR[-1]),
     (4.32, TRANSFER[-1]), (4.87, TRANSFER[-1]), (7.2, local("1252 248")),
     (9, local("647 690")), (10.78, ICHIBATA[-1])],
    [(0, AIRPORTS[0]), (2.6, AIRPORTS[0]), (9.75, AIRPORTS[-1])]
]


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


# 秒、画面の横幅(km)、方位、俯角、注視点の画面座標
CAMERAS = [
    [(0, 198, -8, 51, 920, 650), (2.3, 405, -7, 53, 795, 734),
     (5.5, 406, -6, 53, 784, 704), (7.35, 258, -16, 47, 810, 680),
     (10.2, 146, -31, 43, 760, 611), (13, 120, -14, 46, 789, 660),
     (16, 75, -3, 49, 783, 625), (18.45, 38, 3, 49, 796, 650),
     (20.9, 9, 15, 41, 806, 665)],
    [(0, 16, -8, 51, 874, 694), (3.75, 21, -3, 48, 740, 660),
     (6, 35, 3, 46, 789, 697), (9.4, 34, 5, 50, 840, 742),
     (11.38, 18, 1, 52, 815, 685), (12.97, 5.6, -12, 45, 788, 664)],
    [(0, 12, 4, 52, 783, 705), (3, 14, 0, 52, 837, 636),
     (4.56, 18, -6, 52, 882, 556), (7.38, 35, -3, 51, 791, 465),
     (9.08, 27, -1, 51, 792, 588), (10.97, 10, 7, 44, 805, 652)],
    [(0, 987, -9, 48, 957, 682), (3, 940, -10, 44, 965, 708),
     (7.1, 910, -13, 42, 709, 736), (10, 955, -12, 43, 774, 699)]
]


class Motion:
    def __init__(self, i):
        self.i = i
        self.route = ROUTES[i]
        self.dist = length(self.route)
        self.keys = [(t, self.at(p)) for t, p in TIMES[i]]
        self.camera = [np.array(CAMERAS[i])[:, [0, k]] for k in range(1, 6)]
        # カメラの軌道は線路の細かい折れ曲がりから切り離す。
        self.ts = np.arange(-2, DURATION[i]+2, .01)
        d = interpolate(self.ts, self.keys)
        xy = np.stack([np.interp(d, self.dist, axis) for axis in self.route.T])
        sigma = [.38, .34, .33, .5][i]
        self.center = cv.GaussianBlur(xy, (0, 1), sigma*100)

    def at(self, p):
        return self.dist[np.argmin(np.linalg.norm(self.route-p, axis=1))]

    def position(self, t):
        return float(interpolate(t, self.keys))

    def view(self, t):
        span, yaw, pitch, self.cx, self.cy = [interpolate(t, keys) for keys in self.camera]
        self.center_xy = np.array([np.interp(t, self.ts, a) for a in self.center])
        if self.i == 3:
            self.center_xy = AIRPORTS.mean(axis=0)
        self.yaw, self.pitch = np.radians([yaw, pitch])
        self.meter = geo_unit(self.center_xy)
        self.unit = self.meter * (1.42 + 1.25*smooth(span/75) + 2.8*smooth(span/465))
        self.focal = 1690 + 1080*smooth(span/370)
        self.d = span*1000*self.meter*self.focal/W
        self.wide = .15+.78*smooth(span/370)

    def project(self, pts, heights=0):
        dx, dy = (pts-self.center_xy).T
        sn, cs = math.sin(self.yaw), math.cos(self.yaw)
        si, co = math.sin(self.pitch), math.cos(self.pitch)
        ahead = dx*sn-dy*cs
        z = self.focal/np.maximum(self.d*.08, self.d+ahead*co-heights*si)
        return np.stack([self.cx+(dx*cs+dy*sn)*z, self.cy-(ahead*si+heights*co)*z], axis=-1)


# 時間窓、地名、地図上の基点、札の中心までの差（画素）
LABELS = [
    [(-1, 1.76, "東京", TOKAIDO[0], -72, -132),
     (.79, 2.62, "横浜", east("4390 251"), 26, 154),
     (3.8, 5.52, "名古屋", east("2394 515"), -125, 172),
     (5.47, 6.97, "大阪", east("1385 931"), 15, 136),
     (6.99, 9.4, "岡山", TOKAIDO[-1], 117, 117),
     (12.56, 15.8, "米子", west("649 323"), 11, 150),
     (19.7, 30, "出雲市", SANIN[-1], -50, -167)],
    [(-1, 2.44, "出雲市駅", TO_SHRINE[0], 142, 99),
     (3.25, 6.96, "出雲大社", TO_SHRINE[-1], 0, -153),
     (9.24, 11.97, "宍道湖", local("1610 320"), 0, 0),
     (12, 20, "玉造温泉", TO_SPA[-1], 0, 158)],
    [(-1, 1.81, "玉造温泉", TO_SPA[-1], -209, -62),
     (2.52, 5.37, "松江", JR[-1], 83, 163),
     (4.05, 6.13, "松江しんじ湖温泉駅", TRANSFER[-1], -258, -220),
     (5.24, 7.05, "宍道湖", local("1640 362"), 0, 0),
     (10.16, 20, "出雲大社前", ICHIBATA[-1], -57, -156)],
    [(-1, 4.18, "出雲縁結び空港", AIRPORTS[0], -15, -212),
     (8.5, 20, "羽田空港", AIRPORTS[-1], 130, 141)]
]
GOLD = (48, 191, 255)
RED = (42, 62, 240)
BLUE = (246, 109, 4)
INK = (49, 30, 10)
WHITE = (251, 253, 255)
PLANE = np.array([(52,0), (46,-5), (35,-8), (12,-8), (-13,-51), (-22,-51),
                  (-13,-8), (-37,-5), (-47,-18), (-52,-18), (-48,0),
                  (-52,18), (-47,18), (-37,5), (-13,8), (-22,51), (-13,51),
                  (12,8), (35,8), (46,5)], dtype=float)


@lru_cache(None)
def font(size):
    return ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", size)


@lru_cache(None)
def badge(name):
    size = 56 if len(name) > 7 else 60
    width = int(font(size).getlength(name)) + 58
    im = Image.new("RGBA", (width, 110))
    draw = ImageDraw.Draw(im)
    if name == "宍道湖":
        draw.text((width/2, 49), name, font=font(size), fill="white", anchor="mm",
                  stroke_width=5, stroke_fill="#164866")
    else:
        draw.rounded_rectangle((7, 10, width-6, 106), 19, fill=(1, 12, 32, 115))
        draw.rounded_rectangle((4, 4, width-5, 99), 17, fill="#fffdf6", outline="#102d42", width=4)
        draw.text((width/2, 47), name, font=font(size), fill="#0b1c2b", anchor="mm")
    return cv.cvtColor(np.asarray(im), cv.COLOR_RGBA2BGRA)


@lru_cache(None)
def title(i):
    name = ["行き　寝台特急", "１日目　タクシー", "３日目　JR と 一畑電車", "帰り　飛行機"][i]
    f = font(60)
    w = int(f.getlength(name)) + 142
    im = Image.new("RGBA", (w, 132))
    a = ImageDraw.Draw(im)
    a.rounded_rectangle((5, 9, w-1, 128), 22, fill=(0, 9, 22, 100))
    a.rounded_rectangle((0, 0, w-6, 117), 20, fill="#0b2439", outline="#fce6ac", width=3)
    a.text((108, 54), name, font=f, anchor="lm", fill="#fffcf3")
    x = 108+int(f.getlength(name.split("　")[0]))+30
    a.line((x, 26, x, 91), "#f5c059", 3)
    if i == 2:
        for start, word, c in (("３日目　", "JR", "#4baaff"), ("３日目　JR と ", "一畑電車", "#ff6051")):
            u = 108+int(f.getlength(start))
            a.line((u, 98, u+int(f.getlength(word)), 98), c, 7)
    c = "#ffd16d"
    if i == 3:
        a.polygon([tuple(p) for p in PLANE @ np.array([[.65, -.25], [.25, .65]]) + (58, 58)], c)
    else:
        if i == 1:
            a.polygon([(26, 59), (35, 36), (79, 36), (89, 59)], c)
            a.rectangle((49, 28, 65, 34), c)
            a.rounded_rectangle((24, 55, 91, 78), 7, c)
            a.polygon([(33, 55), (39, 41), (74, 41), (81, 55)], "#0b2439")
            for u in (30, 73):
                a.rounded_rectangle((u, 74, u+11, 86), 3, c)
        else:
            a.rounded_rectangle((31, 23, 84, 80), 11, c)
            a.rounded_rectangle((37, 36, 78, 56), 4, "#0b2439")
            a.line((57, 36, 57, 56), c, 4)
            for u, v in ((43, 31), (72, 84)):
                a.line((u, 77, v, 94), c, 6)
            a.line((39, 86, 76, 86), c, 4)
        for u in (39, 76):
            a.ellipse((u-5, 62, u+5, 72), "#0b2439")
    return cv.cvtColor(np.asarray(im), cv.COLOR_RGBA2BGRA)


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


def pointer(img, p, color, angle=None):
    over(img, flare(color), *(p-73))
    if angle is not None:
        sn, cs = math.sin(angle), math.cos(angle)
        polygon = PLANE @ np.array([[cs, sn], [-sn, cs]]) + p
        path(img, [np.vstack([polygon, polygon[0]])], INK, 9)
        cv.fillPoly(img, [np.rint(polygon*16).astype("i")], WHITE, cv.LINE_AA, 4)
        return
    for r, c in [(27, INK), (23, WHITE), (18, color), (11, WHITE)]:
        dot(img, p, r, c)


def dashes(pts):
    d = length(pts)
    return [np.column_stack([np.interp([s, min(s+13, d[-1])], d, a) for a in pts.T])
            for s in np.arange(0, min(3800, d[-1]), 25)]


def stroke(img, lines, color, night=False):
    if night:
        rect = cv.boundingRect(np.int32(np.clip(lines[0], -3000, 3000)))
        x, y, w, h = rect
        l, r = max(0, x-34), min(W, x+w+34)
        a, b = max(0, y-34), min(H, y+h+34)
        if l < r and a < b:
            mask = np.zeros(((b-a)//2, (r-l)//2), np.uint8)
            path(mask, [(lines[0]-(l, a))/2], 255, 9)
            halo = cv.resize(cv.GaussianBlur(mask, (27, 27), 5), (r-l, b-a))
            area = img[a:b, l:r]
            cv.add(area, cv.merge([halo//14, halo//3, halo//2]), dst=area)
        path(img, lines, (4, 125, 255), 16)
        path(img, lines, (79, 219, 255), 10)
        path(img, lines, (207, 254, 255), 4)
    else:
        path(img, lines, INK, 21)
        path(img, lines, WHITE, 16)
        path(img, lines, color, 11)


def placard(img, text, base, offset, alpha, color):
    stamp = badge(text)
    w, h = stamp.shape[1], stamp.shape[0]
    x, y = base+offset - (w/2, h/2)
    # 字幕や画面の端にかかる少し前から消す。
    clearance = min(x-20, W-x-w-20, y-20, H-y-h-44, max(1146-x-w, y-568))
    alpha *= smooth(clearance/55)
    if alpha <= 0:
        return
    if text != "宍道湖":
        left = int(min(base[0]-25, x))
        top = int(min(base[1]-25, y))
        area = img[top:int(max(base[1]+25, y+h)), left:int(max(base[0]+25, x+w))]
        back = area.copy()
        p = base-(left, top)
        link = [np.array([p, p+offset])]
        path(area, link, INK, 9)
        path(area, link, WHITE, 4)
        for r, c in [(16, INK), (12, WHITE), (8, color)]:
            dot(area, p, r, c)
        cv.addWeighted(area, alpha, back, 1-alpha, 0, dst=area)
    over(img, stamp, x, y, alpha)


class Shot(Motion):
    def __init__(self, i):
        super().__init__(i)
        self.patches = []
        for area in AREAS[i]:
            self.patches.insert(0, Patch(area, self.patches[0] if self.patches else None, i == 0))
        self.layers = (Layer*len(self.patches))()
        for layer, p in zip(self.layers, self.patches):
            layer.scale = p.scale
            layer.h, layer.w = p.height.shape
            layer.height = p.height.ctypes.data
            layer.pix[:] = [x.ctypes.data for x in p.levels]
        self.elevations = self.elevate(self.route)
        if i == 2:
            self.breaks = [0, self.at(TO_JR[-1]), self.at(JR[-1]),
                           self.at(TRANSFER[-1]), self.dist[-1]]

    def elevate(self, points):
        height = np.zeros(len(points))
        for p in reversed(self.patches):
            xy = ((points-p.origin)*p.scale-.5).astype("f")
            valid = ((xy >= 1) & (xy < np.array(p.height.shape[::-1])-2)).all(axis=1)
            if valid.any():
                height[valid] = cv.remap(p.height, xy[valid, None], None, cv.INTER_LINEAR).ravel()
        return height

    def section(self, a, b):
        # 振れの大きい尾根やトンネルでは線の高さを抑える。
        d = np.r_[a, self.dist[(self.dist > a) & (self.dist < b)], b]
        points = np.column_stack([np.interp(d, self.dist, v) for v in self.route.T])
        height = np.interp(d, self.dist, self.elevations)*self.unit*.72
        return self.project(points, height)

    def draw_route(self, img, t):
        d = self.position(t)
        angle = None
        if self.i == 3:
            # 行きの線路を地表に残し、飛行機は放物線の接線方向に向ける。
            before = img.copy()
            rail = self.project(OUTWARD)
            path(img, [rail], INK, 8)
            path(img, [rail], (255, 244, 209), 5)
            cv.addWeighted(img, .69, before, .31, 0, dst=img)
            u = d/self.dist[-1]
            k = np.r_[np.linspace(0, u, 180), u+.001]
            pts = AIRPORTS[0] + k[:, None]*(AIRPORTS[1]-AIRPORTS[0])
            arc = self.project(pts, 129000*self.meter*4*k*(1-k))
            stroke(img, [arc[:-1]], RED)
            head, color = arc[-2], GOLD
            angle = math.atan2(*(arc[-1]-head)[::-1])
        elif self.i == 2:
            for n, (a, b) in enumerate(zip(self.breaks, self.breaks[1:])):
                if d < a:
                    break
                section = self.section(a, min(d, b))
                head = section[-1]
                color = BLUE if n < 2 else RED
                if n in (0, 2):
                    dash = dashes(section)
                    path(img, dash, INK, 13)
                    path(img, dash, WHITE, 7)
                else:
                    stroke(img, [section], color)
        else:
            section = self.section(0, d)
            head = section[-1]
            color = GOLD if self.i == 0 else RED
            stroke(img, [section], color, self.i == 0)
        for start, end, name, p, dx, dy in LABELS[self.i]:
            alpha = smooth((t-start)/.27)*smooth((end-t)/.32)
            if alpha > 0:
                base = self.project(p.reshape(2))
                pin = BLUE if name in ("松江", "玉造温泉") and self.i == 2 else color
                placard(img, name, base, (dx, dy), alpha, pin)
        pointer(img, head, color, angle)

    def frame(self, t):
        self.view(t)
        for layer, p in zip(self.layers, self.patches):
            layer.x, layer.y = p.origin-self.center_xy
        bgra = np.empty((H, W, 4), np.uint8)
        renderer()(self.layers, len(self.layers), bgra.ctypes.data, self.d, self.focal,
                   self.yaw, self.pitch, 0, self.unit, self.cx, self.cy,
                   -self.wide if self.i == 0 else self.wide)
        img = cv.cvtColor(bgra, cv.COLOR_BGRA2BGR)
        self.draw_route(img, t)
        over(img, title(self.i), 43, 40)
        over(img, credit(), 1328, 1016)
        return img


def review(movie, still, n, i):
    info = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(movie)]
    ))
    stream, = info["streams"]
    assert (stream["codec_name"], stream["width"], stream["height"], stream["avg_frame_rate"],
            int(stream["nb_frames"])) == ("h264", W, H, f"{FPS}/1", n)
    # エンコード後の動画から札の出る場面と最後のコマを取り出す。
    times = [[0, 1.25, 2.15, 3.3, 4.4, 6, 7.66, 8.55, 10.8, 13.25, 14.95, 16.5, 18.3, 19.45, 20.2, 22],
             [0, .94, 2.35, 3.75, 5.4, 7.3, 8.75, 9.65, 10.5, 11.4, 12.35, 14],
             [0, .97, 1.73, 2.96, 3.77, 4.58, 5.58, 6.39, 7.33, 8.48, 10.58, 12],
             [0, 2.75, 3.8, 4.95, 6.5, 7.55, 8.85, 11]][i]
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


def encode(i, seconds):
    start = time.monotonic()
    n = max(2, round((DURATION[i] if seconds is None else seconds)*FPS))
    # 尺を変えても最後は1秒静止。極端に短い試写では全体の1/4まで。
    moving = n-min(FPS, n//4)
    print(IDS[i], n, "frames", flush=True)
    shot = Shot(i)
    with TemporaryDirectory(dir=WORK) as tmp:
        path, still = Path(tmp)/"clip.mp4", Path(tmp)/"last.png"
        cmd = ["ffmpeg", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p",
               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0", "-an", "-vcodec", "libx264",
               "-preset", "veryfast", "-crf", "17", "-threads", "3", "-movflags", "+faststart", str(path)]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
            for k in range(n):
                if k < moving:
                    t = (DURATION[i]-1)*k/(moving-1)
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
    parser.add_argument("ids", nargs="*", help="省略時は4本とも作成")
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
