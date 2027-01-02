"""第11話の冒頭。python -B shorts/rogo/ep11/explain3d.py [MAP9_hikawa] [--offline]
map_route と同じ環境で実行。追加タイルと確認用画像は _work/ep11_3d に保存する。
"""
import argparse
import ctypes as ct
import json
import math
import subprocess
import sys
import time
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
import map_route as m
from map_route import ROOT, W, H, FPS, smooth, over, font, dot, path, xy

WORK = m.WORK.parent / "ep11_3d"
IDS = ("MAP7_cost", "MAP8_count42", "MAP9_hikawa")
VECTOR = "experimental_bvmap"
AREAS = [(10, 905, 399, 10, 6), (12, 3632, 1606, 10, 8),
         (14, 14542, 6435, 10, 8), (16, 58181, 25747, 13, 13),
         (17, 116368, 51505, 12, 13)]


def tile(layer, z, x, y):
    if layer != VECTOR:
        old = m.path_for(layer, z, x, y)
        if old.exists():
            return old
    ext = {m.PHOTO: 'jpg', VECTOR: 'pbf'}.get(layer, 'png')
    return WORK/'tiles'/layer/str(z)/str(x)/f'{y}.{ext}'


def prepare():
    # 既存の地図キャッシュは読み取りのみ。標高は z14 から航空写真の解像度へ補間。
    import requests
    from concurrent.futures import ThreadPoolExecutor
    import threading
    jobs = []
    for z, x, y, w, h in AREAS:
        layers = [m.PHOTO, m.DEM] if z <= 14 else [m.PHOTO]
        if z == 16:
            jobs.extend(tile(VECTOR, z, a, b) for b in range(25752,25759) for a in range(58184,58190))
        jobs.extend(tile(l, z, a, b) for l in layers for b in range(y, y+h) for a in range(x, x+w))
    pending = [p for p in jobs if not p.exists() and not p.with_suffix('.404').exists()]
    lock, local, last = threading.Lock(), threading.local(), 0.

    def get(p):
        nonlocal last
        if not hasattr(local, "client"):
            local.client = requests.Session()
        p.parent.mkdir(exist_ok=True, parents=True)
        for k in range(3):
            with lock:
                time.sleep(max(0., last+.26-time.monotonic()))
                last = time.monotonic()
            try:
                r = local.client.get('https://cyberjapandata.gsi.go.jp/xyz/' +
                                     p.relative_to(WORK/'tiles').as_posix(), timeout=20)
                if r.status_code == 404:
                    p.with_suffix('.404').touch()
                    return
                r.raise_for_status()
                if p.suffix != '.pbf':
                    pic = cv.imdecode(np.frombuffer(r.content, 'u1'), 1)
                    if pic is None or pic.shape != (256, 256, 3):
                        raise ValueError(p)
                tmp = p.with_suffix('.part')
                tmp.write_bytes(r.content)
                tmp.replace(p)
                return
            except (requests.RequestException, ValueError):
                if k == 2:
                    raise
                time.sleep(2**k)
    with ThreadPoolExecutor(4) as pool:
        for i, _ in enumerate(pool.map(get, pending), 1):
            if i % 50 == 0 or i == len(pending):
                print(i, '/', len(pending), flush=True)

def integers(data):
    n = shift = 0
    for b in data:
        n |= (b & 127) << shift
        if b < 128:
            yield n
            n = shift = 0
        else:
            shift += 7


def fields(data):
    # 地理院ベクトルタイルの protobuf から長さ付きフィールドと整数だけを読む。
    it = iter(data)
    while (tag := next(it, None)) is not None:
        key = tag & 127
        shift = 7
        while tag & 128:
            tag = next(it)
            key |= (tag & 127) << shift
            shift += 7
        n = next(integers(it))
        if key & 7 == 2:
            n = bytes(next(it) for _ in range(n))
        else:
            assert key & 7 == 0
        yield key >> 3, n


def buildings(p):
    for key, block in fields(p.read_bytes()):
        if key != 3:
            continue
        layer = list(fields(block))
        if dict(layer)[1] != b'building':
            continue
        scale = 512 / dict(layer).get(5, 4096)
        for k, feature in layer:
            if k != 2:
                continue
            f = dict(fields(feature))
            if f.get(3) != 3:
                continue
            commands = iter(integers(f[4]))
            x = y = 0
            rings = []
            for cmd in commands:
                if cmd & 7 == 7:
                    continue
                if cmd & 7 == 1:
                    rings.append([])
                for _ in range(cmd >> 3):
                    u, v = next(commands), next(commands)
                    x += (u >> 1) ^ -(u & 1)
                    y += (v >> 1) ^ -(v & 1)
                    rings[-1].append((x*scale, y*scale))
            yield [np.rint(r).astype('i') for r in rings]


