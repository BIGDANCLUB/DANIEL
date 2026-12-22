"""Coach coordinates: forward -Y, driver's side +X. Roll -90 about Y."""

from stage import *
from gas import layer

rubber = "151d29"
shell = "d6dddb"
blue = "105575"
gold = "eda23b"
seal = "25323b"


def chrome():
    return mat("adc1cd", 0.26, 0.8)


def led(color="cff5ff", power=4):
    return mat(color, light=power)


def seat(par, x, y, small=False):
    o = obj(None, (x, y, 0), par)
    fabric = mat("1c4962", 0.62, grain=110)
    box((0, 0.184, 0.84), (0.5, 0.116, 0.94), rubber, 0.049, o)
    box((0, 0.107, 0.863), (0.48, 0.129, 0.89), fabric, 0.057, o)
    box((0, -0.087, 0.398), (0.49, 0.485, 0.105), fabric, 0.049, o)
    box((0, 0.089, 1.245), (0.406, 0.18, 0.233), "3a7287", 0.073, o)
    box((0, -0.028, 0.197), (0.085, 0.25, 0.394), chrome(), 0.016, o)
    for i in [-1, 1]:
        box((i * 0.22, 0.066, 0.845), (0.074, 0.145, 0.718), rubber, 0.035, o)
        box((i * 0.19, -0.004, 0.822), (0.009, 0.008, 0.596), gold, 0.003, o)
        box((i * 0.251, -0.058, 0.627), (0.047, 0.4, 0.058), seal, 0.018, o)
        if not small:
            box((i * 0.185, -0.32, 0.403), (0.012, 0.011, 0.038), gold, 0.003, o)
            rod((i * 0.18, 0.193, 1.18), (i * 0.18, 0.193, 1.375), 0.014, chrome(), o)
    rod((-0.18, 0.193, 1.374), (0.18, 0.193, 1.374), 0.014, chrome(), o)
    return o


def hatch(parent):
    # Coordinates on the roof when it is the left wall. Hinge at top edge.
    for j in [-1, 1]:
        box((-2.23, 0.575 * j, 1.26), (0.14, 0.092, 1.24), chrome(), 0.028, parent)
        box((-2.23, 0, 1.26 + j * 0.575), (0.14, 1.17, 0.092), chrome(), 0.028, parent)
        for k in range(-3, 4):
            rod(
                (-2.16, 0.575 * j, 1.26 + k * 0.16),
                (-2.146, 0.575 * j, 1.26 + k * 0.16),
                0.013,
                seal,
                parent,
            )
    pivot = obj(None, (-2.28, 0, 1.8), parent)
    box((0, 0, -0.54), (0.095, 1.08, 1.08), seal, 0.033, pivot)
    box((0.042, 0, -0.54), (0.053, 1.016, 1.016), "dad6be", 0.026, pivot)
    box((0.072, 0, -0.54), (0.02, 0.867, 0.83), "828f94", 0.009, pivot)
    box((0.084, 0, -0.54), (0.015, 0.835, 0.792), "c9d6ce", 0.006, pivot)
    panel = obj(None, (0.097, 0, -0.54), pivot)
    panel.rotation_euler.z = pi / 2
    box((0, 0, 0.253), (0.61, 0.025, 0.14), "9f2623", 0.01, panel)
    label("ROOF  EXIT", (0, -0.018, 0.25), 0.084, "ffffff", panel)
    label("TURN  +  PUSH", (0, -0.018, -0.264), 0.062, seal, panel)
    spindle = obj(None, (0.14, 0, -0.585), pivot)
    rod((-0.06, 0, 0), (0.061, 0, 0), 0.072, chrome(), spindle)
    box((0.064, 0, 0), (0.06, 0.47, 0.079), mat("ed361c", 0.26), 0.021, spindle)
    for j in [-1, 1]:
        box((0.064, j * 0.188, 0), (0.068, 0.047, 0.085), rubber, 0.019, spindle)
    return pivot, spindle


