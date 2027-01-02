from build import *
from diner import diner
import cv2

R = Random(270)


def quay():
    r = np.random.default_rng(274)
    n = 1536

    def field(a, b):
        return cv2.resize(r.normal(size=(b, a)).astype("f"), (n, n), interpolation=cv2.INTER_CUBIC)

    base = 94 + field(16, 16) * 4 + field(375, 375) * 5 + field(n, n) * 14
    salt = field(6, 8) + 0.24 * field(32, 47) + 0.09 * field(256, 256)
    base += np.clip(2 * (salt - 1.2), 0, 1) * 21
    base += np.exp(-(((salt - 1.31) * 16) ** 2)) * 15
    x = np.arange(n)[None, :] * 9.6 / n
    for u in [1.6, 4.8, 8]:
        for s in sides:
            path = x - u + s * 0.88 + 0.065 * field(1, 5)
            base -= np.exp(-6 * path**2) * (11 + field(41, 8) * 4)
    for i in range(28):
        u, v = R.randrange(n), R.randrange(n)
        a = R.random() * tau
        for _ in range(R.randrange(7, 31)):
            b = a + R.uniform(-0.95, 0.95)
            xx, yy = int(u + cos(b) * 16), int(v + sin(b) * 16)
            cv2.line(base, (u, v), (xx, yy), R.uniform(34, 72), R.choice([1, 2, 3]))
            u, v = xx, yy
    ink(
        "Asphalt",
        Image.fromarray(np.clip(base[..., None] + [-2, 0, 4], 0, 255).astype("uint8")),
        tile=9.6,
        rough=0.92,
        ao=0,
    )
    for i in range(6):
        im = Image.new("RGBA", (320, 448), (245, 242, 222, 0))
        d = ImageDraw.Draw(im)
        if i:
            d.text((160, 184), str(i), "#f3f1e6", font(480, "Black"), anchor="mm")
        else:
            d.polygon(
                [(160, 6), (310, 183), (201, 137), (201, 444), (119, 444), (119, 137), (10, 183)], "#f4f4ee"
            )
        a = np.array(im)
        a[r.random(a.shape[:2]) < 0.021, 3] = 0
        ink("Marking" if not i else "Number" + str(i), Image.fromarray(a), png=True, cut=0.5, ao=0)
    label = Image.new("RGBA", (512, 256), (245, 242, 222, 0))
    ImageDraw.Draw(label).text((256, 107), "大型", "#ffd553", font(218, "Black"), anchor="mm")
    ink("Heavy", label, png=True, cut=0.5, ao=0)
    with node("Queue"):
        for z in [-69, -47, -28, -21.5]:
            with pose((6.4, 0.009, z), ry(pi)):
                plane("Heavy", 0, 0, 0, 2.33, 1.72)
        box(E, 4.99, 0.004, -44, 0.097, 0.005, 64, c=gold)
        box(D, 0, -3, -53, 104, 5.97, 106, c="929796")
        sheet("Asphalt", (0, 0, -53), 104 * X, -106 * Z, offset=(0.5, 0))
        for i in range(6):
            x = 8 - i * 3.2
            box("Paper", x, 0.002, -44, 0.14, 0.004, 64, c="e1dfce")
            if i < 5:
                u = x - 1.6
                box("Paper", u, 0.003, -12, 3.19, 0.006, 0.27, c="eff1df")
                for z in [-74, -52, -33, -18]:
                    for k, m in [(0, "Number" + str(i or 5)), (3, "Marking")]:
                        with pose((u, 0.009, z + k), ry(pi)):
                            plane(m, 0, 0, 0, 1.36, 2.27)
        for s in sides:
            for i in range(43):
                box(
                    P, s * (4.41 + i * 1.1), 0.063, -0.22, 1.095, 0.157, 0.41, c=gold if i % 2 else "292d31"
                )
            for x in [6, 13, 21, 32, 45]:
                bollard(x * s, -0.99)
                ring(B, x * s, -1.34, 0.156, 0.601, 0.19)
                for k in sides:
                    rod((s * x + k * 0.39, -0.81, 0.18), (s * x + k * 0.59, -0.16, 0), 0.036, m=K)
            for i in range(9):
                box(N, s * 9.95, 0.004, -4.8 - 9 * i, 0.35, 0.01, 8.99)
                for j in range(45):
                    box(K, s * 9.95, 0.011, -0.4 - 9 * i - j * 0.2, 0.274, 0.006, 0.129)
            for i in range(11):
                with pose((s * 13.61, 0, -9 - 2.21 * i)):
                    box(E, 0, 0.007, 0, 4, 0.014, 0.58, c=ivory)
    with node("Mooring"):
        for s in sides:
            for j in range(2):
                tube(
                    "Rope",
                    bez(
                        [s * (13 + 0.138 * j), 0.32, -1],
                        [s * 11, -0.93, 2.71],
                        [s * (8 - 0.27 * j), 2.23, 6],
                        k=15,
                    ),
                    0.074,
                    10,
                    twist=31,
                    flute=0.086,
                    teeth=3,
                )
                torus("Rope", s * 13, 0.27 + 0.11 * j, -0.99, 0.208, 0.066, 21)


