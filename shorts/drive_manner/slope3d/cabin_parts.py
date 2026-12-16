"""Physical dashcams, mirror trim, and electronic parking brake. Vehicle-local coordinates."""

from geometry import (
    V,
    X,
    Z,
    beam,
    bez,
    box,
    cv2,
    cyl,
    ell,
    lathe,
    mat,
    node,
    noise,
    np,
    panel,
    pi,
    pic,
    pose,
    rx,
    ry,
    save_asset,
    sheet,
    torus,
    tube,
)


def finishes():
    rng = np.random.default_rng(12)
    g = noise(rng, 512, 512, 2) * 6.4
    dy, dx = np.gradient(g)
    bump = pic("Mould grain", np.stack([128 + dx * 3, 128 + dy * 3, g * 0 + 252], 2))
    mat("Soft touch", "25272b", 0.56, 0.02, nor=bump, tile=0.045, strength=0.32)
    mat("Collar", "414248", 0.39, 0.21, nor=bump, tile=0.051, strength=0.22)
    mat("Black alloy", "14171d", 0.37, 0.55)
    mat("Milled", "a7afb9", 0.24, 0.91)
    mat("Vulcanite", "101114", 0.82)
    mat("Foam tape", "1a1d24", 0.95)
    mat("Screen", "0e1821", 0.155, 0.33, coat=0.81)
    mat("Coated optic", "112034", 0.079, 0.63, coat=1, cr=0.05)
    mat("Diaphragm", "06070b", 0.33)
    mat("Blue edge", "236799", 0.165, 0.68)
    mat("Record LED", "800004", 0.54, em="ff0100", glow=0.83, ao=0)
    mat("Hot spot", "fff7ed", 0.21, em="ff4b28", glow=2.7, ao=0)
    mat("Smoked indicator", "290c0d", 0.214, em="ff0402", glow=0, ao=0)
    mat("Printed", "dae0df", 0.59, 0.05, ao=0)
    mat("Silver glass", "d3e1e6", 0.027, 1, ao=0)


def lettering_maps():
    # Draw bespoke stroke outlines for the brake symbol and the power state, without font files.
    d = np.zeros((512, 512, 4), np.uint8)
    ink = (241, 244, 246, 255)

    def path(points, t=18):
        cv2.polylines(d, [np.int32(points)], False, ink, t, cv2.LINE_AA)

    cv2.circle(d, (256, 256), 155, ink, 23, cv2.LINE_AA)
    for a in [-44, 136]:
        cv2.ellipse(d, (256, 256), (217, 215), 0, a, a + 88, ink, 22, cv2.LINE_AA)
    path([(218, 342), (218, 174), (269, 174)], 23)
    cv2.ellipse(d, (269, 220), (49, 46), 0, -90, 90, ink, 23, cv2.LINE_AA)
    path([(269, 266), (218, 266)], 23)
    mat("Parking P", diff=pic("P symbol", d, png=True), em="92999a", glow=0.6, cut=0.42, ao=0)
    for state in ["OFF", "ON"]:
        d = np.zeros((172, 367, 4), np.uint8)
        cv2.ellipse(d, (67 if state == "OFF" else 113, 86), (42, 59), 0, 0, 360, ink, 16, cv2.LINE_AA)
        if state == "OFF":
            for x in [155, 269]:
                path([(x, 145), (x, 27), (x + 76, 27)], 16)
                path([(x, 82), (x + 62, 82)], 16)
        else:
            path([(205, 145), (205, 27), (286, 145), (286, 27)], 17)
        mat(
            "Brake " + state,
            diff=pic("Display " + state, d, png=True),
            em="bcdbe9" if state == "OFF" else "ff2c18",
            glow=1.67,
            cut=0.38,
            ao=0,
        )
    # Compact recording display. Draw 録画中 by hand on a 24-unit grid per glyph.
    d = np.zeros((166, 488, 4), np.uint8)

    def stroke(i, pts):
        path([(x * 6 + 4 + 162 * i, y * 6 + 5) for x, y in pts], 7)

    for pts in [
        [(1, 8), (6, 2), (10, 6)],
        [(3, 8), (9, 8)],
        [(2, 12), (10, 12)],
        [(6, 8), (6, 21)],
        [(2, 15), (3, 19)],
        [(10, 15), (9, 18)],
        [(1, 23), (10, 21)],
        [(12, 3), (21, 3), (20, 11)],
        [(12, 7), (20, 7)],
        [(10, 11), (24, 11)],
        [(17, 11), (17, 24), (14, 24)],
        [(11, 14), (13, 16)],
        [(10, 22), (16, 18)],
        [(17, 13), (19, 18), (24, 22)],
        [(23, 14), (20, 17)],
    ]:
        stroke(0, pts)
    for pts in [
        [(2, 3), (23, 3)],
        [(12.5, 3), (12.5, 19)],
        [(7, 8), (18, 8), (18, 19), (7, 19), (7, 8)],
        [(7, 13.5), (18, 13.5)],
        [(3, 7), (3, 23), (22, 23), (22, 7)],
    ]:
        stroke(1, pts)
    stroke(2, [(3, 18), (3, 7), (22, 7), (22, 18)])
    stroke(2, [(3, 16), (22, 16)])
    stroke(2, [(12.5, 1), (12.5, 24)])
    mat("Recording", diff=pic("Status", d, png=True), em="ffcaa0", glow=1.06, cut=0.36, ao=0)