def cabin(diag=False, up=False, empty=False, vent=False):
    base = obj()
    base.rotation_euler.y = 0 if up else -pi / 2
    base.location.z = 0 if up else 1.26
    L = 0.88 if diag else 10
    box((0, 0, -0.109), (2.56, L, 0.218), mat("485365", grain=61), 0.039, base)
    for i in [-1, 1]:
        box((1.257 * i, 0, 0.369), (0.116, L, 0.756), "a0acb6", 0.032, base)
        box((1.257 * i, 0, 2.02), (0.119, L, 0.54), shell, 0.033, base)
        if not (vent and i == 1):
            box(
                (1.267 * i, 0, 1.26),
                (0.051, L, 1.09),
                mat("1b3c52", 0.139, 0.45, light=0.39, grain=43),
                0.018,
                base,
            )
        for z in [0.7, 0.779, 1.765]:
            box((1.182 * i, 0, z), (0.095, L, 0.048), seal, 0.012, base)
        box((1.034 * i, 0, 2.029), (0.354, L, 0.236), "667583", 0.043, base)
        box((0.846 * i, 0, 2.029), (0.042, L, 0.154), rubber, 0.016, base)
        box((0.839 * i, 0, 1.994), (0.04, L, 0.036), led(), 0.01, base)
        box((0.264 * i, 0, 0.006), (0.029, L, 0.01), led("f4b873", 1.45), 0.001, base)
        rod((i * 0.826, -L / 2, 1.836), (i * 0.826, L / 2, 1.836), 0.022, chrome(), base)
        for j in range(-4, 5) if not diag else [-0.34]:
            if vent and i == 1 and j == -1:
                continue
            box((i * 1.19, j, 1.27), (0.106, 0.083, 1.09), seal, 0.018, base)
            rod((i * 0.826, j, 1.83), (i * 0.83, j, 2), 0.016, chrome(), base)
    for j in [-1, 1]:
        if not diag:
            box((0, j * 2.792, 2.32), (2.45, 4.42, 0.121), shell, 0.02, base)
        box((j * 0.934, 0, 2.32), (0.738, 1.18 if not diag else L, 0.121), shell, 0.016, base)
        box((j * 0.663, 0, 2.24), (0.047, L, 0.038), led(), 0.006, base)
    if diag:
        box((0, 0, 2.31), (1.104, L, 0.148), led("27da9b", 1.85), 0.018, base)
    for j in [0] if diag else ([2.3, 3.44, 4.58] if empty else [0, 1.23, 2.46, 3.69]):
        for i in [-1, 1]:
            seat(base, i * 0.69, j, diag)
            if not diag and j > 0:
                seat(base, i * 0.245, j, True)
    if not diag:
        box((0, 4.98, 1.15), (2.5, 0.09, 2.32), "293747", 0.02, base)
        if not up:
            hatchparts = hatch(None)
        for i in [-1, 1]:
            if up or i == 1:
                for k in range(-4, 5):
                    box((i * 1.174, k + 0.5, 1.835), (0.039, 0.692, 0.11), "941f1d", 0.004, base)
                    holder = obj(None, (i * 1.148, k + 0.5, 1.835), base)
                    holder.rotation_euler.z = -i * pi / 2
                    label("EMERGENCY EXIT", (0, 0, 0), 0.065, "ffffff", holder)
        if not up:
            for y in [-0.475, 0.475]:
                box((-0.995, y - 2.43, 0.064), (1.985, 0.91, 0.072), "283945", 0.022)
            for y in [-0.475, 0.475]:
                box((-1.346, y - 2.43, 0.11), (1.05, 0.766, 0.031), mat("121e27", 0.17, 0.44), 0.012)
                rod((-0.21, y - 2.73, 0.142), (-0.21, y - 2.14, 0.142), 0.029, gold)
            for x in [-0.48, -1.85]:
                rod((x, -3.51, 0.13), (x, -3.51, 2.16), 0.035, gold)
            plaque = obj(None, (-1.99, -2.44, 0.16))
            plaque.rotation_euler.y = pi / 2
            box((0, 0, 0), (0.027, 1.45, 0.14), "a12120", 0.01)
            label("FRONT DOOR", (-1, -2.82, 0.157), 0.126, led("ffbe7c", 1)).rotation_euler.x = 0
            return base, hatchparts
    return base, None