def signs():
    blue = "07489e"
    art(
        "Board",
        1800,
        732,
        blue,
        [
            (0.5, 0.295, 194, "乗船待ちの車 専用", ivory),
            (0.5, 0.759, 104, "乗船券をお持ちの方のみ", "fff0a7"),
        ],
        ivory,
        rough=0.47,
    )
    art("Tickets", 1200, 210, teal, [(0.5, 0.44, 144, "乗 船 券 売 場", ivory)])
    art("Restaurant", 1552, 250, "b83824", [(0.5, 0.46, 139, "浜ごはん   潮まど", ivory)])
    art("Terminal", 2048, 248, navy, [(0.5, 0.44, 155, "凪かご港   フェリーのりば", ivory)])
    art("Information", 716, 200, navy, [(0.5, 0.45, 116, "待 合 室", ivory)])
    art(
        "PayAboard",
        1800,
        732,
        blue,
        [(0.5, 0.29, 244, "乗船待ち専用", ivory), (0.5, 0.753, 124, "先着順・船内払い", "fff0a7")],
        ivory,
        rough=0.47,
    )
    art("Parking", 1024, 231, teal, [(0.5, 0.43, 142, "一般駐車場 →", ivory)], ivory)
    for k, label in [("OneLeft", "あと１台"), ("Full", "満 車")]:
        art(k, 960, 420, red, [(0.5, 0.44, 211, label, ivory)], ivory)
    with node("Capacity", (-3.92, 0, -4.4)):
        for u in [-0.92, 0.92]:
            cyl(N, u, 1.31, 0, 0.068, 2.62)
            box(K, u, 0.073, 0, 0.382, 0.146, 1.07)
        board("OneLeft", 0, 2.16, -0.071, 2.66, 1.164)
        board("Full", 0, 2.16, 0.071, 2.66, 1.164, 0)
    with node("Visitor", (-10, 0, -30)):
        cyl(N, 0, 1.74, 0.06, 0.079, 3.48)
        board("Parking", 0, 2.97, -0.06, 3.62, 0.82)
    with node("SignQueue", (4.79, 5.36, -27)):
        board("Board", 0, 0, -0.24, 5.4, 2.196, c="c7d2d7", d=0.191)
        panel("PayAboard", 0, 0, -0.046, 5.4, 2.196)
        cyl(N, 4.11, -2.12, 0.148, 0.146, 6.48)
        for y in [-0.726, 0.726]:
            rod((-2.47, y, 0.12), (4.19, y, 0.12), 0.096, m=N)
            for x in [-2.12, 0, 2.12, 4.11]:
                box(P, x, y, 0.042, 0.144, 0.327, 0.27, 0.01, "b4c6ca")
        beam(N, (4.11, -1.99, 0.12), (0.71, -0.73, 0.12), 0.15)
        box(D, 4.11, -4.96, 0.148, 0.73, 0.8, 0.73, 0.046)
        for i in range(6):
            cyl(E, 4.11, -4.5 + 0.132 * i, 0.148, 0.163, 0.132, 18, [gold, "313434"][i % 2])
    art(
        "Broadsheet",
        700,
        1050,
        "fff6d5",
        [
            (0.5, 0.123, 105, "港の名物", navy),
            (0.5, 0.328, 142, "海鮮丼", red),
            (0.5, 0.54, 114, "2,000円", navy),
            (0.5, 0.71, 65, "小鉢・汁物つき", teal),
            (0.5, 0.876, 80, "潮まど", red),
        ],
        "d38439",
    )
    art("Hours", 780, 210, navy, [(0.5, 0.43, 98, "本日 営業中", ivory)], ivory)
    art("AutoDoor", 420, 155, teal, [(0.5, 0.43, 64, "自動ドア", ivory)])
    with node("Terminal", (-18, 0, -36), ry(pi / 2)):
        box(D, 0, 0.075, 0, 39, 0.15, 10)
        box(E, 0, 3.31, -1.49, 36, 6.32, 8, 0.068, ivory)
        box(P, 0, 3.94, 3.2, 37, 0.21, 3.65, 0.043, navy)
        box(P, 0, 6.5, -1.25, 37, 0.31, 9.1, 0.09, teal)
        for i in range(-8, 9):
            x = i * 2.05
            for y in [1.6, 5.31]:
                box(N, x, y, 2.54, 2.03, 2.78 if y < 2 else 1.78, 0.143)
                box(G, x, y, 2.61, 1.947, 2.63 if y < 2 else 1.62, 0.049)
                box(E, x, y - 0.14, 2.66, 2, 0.057, 0.036, c=ivory)
                if y < 2:
                    box(P, x, y, 2.678, 0.052, 2.727, 0.069, c=ivory)
            if i % 3 == 0:
                cyl(P, x + 1.62, 1.93, 4.56, 0.125, 3.86, 12, ivory)
                cyl(E, x + 1.62, 0.52, 4.56, 0.142, 0.702, 12, teal)
        for x, name in [(-12, "Restaurant"), (0, "Information"), (12, "Tickets")]:
            board(name, x, 3.399, 4.994, 7.3, 1.19, 0)
            with pose((x, 0, 3)):
                for s in sides:
                    box(P, s * 3.66, 0.43, 0.57, 0.451, 0.56, 1, 0.05, navy)
                    for j in range(5):
                        ell(
                            "Leaf",
                            s * 3.66,
                            0.776,
                            j * 0.188 + 0.18,
                            0.32,
                            0.341,
                            0.242,
                            9,
                            5,
                            R.choice(["51934d", "44763b"]),
                        )
                for j in range(6):
                    box(W, 2, 0.56, 0.11 + 0.083 * j, 2.38, 0.067, 0.074)
                for u in [1, 3]:
                    box(K, u, 0.33, 0.29, 0.111, 0.44, 0.39)
        for x in [-12, 0]:
            box(K, x, 0.164, 3.34, 2.58, 0.025, 1.23)
            for k in sides:
                box(N, x + k * 1.08, 1.318, 2.773, 0.099, 2.34, 0.134)
                box(N, x + k * 0.046, 1.318, 2.773, 0.066, 2.34, 0.134)
                box(E, x + k * 0.539, 1.157, 2.821, 1.048, 0.132, 0.022, c=teal)
                board("AutoDoor", x + k * 0.54, 1.15, 2.856, 0.32, 0.107, 0, d=0.02)
            box(N, x, 2.316, 2.742, 2.25, 0.178, 0.16)
            box(K, x, 2.314, 2.832, 0.37, 0.104, 0.082, 0.029)
            board("Hours", x + 0.544, 1.817, 2.846, 0.76, 0.211, 0)
        for j in range(3):
            x = 9.83 + 2.05 * j
            box(E, x, 0.539, 2.857, 2, 0.78, 0.416, c=teal)
            box(P, x, 0.98, 3.012, 2.018, 0.091, 0.77, 0.027, ivory)
            box(K, x, 1.646, 2.79, 1.82, 1.24, 0.13)
            box(W, x, 1.52, 2.884, 1.732, 0.066, 0.201)
            for side in sides:
                box(N, x + side * 0.85, 1.658, 2.876, 0.075, 1.278, 0.124)
            cyl(E, x, 1.074, 3.211, 0.071, 0.091, 16, gold)
            board("Tickets", x, 2.438, 2.925, 1.784, 0.346, 0)
        for x in [-14.72, -9.48]:
            board("Broadsheet", x, 1.645, 2.788, 0.94, 1.41, 0)
            cyl(E, x, 0.631, 3.21, 0.293, 0.432, 18, navy, 0.02)
            for k in range(7):
                ell(
                    "Leaf",
                    x + 0.18 * sin(k),
                    0.952,
                    0.19 * cos(k) + 3.21,
                    0.17,
                    0.225,
                    0.17,
                    12,
                    6,
                    "6b9a56",
                )
                ell(E, x + 0.23 * sin(k), 1.11, 0.2 * cos(k) + 3.21, 0.064, 0.073, 0.068, 9, 5, orange)
        board("Terminal", 0, 7.58, 2.48, 19, 2.24, 0)
        for i in range(-2, 3):
            art("Noren" + str(i), 254, 176, "ab3b28", [(0.5, 0.47, 129, "浜ごはん処"[i + 2], ivory)])
            panel("Noren" + str(i), -12 + i * 1.16, 2.645, 2.913, 0.792, 0.521)
            box(E, -12 + i * 1.16, 2.616, 2.849, 1.132, 0.768, 0.085, c="ab3b28")
            box("Cotton", -12 + i * 1.16, 2.361, 2.896, 1.132, 0.052, 0.01, c=ivory)
    with node("Street"):
        for s in sides:
            for z in [-4, -20, -40, -61, -78]:
                x = s * 11.23
                cyl(N, x, 4.72, z, 0.117, 9.44)
                cyl(P, x, 0.59, z, 0.214, 1.18, 12, navy)
                for k in sides:
                    rod((x, 9.3, z), (x + 1.45 * k, 9.3, z), 0.054, m=N)
                    box(P, x + 1.45 * k, 9.31, z, 0.967, 0.173, 0.504, 0.046, navy)
                    box("Light", x + 1.45 * k, 9.208, z, 0.823, 0.061, 0.379)
            for x, z in [
                (4, -2),
                (4.95, -5),
                (6.94, -8),
                (9, -11),
                (9, -15),
                (9, -18),
                (9, -24),
                (9, -30),
                (9, -44),
                (9, -61),
                (9, -76),
            ]:
                box(B, x * s, 0.033, z, 0.435, 0.066, 0.435, 0.018)
                lathe(E, x * s, 0, z, [(0.174, 0.054), (0.035, 0.72), (0, 0.72)], 14, "ef3817")
                for h in [0.26, 0.48]:
                    lathe(
                        E, x * s, 0, z, [(0.188 - h * 0.209, h), (0.169 - h * 0.209, h + 0.092)], 14, ivory
                    )


