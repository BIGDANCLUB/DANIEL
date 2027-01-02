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
            color[lum == 0] = (159, 100, 15)
        if z == 17:
            # 建物の平面形に約6 m の模式的な高さをつける。屋根の明暗と接地影。
            roofs = roof_mask(area)
            height += roofs*6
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
    ImageDraw.Draw(im).text((108,54),'大宮の氷川参道',font=font(54),anchor='lm',fill=CREAM)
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
                      [(-.09,246000),(.42,24100),(.79,3940),(1.06,2530)]])) - v*112
        approach = smooth((u-.40)/.65)
        self.center_xy = m.OMIYA+(CENTER-m.OMIYA)*approach
        self.cx,self.cy = 758+69*approach,548-14*approach
        self.yaw,self.pitch = np.radians([-9+17*approach+4*v, 61-27*approach-.7*v])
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
        a,d = self.second
        route = self.project(SANDO,self.elevate(SANDO))
        start,shrine = route[[0,-1]]
        omiya = self.project(m.OMIYA)
        alpha = smooth((u-.22)/.09)*smooth((.78-u)/.12)
        if alpha:
            m.placard(img,'大宮',omiya,(-167,-114),alpha)
            m.pin(img,omiya,17*alpha)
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
                head = m.partial(route,move)[-1]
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
            m.pin(img,shrine,16*alpha)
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

