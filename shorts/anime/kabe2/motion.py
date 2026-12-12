"""脚の二節を進行方向の鉛直面で解く。足裏は支持期の間、同じ世界座標に置く。"""

from math import atan2, acos, degrees, radians, sin, cos, hypot, pi
import kit as K
from mathutils import Vector, Quaternion
import mh as MH
import bmesh
from landscape import mat, Shader


def costume(body):
    me = body.data
    if len(me.materials) > 2:
        return
    bm = bmesh.new()
    bm.from_mesh(me)
    for z in (0.31, 0.546, 0.57, 0.952):
        bmesh.ops.bisect_plane(
            bm,
            geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
            plane_co=(0, 0, z),
            plane_no=(0, 0, 1),
            dist=0.00001,
        )
    bm.to_mesh(me)
    bm.free()
    me.update()
    me.materials.append(mat("cloth"))
    me.materials.append(mat("timber"))
    # 巨人は服を着ない（腰まわりは mh.py の処理で、人形のようにのっぺりさせてある）
    # さらに のっぺりさせる：下腹から股まで、まん中の前へのふくらみを、両わきの面より少し引っこむ なだらかな面へ寄せて、ならす
    pts = [(v.co.z, v.co.y) for v in me.vertices if 0.42 < v.co.z < 0.56 and 0.085 < abs(v.co.x) < 0.115 and v.co.y > 0]
    n = len(pts)
    mz, my = sum(a for a, _ in pts) / n, sum(b for _, b in pts) / n
    slope = sum((a - mz) * (b - my) for a, b in pts) / sum((a - mz) ** 2 for a, _ in pts)
    step = lambda t: max(0.0, min(1.0, t)) ** 2 * (3 - 2 * max(0.0, min(1.0, t)))
    reg = []
    for v in me.vertices:
        x, y, z = v.co
        if 0.40 < z < 0.58 and abs(x) < 0.095 and y > 0:
            reg.append(v.index)
            u = step((z - 0.425) / 0.11)
            top = (my + slope * (z - mz)) * (0.62 + 0.38 * u)      # 股に近いほど奥へ
            w = step((0.09 - abs(x)) / 0.03) * step((0.565 - z) / 0.05)   # わきと上へは なめらかに つなぐ
            if y > top:
                v.co.y = y + (top - y) * w
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    for _ in range(30):
        bmesh.ops.smooth_vert(bm, verts=[bm.verts[i] for i in reg], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(me)
    bm.free()
    me.update()
    for p in me.polygons:
        x, y, z = p.center
        if z > 0.941 and y > -0.005:
            p.material_index = 1 if z > 0.952 else 0
    # 転写元と足の踵の位置が少し違うため、足底を足首の骨に固定
    for sign, side in ((-1, "L"), (1, "R")):
        ids = [v.index for v in me.vertices if sign * v.co.x > 0 and v.co.z < 0.046]
        for group in body.vertex_groups:
            if group.name.endswith("." + side) and group.name.startswith(("foot", "toe", "lowerleg")):
                group.remove(ids)
        body.vertex_groups["foot." + side].add(ids, 1.0, "REPLACE")


class Giant(MH.HYGiant):
    def __init__(self, h, pos, face, seed=1, anatomy=False):
        tint = [(0.51, 0.27, 0.173), (0.60, 0.342, 0.218), (0.432, 0.209, 0.135), (0.55, 0.311, 0.22)][seed % 4]
        super().__init__(h, pos, face, tint, "walker", seed)
        costume(self.body)
        self.body.material_slots[2].link = "OBJECT"
        self.body.material_slots[2].material = mat(["slate", "cloth", "sill", "timber"][seed % 4])
        if anatomy:
            # 模型用のつや消しの赤土色。顔立ちは共通のままにする。
            m = K.mat("maquette", (0.44, 0.094, 0.052), 0.56)
            s = Shader(m)
            p = s.scale(s.node("TexCoord").outputs["Generated"], (94, 94, 13))
            s.link(
                s.ramp(s.noise(p, 1), [(0.25, (0.219, 0.043, 0.023)), (0.71, (0.588, 0.165, 0.091))]),
                s.bs.inputs["Base Color"],
            )
            self.body.material_slots[0].material = self.body.material_slots[1].material = m
        else:
            self.body.material_slots[0].material = K.mat("terra" + str(seed % 4), tint, 0.58)
            self.body.material_slots[1].material = K.mat(
                "crop" + str(seed % 3),
                [(0.049, 0.028, 0.016), (0.072, 0.046, 0.03), (0.136, 0.085, 0.051)][seed % 3],
            )
        self.dir = Vector((-sin(radians(face)), cos(radians(face)), 0))
        self.start = Vector(pos)
        bones = MH.base()["bones"]
        hip, knee, foot = [bones[k + ".L"][0] for k in ("upperleg01", "lowerleg01", "foot")]
        a, b = knee - hip, foot - knee
        self.lengths = hypot(a.y, a.z), hypot(b.y, b.z)
        self.rest = atan2(a.y, -a.z), atan2(b.y, -b.z)
        self.offset = foot - hip

    def legs(self, f, drop, left, right, **pose):
        """left, right = 足首の前後・持ち上げ量（身長比）と足先角度。"""
        a, b = self.lengths
        for side, (dy, lift, pitch) in zip("LR", (left, right)):
            y = self.offset.y + dy
            z = -self.offset.z - lift - drop
            angle = atan2(y, z)
            bend = acos(max(-1, min(1, (y * y + z * z - a * a - b * b) / (2 * a * b))))
            thigh = angle + atan2(b * sin(bend), a + b * cos(bend))
            hip = thigh - self.rest[0]
            shin = thigh - bend - self.rest[1]
            pose["hip" + side] = degrees(hip)
            pose["knee" + side] = degrees(shin - hip)
            bone = self.pb["foot." + side]
            rest = bone.bone.matrix_local.to_quaternion()
            bone.rotation_quaternion = rest.inverted() @ Quaternion((1, 0, 0), radians(pitch) - shin) @ rest
            bone.keyframe_insert("rotation_quaternion", frame=f)
        self.pose(f, hz=-drop, **pose)

    def walk(self, nf, period=30, phase=0, stride=0.253, arms=None, cross=False):
        """一歩は約1秒。左右の着地点を2歩おきに更新し、両脚支持を約0.1秒取る。"""
        for f in range(1, nf + 1):
            t = (f - 1) / period + phase
            u = t % 1
            drop = 0.009 + 0.026 * (0.5 + 0.5 * cos(2 * pi * (u - 0.055)))
            if cross:
                drop += 0.014
            feet = []
            for foot in (0, 1):
                age = (t - foot) % 2
                swing = max(0, (age - 1.09) / 0.91)
                dy = stride * (0.545 - age + 2 * K.smooth(swing))
                arc = sin(pi * swing) ** 2
                lift = 0.055 * arc
                if cross and 1 < t < 3.01:
                    if foot == 1:
                        dy -= 0.141 * sin(pi * min(1, swing / 0.45)) ** 2
                    lift += 0.234 * K.smooth(min(swing, 1 - swing) / 0.265)
                feet.append((dy, lift, -16 * arc * cos(pi * swing)))
            w = cos(pi * (t - 0.09))
            raise_arm = 8 if cross else 0
            pose = dict(
                spine=(-6 - 1.6 * cos(2 * pi * u), -4 * w, 2 * sin(pi * t)),
                neck=(4 + sin(2 * pi * u), 3 * w, 0),
                shL=(-17 * w, 10 + raise_arm),
                shR=(17 * w, 10 + raise_arm),
                elL=14 + 4 * w,
                elR=14 - 4 * w,
            )
            if arms:
                pose.update(arms)
            self.legs(f, drop, *feet, **pose)
            self.place(f, self.start + self.dir * (self.h * stride * (t - phase)))

    def wait(self, nf, seed=0, reach=False):
        for f in range(1, nf + 1, 3):
            t = f / 30 + seed * 1.9
            w = sin(t * 1.95)
            if reach:
                pose = dict(
                    shL=(150 + 4 * w, 10),
                    shR=(147 - 3 * w, 12),
                    elL=18,
                    elR=22,
                    spine=(-4 + 1.2 * w, 2 * w),
                    neck=-19 + 2 * sin(t),
                )
            else:
                pose = dict(
                    shL=(4 * w, 9),
                    shR=(-4 * w, 9),
                    elL=12,
                    elR=14,
                    spine=(-3 + 1.7 * w, 3 * w),
                    neck=(2 + 3 * w, 6 * sin(t)),
                )
            self.legs(f, 0.007 + 0.003 * w, (-0.047, 0, 0), (0.047, 0, 0), **pose)

    def features(self):
        """アップ用。元の造形の眼窩と眉の位置に合わせ、頭の骨に追従させる。"""
        hb = self.root.data.bones["head"]
        inv = hb.matrix_local.to_3x3().inverted()
        tail = hb.tail_local

        def detail(pos, size, color, key, tilt=0):
            o = K.obj(K.ellip_mesh(*size), K.mat("portrait." + key, color, 0.44), name=key)
            o.parent = self.root
            o.parent_type = "BONE"
            o.parent_bone = "head"
            o.location = inv @ (Vector(pos) - tail)
            o.rotation_euler = (inv.to_quaternion() @ Quaternion((0, 1, 0), tilt)).to_euler()

        for side in (-1, 1):
            x = side * 0.018
            detail((x, 0.0529, 0.927), (0.0088, 0.0036, 0.00377), (0.105, 0.061, 0.04), "lid", -side * 0.07)
            detail((x, 0.0536, 0.927), (0.0079, 0.0038, 0.0029), (0.63, 0.55, 0.432), "eye", -side * 0.07)
            detail((x, 0.05665, 0.9274), (0.0034, 0.0016, 0.00335), (0.061, 0.035, 0.019), "iris")
            detail((x, 0.05794, 0.9274), (0.00195, 0.00077, 0.0021), (0.014, 0.009, 0.008), "pupil")
            detail((x + 0.00093, 0.05862, 0.9284), (0.00059, 0.00033, 0.0006), (0.99, 0.95, 0.87), "light")
            detail(
                (side * 0.019, 0.0557, 0.936),
                (0.0128, 0.00245, 0.0018),
                (0.075, 0.045, 0.028),
                "brow",
                -side * 0.13,
            )
        detail((0, 0.0603, 0.896), (0.014, 0.00146, 0.00091), (0.183, 0.069, 0.045), "mouth")