def coach():
    root = obj()
    glass = mat("122b41", 0.137, 0.52, grain=65)
    body = mat("dce5e3", 0.294, 0.3)
    box((0, 0, 1.76), (2.54, 11.38, 3.01), body, 0.174, root)
    box((0, 0, 2.352), (2.571, 11.45, 1.47), glass, 0.149, root)
    box((0, 0, 3.22), (2.54, 11.37, 0.182), body, 0.088, root)
    box((0, 0, 0.769), (2.58, 11.36, 0.881), blue, 0.089, root)
    for i in [-1, 1]:
        for y in np.arange(-5.22, 5.65, 1.192):
            box((1.286 * i, y, 2.36), (0.038, 0.083, 1.406), rubber, 0.012, root)
            box((1.289 * i, y + 0.465, 2.913), (0.021, 0.84, 0.029), led("ffc780", 1.51), 0.008, root)
            box((1.286 * i, y, 3.177), (0.036, 0.123, 0.054), led("ff8c17", 3), 0.012, root)
            box((1.3 * i, y, 0.784), (0.024, 0.018, 0.68), seal, 0, root)
        for z, d, m in [
            (1.256, 0.078, gold),
            (1.354, 0.038, blue),
            (1.61, 0.05, seal),
            (0.43, 0.046, chrome()),
        ]:
            box((1.29 * i, 0, z), (0.036, 11.19, d), m, 0.005, root)
        for y in [-3.55, 3.01, 4.16]:
            for x, r, m in [
                (1.264, 0.595, seal),
                (1.31, 0.548, rubber),
                (1.351, 0.342, chrome()),
                (1.388, 0.216, "414957"),
                (1.41, 0.143, chrome()),
            ]:
                rod((i * (x - 0.18), y, 0.538), (i * x, y, 0.538), r, m, root)
            for k in range(8):
                ball(
                    (i * 1.38, y + 0.267 * sin(k * pi / 4), 0.538 + 0.267 * cos(k * pi / 4)),
                    (0.023, 0.072, 0.072),
                    seal,
                    root,
                )
        for k in range(7):
            box((i * 1.32, 5.062, 0.65 + 0.071 * k), (0.031, 0.8, 0.043), seal, 0.006, root)
        rod((1.18 * i, -5.41, 2.87), (1.54 * i, -5.87, 2.78), 0.039, seal, root)
        box((1.53 * i, -5.87, 2.483), (0.172, 0.25, 0.615), seal, 0.072, root)
        box((i * 0.966, -5.696, 0.884), (0.54, 0.125, 0.257), rubber, 0.059, root)
        for k in [-0.098, 0.098]:
            rod(
                (i * (0.96 + k), -5.727, 0.875),
                (i * (0.96 + k), -5.774, 0.875),
                0.077,
                led("daefff", 16),
                root,
            )
        box((i * 1.04, 5.701, 0.951), (0.235, 0.09, 0.83), led("ff2820", 5), 0.032, root)
        lamp((i * 0.937, -5.9, 0.82), 360, "deeaff", 0.64, (i, -10, 0), root)
        rod((i * 0.71, -5.78, 1.306), (i * 0.37, -5.78, 2.09), 0.017, seal, root)
        rod((i * 0.33, -5.78, 1.826), (i * 0.42, -5.78, 2.58), 0.025, seal, root)
    box((0, -5.69, 2.104), (2.34, 0.096, 1.807), glass, 0.048, root)
    box((0, -5.79, 2.821), (1.74, 0.046, 0.314), rubber, 0.023, root)
    label("08   NIGHT EXPRESS", (0, -5.827, 2.818), 0.151, led("ffb238", 3), root)
    box((0, -5.688, 0.424), (2.31, 0.123, 0.188), chrome(), 0.031, root)
    for k in range(8):
        box((0, -5.709, 0.605 + 0.065 * k), (1.23, 0.058, 0.041), seal, 0.011, root)
    for k in range(13):
        box((0, 5.724, 0.646 + 0.082 * k), (1.69, 0.055, 0.057), rubber, 0.012, root)
    box((-1.307, -4.873, 1.585), (0.056, 1.15, 2.38), seal, 0.028, root)
    for j in [-1, 1]:
        box((-1.35, -4.873 + 0.278 * j, 1.56), (0.032, 0.464, 2.2), glass, 0.016, root)
    box((0, 0, 3.354), (1.23, 1.23, 0.124), seal, 0.05, root)
    box((0, 0, 3.41), (1.12, 1.12, 0.054), body, 0.026, root)
    box((0, 3.28, 3.414), (1.71, 2.35, 0.222), "94a1a7", 0.085, root)
    return root
