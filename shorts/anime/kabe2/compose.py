"""アニメ設定3D 第1話「巨人に破られない壁の作り方」の合成。作り方シリーズの合成（howto/hcompose.py）を土台にする。
参考元と同じ見せ方：画面の中ほど（高さ約63%）に白い太字＋黒い縁の字幕を句ごとに切りかえ、
「これが○○です」の名前・「×3」「1周 3200km」は上のほうに大きな白文字、物差しの横に「50m」などの白文字。
左上のチェックリストや右上のレーダーは参考元にないので出さない。
usage: python3 compose.py frames_root out.mp4   → 59.0秒"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "howto"))
sys.path.insert(0, os.path.join(HERE, ".."))
import hcompose as HC  # noqa: E402
from atimeline import Timeline  # noqa: E402

W, H = HC.W, HC.H
T = Timeline(HERE)
LT, LE = T.LT, T.LE
BGM = os.path.join(HERE, "..", "..", "bgm", "anime_kabe.wav")
F_CAP = HC.font(74, 900)
F_BIG = HC.font(118, 900)
F_MK = HC.font(54, 900)


def nxt(i):
    return T.lines[i + 1]["start"] if i + 1 < len(T.lines) else T.TOTAL


def scene_end(i):
    sc = T.lines[i]["scene"]
    k = i
    while k + 1 < len(T.lines) and T.lines[k + 1]["scene"] == sc:
        k += 1
    return nxt(k)


# 上のほうの大きな文字：(出す, 消す, 文字, 高さの割合)
BIG = []
for i, L in enumerate(T.lines):
    if L.get("over"):
        BIG.append((L["start"], scene_end(i), L["over"], 0.30))
    if L.get("label"):
        BIG.append((L["start"] - 0.1, scene_end(i), L["label"], 0.30))

# 物差しなどの印の横の文字：(場面, 印, 文字, 出す秒（全体）)
st = dict(T.CUTS)
MARKS = [("s03_wall", "bar50", "50m", st["s03_wall"] + 0.5),
         ("s04_thick", "bar10", "10m", st["s04_thick"] + 0.35),
         ("s05_x3", "bar15", "15m", st["s05_x3"] + 0.3), ("s05_x3", "bar50", "50m", st["s05_x3"]),
         ("s14_peek", "bar60", "60m", LT(22) + 0.3), ("s14_peek", "bar50", "50m", LT(22) + 0.45),
         ("s18_names", "maria", "マリア", LT(27) + 0.35), ("s18_names", "rose", "ローゼ", LT(27) + 0.85),
         ("s18_names", "sina", "シーナ", LT(27) + 1.3)]


def sfx(put, TL):
    s = dict(TL.CUTS)
    # 1) 足音ドシン（最初の5秒は強く）、柵をとびこえる、着地ドーン
    put(HC.thud(1, 50, 0.6), 0.05, 1.0)
    for k in range(6):
        put(HC.thud(2 + k, 55, 0.4), 0.35 + 0.55 * k, 0.55)
    put(HC.whoosh(0.5, 9), s["s01_fence"] + LT(1) - 0.2, 0.6)
    for k in range(5):
        put(HC.thud(10 + k, 60, 0.35), s["s02_jump"] + 0.1 + 0.32 * k, 0.6)
    put(HC.whoosh(0.8, 16), LT(3) - 0.25, 0.8)
    put(HC.boom(17, 1.5) * 0.8, LT(3) + 0.5, 0.9)
    # 2) 壁がゴゴゴとせり上がる
    put(HC.rumble(1.4, 20), s["s03_wall"], 0.9)
    put(HC.thud(21, 45, 0.8), s["s03_wall"] + 1.1, 0.8)
    put(HC.ding(), s["s04_thick"] + 0.35, 0.5)
    put(HC.swish(0.6, 22), s["s05_x3"], 0.5)
    put(HC.ding(), LT(7) + 0.1, 0.6)
    put(HC.whoosh(1.0, 23), s["s06_ring"], 0.6)
    put(HC.ding(), LT(9) + 0.1, 0.6)
    # 3) 突出区がせり上がる、家がポンポン、巨人の足音、強調のピン
    put(HC.rumble(1.2, 30), s["s08_district"] + 0.2, 0.9)
    for k in range(10):
        put(HC.thud(31 + k, 140, 0.2), LT(12) + 0.09 * k, 0.4)
    for k in range(10):
        put(HC.thud(45 + k, 55, 0.35), s["s09_gather"] + 0.3 * k, 0.45)
    put(HC.ding(), LT(15), 0.8)
    # 4) はりつく、レール、大砲がガシャン、ドーン
    put(HC.creak(50, 0.6), s["s11_cling"] + 0.2, 0.5)
    for k in range(6):
        put(HC.clack(51 + k), s["s12_rail"] + 0.3 + 0.12 * k, 0.6)
    for k in range(10):
        put(HC.clack(60 + k), LT(19) + 0.1 + 0.1 * k, 0.5)
    put(HC.boom(70, 2.0), s["s13_fire"] + 0.25, 1.0)
    put(HC.ding(), LT(20) + 0.1, 0.7)
    # 5) 60mの巨人：ズシン、物差し、蹴り破る バキッ ガラガラ
    put(HC.thud(80, 40, 0.9), s["s14_peek"] + 0.1, 1.0)
    put(HC.thud(81, 38, 0.9), s["s14_peek"] + 1.2, 1.0)
    put(HC.swish(0.5, 82), LT(22), 0.5)
    put(HC.bang(83), s["s15_kick"] + 0.25, 1.0)
    put(HC.boom(84, 1.8), s["s15_kick"] + 0.27, 0.9)
    for k in range(12):
        put(HC.clack(85 + k), s["s15_kick"] + 0.5 + 0.06 * k, 0.5)
    put(HC.rumble(1.0, 90), s["s16_triple"], 0.8)
    for k, d in enumerate((0.35, 0.85, 1.3)):
        put(HC.ding(), LT(27) + d, 0.55)
    # 6) なだれこむ足音、岩がゴロゴロ ドスン
    for k in range(8):
        put(HC.thud(100 + k, 55, 0.35), s["s19_rush"] + 0.28 * k, 0.6)
    put(HC.rumble(2.0, 110), s["s20_rock"], 0.9)
    put(HC.thud(111, 40, 1.0), LT(31) + 0.2, 1.0)
    # 7) 檻がガタガタ組み上がる、手を振る、重りドーン
    for k in range(10):
        put(HC.clack(120 + k), s["s22_cage"] + 0.2 + 0.09 * k, 0.5)
    put(HC.thud(130, 50, 0.4), s["s23_lure"] + 0.2, 0.6)
    put(HC.thud(131, 50, 0.4), s["s23_lure"] + 0.7, 0.6)
    put(HC.whoosh(0.4, 132), LT(38) - 0.3, 0.7)
    put(HC.boom(133, 1.5), LT(38), 1.0)
    put(HC.ding(), LT(39), 0.8)
    # 8) 完成の歓声、壁がピキッ ガラガラ
    put(HC.cheer(2.0, 140), LT(40), 0.5)
    put(HC.ding(), LT(41) + 0.3, 0.7)
    put(HC.creak(150, 0.5), LT(42) + 0.5, 0.35)
    for k in range(8):                     # 石がくずれる音は やわらかく（低いポコポコ＋小さな地鳴り）
        put(HC.thud(151 + k, 85, 0.25), LT(43) - 0.05 + 0.11 * k, 0.22 * (1 - k / 10))
    put(HC.rumble(1.0, 170), LT(43), 0.3)


class Composer(HC.Composer):
    def __init__(self):
        self.cfg = sys.modules[__name__]
        self.TL = T
        self.LINES = T.lines
        self.markers = {}
        self.root = None

    def caption(self, g, t):
        cur = None
        for i, l in enumerate(self.LINES):
            if l["start"] - 0.03 <= t < nxt(i) - 0.03:
                cur = l
        if cur is None:
            return
        txt = cur["text"].replace(" ", "").replace("…", "")
        f = F_CAP
        while f.getlength(txt) > W - 100 and f.size > 44:
            f = HC.font(f.size - 2, 900)
        HC.outlined(g, (W // 2, int(H * 0.63)), txt, f, stroke=8)

    def kit(self, g, t):
        pass

    def scope(self, g, t):
        pass

    def over_text(self, g, t):
        for a, b, txt, y in BIG:
            if a <= t < b:
                age = t - a
                s = 1.0 + 0.22 * max(0.0, 1 - age / 0.15)
                f = HC.font(int(F_BIG.size * s), 900)
                while f.getlength(txt) > W - 80 and f.size > 60:
                    f = HC.font(f.size - 6, 900)
                HC.outlined(g, (W // 2, int(H * y)), txt, f, stroke=9)
        # 印の横の文字（物差しの長さ・壁の名前）
        for sc, mk, txt, t_on in MARKS:
            if t < t_on or sc not in st:
                continue
            f0, nf = self.TL.frames()[sc]
            fl = int(round(t * self.TL.FPS)) - f0 + 1
            if not (1 <= fl <= nf):
                continue
            v = self.marker_at(sc, mk, fl)
            if v:
                a = min(1.0, (t - t_on) / 0.12)
                HC.outlined(g, (int(v[0]), int(v[1])), txt, F_MK, stroke=6, alpha=int(255 * a))

    def marker_at(self, scene, name, f_local):
        import json
        mk = self.markers.get(scene)
        if mk is None:
            p = os.path.join(self.root, scene, "markers.json")
            mk = self.markers[scene] = json.load(open(p)) if os.path.exists(p) else {}
        keys = sorted(int(k) for k in mk)
        if not keys:
            return None
        k = min(keys, key=lambda q: abs(q - f_local))
        v = mk[str(k)].get(name)
        if not v or v[2] <= 0:
            return None
        sc = W / HC.RW
        return v[0] * sc, v[1] * sc


RINGS = []
GRADE = dict(lo=0.03, hi=0.95, gam=0.97, sat=1.02, r=1.0, b=1.0)   # 参考元：自然な色（彩度は上げない）

# ---------- ループ：最後の「巨人が 詰まっています」を動画の頭に回す ----------
# 動画は「巨人が詰まっています」（壁の中の顔）から始まり、「ただし 壁の中には」で終わる。
# 最後まで見ると頭へ戻って「巨人が詰まっています」につながる（尺は 59.0秒のまま、順番を回すだけ）。
FPS = T.FPS
LOOP_F = int(round((T.lines[-1]["start"] + 0.01) * FPS))   # この コマから始める
LOOP_T = LOOP_F / FPS
END_F = int(round((T.lines[-1]["start"] + T.lines[-1]["dur"] + 0.3) * FPS))   # 頭は「巨人が詰まっています」の一言だけ（そのあとの間は捨てる）
END_T = END_F / FPS


class LoopComposer(Composer):
    def build_audio(self):
        import numpy as np
        SR = HC.SR
        total = self.TL.TOTAL
        n = int(round(total * SR))
        voice = np.zeros(n + SR)
        sfx = np.zeros(n + SR)

        def put(x, at, g=1.0, buf=None):
            buf = sfx if buf is None else buf
            i = int(at * SR)
            j = min(len(buf), i + len(x))
            if j > i and i >= 0:
                buf[i:j] += g * x[: j - i]
        for l in self.LINES:
            put(HC.read_wav(l["wav"]), l["start"], 1.0, voice)
        self.cfg.sfx(put, self.TL)
        X = int(1.0 * SR)                       # BGM はおしりを頭へ 1秒かけて重ね、59秒で一周する輪にする（つなぎ目なし）
        bgm = HC.read_wav(self.cfg.BGM)
        bgm = np.pad(bgm, (0, max(0, n + X - len(bgm))))[:n + X].copy()
        ramp = np.linspace(0, 1, X)
        bgm[:X] = bgm[:X] * ramp + bgm[n:n + X] * (1 - ramp)
        bgm = bgm[:n]
        v = voice[:n] / max(1e-6, np.abs(voice).max()) * 0.9
        s = sfx[:n] / max(1e-6, np.abs(sfx).max()) * 0.45
        b = bgm / max(1e-6, np.abs(bgm).max()) * 0.16
        mix = v + s + b
        i0, i1 = int(round(LOOP_T * SR)), int(round(END_T * SR))
        head, rest = mix[i0:i1].copy(), mix[:i0].copy()
        fd = int(0.06 * SR)                     # 頭の一言から本編へのつなぎ目は短くフェード
        head[-fd:] *= np.linspace(1, 0, fd)
        rest[:fd] *= np.linspace(0, 1, fd)
        mix = np.concatenate([head, rest])
        mix = mix / max(1e-6, np.abs(mix).max()) * 0.78
        return HC.loudness_to(mix, -13.0)

    def run(self, root, out):
        import subprocess
        tmp = out + ".lin.mp4"
        super().run(root, tmp)                  # 映像はふつうの順、音はもう回してある
        fc = (f"[0:v]trim=start_frame={LOOP_F}:end_frame={END_F},setpts=PTS-STARTPTS[a];"
              f"[0:v]trim=start_frame=0:end_frame={LOOP_F},setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "copy",
                        "-movflags", "+faststart", out], check=True)
        os.remove(tmp)
        print("loop", out, f"head={LOOP_T:.2f}-{END_T:.2f}s total={(END_F) / FPS:.2f}s")


if __name__ == "__main__":
    LoopComposer().run(sys.argv[1], sys.argv[2])