def roof_mask(area):
    z, x, y, w, h = area
    mask = np.zeros((h*256, w*256), 'u1')
    for b in range(y//2, (y+h+1)//2):
        for a in range(x//2, (x+w+1)//2):
            p = tile(VECTOR, z-1, a, b)
            block = np.zeros((512, 512), 'u1')
            for rings in buildings(p):
                cv.fillPoly(block, rings, 255)
            i, j = (2*b-y)*256, (2*a-x)*256
            roi = mask[max(0,i):i+512, max(0,j):j+512]
            s, t = max(0,-i), max(0,-j)
            roi[:] = block[s:s+roi.shape[0], t:t+roi.shape[1]]
    return cv.GaussianBlur(mask.astype('f')/255, (5,5), .96)


def mosaic(area, layer):
    z, x, y, w, h = area
    pic = np.zeros((h*256, w*256, 3), 'u1')
    if layer == m.DEM:
        pic[:, :, 2] = 128
    for b in range(h):
        for a in range(w):
            p = tile(layer, z, x+a, y+b)
            if p.exists():
                pic[b*256:b*256+256, a*256:a*256+256] = cv.imread(str(p))
            elif not p.with_suffix('.404').exists():
                raise FileNotFoundError(p)
    if layer == m.PHOTO:
        return pic
    raw = pic @ np.array([1, 256, 65536], 'i')
    raw[raw == 2**23] = 0
    raw[raw > 2**23] -= 2**24
    return raw.astype('f')*.01


class Town:
    def __init__(self, area, parent):
        z, x, y, w, h = area
        self.origin = np.array([x,y])/2**(z-7)
        self.scale = 256 * 2**(z-7)

        def expand(data, level=0):
            r = parent.scale/self.scale
            src = max(0, level + round(math.log2(r)))
            ratio = r*2**(level-src)
            u,v = (self.origin-parent.origin)*parent.scale/2**src + (ratio-1)/2
            matrix = np.float64([[ratio,0,u],[0,ratio,v]])
            return cv.warpAffine(data, matrix, (w*256 >> level,h*256 >> level),
                                 flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP, borderMode=cv.BORDER_REPLICATE)

        photo = mosaic(area, m.PHOTO)
        height = mosaic(area, m.DEM) if z <= 14 else expand(parent.height)
        b,g,r = cv.split(photo.astype('f'))
        lum = .23*r+.6*g+.17*b
        green = smooth((g-r+1)/17)*smooth((g-b+11)/21)
        color = cv.merge([b*1.09-18-24*green, g*1.08-8+24*green, r*1.11-11-13*green])
        if z == 10:
            _, labels, stats, _ = cv.connectedComponentsWithStats((height==0).astype('u1'))
            water = (labels!=0) & (stats[labels,cv.CC_STAT_AREA]>10000)
            depth = cv.distanceTransform(water.astype('u1'),cv.DIST_L2,3)
            color[water] = np.float32([159,100,15])+np.exp(-depth[water,None]/12)*[38,78,37]
        if z == 17:
            # 建物の平面形に約6 m の模式的な高さをつける。屋根の明暗と接地影。
            roofs = roof_mask(area)
            height += cv.GaussianBlur(roofs,(5,5),1)*6
            shade = 1+.085*roofs-.28*np.maximum(0, np.roll(roofs,(3,3),(0,1))-roofs)
            color *= shade[:,:,None]
        if z <= 14:
            k = 2.8/(8*32700000/256/2**z)
            light = cv.Sobel(height,-1,1,0,scale=k)+cv.Sobel(height,-1,0,1,scale=k)
            color *= np.clip(1+.5*light,.58,1.35)[:,:,None]
        if parent:
            valid = (lum>0).astype('u1')
            valid[[0,-1],:] = valid[:,[0,-1]] = 0
            mix = smooth((cv.distanceTransform(valid,cv.DIST_L2,3)-26)/215)
            low = expand(parent.height)
            height = low + (height-low)*mix
            low = expand(parent.levels[0][:,:,:3])
            color = low + (color-low)*mix[:,:,None]
        self.height = np.ascontiguousarray(height, dtype='f')
        self.levels = [cv.cvtColor(np.clip(color,0,255).astype('u1'), cv.COLOR_BGR2BGRA)]
        for level in range(1,4):
            self.levels.append(cv.resize(self.levels[-1], None, fx=.5, fy=.5, interpolation=cv.INTER_AREA))
        if parent:
            for level, weight in [(2,.28),(3,1.)]:
                src = max(0,level+round(math.log2(parent.scale/self.scale)))
                low = expand(parent.levels[src], level)
                self.levels[level] = cv.addWeighted(self.levels[level],1-weight,low,weight,0)


def place(img, stamp, x, y, alpha=1.):
    if alpha <= 0:
        return
    h,w = stamp.shape[:2]
    assert 0 <= x <= W-w and 0 <= y <= H-h and (x+w < 1180 or y > 560), (x,y,w,h)
    over(img, stamp, x,y,alpha)


CREAM, GOLD, NAVY, RED = '#fffdf6', '#ffcf70', '#0b2439', '#cd3022'


@lru_cache(None)
def card(parts, light=False):
    widths = [font(s).getlength(txt) for txt,s,c in parts]
    w = int(sum(widths)+86+12*(len(parts)-1))
    h = max(s for txt,s,c in parts)+54
    im = Image.new('RGBA',(w,h))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((7,11,w-1,h-1),26,(0,9,22,130))
    d.rounded_rectangle((1,1,w-7,h-13),24,CREAM if light else NAVY,NAVY if light else '#fce6ac',4)
    x = 39
    for (txt,s,c),width in zip(parts,widths):
        d.text((x,(h-12)/2-s*.07),txt,font=font(s),fill=c,anchor='lm')
        x += width+12
    return cv.cvtColor(np.asarray(im),cv.COLOR_RGBA2BGRA)


@lru_cache(None)
def hikawa_title():
    # MAP1の鳥居、枠と同じ文字幅
    stamp = m.title(0).copy()
    stamp[6:110,103:-13,:] = (57,36,11,255)
    im = Image.fromarray(cv.cvtColor(stamp,cv.COLOR_BGRA2RGBA))
    ImageDraw.Draw(im).text((108,54),'氷川神社参道',font=font(60),anchor='lm',fill=CREAM)
    return cv.cvtColor(np.asarray(im),cv.COLOR_RGBA2BGRA)


# 標準地図と航空写真の z16 で並木を追い、z18 で一の鳥居、神橋、楼門、拝殿を照合。
SANDO = m.trace(16,58186,25753, """
 294 1408 293 1370 289 1203 286 1102 281 942 277 808 272 734 262 599 259 533
 255 415 249 330 244 286 241 270 236 257 228 242 223 232 218 224 211 203
""")
CENTER = m.trace(16,58186,25753,'285 1086')[0]


class Hikawa(m.Shot):
    def __init__(self, speech, end):
        self.first, self.second = speech
        self.end = end
        self.patches = []
        parent = None
        for area in AREAS:
            parent = Town(area, parent)
            self.patches.insert(0, parent)
        self.layers = (m.Layer*len(self.patches))()
        for layer,p in zip(self.layers,self.patches):
            layer.scale = p.scale
            layer.h,layer.w = p.height.shape
            layer.height = p.height.ctypes.data
            layer.pix[:] = [x.ctypes.data for x in p.levels]

    def view(self,t):
        a,d = self.first
        u = (t-a)/d
        v = smooth((t-self.second[0])/(self.end-self.second[0]))
        # 対数縮尺で速度をつなぐ。最後は参道の南から約840mの高さで見渡す。
        span = np.exp(m.interpolate(u,[(q,np.log(s)) for q,s in
                      [(-.09,217000),(.42,24100),(.79,3940),(1.06,2530)]])) - v*79
        approach = smooth((u-.40)/.65)
        self.center_xy = m.OMIYA+(CENTER-m.OMIYA)*approach
        self.cx,self.cy = 758+69*approach,548-14*approach
        self.yaw,self.pitch = np.radians([-9+17*approach+2.4*v, 61-27*approach-.7*v])
        self.meter = m.geo_unit(self.center_xy)
        self.focal = 1220+550*(1-approach)
        self.unit = self.meter*(1+1.85*smooth(span/66000))
        self.d = span*self.meter*self.focal/W
        self.wide = .32+.48*smooth(span/66000)

    def frame(self,t):
        self.view(t)
        for layer,p in zip(self.layers,self.patches):
            layer.x,layer.y = p.origin-self.center_xy
        out = np.empty((H,W,4),'u1')
        m.renderer()(self.layers,len(self.layers),out.ctypes.data,self.d,self.focal,
                     self.yaw,self.pitch,0,self.unit,self.cx,self.cy,self.wide)
        img = cv.cvtColor(out,cv.COLOR_BGRA2BGR)
        u = (t-self.first[0])/self.first[1]
        img = cv.GaussianBlur(img,(5,5),.77+.62*(1-smooth((u-.57)/.43)))
        a,d = self.second
        route = self.project(SANDO,self.elevate(SANDO))
        start,shrine = route[[0,-1]]
        omiya = self.project(m.OMIYA)
        alpha = smooth((u-.22)/.09)*smooth((.78-u)/.12)
        if alpha:
            m.placard(img,'大宮',omiya,(-167,-114),alpha)
            m.pin(img,omiya,4+13*alpha)
        if t>a:
            assert route[:,0].max()<1140 and route[:,1].max()<1045 and shrine[1]>115, route
            fraction = m.progress((t-a)/(.293*d))
            pts = m.partial(route, fraction)
            path(img,[pts],m.INK,21)
            path(img,[pts],(5,124,255),15)
            path(img,[pts],(55,219,255),11)
            path(img,[pts],(193,255,255),5)
            m.pin(img,start,13)
            if fraction<1:
                over(img,m.flare(m.GOLD),*(pts[-1]-73))
                dot(img,pts[-1],12,m.WHITE)
            move = m.progress((t-a-d*.36)/(self.end-a-d*.36))
            if move>0:
                head = m.partial(route,move*.944)[-1]
                for dx,clr in [(-18,(15,177,255)),(18,(255,209,65))]:
                    p = head+(dx,-dx*.25)
                    over(img,m.flare(clr),*(p-73),.85)
                    for radius,color in [(16,m.INK),(13,clr),(8,m.WHITE)]:
                        dot(img,p,radius*min(1,move*68),color)
            place(img,card((('およそ',62,CREAM),('2',124,GOLD),('キロ',72,CREAM))),
                  1230,696,smooth(((t-a)/d-.145)/.06))
        alpha = smooth((u-.78)/.09)
        if alpha:
            m.placard(img,'氷川神社',shrine,(-218,102),alpha)
            m.pin(img,shrine,4+12*alpha)
        place(img,hikawa_title(),43,40)
        place(img,m.credit(),1325,1008)
        return img


# 5社、6社は MAP2・MAP6 と同じ点群を参照。社名のない地域は台本に沿った例示。
VISITED = np.vstack([m.KANSAI,m.KYUSHU,m.shrines("""
 氷川神社 度津神社 田村神社(高松市) 大山祇神社 大麻比古神社 土佐神社
 氣多大社 気多神社(高岡市) 射水神社 雄山神社 高瀬神社 白山比咩神社 氣比神宮 若狭彦神社
 飛騨一宮水無神社 南宮大社 真清田神社 大神神社(一宮市) 富士山本宮浅間大社 三嶋大社
 椿大神社 砥鹿神社 小國神社 事任八幡宮
 寒川神社 玉前神社 鶴岡八幡宮 日光二荒山神社 宇都宮二荒山神社 安房神社 洲崎神社(館山市)
""")])
COLLECTED = (m.PINS[0][:,None,:]==VISITED).all(axis=2).any(axis=1)
assert COLLECTED.sum()==len(VISITED)==42


class Count(m.Shot):
    def __init__(self,speech,end):
        super().__init__(0)
        self.speech, = speech
        self.end = end

    def view(self,t):
        q = 1-(1-t/self.end)**1.55
        super().view(0)
        self.center_xy = xy(136,36.35)
        self.cx, self.cy = 660+20*q,500-11*q
        self.yaw, self.pitch = np.radians([-5+4*q,60-4*q])
        self.d = (3970000-126000*q)*self.meter*self.focal/W

    def draw_route(self,img,t):
        u = (t-self.speech[0])/self.speech[1]
        pts = m.PINS[0]
        ground = self.elevate(pts)
        bases = self.project(pts,ground)
        order = np.argsort(bases[:,1])
        rise = smooth((u+.012-np.linspace(0,.135,len(pts)))/.154)
        red = COLLECTED*smooth((u-.758-np.linspace(.06,0,len(pts)))/.15)
        tops = self.project(pts,ground+self.meter*rise*(82000+red*151000))
        assert max(tops[:,0])<1160 and min(tops[:,1])>20
        for j in order:
            if red[j]:
                over(img,m.flare(m.RED),*(tops[j]-73),red[j]*.41)
        for j in order:
            if not rise[j]:
                continue
            p,b = tops[j],bases[j]
            k = red[j]
            def mix(a,b):
                return tuple(float(v) for v in np.array(a)*(1-k)+np.array(b)*k)
            width = rise[j]**.4
            dot(img,b+(3,2),6*width,(63,67,55))
            for size,clr in [(13,m.INK),(10,mix((146,139,132),(21,27,169))),
                             (7,mix((202,198,190),(29,50,250)))]:
                path(img, [np.array([p,b])],clr,max(1,round(size*width)))
            path(img,[np.array([p,b])+(-2,0)],mix((232,231,227),(68,121,255)),2)
            dot(img,p,6.7*width,m.WHITE)
            dot(img,p,4.8*width,mix((186,179,171),(35,46,255)))
        target = card((('目標',70,CREAM),('100',113,GOLD),('社',70,CREAM)))
        place(img,target,1278,586,smooth((u+.02)/.13))
        show = smooth((u-.466)/.1)
        if show:
            # 先に言葉を表示し、数字は「よんじゅうにしゃ」の発声で点灯する。
            total = card((('集まったのは',54,NAVY),('42',134,RED),('社',72,NAVY)),True)
            tag = total.copy()
            x = round(51+font(54).getlength('集まったのは'))
            tag[12:-22,x:-30,:3] = (246,253,255)
            alpha = smooth((u-.757)/.094)
            place(img,cv.addWeighted(total,alpha,tag,1-alpha,0),1117,781,show)


def timing(name):
    lengths = json.loads((ROOT/'cut_lengths.json').read_text())
    n = round((lengths[name]['longest_sec']+.9)*FPS)
    cut = next(c for c in json.loads((ROOT/'timeline.json').read_text())['cuts'] if c.get('img')==name)
    speech = [(it['t']-cut['start'],it['d']) for it in cut['items'] if 'who' in it]
    return n,speech,(n-1-15)/FPS


def preview(scene,name,times):
    n,speech,end = timing(name)
    shot = scene(speech,end)
    for t in times:
        img = shot.frame(min(t,end))
        cv.imwrite(str(WORK/f'{name}_{t}.jpg'),cv.resize(img,(960,540),interpolation=cv.INTER_AREA))


SAMPLES = [[0,1.25,2.7,3.7,5.43,7.55],[0,.7,1.5,2.53,3.37,5.1],[0,2.65,5.5,7.15,12,15.5]]


def check(movie,name,n,still):
    info = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(movie)]))
    stream, = info['streams']
    assert (stream['codec_name'],stream['width'],stream['height'],stream['avg_frame_rate'],
            int(stream['nb_frames'])) == ('h264',W,H,'30/1',n)
    assert movie.stat().st_size<=25_000_000
    indices = {min(n-1,int(round(s*FPS))) for s in SAMPLES[IDS.index(name)]}
    frames = []
    video = cv.VideoCapture(str(movie))
    try:
        for j in range(n):
            ok,img = video.read()
            if not ok:
                raise RuntimeError(j)
            if j in indices:
                frames.append(cv.resize(img,(640,360),interpolation=cv.INTER_AREA))
        assert not video.grab() and len(frames)==6
        assert cv.imwrite(str(still),img) and np.array_equal(img,cv.imread(str(still)))
        sheet = np.vstack([np.hstack(frames[j:j+2]) for j in [0,2,4]])
        assert cv.imwrite(str(WORK/f'{name}.jpg'),sheet,[cv.IMWRITE_JPEG_QUALITY,96])
    finally:
        video.release()


