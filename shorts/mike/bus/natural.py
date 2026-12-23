"""Anatomical pass over an authored pose, run after each animate() and before the exposure.

Shoulders, hips, palms and soles stay where the shot put them. Only the elbow or knee
swivel and the axial roll of each segment change: the hinge faces the way a real elbow
bends, the forearm carries pronation, and the wrist is left with flexion it can do.
"""

from acting import *
from pose import rotation

RATE = 7.5  # degrees of elbow swivel per frame at 24 fps
TURN = 17.0  # degrees of pronation per frame
FOREARM = 84.0
WRIST = (74.0, 36.0, 20.0)  # flexion, sideways deviation, roll
EXTEND = 86.0  # a loaded palm bends back further than it curls in
PALM = 0.82


def angle(q):
    return 2 * math.atan2(V((q.x, q.y, q.z)).length, abs(q.w))


def roll_about(q, axis):
    """Signed roll of q about axis, in (-pi, pi]."""
    a = 2 * math.atan2(V((q.x, q.y, q.z)).dot(axis), q.w)
    return (a + pi) % (2 * pi) - pi


def flat(v, axis):
    v = v - axis * v.dot(axis)
    return v.normalized() if v.length > 1e-7 else axis.orthogonal().normalized()


def soft(x, lo, hi):
    return smooth(x, lo, hi)