def cargo():
    with node("Freight"):
        for j in range(3):
            for i in range(6):
                for h in range(1 + int(i % 3 == 0) + int(i == 0)):
                    with pose((26 + 6.26 * j, 1.31 + h * 2.61, -5 - 2.61 * i)):
                        c = R.choice(["176979", "b24327", "326094", "ca7831", "d0c8ae"])
                        box(P, 0, 0, 0, 6, 2.58, 2.46, 0.047, c)
                        for k in range(27):
                            box(P, -2.82 + 0.216 * k, 0, 0, 0.083, 2.4, 2.52, c=c)
                        for k in sides:
                            box(P, -3.032, 0, k * 0.585, 0.061, 2.37, 1.113, c=c)
                            for v in [0.261, 0.822]:
                                box(N, -3.11, 0, k * v, 0.054, 2.39, 0.06)
        with pose((16.4, 0, -8.9), ry(-1.97)):
            box(E, 0, 0.79, -0.08, 1.51, 1.03, 2.67, 0.165, gold)
            box(K, 0, 1.23, -0.17, 1.43, 0.18, 2)
            box(B, 0, 1.63, -0.68, 0.72, 0.673, 0.195, 0.061)
            box(B, 0, 1.397, -0.48, 0.728, 0.16, 0.69, 0.048)
            for s in sides:
                for z in [-0.926, 0.734]:
                    with pose((0.726 * s, 0.433, z), ry(pi / 2)):
                        disc(B, 0, 0, 0, 0.428, 0.305, b=0.041)
                        disc(E, 0, 0, 0, 0.244, 0.327, gold)
                        disc(K, 0, 0, 0, 0.119, 0.37)
                    box(K, 0.633 * s, 1.87, z, 0.091, 1.497, 0.105)
                box(K, 0.59 * s, 1.56, 1.284, 0.14, 3.12, 0.132)
                box(K, 0.54 * s, 0.157, 2.17, 0.166, 0.102, 1.97)
            box(K, 0, 0.65, 1.43, 1.372, 1.09, 0.145)
            box(E, 0, 2.643, -0.084, 1.47, 0.147, 2.19, 0.041, gold)
            cyl("Ruby", 0.44, 2.814, -0.81, 0.106, 0.222, 14)
    mat("Haze", rough=0.96, both=True, cast=False)
    with node("Horizon"):
        for i in range(42):
            a = i * 2.4
            r = R.uniform(350, 477)
            h = R.uniform(17, 51)
            if cos(a) > 0.89:
                h *= 0.44
            with pose((sin(a) * r, -6, cos(a) * r), ry(a)):
                t, u = np.meshgrid(np.linspace(0, tau, 40), np.linspace(0, 1, 14))
                w = (1 - u**1.55) * (1 + 0.044 * np.sin(t * 13 + u * 7))
                surface(
                    "Haze",
                    np.stack(
                        [
                            w * 112 * np.cos(t),
                            u * h * (1 + w * 0.17 * np.sin(t * 6 + u)),
                            w * 81 * np.sin(t),
                        ],
                        2,
                    ),
                    c=rgb(R.choice(["406874", "425f5a", "41685a", "537767"]))
                    * (0.65 + 0.45 * u[..., None]),
                    rev=True,
                )
        for x in range(16, 48, 8):
            box(D, x, 4, -80, 7.99, 8, 32)
            box(P, x, 8, -80, 8, 0.34, 32, c=teal)


