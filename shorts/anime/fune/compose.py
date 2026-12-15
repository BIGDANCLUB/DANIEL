"""アニメ設定3D 第7話「海賊船の作り方」（ONE PIECE）の合成（第1話 kabe と同じしくみ）。作り方シリーズの合成（howto/hcompose.py）を土台にする。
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
BGM = os.path.join(HERE, "..", "..", "bgm", "anime_fune.wav")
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

# 物差しなどの印の横の文字（この話では使わない）
st = dict(T.CUTS)
MARKS = []


def sfx(put, TL):
    put(HC.swish(0.6, 1), 0.2, 0.4)
    # 波
    put(HC.rumble(2.5, 2) * 0.5, 0.0, 0.25)
    put(HC.whoosh(1.0, 3), LT(2) + 0.4, 0.45)
    # 竜骨：ドン
    put(HC.thud(4, 70, 0.35), LT(3) + 0.8, 0.5)
    put(HC.ding(), LT(4), 0.6)
    # 板を張る：トントン
    for k in range(5):
        put(HC.thud(6 + k, 500, 0.05), LT(7) + 0.2 + 0.25 * k, 0.3)
    # 帆が張る：ばさっ
    put(HC.whoosh(0.7, 12), LT(10) + 1.2, 0.45)
    # 帆が回る：ぎい
    put(HC.creak(14, 0.6), LT(12) + 0.8, 0.35)
    # 舵
    put(HC.creak(16, 0.5), LT(15) + 0.6, 0.35)
    # 錨：ガラガラ、ドボン
    for k in range(6):
        put(HC.thud(18 + k, 900, 0.03), LT(17) + 0.2 + 0.08 * k, 0.3)
    put(HC.thud(25, 60, 0.4), LT(17) + 0.8, 0.45)
    # 見張り台
    put(HC.swish(0.5, 27), LT(19) + 0.6, 0.3)
    # 樽：ゴロン
    put(HC.thud(30, 120, 0.2), LT(22) + 0.5, 0.35)
    # 大砲：ドーン
    put(HC.thud(33, 45, 0.6), LT(25) + 1.0, 0.55)
    # ランタン
    put(HC.ding(), LT(28) + 1.0, 0.35)
    # 船首像
    put(HC.swish(0.6, 37), LT(30) + 0.6, 0.35)
    # 完成
    put(HC.cheer(2.0, 40), LT(32), 0.4)
    # 旗：ばさばさ
    put(HC.whoosh(1.2, 44), LT(35) + 0.2, 0.45)
    put(HC.ding(), LT(35), 0.7)
    # 「これが◯◯だ」の名前：ピン
    for i in (6, 13, 20, 23, 26, 31, 36):
        put(HC.ding(), LT(i), 0.55)
    # 海軍：ドーン
    put(HC.thud(47, 45, 0.6), LT(38) + 1.2, 0.5)


# 最後の吹き出し（作中のセリフはそのまま使わない）
BUBBLE = ()
BUBBLE_T = T.lines[-1]["start"] + T.lines[-1]["dur"] + 0.05


def bubble(g, t):
    from PIL import Image, ImageDraw
    if not BUBBLE or t < BUBBLE_T:
        return
    age = t - BUBBLE_T
    s = min(1.0, 0.6 + age / 0.12 * 0.4)
    wob = 6 * __import__("math").sin(age * 22) if age < 0.6 else 0
    f = HC.font(int(64 * s), 900)
    cx, cy = W // 2 + int(wob), int(H * 0.27)
    w = max(f.getlength(x) for x in BUBBLE) + 80 * s
    h = (f.size * 1.25) * len(BUBBLE) + 50 * s
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    d.rounded_rectangle(box, radius=int(46 * s), fill=(255, 255, 255, 245), outline=(20, 20, 20, 255), width=6)
    tail = [(cx - 30 * s, cy + h / 2 - 4), (cx + 34 * s, cy + h / 2 - 4), (cx + 6 * s, cy + h / 2 + 70 * s)]
    d.polygon(tail, fill=(255, 255, 255, 245), outline=(20, 20, 20, 255))
    d.line([tail[0], tail[2], tail[1]], fill=(20, 20, 20, 255), width=6)
    d.line([(tail[0][0] + 4, tail[0][1]), (tail[1][0] - 4, tail[1][1])], fill=(255, 255, 255, 245), width=8)
    for i, x in enumerate(BUBBLE):
        y = cy - h / 2 + 25 * s + f.size * 1.25 * (i + 0.5)
        d.text((cx, y), x, font=f, fill=(25, 25, 25, 255), anchor="mm")
    g.alpha_composite(lay)


CAP_MAX = 10  # 字幕ひとかたまりの最大の文字数（これより長い行は句で区切って順に出す）


def cap_chunks(text):
    parts = [p for p in text.replace("…", "").split(" ") if p]
    out, cur = [], ""
    for p in parts:
        if cur and len(cur) + len(p) > CAP_MAX:
            out.append(cur)
            cur = p
        else:
            cur += p
    if cur:
        out.append(cur)
    # 「だが」「しかし」のような短いかたまりは、次のかたまりにつなげる（一瞬だけ出て消えないように）
    i = 0
    while i < len(out) - 1:
        if len(out[i]) <= 4 or len(out[i + 1]) <= 3:
            out[i:i + 2] = [out[i] + out[i + 1]]
        else:
            i += 1
    return out


class Composer(HC.Composer):
    def __init__(self):
        self.cfg = sys.modules[__name__]
        self.TL = T
        self.LINES = T.lines
        self.markers = {}
        self.root = None

    def caption(self, g, t):
        """字幕は1行が長くならないよう、句（台本の空白）ごとに区切って、短いかたまりを順に出す。
        かたまりの切りかえは、行の声の長さを文字数で分けた時刻。"""
        cur = None
        for i, l in enumerate(self.LINES):
            if l["start"] - 0.03 <= t < nxt(i) - 0.03:
                cur = l
        if cur is None:
            return
        chunks = cap_chunks(cur["text"])
        total = sum(len(c) for c in chunks)
        k, acc = 0, 0
        for j, c in enumerate(chunks):
            if t >= cur["start"] - 0.03 + cur["dur"] * acc / total:
                k = j
            acc += len(c)
        txt = chunks[k]
        f = F_CAP
        while f.getlength(txt) > W - 100 and f.size > 44:
            f = HC.font(f.size - 2, 900)
        HC.outlined(g, (W // 2, int(H * 0.63)), txt, f, stroke=8)

    def kit(self, g, t):
        pass

    def scope(self, g, t):
        pass

    def over_text(self, g, t):
        bubble(g, t)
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

# ---------- ループ：最後の「中の人も 外に出られません」を動画の頭に回す ----------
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
    # 冒頭ループの形式はいったんやめる（ユーザー指定）。頭から順にふつうに流す。
    # ループに戻すときは LoopComposer に切りかえる。
    Composer().run(sys.argv[1], sys.argv[2])
