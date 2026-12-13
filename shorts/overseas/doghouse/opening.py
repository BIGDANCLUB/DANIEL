"""Finishing sparkle, projected on the door frame."""

from math import sin, pi, cos
from PIL import ImageDraw


def sparkle(cap, t, screen):
    draw = ImageDraw.Draw(cap.image)
    for x, z, a in [
        (-0.353, 0.59, 5.17),
        (0.315, 0.691, 5.24),
        (0.39, 0.466, 5.31),
        (-0.303, 0.348, 5.36),
    ]:
        u = (t - a) / 0.535
        if not 0 < u < 1:
            continue
        cx, cy = screen(x, -0.05, z + 0.075 * u) * cap.scale
        for size, col in [(51, "#ffb51b"), (37, "#ffffee")]:
            r = size * cap.scale * sin(pi * u) ** 0.64
            draw.polygon(
                [
                    (
                        cx + cos(i * pi / 4) * r * (0.24 if i % 2 else 1),
                        cy + sin(i * pi / 4) * r * (0.24 if i % 2 else 1.24),
                    )
                    for i in range(8)
                ],
                fill=col,
            )