def brake():
    # Optional neutral readout, aligned with the existing instrument cluster.
    mat("Indigo", "0c1622", 0.3, 0.11, em="0e1923", glow=0.8, ao=0)
    mat("Phosphor", "b1f6cf", 0.36, em="6affe3", glow=1.16, ao=0)
    with node("Neutral", (-0.438, 1.125882, 0.977294), rx(0.283) @ ry(pi)):
        box("Indigo", 0, 0, 0.051, 0.089, 0.139, 0.006, 0.0025)
        for dx in [-1, 1]:
            box("Phosphor", dx * 0.015, 0, 0.0544, 0.006, 0.046, 0.0007)
        beam("Phosphor", (-0.015, 0.021, 0.0544), (0.015, -0.021, 0.0544), 0.006, 0.00071)
        for y in [-0.041, 0.041]:
            box("Milled", 0, y, 0.0542, 0.063, 0.0011, 0.0004)
    # Right side of the shift gate. Positive y is up, -X is the driver's side.
    with node("ParkingBrake", (-0.081, 0.724, 0.642)):
        box("Vulcanite", 0, 0, 0, 0.072, 0.009, 0.129, 0.004)
        box("Milled", 0, 0.004, 0, 0.068, 0.006, 0.124, 0.003)
        box("Collar", 0, 0.0068, 0, 0.064, 0.006, 0.12, 0.003)
        box("Black alloy", 0, 0.0091, 0.012, 0.056, 0.005, 0.082, 0.002)
        box("Vulcanite", 0, 0.011, 0.009, 0.052, 0.004, 0.071, 0.0015)
        with pose((0, 0.017, 0.017), rx(0.087)):
            box("Milled", 0, 0, 0, 0.048, 0.012, 0.047, 0.0048)
            box("Soft touch", 0, 0.0039, 0.001, 0.0475, 0.012, 0.0445, 0.0044)
            box("Black alloy", 0, 0.009, -0.019, 0.044, 0.0026, 0.003, 0.001)
            box("Smoked indicator", 0, 0.0102, 0.017, 0.017, 0.0017, 0.002, 0.0007)
            # From behind in a +Z car, the screen-right direction is -X.
            sheet("Parking P", (0, 0.010055, 0), -X * 0.029, Z * 0.029, fit=True)
        box("Screen", 0, 0.010, -0.04, 0.049, 0.004, 0.023, 0.0017)
        for state in ["OFF", "ON"]:
            with node("Display" + state):
                sheet(
                    "Brake " + state,
                    (0, 0.01212 if state == "OFF" else 0.008, -0.04),
                    -X * 0.031,
                    Z * 0.0146,
                    fit=True,
                )
        for x in [-0.019, 0.019]:
            for z in [-0.020, -0.017, -0.014, -0.011]:
                box("Collar", x, 0.0128, z, 0.005, 0.0017, 0.0015, 0.00065)