class Limb:
    def __init__(self, r, side, arm=True):
        self.r, self.side, self.arm = r, side, arm
        self.s = 1 if side == "Left" else -1
        root, up, low, end = (
            ("Shoulder", "Arm", "ForeArm", "Hand") if arm else (None, "UpLeg", "Leg", "Foot")
        )
        self.names = [side + k for k in (up, low, end)]
        self.last = None
        self.keep = None
        self.parent = side + root if root else "Hips"
        a, b, c = [r.data.bones[k] for k in self.names]
        self.ru = (b.head_local - a.head_local).normalized()
        self.rf = (c.head_local - b.head_local).normalized()
        self.l = (b.head_local - a.head_local).length
        self.m = (c.head_local - b.head_local).length
        self.front = V((0, -1, 0)) if arm else V((0, 1, 0))
        self.hand_axis = (c.tail_local - c.head_local).normalized()
        self.flexor = self.hand_axis.cross(V((-self.s, 0, -0.51))).normalized()
        self.palm = (
            (r.data.bones[side + "HandMiddle1"].head_local - c.head_local) * PALM
            if arm
            else V((0, 0, 0))
        )

    def bones(self, du, df, qe, qp, p):
        """Upper, lower and end rotations for two directions and the wanted end rotation."""
        q0 = (qp @ self.ru).rotation_difference(du) @ qp
        flex = math.degrees(du.angle(df, 0))
        have = flat(q0 @ self.front, du)
        # Taken from the pole, not the lower segment: still defined on a straight limb.
        want = p.normalized()
        tw = math.atan2(du.dot(have.cross(want)), have.dot(want))
        qu = Q(du, tw) @ q0
        base = (qu @ self.rf).rotation_difference(df) @ qu
        rel = base.inverted() @ qe
        th = roll_about(rel, self.rf)
        lim = rad(FOREARM if self.arm else 14)
        # Smooth saturation. A hard stop would make the forearm click into place.
        use = lim * math.tanh(th / lim * 1.12) if abs(th) < 1.5 * lim else math.copysign(lim, th)
        fade = 1 - soft(abs(math.degrees(th)), 150, 180)
        use *= fade
        if self.keep:
            was, most = self.keep
            use = was + max(-most, min(most, use - was))
        ql = base @ Q(self.rf, use)
        return qu, ql, tw, th, use, flex

    def wrist(self, ql, qe):
        rel = ql.inverted() @ qe
        t = roll_about(rel, self.hand_axis)
        swing = rel @ Q(self.hand_axis, -t)
        if swing.w < 0:
            swing.negate()
        a = math.degrees(angle(swing))
        ax = V((swing.x, swing.y, swing.z))
        ax = ax.normalized() if ax.length > 1e-7 else V((0, 1, 0))
        f, d, _ = WRIST
        # The palm faces the thigh at rest, so flexion turns about the front-back axis.
        y = ax.dot(self.flexor)
        f = mix(EXTEND, f, smooth(y, -0.6, 0.6))
        lim = 1 / sqrt((y / f) ** 2 + max(0, 1 - y * y) / d**2)
        return ax, a, lim, math.degrees(t)

    def turned(self, p, axis, was, root):
        """Signed angle from the last world elbow direction to p, about the reach axis."""
        q = flat(root.to_quaternion().inverted() @ was, axis)
        return math.degrees(math.atan2(axis.dot(q.cross(p)), q.dot(p)))

    def solve(self):
        r = self.r
        qp = rotation(r, self.parent)
        s, e, w = [position(r, k) for k in self.names]
        qe = rotation(r, self.names[2])
        centre = w + qe @ self.palm
        pole0 = e - s
        chest = position(r, "Spine2")
        root = transform(r)
        # Carry the elbow over from the previous frame unless the shot itself cuts.
        old = None
        self.keep = None
        if self.last:
            when, where, was, roll0 = self.last
            gap = round((state.t - when) * 24)
            if 0 <= gap <= 3 and (root @ centre - where).length < 0.19 * max(1, gap):
                old = (was, (RATE if self.arm else 12.0) * gap)
                self.keep = (roll0, rad(TURN * gap))
        spine = rotation(r, "Spine2")
        for step in range(4 if self.arm else 1):
            d = w - s
            axis = d.normalized()
            dist = max(abs(self.l - self.m) + 1e-4, min(d.length, self.l + self.m - 1e-4))
            f = (dist * dist + self.l**2 - self.m**2) / (2 * dist)
            h = sqrt(max(0, self.l**2 - f * f))
            pole = flat(pole0, axis)
            # An almost straight arm has no authored elbow. Let it fall down and outwards.
            if self.arm:
                loose = 1 - soft(h, 0.012, 0.07)
                pole = flat(pole.lerp(flat(V((self.s * 0.4, 0.75, -1)), axis), 0.9 * loose), axis)
            else:
                # A locked knee still has a front. It follows the pelvis.
                loose = 1 - soft(h, 0.01, 0.05)
                pole = flat(pole.lerp(flat(qp @ V((self.s * 0.12, -1, 0)), axis), loose), axis)
            spread = 72 if self.arm else 14
            options = []
            for k in range(-12, 13):
                phi = spread * k / 12
                p = Q(axis, rad(phi)) @ pole
                du = (axis * f + p * h).normalized()
                df = (axis * dist - du * self.l).normalized()
                qu, ql, tw, th, use, flex = self.bones(du, df, qe, qp, axis * h - p * f)
                cost = 0.9 * (phi / 34) ** 2 if self.arm else 0.6 * (phi / 8) ** 2
                if self.arm:
                    ax, a, lim, roll = self.wrist(ql, qe)
                    cost += (a / lim) ** 2 + 5 * max(0, a / lim - 0.9) ** 2
                    cost += 3 * max(0, (abs(math.degrees(th)) - 62) / 26) ** 2
                    cost += 2 * max(0, (abs(math.degrees(tw)) - 62) / 26) ** 2
                    elbow = spine.inverted() @ (s + du * self.l - chest)
                    # Keep the elbow outside the ribs and off the front of the face.
                    inside = max(0, 0.17 - sqrt((elbow.x / 1.15) ** 2 + (elbow.y / 0.8) ** 2))
                    cost += (inside / 0.03) ** 2 * (elbow.z < 0.14)
                    cost += 1.2 * max(0, -self.s * elbow.x / 0.08) ** 2
                    if old:
                        cost += 0.8 * (self.turned(p, axis, old[0], root) / 40) ** 2
                else:
                    cost += 1.4 * max(0, (abs(math.degrees(th)) - 12) / 12) ** 2
                options.append((phi, cost))
            low = min(c for _, c in options)
            weight = [(phi, math.exp(-(c - low) / 0.22)) for phi, c in options]
            phi = sum(a * b for a, b in weight) / sum(b for _, b in weight)
            p = Q(axis, rad(phi)) @ pole
            if old:
                away = self.turned(p, axis, old[0], root)
                if abs(away) > old[1]:
                    p = Q(axis, rad(math.copysign(old[1], away) - away)) @ p
            du = (axis * f + p * h).normalized()
            df = (axis * dist - du * self.l).normalized()
            qu, ql, tw, th, use, flex = self.bones(du, df, qe, qp, axis * h - p * f)
            if not self.arm:
                # Keep the ankle inside its range, with slack for deep planted squats.
                rel = ql.inverted() @ qe
                t = roll_about(rel, self.rf)
                swing = rel @ Q(self.rf, -t)
                if swing.w < 0:
                    swing.negate()
                a = math.degrees(angle(swing))
                ax = V((swing.x, swing.y, swing.z))
                ax = ax.normalized() if ax.length > 1e-7 else V((1, 0, 0))
                # +x points the toes, -x lifts them.
                top = mix(40, 58, smooth(ax.x, -0.5, 0.5))
                qe = ql @ Q(ax, rad(min(a, top))) @ Q(self.rf, max(-rad(24), min(rad(24), t)))
                break
            ax, a, lim, roll = self.wrist(ql, qe)
            if a <= lim + 0.05 and abs(roll) <= WRIST[2] + 0.05:
                break
            if step == 3:
                break
            fit = Q(ax, rad(min(a, lim))) @ Q(
                self.hand_axis, rad(max(-WRIST[2], min(WRIST[2], roll)))
            )
            # Turn the hand about the middle of the palm. The grip stays on the prop.
            qe = ql @ fit
            w = centre - qe @ self.palm
            far = w - s
            if far.length > self.l + self.m - 0.0005:
                w = s + far.normalized() * (self.l + self.m - 0.0005)
        for k, q in zip(self.names, (qu, ql, qe)):
            absolute(r, k, q)
        self.last = (state.t, root @ centre, root.to_quaternion() @ p, use)
        return dict(
            swivel=phi, flex=flex, upper=math.degrees(tw), fore=math.degrees(th), wrist=a if self.arm else 0,
            limit=lim if self.arm else 0, roll=roll if self.arm else 0,
            slip=(centre - (position(r, self.names[2]) + qe @ self.palm)).length,
        )