def waterfront():
    # Low sheds, a rail across the breakwater, baggage carts, pier sheds.
    with node("Town"):
        box(D, 0, -3.24, -154, 354, 6.4, 97)
        for j in range(47):
            x = -160 + j * 7.13
            z = R.uniform(-161, -129)
            h = R.uniform(4, 14)
            box(P, x, h / 2, z, 6.81, h, 9, c=R.choice(["d1cebb", "c6c3ac", "9a9c96", "e1ddca", "cfbba9"]))
            for y in np.arange(2.43, h - 0.5, 2.75):
                for u in [-2, 0, 2]:
                    box(G, x + u, y, z + 4.54, 1.31, 1.27, 0.12)
            box(P, x, h, z, 7.01, 0.25, 9.64, c=R.choice([navy, "8e4941", teal]))
        for j in range(46):
            x = -129 + 5.8 * j
            for _ in range(3):
                ell(
                    "Leaf",
                    x + R.random() * 4.1,
                    1.7,
                    R.uniform(-129, -116),
                    4.8,
                    R.uniform(2.83, 6.14),
                    4.53,
                    9,
                    5,
                    R.choice(["425b38", "57724a", "6e8945"]),
                )
        for i in range(6):
            for j in range(2):
                with pose((-28.71 - j * 12, 0, -21 - i * 7.32)):
                    c = R.choice(["b0482a", "3c737a", "366196", "d6802c"])
                    box(P, 0, 1.33, 0, 8.81, 2.66, 5.6, 0.082, c)
                    for k in range(4):
                        box(K, -3.3 + k * 2.2, 1.32, 2.807, 2.18, 2.56, 0.038)
                        box(P, -3.3 + k * 2.2, 1.31, 2.83, 2.1, 2.46, 0.029, c=c)
                        for s in sides:
                            box(N, -3.3 + s * 0.72 + k * 2.2, 1.31, 2.858, 0.048, 2.41, 0.038)
        for i in range(3):
            with pose((-44 + i * 6, 0, -9)):
                cyl(P, 0, 3.7, 0, 2.64, 7.4, 24, "ccd0c9")
                for y in [5, 5.81]:
                    cyl(P, 0, y, 0, 2.661, 0.46, 24, teal)
                lathe(P, 0, 0, 0, [(2.68, 7.36), (1, 8), (0.47, 8), (0.47, 8.56), (0, 8.56)], 24, navy)
                torus(P, 0, 8.184, 0, 2.445, 0.036, 24, 6, ivory)
                for j in range(18):
                    with pose(r=ry(j * tau / 18)):
                        cyl(P, 0, 7.78, 2.446, 0.031, 0.844, 6)
        for j in range(5):
            x = -50 + j * 6.6
            for v in [0, 1]:
                box(P, x, 0.182 + v * 0.36, -3, 5.4, 0.36, 1.22, 0.062, "b9905b")
                for i in range(7):
                    box(W, x - 2.41 + i * 0.802, 0.191 + v * 0.36, -2.372, 0.66, 0.188, 0.068)
        # End elevation facing the water.
        with node("TerminalEnd"):
            for y in [1.87, 5.23]:
                for x in [-22, -20, -18, -16]:
                    box(G, x, y, -17.93, 1.82, 1.67, 0.174)
                    box(P, x, y, -17.827, 0.075, 1.69, 0.062, c=ivory)
            board("Terminal", -19, 3.58, -17.74, 7.63, 1.09, 0)
        # Keep the background off the isolated Diner set.
        for x in [-34, -27, -20]:
            for j in range(2):
                with pose((x + 2 * j, 0, -7.85)):
                    box(P, 0, 0.354, 0, 1.8, 0.48, 1.15, 0.05, teal)
                    for k in sides:
                        for m in sides:
                            disc(B, k * 0.64, 0.208, m * 0.593, 0.2, 0.119, n=10)
                    for h in [0.71, 1.06]:
                        box("Clay", 0, h, 0, 1.5, 0.342, 1.04, 0.032, "c29f75")
                        for k in sides:
                            box(K, k * 0.451, h, 0, 0.073, 0.35, 1.06)


if __name__ == "__main__":
    setup()
    quay()
    signs()
    cargo()
    waterfront()
    diner()
    scene("port")
