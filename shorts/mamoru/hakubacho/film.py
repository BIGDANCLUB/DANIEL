"""MM-001「駅のホームで後ろから押されたら」全場面の3D。s03（巻き戻し）は合成で s01〜s02 を逆に流すので、ここでは作らない。
usage: python3 film.py 場面名 出力フォルダ [step] [最初 最後]
場面の長さは voice/timing.json から（場面の頭＝その場面の最初の行の 0.08秒前、最初の場面は 0）。"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import stage as S  # noqa: E402

K, bpy = S.K, S.bpy
D2R, FPS, fr = S.D2R, S.FPS, S.fr
from mathutils import Vector  # noqa: E402

T = json.load(open(os.path.join(HERE, "voice", "timing.json")))
TOTAL = T["total"]
LEAD_CUT = 0.08
CUTS = []
for L in T["lines"]:
    CUTS.append((L["scene"], 0.0 if not CUTS else round(L["start"] - LEAD_CUT, 3)))


def scene_span(name):
    names = [n for n, _ in CUTS]
    i = names.index(name)
    t0 = CUTS[i][1]
    t1 = CUTS[i + 1][1] if i + 1 < len(CUTS) else TOTAL
    f0 = int(round(t0 * FPS))
    f1 = int(round(t1 * FPS))
    return t0, f1 - f0


SC = {}


def lt(scene, k=0):
    """その場面の k 番目の字幕の頭（場面の頭からの秒）。"""
    L = next(L for L in T["lines"] if L["scene"] == scene)
    return L["caps"][k]["t"] - SC["t0"]


RED = (0.92, 0.08, 0.06)
W0 = (2.0, -1.25, 0.0)      # 女子大学生の立つ場所（黄色いブロックのすぐうしろ）


def arrow(p0, p1, f_on, f_off, col=RED, width=0.09, name="arr"):
    """赤い矢印（押す力）。p0→p1。"""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    g = K.empty(tuple(p0), name=name)
    g.rotation_euler = d.to_track_quat('Y', 'Z').to_euler()
    m = S.flat(f"arrow_{col}", col, 1.0)
    K.obj(K.box_mesh(width, L * 0.72, width * 0.5), m, g, (0, L * 0.36, 0), name=f"{name}_shaft", shadow=False)
    me = bpy.data.meshes.new(f"{name}_hm")
    hw = width * 2.4
    me.from_pydata([(-hw, L * 0.70, 0), (hw, L * 0.70, 0), (0, L, 0)], [], [(0, 1, 2)])
    me.materials.append(m)
    h = bpy.data.objects.new(f"{name}_head", me)
    bpy.context.collection.objects.link(h)
    h.parent = g
    for f, s in ((f_on - 1, 0.0), (f_on, 0.0), (f_on + 4, 1.0), (f_off, 1.0), (f_off + 3, 0.0)):
        g.scale = (max(s, 0.001),) * 3
        g.keyframe_insert("scale", frame=max(1, f))
    return g


def hands_up(P, f, amt=1.0):
    P.stand(f, shL=(70 * amt, 4), shR=(70 * amt, 4), elL=40 * amt, elR=40 * amt, spine=-3 * amt)


def push(P, f):
    P.stand(f, shL=(88, 2), shR=(88, 2), elL=5, elR=5, spine=-14, hipL=18, hipR=-12, kneeL=-10)


def idle(P, f0, f1, seed=0, amp=1.5):
    """立ったまま少し揺れる（止まった人形に見えないように）。"""
    for f in range(f0, f1 + 1, 8):
        ph = (f + seed * 13) / FPS * 2 * math.pi * 0.35
        P.stand(f, spine=amp * math.sin(ph), neck=amp * 0.8 * math.sin(ph * 1.3 + 1), shL=(2, 3), shR=(2, 3))


def phone_idle(P, f0, f1, seed=0):
    for f in range(f0, f1 + 1, 8):
        ph = (f + seed * 7) / FPS * 2 * math.pi * 0.3
        S.look_phone(P, f)
        P.j["neck"].rotation_euler.x = (-28 + 2 * math.sin(ph)) * D2R
        P.j["neck"].keyframe_insert("rotation_euler", frame=f)


def extras(spots, seed=1):
    ps = []
    for i, (x, y, face) in enumerate(spots):
        p = S.person((x, y, 0), face, S.EXTRAS[(i + seed) % len(S.EXTRAS)], f"x{i}", 1.0, seed + i)
        ps.append(p)
    return ps


def base(doors=False, benches=(10.0,), button_x=6.0, columns=True, no_ceiling=False, stripe=None, seed=1):
    K.W.reset()
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'BEZIER'   # 動きに「ため・つめ」（ゆっくり入ってゆっくり止まる）
    S.station(doors=doors, benches=benches, button_x=button_x, columns=columns, stripe=stripe, seed=seed)
    if no_ceiling:
        for o in bpy.data.objects:
            if o.name.startswith(("ceiling", "lamp")):
                o.hide_render = True
    S.lights()
    S.ink(1.5)


# ---------- 場面 ----------
M0 = (0.2, -3.2, 0.0)       # 男の最初の位置（s13 の最後もここ）
CAM0 = ((-0.4, -4.6, 2.3), (1.5, -1.8, 1.0), 24)     # 最初の画（s13 の最後もこれ）


def s01_open(nf, loop=False):
    """つかみ（最初の3秒で押す）：a 引き：スマホを見る女子大学生、うしろから黒い男 → b 横から：両手が上がり、「でも」で押す。"""
    base()
    w = S.person(W0, 0, S.WOMAN, "w")
    S.phone(w)
    m = S.person(M0, 55, S.SHADOW, "m")
    ex = extras([(8.5, -1.6, 0), (9.3, -2.4, 10), (12.5, -1.7, -15), (-7.5, -2.0, 20)], 2)
    for i, p in enumerate(ex):
        idle(p, 1, nf, i)
    if loop:   # 最後の場面：最初の画の男の位置へ歩いて来て、最初の画と同じカメラで終わる（くり返し再生でつながる）
        phone_idle(w, 1, nf)
        d = Vector((1.35 - M0[0], -2.15 - M0[1], 0)).normalized()
        L0 = 2.4
        st0 = tuple(Vector(M0) - d * L0)
        m.walk(1, nf, [st0, M0], step=1, phase=-2 * math.pi * L0 / 1.4)
        c0, a0, l0 = CAM0
        K.campath([(0, (-1.0, -5.0, 2.6), (1.4, -1.8, 1.0), 22), (nf / FPS, c0, a0, l0)], nf, shake=0.0)
        return
    tp = lt("s01_open", 5)            # 「でも」
    t_b = 1.55
    phone_idle(w, 1, fr(tp))
    m.walk(1, fr(t_b), [M0, (1.35, -2.15, 0)], step=2)
    m.place(fr(t_b + 0.1), None, 12)
    m.stand(fr(t_b + 0.1))
    hands_up(m, fr(tp - 0.6), 1.0)
    hands_up(m, fr(tp - 0.12), 1.05)
    push(m, fr(tp + 0.08))
    S.look_phone(w, fr(tp + 0.02))
    w.place(fr(tp + 0.02), W0)
    w.stand(fr(tp + 0.35), spine=-22, neck=14, shL=(70, 40), shR=(85, 40), elL=20, elR=20, hipL=30, kneeL=-20)
    w.place(fr(tp + 0.35), (W0[0], W0[1] + 0.3, 0))
    w.place(nf, (W0[0], W0[1] + 0.36, 0))
    c0, a0, l0 = CAM0
    K.campath([(0, c0, a0, l0), (t_b - 0.01, (-0.1, -4.4, 2.15), (1.6, -1.8, 1.0), 25),
               (t_b, (4.4, -2.5, 1.3), (1.75, -1.65, 1.25), 32), (nf / FPS, (4.0, -2.3, 1.25), (1.8, -1.5, 1.2), 36)],
              nf, shake=0.0, cuts=[t_b])


def s02_push(nf):
    """押されたあと（落ちる手前まで、ゆっくり）：a 線路側の低い所から、ふちで前へ傾く → b トンネルの奥から電車のライト（警笛）
    → c 男が手を引いて背を向ける → d 正面の顔のアップ（ライトが強くなる）。このあと巻き戻し。"""
    base()
    w = S.person((W0[0], W0[1] + 0.36, 0), 0, S.WOMAN, "w")
    S.phone(w)
    lean = dict(spine=-22, neck=14, shL=(70, 40), shR=(85, 40), elL=20, elR=20, hipL=30, kneeL=-20)
    w.stand(1, **lean)
    lean2 = dict(lean, spine=-30, neck=20, shL=(110, 55), shR=(120, 55))
    w.stand(nf, **lean2)
    w.place(1, (W0[0], W0[1] + 0.36, 0))
    w.place(nf, (W0[0], W0[1] + 0.52, 0))
    m = S.person((1.4, -1.95, 0), 12, S.SHADOW, "m")
    push(m, 1)
    t_c, t_d = 3.6, 5.3
    m.stand(fr(t_c + 0.5), shL=(20, 5), shR=(20, 5), elL=30, elR=30)
    m.place(fr(t_c + 0.5), (1.4, -1.95, 0), 12)
    m.walk(fr(t_c + 0.6), nf, [(1.4, -1.95, 0), (-1.5, -3.6, 0)], step=2)
    tr = S.train(-110)
    K.key_loc(tr, 1, (-110, 1.555, S.TRACK_Z + 0.25))
    K.key_loc(tr, nf, (-110 + 14.0 * nf / FPS, 1.555, S.TRACK_Z + 0.25))
    ex = extras([(9.5, -1.7, 0), (12.5, -2.2, -15)], 3)
    for i, p in enumerate(ex):
        idle(p, 1, nf, i)
    t_b = 2.0
    K.campath([(0, (3.0, 0.7, 0.35), (2.0, -0.9, 1.2), 24), (t_b - 0.01, (2.85, 0.75, 0.3), (2.0, -0.85, 1.25), 26),
               (t_b, (6.0, -0.55, 0.9), (-30, 1.4, 0.0), 28), (t_c - 0.01, (5.8, -0.55, 0.92), (-30, 1.4, 0.1), 32),
               (t_c, (0.2, -2.6, 1.5), (1.4, -1.8, 1.35), 30), (t_d - 0.01, (0.0, -2.9, 1.5), (0.9, -2.4, 1.3), 30),
               (t_d, (2.9, 1.3, 1.45), (2.0, -0.7, 1.35), 34), (nf / FPS, (2.75, 1.1, 1.45), (2.0, -0.7, 1.35), 42)],
              nf, shake=0.012, cuts=[t_b, t_c, t_d])


def s04_choose(nf):
    """男がホームドアのないホームを、左右を見ながら歩く。カメラは前から下がりながら。"""
    base(columns=False)
    m = S.person((-9, -1.9, 0), -90, S.SHADOW, "m")
    m.walk(1, nf, [(-9, -1.9, 0), (-3.5, -1.8, 0)], step=2)
    for f in range(1, nf + 1, 2):       # 首を左右に（ホームの端を見る）
        u = (f - 1) / FPS
        m.j["neck"].rotation_euler.z = 35 * math.sin(u * 2.4) * D2R
        m.j["neck"].keyframe_insert("rotation_euler", frame=f)
    ex = extras([(4.5, -1.6, 0), (7.5, -2.3, 20)], 4)
    for i, p in enumerate(ex):
        idle(p, 1, nf, i)
    t_b = 2.0
    K.campath([(0, (-5.2, -3.6, 1.4), (-8.0, -1.7, 1.2), 28), (t_b - 0.01, (-3.6, -3.5, 1.45), (-6.4, -1.7, 1.2), 28),
               (t_b, (-1.5, -0.25, 0.25), (-6.0, -1.0, 0.9), 26), (nf / FPS, (-1.2, -0.25, 0.3), (-4.6, -1.2, 1.0), 28)],
              nf, shake=0.01, cuts=[t_b])
    K.marker("edge", (-4.0, -0.03, 0.0))


def s05_door(nf):
    """ホームドアのある駅：閉まったドアの前で待つ。男が近づくが、手を下ろして離れる。"""
    base(doors=True)
    w = S.person((2.65, -0.95, 0), 0, S.WOMAN, "w")
    S.phone(w)
    phone_idle(w, 1, nf)
    m = S.person((-1.5, -3.4, 0), 50, S.SHADOW, "m")
    m.walk(1, fr(1.4), [(-1.5, -3.4, 0), (1.1, -2.0, 0), (2.0, -1.75, 0)], step=2)
    m.place(fr(1.45), None, 0)
    hands_up(m, fr(1.5), 0.2)
    hands_up(m, fr(2.0), 0.8)
    m.stand(fr(2.5))
    m.walk(fr(2.6), nf, [(2.0, -1.75, 0), (4.5, -2.6, 0)], step=2)
    K.campath([(0, (6.2, -4.3, 2.2), (2.4, -1.2, 0.9), 26), (nf / FPS, (5.6, -4.0, 2.0), (2.5, -1.2, 0.9), 28)], nf, shake=0.008)
    K.marker("door", (2.65, -0.2, 1.3))


def s06_twostep(nf):
    """真上から：黄色いブロックの前から、2歩うしろへ下がる。"""
    base(no_ceiling=True)
    x = 2.0
    w = S.person((x, -1.2, 0), 0, S.WOMAN, "w")
    S.phone(w)
    w.stand(1)
    t1 = lt("s06_twostep", 4)       # 「2歩」
    w.stand(fr(t1 - 0.4))
    # 1歩目・2歩目（うしろへ）
    w.walk(fr(t1 - 0.3), fr(t1 + 0.35), [(x, -1.2, 0), (x, -1.9, 0)], step=1, face_path=False, stride=1.4)
    w.walk(fr(t1 + 0.4), fr(t1 + 1.05), [(x, -1.9, 0), (x, -2.6, 0)], step=1, face_path=False, stride=1.4, phase=math.pi)
    w.place(fr(t1 + 1.05), None, 0)
    w.stand(fr(t1 + 1.2))
    K.campath([(0, (x + 0.15, -1.5, 5.2), (x, -1.45, 0), 24), (nf / FPS, (x + 0.1, -1.7, 4.9), (x, -1.6, 0), 24)], nf, shake=0.004)
    for k, yy in enumerate((-1.9, -2.6)):
        K.marker(f"step{k + 1}", (x, yy, 0))
    K.marker("yellow", (x, -0.9, 0))


def s07_stagger(nf):
    """真横から：うしろから押されて1歩よろけるが、ホームの上で止まる（赤い矢印）。"""
    base()
    x = 2.0
    w = S.person((x, -2.6, 0), 0, S.WOMAN, "w")
    S.phone(w)
    phone_idle(w, 1, fr(0.9))
    m = S.person((x - 0.1, -3.35, 0), 0, S.SHADOW, "m")
    m.stand(1)
    hands_up(m, fr(0.6), 1.0)
    tp = 1.0
    push(m, fr(tp))
    m.stand(fr(tp + 0.6))
    w.place(fr(tp), (x, -2.6, 0))
    w.stand(fr(tp), neck=-20)
    w.place(fr(tp + 0.45), (x, -2.05, 0))
    w.stand(fr(tp + 0.25), spine=-16, neck=12, shL=(70, 35), shR=(80, 35), elL=25, elR=25, hipL=30, kneeL=-25)
    w.stand(fr(tp + 0.4), spine=-14, neck=8, shL=(65, 40), shR=(75, 40), elL=25, elR=25, hipL=55, kneeL=-70, kneeR=-10, hz=-0.02)
    w.stand(fr(tp + 0.55), spine=-4, shL=(40, 45), shR=(45, 45), hipL=28, hipR=-14, kneeL=-38, kneeR=-30, hz=-0.13)
    w.stand(fr(tp + 0.8), spine=-6, shL=(30, 35), shR=(35, 35), hipL=24, hipR=-12, kneeL=-34, kneeR=-26, hz=-0.11)
    w.place(fr(tp + 0.7), (x, -1.9, 0))
    w.stand(fr(tp + 1.1), neck=-5, shL=(10, 10), shR=(10, 10))
    arrow((x, -3.2, 1.25), (x, -2.35, 1.25), fr(tp - 0.05), fr(tp + 0.9))
    t_b = tp + 1.0
    K.campath([(0, (x + 3.6, -2.1, 1.3), (x, -2.3, 0.85), 32), (t_b - 0.01, (x + 3.3, -1.95, 1.25), (x, -2.2, 0.85), 34),
               (t_b, (x + 1.1, -0.6, 0.35), (x, -1.7, 0.15), 28), (nf / FPS, (x + 0.9, -0.7, 0.3), (x, -1.75, 0.15), 30)],
              nf, shake=0.006, cuts=[t_b])
    K.marker("stop", (x, -1.6, 0.0))


def s08_crowd(nf):
    """混んだホーム：列の先頭の彼女のうしろに、すき間なく人が並ぶ（黒い男もまぎれる）。"""
    base()
    x = 2.0
    w = S.person((x, -1.25, 0), 0, S.WOMAN, "w")
    S.phone(w)
    phone_idle(w, 1, nf)
    spots = [(x - 0.05, -1.75, 0), (x + 0.45, -2.15, 5), (x - 0.4, -2.3, -8), (x + 0.1, -2.75, 0), (x - 0.6, -2.95, 10),
             (x + 0.65, -3.2, -6), (x + 1.4, -1.3, 0), (x + 1.35, -1.85, 0), (x + 1.85, -2.4, -10), (x - 1.3, -1.35, 0),
             (x - 1.4, -1.9, 5), (x - 1.0, -2.6, 10)]
    ex = extras(spots[1:], 5)
    for i, p in enumerate(ex):
        idle(p, 1, nf, i)
    m = S.person(spots[0], 0, S.SHADOW, "m")
    idle(m, 1, nf, 9)
    K.campath([(0, (x + 4.6, -5.0, 2.9), (x, -2.0, 0.9), 26), (nf / FPS, (x + 4.0, -4.7, 2.6), (x, -1.9, 0.9), 28)], nf, shake=0.006)


def s09_bench(nf):
    """壁ぎわのベンチに座って待つ。"""
    base()
    bx = 10.0
    w = S.person((bx, S.WALL_Y + 0.52, 0), 0, S.WOMAN, "w")
    S.phone(w)
    bpy.data.objects["w_coat"].hide_render = True
    sit = dict(hipL=88, hipR=88, kneeL=-88, kneeR=-88, hz=-0.44, spine=-4, neck=-20, shR=(38, 8), elR=95)
    for f in range(1, nf + 1, 10):
        w.stand(f, **sit)
    ex = extras([(bx - 0.9, S.WALL_Y + 0.52, 0), (6.5, -1.5, 0)], 6)
    ex[0].stand(1, hipL=88, hipR=88, kneeL=-88, kneeR=-88, hz=-0.44)
    idle(ex[1], 1, nf, 2)
    K.campath([(0, (bx + 1.4, -1.6, 1.6), (bx, S.WALL_Y + 0.6, 0.8), 30), (nf / FPS, (bx + 1.0, -1.9, 1.45), (bx, S.WALL_Y + 0.6, 0.8), 32)],
              nf, shake=0.006)


def s10_wall(nf):
    """座れない時は壁ぎわに立つ：背中は壁、前は見わたせる（青い扇＝見える範囲）。男は前を通りすぎるしかない。"""
    base()
    x = -6.0
    wy = S.WALL_Y + 0.28
    w = S.person((x, wy, 0), 0, S.WOMAN, "w")
    S.phone(w)
    idle(w, 1, nf, 1, 1.0)
    for f in range(1, nf + 1, 4):        # まわりを見る
        u = (f - 1) / FPS
        w.j["neck"].rotation_euler.z = 30 * math.sin(u * 1.6) * D2R
        w.j["neck"].keyframe_insert("rotation_euler", frame=f)
    m = S.person((x - 6, -3.0, 0), -90, S.SHADOW, "m")
    m.walk(fr(1.0), nf, [(x - 6, -3.0, 0), (x + 6, -3.2, 0)], step=2)
    m.stand(1)
    fan = K.fan((x, wy + 0.15, 0.03), (0, 1, 0), 65, 2.2, _alpha("fan_a", (0.25, 0.6, 1.0), 0.35), "fan")
    K.show(fan, fr(lt("s10_wall", 5)), None)
    t_b = lt("s10_wall", 4) - 0.1
    K.campath([(0, (x + 0.3, -2.4, 1.5), (x, wy, 1.25), 30), (t_b - 0.01, (x + 0.2, -2.7, 1.5), (x, wy, 1.25), 32),
               (t_b, (x + 2.4, -1.0, 2.6), (x, -4.0, 0.7), 26), (nf / FPS, (x + 2.0, -1.2, 2.6), (x, -4.0, 0.7), 28)],
              nf, shake=0.005, cuts=[t_b])
    K.marker("back", (x, S.WALL_Y, 1.2))


def _alpha(name, col, a):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = a
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def s11_fall(nf):
    """もし落ちたら：線路の高さから、ホームの下のすき間（退避スペース）へ体を入れる → 柱の非常停止ボタンを押す。"""
    base()
    t_b = lt("s11_fall", 6) - 0.1        # 「見ていた人は」
    x = 2.0
    v = S.person((x, 1.0, S.TRACK_Z), 90, S.EXTRAS[1], "v")
    # 線路にしゃがむ → 横になって、すき間へすべりこむ
    v.stand(1, hipL=80, hipR=80, kneeL=-110, kneeR=-110, hz=-0.5, spine=-30, shL=(40, 10), shR=(40, 10))
    v.place(1, (x, 1.0, S.TRACK_Z), 90)
    v.place(fr(0.9), (x, 0.8, S.TRACK_Z), 90, (0, 0))
    v.place(fr(1.4), (x, 0.4, S.TRACK_Z + 0.25), 90, (0, -90))
    v.stand(fr(1.4), hipL=40, hipR=40, kneeL=-70, kneeR=-70, spine=-10, shL=(60, 10), shR=(60, 10), elL=60, elR=60)
    v.place(fr(2.6), (x, -0.45, S.TRACK_Z + 0.25), 90, (0, -90))
    tr = S.train(-70)
    K.key_loc(tr, 1, (-60, 1.555, S.TRACK_Z + 0.25))
    K.key_loc(tr, fr(t_b), (-60 + 9 * t_b, 1.555, S.TRACK_Z + 0.25))
    # 非常ボタン（柱 x=6）を押す手
    bx = 6.0
    p = S.person((bx - 0.45, -1.85, 0), 150, S.EXTRAS[2], "h")
    p.stand(1)
    p.stand(fr(t_b + 0.5))
    p.stand(fr(t_b + 1.3), shR=(95, -5), elR=10, spine=-4)
    p.stand(fr(t_b + 1.6), shR=(98, -5), elR=4, spine=-6)
    btn = bpy.data.objects["ebutton"]
    ns = btn.active_material.node_tree.nodes
    es = [n for n in ns if n.type == 'EMISSION'][-1]
    for f, s_ in ((1, 0), (fr(t_b + 1.55), 0), (fr(t_b + 1.6), 4), (nf, 4)):
        es.inputs["Strength"].default_value = s_
        es.inputs["Strength"].keyframe_insert("default_value", frame=f)
    K.campath([(0, (x + 3.2, 2.6, -0.45), (x, -0.2, -0.75), 26), (t_b - 0.01, (x + 2.6, 2.3, -0.5), (x, -0.3, -0.8), 28),
               (t_b, (bx + 1.6, -0.9, 1.6), (bx - 0.1, -2.3, 1.3), 30), (nf / FPS, (bx + 1.2, -1.3, 1.5), (bx, -2.35, 1.35), 36)],
              nf, shake=0.006, cuts=[t_b])
    K.marker("recess", (x, -0.45, -0.75))


def s12_face(nf):
    """スマホをしまって顔を上げ、まわりを見る → 正面の顔のアップ。"""
    base()
    w = S.person(W0, 0, S.WOMAN, "w")
    ph = S.phone(w)
    phone_idle(w, 1, fr(0.6))
    w.stand(fr(1.1), neck=0, shR=(5, 8), elR=20)
    K.show(ph, 1, fr(0.95))
    for f in range(fr(1.1), nf + 1, 3):
        u = (f - fr(1.1)) / FPS
        w.j["neck"].rotation_euler.z = (28 * math.sin(u * 2.6) * max(0, 1 - u / 2.2)) * D2R
        w.j["neck"].keyframe_insert("rotation_euler", frame=f)
    head = (W0[0], W0[1], 1.6)
    K.campath([(0, (W0[0] + 0.5, 1.2, 1.5), head, 30), (nf / FPS, (W0[0] + 0.05, 0.1, 1.6), head, 52)], nf, shake=0.004)


def s13_loop(nf):
    s01_open(nf, loop=True)


def s04b_other(nf):
    """その日、ドアのない別の駅にも立ち寄っていた：別の駅（緑の帯）で、男がホームのふちを見下ろす → 背を向けて去る。"""
    base(columns=False, stripe=(0.12, 0.52, 0.30), seed=7, benches=(), button_x=None)
    m = S.person((0.0, -1.5, 0), 0, S.SHADOW, "m")
    for f in range(1, fr(1.9), 6):
        u = (f - 1) / FPS
        m.stand(f, neck=-25 + 5 * math.sin(u * 2))
        m.j["neck"].rotation_euler.z = 25 * math.sin(u * 1.8) * D2R
        m.j["neck"].keyframe_insert("rotation_euler", frame=f)
    m.walk(fr(2.0), nf, [(0.0, -1.5, 0), (-0.6, -3.0, 0), (-3.0, -3.6, 0)], step=2)
    t_b = 1.9
    K.campath([(0, (0.9, 0.9, 0.2), (0.0, -1.4, 1.3), 24), (t_b - 0.01, (0.75, 0.85, 0.25), (0.0, -1.4, 1.35), 27),
               (t_b, (2.6, -0.4, 1.7), (-0.3, -2.4, 1.0), 26), (nf / FPS, (2.2, -0.6, 1.6), (-1.2, -3.0, 1.0), 26)],
              nf, shake=0.01, cuts=[t_b])


def s10b_ear(nf):
    """イヤホンを片方はずす：a 横顔のアップ、右手で耳のイヤホンをはずす → b うしろの足音にふり返る（奥を黒い男が歩く）。"""
    base()
    look = dict(S.WOMAN, earbuds=True)
    w = S.person(W0, 0, look, "w")
    t_off = 1.3
    w.stand(1)
    w.stand(fr(0.6), shR=(150, -10), elR=120, neck=4)
    w.stand(fr(t_off), shR=(155, -12), elR=125, neck=6)
    w.stand(fr(t_off + 0.5), shR=(40, 0), elR=80)
    bud = w.earbuds[1]
    bud.parent = w.j["handR"]
    bud.location = (0, 0.02, -0.03)
    K.show(bud, fr(t_off), None)
    w.earbuds[1] = bud
    # 耳についていた方（はずす前まで見せる）
    ear = S.obj(S.ellip_mesh(0.018, 0.016, 0.02), S.toon("earbud", (0.97, 0.97, 0.97), 0.7), w.j["neck"], (0.108, 0.012, 0.135), name="w_earbud_on")
    K.show(ear, 1, fr(t_off))
    t_b = 2.1
    for f in range(fr(t_b + 0.3), nf + 1, 3):
        u = min(1, (f - fr(t_b + 0.3)) / FPS / 0.5)
        w.j["neck"].rotation_euler.z = -55 * K.smooth(u) * D2R
        w.j["neck"].keyframe_insert("rotation_euler", frame=f)
    m = S.person((-4.0, -3.4, 0), -90, S.SHADOW, "m")
    m.walk(1, nf, [(-4.0, -3.4, 0), (3.0, -3.3, 0)], step=2)
    head = (W0[0], W0[1], 1.55)
    K.campath([(0, (W0[0] + 0.75, W0[1] + 0.1, 1.6), head, 40), (t_b - 0.01, (W0[0] + 0.65, W0[1] + 0.12, 1.6), head, 44),
               (t_b, (W0[0] + 0.9, 0.2, 1.65), (W0[0] - 0.6, -2.4, 1.3), 26), (nf / FPS, (W0[0] + 0.8, 0.05, 1.6), (W0[0] - 0.4, -2.4, 1.3), 28)],
              nf, shake=0.006, cuts=[t_b])


def s10c_move(nf):
    """ずっと近くに立つ人がいたら、だまって場所をかえる：a 黒い男がすぐ横うしろに立つ → b 彼女が歩いて柱の前へ移る。"""
    base()
    w = S.person(W0, 0, S.WOMAN, "w")
    S.phone(w)
    m = S.person((W0[0] - 0.45, W0[1] - 0.55, 0), 15, S.SHADOW, "m")
    idle(m, 1, nf, 3, 1.0)
    t_b = 1.6
    w.stand(1)
    w.stand(fr(0.8))
    w.j["neck"].rotation_euler.z = 0
    w.j["neck"].keyframe_insert("rotation_euler", frame=fr(0.5))
    w.j["neck"].rotation_euler.z = 40 * D2R
    w.j["neck"].keyframe_insert("rotation_euler", frame=fr(0.9))
    w.j["neck"].rotation_euler.z = 0
    w.j["neck"].keyframe_insert("rotation_euler", frame=fr(1.4))
    w.walk(fr(t_b), nf, [W0, (W0[0] + 1.2, W0[1] - 0.9, 0), (W0[0] + 3.6, -2.0, 0)], step=2)
    K.campath([(0, (W0[0] + 1.6, 0.1, 1.7), (W0[0] - 0.2, -1.6, 1.2), 26), (t_b - 0.01, (W0[0] + 1.5, 0.0, 1.7), (W0[0] - 0.2, -1.7, 1.2), 28),
               (t_b, (W0[0] - 1.6, -4.6, 2.4), (W0[0] + 2.2, -1.6, 0.9), 24), (nf / FPS, (W0[0] - 0.6, -4.6, 2.3), (W0[0] + 3.4, -1.8, 0.9), 24)],
              nf, shake=0.008, cuts=[t_b])


SCENES = {n: globals()[n] for n, _ in CUTS if n in globals()}


if __name__ == "__main__":
    name, out = sys.argv[1], sys.argv[2]
    step = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    t0, nf = scene_span(name)
    SC.update(t0=t0, nf=nf)
    SCENES[name](nf)
    S.toonify_all(0.3)          # 人物の服・肌は影の面を暗めに（参考元のように服に影が出る）
    first = int(sys.argv[4]) if len(sys.argv) > 4 else None
    last = int(sys.argv[5]) if len(sys.argv) > 5 else None
    S.render(out, nf, step, first, last)