def encode(scene,name):
    n,speech,end = timing(name)
    shot = scene(speech,end)
    with TemporaryDirectory(dir=WORK) as tmp:
        movie,still = Path(tmp)/'clip.mp4',Path(tmp)/'still.png'
        cmd = ['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','yuv420p','-s','1920x1080',
               '-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','fast','-threads','3',
               '-crf','18' if name==IDS[2] else '16','-maxrate','19M','-bufsize','20M',
               '-movflags','+faststart',str(movie)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
            for j in range(n):
                if j<=n-16:
                    img = shot.frame(j/FPS)
                    yuv = cv.cvtColor(img,cv.COLOR_BGR2YUV_I420)
                enc.stdin.write(yuv)
                if j%90==0:
                    print(name,j,n,flush=True)
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError(name)
        print(name,movie.stat().st_size,flush=True)
        check(movie,name,n,still)
        movie.replace(ROOT/'clips'/f'{name}.mp4')
        still.replace(ROOT/'images'/f'{name}.png')


# 円柱とカメラ光線の交差を解く。各列で側面・天面の可視範囲を決め、
# 彫りのある側面、丸めた上下の縁に映る面光源と天面の同心円を描く。
COINS = r"""
#include <cmath>
#include <algorithm>
#include <cstdint>
using namespace std;
using byte_t=uint8_t;
constexpr float R=174, CX=616, F=2370, thick=29;
inline float sat(float v){return clamp(v,0.f,1.f);}
inline float sq(float v){return v*v;}
inline float bell(float v){return expf(-v*v);}
inline void blend(byte_t* p,float r,float g,float b,float a){
    p[0]+=a*(clamp(b,0.f,255.f)-p[0])+.5f;
    p[1]+=a*(clamp(g,0.f,255.f)-p[1])+.5f;
    p[2]+=a*(clamp(r,0.f,255.f)-p[2])+.5f;
}
extern "C" void coins(byte_t* img, const byte_t* wood, float D,float eye,float cy,float *list,int n,float growth) {
    // 机は透視投影。手前の接触影とランプが落とす半影を分ける。
    #pragma omp parallel for num_threads(3) schedule(dynamic,16)
    for(int y=0;y<1080;y++){
        if(y<=cy+F*eye/(D+1330))continue;
        float z=F*eye/(y+.5f-cy), v=z-D, a=sat((1325-v)/65);
        float ty=1500-v;
        int j=int(ty);
        float sy=ty-j;
        for(int x=0;x<1920;x++){
            float u=(x+.5f-CX)*z/F, tx=u+1050;
            int i=int(tx);
            float sx=tx-i;
            auto src=wood+j*4096+i;
            float g=(1-sy)*(src[0]*(1-sx)+src[1]*sx)+sy*(src[4096]*(1-sx)+src[4097]*sx)-128;
            float sun=bell((u+220)*.001f);
            float light=.84f+.26f*sun+.095f*bell((v-440)*.002f);
            float reflection=0;
            for(int k=0;k<2;k++){
                float b=u+(k?-263:263), amount=k?growth:1;
                float h=k?growth*690:58;
                float dist=max(0.f,sqrtf(b*b+v*v)-R);
                float cast=clamp((b*.75f-v*.66f),0.f,h*.86f);
                float pen=max(0.f,sqrtf(sq(b-.75f*cast)+sq(v+.66f*cast))-R+8);
                light*=1-amount*(.57f*expf(-dist/19)+.18f*expf(-dist/130));
                light*=1-amount*.46f*expf(-pen/(27+cast*.18f));
                reflection+=amount*bell(b/158)*bell((v+225)/145);
            }
            auto p=img+(y*1920+x)*3;
            blend(p,(178+g+50*reflection)*light,(93+.88f*g+39*reflection)*light,
                   (42+.6f*g+8*reflection)*light,a);
        }
    }
    #pragma omp parallel for num_threads(3) schedule(static)
    for(int x=104;x<2308;x++){
        for(int y=0;y<2160;y++){
            auto p=img+((y/2)*1920+x/2)*3;
            auto q=img+1920*1080*3+(y*2204+x-104)*3;
            q[0]=p[0]; q[1]=p[1]; q[2]=p[2];
        }
        float vx=((x+.5f)*.5f-CX)/F;
        for(int i=0;i<n;i++){
            const auto c=list+i*4;
            float X=c[0], bottom=c[1], alpha=c[2], id=c[3];
            float t=X-vx*D, disc=R*R*(1+vx*vx)-t*t;
            if(disc<=0)continue;
            float root=sqrtf(disc);
            float zn=(D+X*vx-root)/(1+vx*vx), zf=(D+X*vx+root)/(1+vx*vx);
            float high=eye-bottom-thick, low=eye-bottom;
            float top=cy+high*F/zn, bot=cy+low*F/zn;
            float start=min(top,cy+high*F/zf), end=max(bot,cy+low*F/zf);
            float theta=atan2f(zn*vx-X,D-zn)-atanf(vx);
            float p=theta+.012f*sinf(7*id)+.000057f*bottom;
            float key=bell((p+.56f)/.33f), panel=bell((p-.49f)/.18f);
            float edge=bell((p-1.15f)/.09f)+bell((p+1.2f)/.12f);
            float spec=bell((p+.68f)/.07f)+.66f*bell((p-.38f)/.034f)+.3f*edge;
            float grooves=sinf(135*theta+id*4.36f);
            float reed=(.22f*grooves-.10f*cosf(270*theta+id*8.72f))*sat((1.39f-fabsf(theta))*1.85f);
            float value=.53f+.7f*key+.56f*panel+.66f*edge+.2f*bell(p/.22f)-.2f*bell((p-.12f)/.1f);
            for(int y=max(0,int(start*2));y<min(2160,int(end*2+1));y++){
                float yy=(y+.5f)*.5f;
                if(yy<start||yy>end)continue;
                float bright, shine;
                if(yy<top || yy>bot){
                    float depth=F*(yy<top?high:low)/(yy-cy);
                    float dx=vx*depth-X, dz=depth-D;
                    float r=sqrtf(dx*dx+dz*dz);
                    float stripe=bell((dx+dz*.3f+45)/72);
                    bright=(yy<top?1.06f:.61f)+.31f*stripe+.11f*dz/R;
                    shine=.23f*stripe+.7f*bell((r-169)/2.5f)-.42f*bell((r-160)/3);
                    shine+=.26f*bell((r-152)/2)-.19f*bell((r-138)/2);
                }else{
                    float h=(yy-top)*zn/F;
                    float bevel=min(h,thick-h);
                    bright=value*(1+.08f*sinf(.35f*h)+reed*sat((bevel-4)*1.5f));
                    shine=spec*.85f;
                    if(bevel<4.3f){
                        float f=bell((bevel-2.65f)/1.03f);
                        bright*=.48f+.29f*bevel/4;
                        shine= f*(1.04f+.48f*key+.45f*panel)+spec*.2f;
                    }
                }
                float rr=226*bright+150*shine, gg=154*bright+161*shine;
                float bb=48*bright+139*shine+68*max(0.f,bright-1);
                // 2x2 サンプルを同じ画素へ直接加算せず、作業面に保存。
                auto px=img+1920*1080*3+(y*2204+x-104)*3;
                blend(px,rr,gg,bb,alpha);
            }
        }
    }
}
"""


def room():
    # 夜の窓、書棚とスタンド。遠景だけにレンズぼけをかける。
    pic = np.full((750,1152,3),(40,69,111),'u1')
    rng = np.random.default_rng(25)
    cv.rectangle(pic,(0,0),(395,604),(18,35,65),-1)
    for x in [0,202]:
        for y in [0,246]:
            cv.rectangle(pic,(x,y),(x+175,y+223),(59,34,15),-1)
    for _ in range(28):
        x,y = rng.integers((0,214),(380,440))
        cv.circle(pic,(x,y),int(rng.integers(5,16)),(103,159,218),-1)
    cv.rectangle(pic,(578,0),(945,574),(13,19,44),-1)
    for base in [164,320,490]:
        for x in range(600,910,30):
            color = rng.choice([(30,62,102),(47,80,124),(26,39,64),(36,58,66),(55,106,151)])
            cv.rectangle(pic,(x,base-int(rng.integers(66,137))),(x+25,base),color.tolist(),-1)
        cv.rectangle(pic,(584,base),(940,base+16),(31,56,98),-1)
    cv.rectangle(pic,(993,363),(1140,520),(23,42,80),-1)
    cv.line(pic,(455,245),(455,550),(24,31,58),16)
    cv.fillConvexPoly(pic,np.int32([[394,172],[514,172],[559,276],[350,276]]),(52,149,251))
    cv.ellipse(pic,(455,275),(106,13),0,0,360,(172,236,255),-1)
    cv.circle(pic,(455,279),24,(227,250,255),-1)
    y,x = np.ogrid[:750,:1152]
    glow = np.exp(-((x-455)**2+(y-283)**2)/27200)
    light = pic.astype('f')*.83+glow[:,:,None]*[58,103,157]
    return cv.GaussianBlur(np.clip(light,0,255).astype('u1'),(0,0),13)


def grain():
    rng = np.random.default_rng(17)
    def noise(w,h):
        return cv.resize(rng.standard_normal((h,w),dtype='f'),(4096,3072),interpolation=cv.INTER_CUBIC)
    y,x = np.ogrid[:3072,:4096]
    rings = (y + 9*noise(9,45) + 1.6*noise(29,201) + .01*x).astype('f')
    wood = 128+noise(4,46)*9+noise(12,220)*7+noise(52,740)*6+noise(560,2350)*4
    wood -= 20*np.exp(-12*np.sin(.099*rings)**2)
    wood -= 35*np.exp(-((y%500-2)/2)**2)
    return cv.GaussianBlur(np.clip(wood,0,255).astype('u1'),(5,5),.9)


class Cost:
    def __init__(self,speech,end):
        self.speech, = speech
        self.end = end
        self.room,self.wood = room(),grain()
        self.buf = np.empty((H*W+2160*2204,3),'u1')
        with TemporaryDirectory(dir=WORK) as tmp:
            lib = str(Path(tmp)/'coins.so')
            subprocess.run(['g++','-x','c++','-std=c++17','-O3','-ffast-math','-march=native',
                            '-fopenmp','-fPIC','-shared','-','-o',lib],input=COINS.encode(),check=True)
            self.render = ct.CDLL(lib).coins
            self.render.argtypes = [ct.c_void_p]*2+[ct.c_float]*3+[ct.c_void_p,ct.c_int,ct.c_float]
            self.render.restype = None

    def frame(self,t):
        # 落下中の硬貨だけはシャッターが開いている間の4時点を平均する。
        if t > self.speech[0]+self.speech[1]*.52:
            return self.sample(t,0)
        both = []
        for delta in (-.006,-.002,.002,.006):
            frame = self.sample(t,delta)
            both.append(frame[:900,646:1154].copy())
        a,b,c,d = both
        frame[:900,646:1154] = cv.addWeighted(cv.addWeighted(a,.5,b,.5,0),.5,
                                              cv.addWeighted(c,.5,d,.5,0),.5,0)
        return frame

    def sample(self,t,delta):
        u = (t-self.speech[0])/self.speech[1]
        q = smooth((u+.07)/.73)
        pull = 1-(1-t/self.end)**2
        dist = 1990+317*q+108*pull
        scale = 2370/dist
        eye = 329-31*q
        cy = 709+120*q-eye*scale
        img = self.buf[:W*H].reshape(H,W,3)
        # カメラの移動による遠景の視差。
        cv.warpAffine(self.room,np.float64([[1.99-.12*q,0,-95+24*q],
                                             [0,1.99-.12*q,-290+(cy-320)*.84]]),
                      (W,H),img,borderMode=cv.BORDER_REPLICATE)
        # 2枚 : 24枚。厚みも、カメラからの距離も同じ。
        coins = [(-263.,0,1.,-2),(-263.,29,1.,-1)]
        for i in range(24):
            dt = (.052+.465*i/23-u)*self.speech[1]-delta
            if dt>.61:
                break
            h = 29*i
            f = max(0.,dt)/.61
            h += (1-(1-f)**2)*248
            wobble = 12*f*math.sin(i*2.78)+2.1*math.sin(i*6.9)
            alpha = smooth((.61-dt)/.16)
            coins.append((263+wobble,h,alpha,i))
        rows = np.float32(sorted(coins,key=lambda c:-abs(c[1]+14.5-eye)))
        self.render(self.buf.ctypes.data,self.wood.ctypes.data,dist,eye,cy,rows.ctypes.data,
                    len(rows),.035+.965*smooth(u/.51))
        img[:,52:1154] = cv.resize(self.buf[H*W:].reshape(2160,2204,3),(1102,H),interpolation=cv.INTER_AREA)
        left,right = 616-263*scale,616+263*scale
        plan = card((('予定',62,CREAM),('5',113,GOLD),('万円',69,CREAM)))
        actual = card((('1年後',56,NAVY),('60',118,RED),('万円',66,RED)),True)
        place(img,plan,left-plan.shape[1]/2,881)
        place(img,actual,right-actual.shape[1]/2,878,smooth((u-.381)/.087))
        if u>.785:
            front = 2370/(dist-174)
            low,high = cy+(eye-58)*front,cy+(eye-696)*front
            points = np.float32([[left,low],[616,low],[616,high],[right,high]])
            line = m.partial(points,m.progress((u-.785)/.135))
            for clr,w in [(m.INK,12),(m.WHITE,6)]:
                path(img,[line],clr,w)
                for p in line[[0,-1]]:
                    dot(img,p,w+2,clr)
            ratio = card((('10',110,GOLD),('倍以上',71,CREAM)))
            place(img,ratio,561-ratio.shape[1],(low+high)/2-83,smooth((u-.812)/.079))
        return img


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names',nargs='*')
    parser.add_argument('--offline',action='store_true')
    args = parser.parse_args()
    names = args.names or IDS
    for name in names:
        if name not in IDS:
            parser.error(name)
    WORK.mkdir(parents=True, exist_ok=True)
    if IDS[2] in names and not args.offline:
        prepare()
    for name in names:
        encode((Cost,Count,Hikawa)[IDS.index(name)],name)


if __name__=='__main__':
    main()