def screw(x, y, z):
    with pose((x, y, z), rx(pi / 2)):
        cyl("Black alloy", 0, 0, 0, 0.0029, 0.0013, 14)
        for a in [0, pi / 2]:
            with pose(r=ry(a)):
                box("Diaphragm", 0, 0.00068, 0, 0.0032, 0.00014, 0.00071)


def device(front):
    # The lens points along device +Z. The body of the rear unit is 72% of the front unit.
    name = "FrontRecorder" if front else "RearRecorder"
    size = 1 if front else 0.72
    pivot = (0.194, 1.421, 0.749) if front else (0.073, 1.432, -1.446)
    with node(name, pivot, ry(0 if front else pi) @ rx(0.106 if front else 0.155), size):
        box("Soft touch", 0, 0, 0, 0.098, 0.057, 0.032, 0.009)
        box("Black alloy", 0, 0, -0.005, 0.0983, 0.0569, 0.0014, 0.0006)
        box("Collar", 0, 0, -0.0134, 0.095, 0.054, 0.008, 0.0036)
        box("Black alloy", 0, 0.002, -0.017, 0.088, 0.039, 0.003, 0.0014)
        box("Screen", 0, 0.002, -0.0184, 0.084, 0.035, 0.0022, 0.0011)
        with pose((0, 0.002, -0.01965), ry(pi)):
            # Light pipe on the cabin-facing control surface.
            with node(name + "Light"):
                cyl_pos = rx(pi / 2)
                with pose((-0.031, 0, 0), cyl_pos):
                    cyl("Vulcanite", 0, 0, 0, 0.00455, 0.0018, 28)
                    ell("Record LED", 0, 0.00078, 0, 0.00361, 0.00184, 0.00361, 28, 8)
                    ell("Hot spot", 0.00073, 0.00246, 0.00065, 0.00086, 0.00023, 0.00063, 12, 6)
            panel("Recording", -0.003, 0, 0.0001, 0.0367, 0.01248)
            for k in range(4):
                h = 0.0036 + 0.00213 * k
                box("Printed", 0.023 + k * 0.00365, -0.0049 + h / 2, 0, 0.0022, h, 0.00024)
        for j in range(4):
            x = -0.027 + j * 0.018
            box("Vulcanite", x, -0.021, -0.016, 0.014, 0.0053, 0.005, 0.0021)
            box("Collar", x, -0.021, -0.018, 0.0128, 0.0039, 0.0021, 0.0008)
            if j in [1, 2]:
                box("Printed", x, -0.021, -0.0191, 0.004, 0.00044, 0.00021)
                if j == 1:
                    box("Printed", x, -0.021, -0.01913, 0.00044, 0.0025, 0.00022)
        for k in [-1, 1]:
            for h in [-0.017, 0.017]:
                screw(k * 0.039, h, 0.016)
        for i in range(7):
            box("Vulcanite", -0.033 + i * 0.0034, 0, 0.016, 0.00163, 0.017, 0.0013, 0.0006)
        with pose((0.011, 0, 0.016), rx(pi / 2)):
            lathe(
                "Black alloy",
                0,
                0,
                0,
                [
                    (0.023, -0.004),
                    (0.023, 0.001),
                    (0.021, 0.004),
                    (0.019, 0.005),
                    (0.018, 0.015),
                    (0.016, 0.017),
                    (0.012, 0.017),
                    (0.010, 0.013),
                ],
                52,
            )
            for i in range(4):
                torus("Collar", 0, 0.006 + 0.0022 * i, 0, 0.0185, 0.00063, 44, 5)
            torus("Milled", 0, 0.0147, 0, 0.0179, 0.00068, 56, 7)
            cyl("Diaphragm", 0, 0.013, 0, 0.012, 0.003, 52)
            ell("Coated optic", 0, 0.014, 0, 0.0117, 0.0042, 0.0117, 52, 12)
            torus("Blue edge", 0, 0.016, 0, 0.0103, 0.00061, 52, 6)
            torus("Black alloy", 0, 0.0174, 0, 0.0127, 0.00099, 48, 6)
        # Secondary forward-facing indicator is visible through the window.
        with pose((-0.033, 0.014, 0.016), rx(pi / 2)):
            cyl("Vulcanite", 0, 0, 0, 0.00268, 0.002, 20)
            ell("Record LED", 0, 0.0008, 0, 0.002, 0.0013, 0.002, 18, 6)
        tube("Soft touch", [(-0.014, 0.031, 0), (0.014, 0.031, 0)], 0.007, 20)
        tube("Milled", [(-0.014, 0.031, 0), (-0.015, 0.031, 0)], 0.004, 14)
    # Adhesive pads follow the two different window rakes. Ball joint and power lead.
    anchor = (0.194, 1.497, 0.737) if front else (0.073, 1.481, -1.480)
    with node(name + "Bracket"):
        with pose(anchor, ry(0 if front else pi) @ rx(-0.93 if front else -0.41), size):
            box("Foam tape", 0, 0, 0, 0.046, 0.046, 0.004, 0.0017)
            box("Black alloy", 0, 0, -0.004, 0.045, 0.045, 0.006, 0.002)
            box("Collar", 0, 0, -0.008, 0.03, 0.025, 0.006, 0.0023)
        ball = V(anchor) - V([0, 0.011, 0.011 if front else -0.012])
        ell("Collar", *ball, 0.011, 0.011, 0.011, 18, 8)
        start = V(pivot) + [0, 0.031 * size, 0.002 if front else -0.003]
        tube("Black alloy", [start, ball], 0.007 * size, 15)
        out = V(pivot) + [0.037 * size, 0.026 * size, 0]
        cyl("Black alloy", *out, 0.004, 0.011, 14)
        far = (0.265, 1.587, 0.566) if front else (0.141, 1.598, -1.392)
        tube(
            "Vulcanite",
            bez(out, out + [0, 0.069, 0.001], V(far) - [0, 0.031, 0.001], far, k=23),
            0.00234,
            8,
        )


