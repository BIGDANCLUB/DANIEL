"""Height shown in the side-on scale shots. Shared by the scene and the overlay."""

from script import *


def height(t, n):
    a, _ = SHOTS[n]
    if n == "fall":
        return 4000 * (1 - min(1, max(0, (t - a) / (when(2, "twenty") + 0.45 - a))))
    u = min(1, max(0, (t - a) / (when(10, "twenty") - a)))
    return 4000 - 1500 * u * u * (3 - 2 * u)


def height_z(ft):
    return -3.4 + 4.6 * ft / 4000


def height_px(ft):
    """Row on the 1080x1920 frame. Lens 41, 15.5 m away, 36 mm sensor height."""
    return 960 - height_z(ft) / (15.5 * 36 / 41) * 1920