def people():
    return [o for o in bpy.context.scene.objects if o.type == "ARMATURE" and o.get("actor")]


class Natural:
    """Wrap animate(). The shot always resumes from its own raw pose, never from our result."""

    current = None

    def __init__(self, animate):
        self.animate = animate
        self.raw = {}
        self.limbs = {}
        self.log = {}
        self.done = False

    def relax(self):
        """Settle the pose once per frame. Cloth contact calls this before reading a mesh."""
        if self.done:
            return
        self.done = True
        self.log = {}
        self.raw = {}
        for r in people():
            if r not in self.limbs:
                self.limbs[r] = [Limb(r, s, arm) for arm in (True, False) for s, _ in sides]
            self.raw[r] = {
                k: r.pose.bones[k].rotation_quaternion.copy()
                for limb in self.limbs[r]
                for k in limb.names
            }
            for limb in self.limbs[r]:
                self.log[r["actor"], limb.names[0]] = limb.solve()
        update()

    def __call__(self, t, u, n):
        Natural.current = self
        self.done = False
        for r, pose in self.raw.items():
            for k, q in pose.items():
                r.pose.bones[k].rotation_quaternion = q
        out = self.animate(t, u, n)
        self.relax()
        return out


def relax():
    if Natural.current:
        Natural.current.relax()