def mirror():
    # Centre and yaw of the mint car's existing shell.
    with node("MirrorInsert", (0, 1.429, 0.58), ry(0.209 + pi)):
        box("Black alloy", 0, 0, 0.029, 0.265, 0.079, 0.003, 0.0014)
        box("Milled", 0, 0, 0.0305, 0.262, 0.076, 0.0015, 0.0007)
        box("Screen", 0, 0, 0.0317, 0.2605, 0.074, 0.0015, 0.00065)
        panel("Silver glass", 0, 0, 0.0326, 0.258, 0.072)
        box("Soft touch", 0.005, -0.046, 0.004, 0.049, 0.012, 0.028, 0.005)
        for k in range(-3, 4):
            box("Black alloy", 0.005 + 0.005 * k, -0.049, 0.016, 0.001, 0.005, 0.005)
        for dx in [-1, 1]:
            box("Collar", dx * 0.133, 0.001, 0.015, 0.006, 0.05, 0.007, 0.002)


def inserts(draft):
    for name in ["brake", "recorders"]:
        finishes()
        lettering_maps()
        if name == "brake":
            brake()
            info = {"forModel": "van", "engaged": False, "button": [-0.081, 0.749, 0.659]}
        else:
            for front in [True, False]:
                device(front)
            mirror()
            info = {
                "forModel": "kei_mint",
                "frontEye": [0.205, 1.4173, 0.7838],
                "rearEye": [0.06508, 1.4281, -1.4709],
                "mirror": [-0.00676, 1.429, 0.54811],
                "mirrorYaw": 0.209,
                "mirrorSize": [0.258, 0.072],
            }
        save_asset(name, 0 if draft else 40, info)
