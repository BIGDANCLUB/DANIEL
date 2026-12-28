"""Distance layers, skyline and surface dressing for the forecourt."""

from base import *


def sky():
    # Daylight uses the original HDR. Include a matching LDR background for standalone viewers.
    hdr = cv2.imread(str(here.parent / "town3d/out/day.hdr"), cv2.IMREAD_UNCHANGED)[:, :, ::-1]
    hdr = cv2.resize(hdr, (2048, 1024), interpolation=cv2.INTER_AREA)
    for i in range(448, 1024):
        u = np.clip((i - 448) / 49, 0, 1)
        hdr[i] = hdr[i] * (1 - u) + V([0.76, 0.95, 1.32]) * u
    hdr = np.clip(hdr, 0, 5)
    ldr = np.power(np.clip(hdr / (0.6 + 0.684 * hdr), 0, 1), 1 / 2.2)
    mat("Sky", diff=pic("Sky", ldr * 255, 92), unlit=True, ao=0, cast=False)
    u, v = np.meshgrid(np.linspace(0.00025, 0.99975, 129), np.linspace(0.538, 0.0005, 46))
    t = (u - 0.5) * tau - 1.41
    y = (0.5 - v) * pi
    with node("Sky"):
        p = np.stack([np.cos(t) * np.cos(y), np.sin(y), np.sin(t) * np.cos(y)], 2)
        surface("Sky", p * 365, np.stack([u, v], 2), norm=-p)


def hills():
    sky()
    gen = np.random.default_rng(17122)
    g = (
        noise(gen, 1024, 1024, 46) * 8
        + noise(gen, 1024, 1024, 11) * 9
        + noise(gen, 1024, 1024, 3) * 13
        + noise(gen, 1024, 1024, 1) * 8
    )
    mat(
        "Ridges",
        diff=pic("Woodland", g[:, :, None] + [226, 237, 224]),
        rough=0.99,
        both=True,
        cast=False,
        ao=0,
    )
    with node("FarHorizon"):
        t = np.linspace(0, tau, 709)
        for j, (rad0, h, col) in enumerate(
            [(58, 6, "53723c"), (83, 12, "4f714c"), (143, 19, "526f66"), (201, 29, "67868d")]
        ):
            q = j * 1.29
            f = (
                0.79
                + 0.278 * np.sin(t * 4 + q)
                + 0.18 * np.cos(t * 9 - q)
                + 0.079 * np.sin(22 * t + q)
                + 0.047 * np.cos(t * 43 - q)
                + 0.029 * np.sin(144 * t)
            )
            rings = []
            clrs = []
            uv = []
            for v in np.linspace(0, 1, 16):
                r = rad0 + v * (h * 1.91 + 8) + np.sin(t * 9 + v * 1.77) * 3
                y = (
                    (1 - (1 - v) ** 1.6) * h * f
                    - 1.4
                    + np.sin(t * 13 + v * 6) * 0.54
                    + 0.27 * np.cos(t * 41 - v * 9)
                )
                rings.append(np.stack([r * np.sin(t), y, r * np.cos(t)], 1))
                light = (
                    0.87
                    + 0.086 * np.sin(26 * t + v * 11 + q)
                    + 0.102 * np.sin(83 * t - v * 15)
                    + 0.13 * gen.uniform(-1, 1, len(t))
                )
                clrs.append(rgb(col) * light[:, None])
                uv.append(np.stack([t * rad0 / 31, np.full_like(t, v * h * 0.075)], 1))
            surface("Ridges", rings, uv=uv, c=clrs, norm=Y)
    with node("FarShrubs"):
        hedge(0, 0.045, 0, 6.83, 2.675, 1.87, 14)
    for i in range(53):
        t = tau * i / 53
        place("FarShrubs", 56 * sin(t), 0, 56 * cos(t), t, U(0.934, 1.89))
        place("Tree" + str(i % 2 + 2), 53 * sin(t), 0, 53 * cos(t), t * 3, U(0.784, 1.72))
    with node("FarBoundary"):
        for j in range(118):
            t = tau * j / 118
            with pose((52 * sin(t), 0, 52 * cos(t)), ry(t)):
                for x in [-1.38, 0, 1.38]:
                    cyl("Zinc", x, 0.45, 0, 0.072, 0.919, 8)
                box("Ivory", 0, 0.62, 0, 2.8, 0.218, 0.061)
                box("Steel", 0, 0.334, 0, 2.8, 0.082, 0.037)
        for i in range(4):
            with pose(r=ry(i * pi / 2)):
                box("Cement", 0, 0.097, 39, 45, 0.206, 11, 0.023)
                box("Paint", 0, 0.195, 39, 44.45, 0.031, 10.52, c="626c42")
                for k in range(6):
                    hedge(-17.5 + k * 7, 0.198, 34, 6.68, 0.79, 0.873, k * 121 + 4)


def roof_kit():
    # Vent cowls, seams, drains and service-room outdoor condensing units
    with node("RoofEquipment"):
        for x in [0, 7]:
            for z in [-1.8, 1.8]:
                box("Steel", x, 5.57, z, 0.721, 0.169, 0.721, 0.034)
                cyl("Grate", x, 5.741, z, 0.219, 0.258, 22)
                cyl("Steel", x, 5.874, z, 0.289, 0.083, 28, b=0.017)
                for a in range(12):
                    with pose((x, 5.71, z), ry(a * pi / 6)):
                        box("Zinc", 0, 0, 0.22, 0.038, 0.174, 0.028)
        for z in [-5.74, 5.74]:
            box("Steel", 3.5, 5.551, z, 17.74, 0.124, 0.164, 0.021)
        for x in [16.5, 18.2]:
            box("Ivory", x, 4.376, -2.937, 1.263, 0.541, 1.82, 0.036)
            for z in [-3.307, -2.558]:
                cyl("Iron", x, 4.656, z, 0.329, 0.031, 32)
                for k in range(7):
                    torus("Zinc", x, 4.681, z, 0.049 + k * 0.045, 0.0049, 36, 4)
                for j in range(3):
                    with pose((x, 4.692, z), ry(j * pi / 3)):
                        box("Zinc", 0, 0, 0, 0.664, 0.011, 0.015)
        for z in [-5.262, 5.262]:
            for x in [15.05, 19.334]:
                cyl("Steel", x, 2.132, z, 0.072, 4.103)
