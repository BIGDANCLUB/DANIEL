"""Production blocking, world-space anchors and shot recipes for script v3."""

from math import degrees, radians

import flap
import meter
import parking_print as art
from mesh import V, ry


def add(settings):
    def at_meter(p):
        return (V(meter.METER) + ry(meter.YAW) @ p).round(6).tolist()

    for bay in settings["bays"]:
        i = bay["id"]
        x, _, z = bay["center"]
        bay["numberSign"] = {"node": f"Bay_tag_{i}", "position": [x, *meter.TAG[1:]], "paint": [x, 0, 7.06]}
        bay["lock"] = {
            "node": f"Lock_{i}",
            "position": [x, 0, z],
            "flap": f"Flap_{i}",
            "pivot": (V(bay["center"]) + flap.PIN).round(6).tolist(),
            "axis": [1, 0, 0],
            "down": 0,
            "up": flap.UP,
        }
    settings["coinParking"] = {
        "operator": art.PARK,
        "coordinates": "World metres. Flap angles in local radians. Facing yaw in degrees, baked into meshes.",
        "delaySeconds": 300,
        "yenPerBay": 400,
        "minutes": 30,
        "fictionalRate": True,
        "cue16": [{"bay": 3, "start": 0, "duration": 0.48}, {"bay": 4, "start": 0.57, "duration": 0.48}],
        "meter": {
            "node": "Pay_station",
            "position": meter.METER,
            "yaw": degrees(meter.YAW),
            "display": {
                "node": "Meter_screen",
                "material": "Meter LCD",
                "position": at_meter(meter.LCD),
                "default": "input",
                "states": {
                    k: {"text": v, "file": f"parking/screen_{k}.png"} for k, v in art.SCREENS.items()
                },
            },
        },
        "signs": [
            {
                "node": "Rule_sign",
                "position": meter.RULES,
                "face": (V(meter.RULES) + meter.RULE_FACE).round(6).tolist(),
                "yaw": 0,
                "file": "parking/rules.png",
                "lines": [art.LOCK, art.ONE, art.BOTH, art.RATE],
            },
            {
                "node": "Tariff_sign",
                "position": at_meter(meter.TARIFF),
                "face": at_meter(V(meter.TARIFF) + [0, 0, 0.058]),
                "yaw": degrees(meter.YAW),
                "file": "parking/rate.png",
                "lines": [art.RATE, art.LOCK],
            },
        ],
        "beginner": {"file": "kei_yellow_beginner.glb", "nodes": ["Wakaba_Front", "Wakaba_Rear"]},
        "timer": {
            "firstSecond": 238,
            "lastSecond": 300,
            "archive": "parking/timer.zip",
            "file": "parking/timer_%03d.png",
            "command": "python parking_print.py",
        },
    }
    settings["blocking"]["turning"] = {"position": [0.63, 0, 9.44], "yaw": -111}
    settings["blocking"]["beginner"] = {"position": [-1.58, 0, 9.72], "yaw": 16}
    cameras = settings["cameras"]

    def shot(key, pos, aim, fov, aspect=(9, 16), **kw):
        cameras["lot_" + key] = dict(
            position=pos, target=aim, verticalFov=fov, aspect=aspect, file="lot_" + key + ".jpg", **kw
        )

    def pay(key, p, q, fov, **kw):
        shot(key, at_meter(p), at_meter(q), fov, **kw)

    shot("wide", [-0.62, 5.4, 14.94], [-0.98, 0.96, 4.45], 61.5, (16, 9), shadowRadius=13)
    shot("sign", [1.371, 1.494, 3.28], [1.54, 1.547, 1.155], 55, shadowRadius=2)
    pay("rate", [-0.14, 1.844, 2.36], [0, 2.55, -0.305], 32, aspect=(5, 4), shadowRadius=2.4)
    pay("station", [0.782, 1.378, 3.775], [0, 1.56, -0.126], 52, shadowRadius=4.3)
    pay("meter", [0.46, 1.379, 2.395], [0, 0.944, 0.125], 49.5, shadowRadius=2.8)
    pay("keypad", [-0.042, 1.19, 0.996], [0, 1.105, 0.237], 69, shadowRadius=1.4, aperture=0.0035)
    for k in art.SCREENS:
        pay(
            "screen_" + k,
            [0.067, 1.411, 0.807],
            meter.LCD,
            26,
            aspect=(16, 9),
            near=0.018,
            shadowRadius=1.3,
            screen=k,
        )
    for name, raised in [("down", []), ("up", [3])]:
        shot(
            "flap_" + name,
            [-1.845, 0.57, 6.46],
            [-1.334, 0.071, 4.855],
            39,
            (16, 9),
            raised=raised,
            shadowRadius=1.85,
            aperture=0.008,
        )
    shot("overhead", [0, 11.72, 6.72], [0, 0.32, 4.94], 43, van=True, shadowRadius=7)
    for name, raised in [("before", []), ("after", [3, 4])]:
        shot("van_" + name, [0, 5.01, 12.47], [0, 0.53, 4.86], 56, van=True, raised=raised, shadowRadius=6)
        shot(
            "low_" + name,
            [0, 0.605, 15.08],
            [0, 0.84, 5.26],
            16.1,
            (16, 9),
            van=True,
            raised=raised,
            shadowRadius=5,
        )
    for i, x in [(3, -1.25), (4, 1.25)]:
        sign = x / abs(x)
        shot(
            "lock_" + str(i),
            [sign * 2.539, 0.299, 5.84],
            [sign * 1.60, 0.119, 4.866],
            39,
            (16, 10),
            van=True,
            raised=[3] if i == 3 else [3, 4],
            shadowRadius=1.5,
            aperture=0.007,
        )
    kei = settings["blocking"]["beginner"]

    def at_kei(p):
        return (V(kei["position"]) + ry(radians(kei["yaw"])) @ p).round(6).tolist()

    for label, s in [("front", 1), ("rear", -1)]:
        shot(
            label,
            at_kei([-1.18 * s, 1.28, 4.31 * s]),
            at_kei([0.061 * s, 0.848, 0.74 * s]),
            43,
            (4, 5),
            kei="beginner",
            shadowRadius=4,
        )
    shot(
        "mark_front",
        at_kei([-0.45, 0.82, 2.602]),
        at_kei([-0.192, 0.708, 1.61]),
        24,
        (5, 4),
        kei="beginner",
        shadowRadius=1.3,
        aperture=0.009,
    )
    shot(
        "mark_rear",
        at_kei([0.693, 0.93, -2.636]),
        at_kei([0.387, 0.788, -1.63]),
        24,
        (5, 4),
        kei="beginner",
        shadowRadius=1.3,
        aperture=0.009,
    )
    shot("turn", [-4.05, 2.758, 10.36], [0.20, 0.85, 8.167], 64, van=True, kei="turning", shadowRadius=7)
