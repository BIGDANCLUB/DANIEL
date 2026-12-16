"""3Dの発光位置を画像平面に投影。第8話と同じく光の線とにじみを重ねる。"""

from math import cos, sin, tau

import cv2
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from kit import smooth
from mathutils import Vector


class Light:
    def __init__(self, path, scene, obj):
        self.path = path
        self.scene = scene
        self.obj = obj
        self.image = cv2.imread(path)
        self.k = self.image.shape[1] / 540
        self.layer = np.zeros_like(self.image)

    def project(self, x, y, z):
        p = world_to_camera_view(self.scene, self.scene.camera, self.obj.matrix_world @ Vector((x, y, z)))
        return (540 * p.x, 960 * (1 - p.y))

    def pt(self, xy):
        return tuple(round(v * self.k) for v in xy)

    def line(self, a, b, color, width=2):
        cv2.line(self.layer, self.pt(a), self.pt(b), color, max(1, round(width * self.k)), cv2.LINE_AA)

    def save(self, opacity=1):
        blur = cv2.GaussianBlur(self.layer, (0, 0), 7 * self.k)
        image = cv2.addWeighted(self.image, 1, self.layer, opacity, 0)
        image = cv2.addWeighted(image, 1, blur, opacity * 1.15, 0)
        if not cv2.imwrite(self.path, image, [cv2.IMWRITE_PNG_COMPRESSION, 2]):
            raise OSError(self.path)


def solar(board, start, charge):
    def effect(path, sc, t):
        age = t - start
        if age < 0.44:
            return
        fx = Light(path, sc, board)
        # 同じ8目盛りを、裏側が見えなくなる間だけ画面下に映す。
        n = round(8 * charge(t))
        alpha = smooth((age - 0.44) / 0.32)
        patch = fx.image.copy()
        cv2.rectangle(patch, fx.pt((167, 693)), fx.pt((373, 757)), (18, 21, 26), -1)
        fx.image = cv2.addWeighted(fx.image, 1 - 0.83 * alpha, patch, 0.83 * alpha, 0)
        cv2.rectangle(
            fx.layer,
            fx.pt((167, 693)),
            fx.pt((373, 757)),
            (179, 187, 189),
            max(1, round(fx.k * 4)),
            cv2.LINE_AA,
        )
        fx.line((380, 714), (380, 736), (173, 185, 191), 7)
        for i in range(8):
            c = (122, 197, 25) if i < n else (26, 28, 31)
            x = 186 + 24 * i
            fx.line((x, 709), (x, 741), c, 14)
        shine = smooth((age - 0.87) / 0.32) * (1 - smooth((age - 1.75) / 0.41))
        for i in range(5):
            x = i - 2
            u = (age * 1.85 + i * 0.09) % 1
            a = fx.project(x - 1.52 * (1 - u), 0.27, 0.36 + 3.44 * (1 - u))
            b = fx.project(x - 1.52 * (1 - u + 0.29), 0.27, 0.36 + 3.44 * (1 - u + 0.29))
            fx.line(a, b, tuple(v * shine * sin(u * tau / 2) for v in (43, 159, 199)), 4)
        fx.save(alpha)

    return effect


def exhaust(jet, start):
    def effect(path, sc, t):
        u = smooth((t - start) / 0.34)
        if not u:
            return
        fx = Light(path, sc, jet)
        for i in range(11):
            angle = i * tau / 11
            age = ((t - start) * 2.67 + i * 0.29) % 1

            def pos(d, angle=angle):
                r = 0.285 + 0.19 * d
                return fx.project(-0.605 - d * 1.56, r * cos(angle), r * sin(angle))

            power = sin(age * tau / 2) * (0.67 + 0.25 * sin(i))
            fx.line(pos(age * 0.85), pos(age + 0.08), tuple(v * power for v in (32, 147, 255)), 2.3)
        center = fx.pt(fx.project(-0.605, 0, 0))
        cv2.circle(fx.layer, center, round(fx.k * 37), (0, 16, 51), -1, cv2.LINE_AA)
        fx.save(u)

    return effect


def headlight(lamp, start):
    def effect(path, sc, t):
        if t < start:
            return
        fx = Light(path, sc, lamp)
        a = fx.project(0.23, 0, 0)
        for size, c in [(24, (28, 20, 12)), (13, (62, 55, 36)), (6, (169, 156, 109))]:
            cv2.circle(fx.layer, fx.pt(a), round(size * fx.k), c, -1, cv2.LINE_AA)
        fx.line((a[0] - 51, a[1]), (a[0] + 51, a[1]), (46, 36, 22), 1.5)
        fx.save(smooth((t - start) / 0.092))

    return effect


def boost(nozzle, start):
    """走り去る板に合わせて発光の径も小さくする。噴射方向はノズルの +Z。"""

    def effect(path, sc, t):
        if t <= start:
            return
        fx = Light(path, sc, nozzle)
        center = fx.pt(fx.project(0, 0, 0.15))
        edge = fx.pt(fx.project(0.32, 0, 0.15))
        r = max(1, abs(center[1] - edge[1]))
        pulse = 1 + 0.1 * sin(40 * t)
        for size, color in [(2.8, (0, 22, 76)), (1.6, (0, 85, 208)), (0.9, (132, 245, 255))]:
            cv2.circle(fx.layer, center, round(size * pulse * r), color, -1, cv2.LINE_AA)
        fx.save(smooth((t - start) / 0.13))

    return effect
