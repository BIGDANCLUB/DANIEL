"""アニメ設定3D 第2話「速く滑れるスキー板の作り方」の合成（第1話 kabe と同じしくみ）。作り方シリーズの合成（howto/hcompose.py）を土台にする。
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
BGM = os.path.join(HERE, "..", "..", "bgm", "anime_ski.wav")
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
MARKS = [("s11_long", "bar2", "2.2m", LT(28) + 0.4)]


def sfx(put, TL):
    s = dict(TL.CUTS)
    # 1) 木の板：ずずっと止まる、雪のかたまり
    put(HC.swish(0.8, 1), 0.3, 0.5)
    for k in range(4):
        put(HC.thud(2 + k, 140, 0.15), LT(1) + 0.15 * k, 0.25)
    # 2) ソールに変わる（キラッ）→ すいすい
    put(HC.ding(), LT(4) + 0.6, 0.5)
    put(HC.whoosh(1.2, 10), LT(5), 0.5)
    put(HC.ding(), LT(6), 0.7)
    # 3) とけた水がブレーキ（ジュッ・キュッ）、みぞを彫る、水が抜ける
    put(HC.whoosh(1.0, 20), s["s04_melt"], 0.5)
    put(HC.creak(21, 0.4), LT(9) + 0.3, 0.5)
    for k in range(6):
        put(HC.clack(22 + k), s["s05_structure"] + 0.3 + 0.12 * k, 0.25)
    put(HC.swish(0.6, 28), LT(12), 0.4)
    put(HC.ding(), LT(13), 0.7)
    # 4) ワックス：アイロンのジュー、すいすい
    put(HC.rumble(1.2, 30) * 0.4, LT(15), 0.4)
    put(HC.whoosh(1.2, 31), LT(17), 0.5)
    # 5) 横すべり（ザザー）→ エッジ（キラッ）→ きれいなカーブ
    put(HC.swish(1.2, 40), LT(19), 0.7)
    put(HC.ding(), LT(21) + 0.5, 0.5)
    put(HC.ding(), LT(22), 0.7)
    put(HC.whoosh(1.0, 41), LT(23), 0.5)
    # 6) ガタガタ、長い板にのびる
    for k in range(14):
        put(HC.clack(50 + k), s["s10_chatter"] + 0.2 + 0.16 * k, 0.3)
    put(HC.swish(0.6, 60), s["s11_long"] + 0.4, 0.5)
    put(HC.ding(), LT(28) + 0.4, 0.6)
    # 7) 空気の音（ゴォー）→ 丸めると静か、完成
    put(HC.rumble(2.5, 70), s["s12_air"], 0.6)
    put(HC.whoosh(1.0, 71), s["s13_tuck"] + 0.4, 0.5)
    put(HC.ding(), LT(32), 0.7)
    put(HC.cheer(2.0, 80), LT(33), 0.4)
    put(HC.whoosh(2.0, 81), LT(34), 0.6)
    # 8) ただし…止まれない：ザザッ、ドサッ（やわらかく）
    put(HC.whoosh(1.0, 90), LT(35), 0.5)
    put(HC.thud(91, 70, 0.5), LT(36) + 0.25, 0.6)
    put(HC.rumble(0.8, 92) * 0.5, LT(36) + 0.25, 0.4)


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

# ---------- ループ：最後の「止まれません」を動画の頭に回す ----------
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
