import parking_layout
from mesh import *
from finish import BAYS, SUN_ROT, STOP_Z, PAINT_END


def save():
    cameras = {}

    def cam(key, pos, target, fov, wh=(9, 16), **kw):
        cameras[key] = dict(position=pos, target=target, verticalFov=fov, aspect=list(wh), **kw)

    cam("aerial", [-4.58, 29.4, 14.2], [0, 0.1, 4.2], 60, (4, 5))
    cam("dash", [0.01, 1.29, 11.14], [0, 1.665, 1.8], 68)
    cam("entrance", [-0.963, 1.572, 7.84], [0.101, 1.974, 0.33], 61)
    cam("facade", [-6.026, 1.921, 15.04], [-1.961, 1.634, 1.571], 49, (16, 10))
    cam("line", [0.034, 0.241, 8.378], [0.006, 0.127, 7.12], 56, aperture=0.007)
    cam("notice", [-1.58, 1.126, 2.46], [-1.167, 0.748, 1.028], 56)
    cam("window", [-2.84, 1.661, -1.835], [0.174, 0.891, 5.654], 58)
    cam(
        "cast",
        [0.132, 1.238, 9.931],
        [0.015, 1.204, 5.535],
        50,
        cast=True,
        shadowRadius=7,
        aperture=0.014,
        near=0.42,
    )
    from dessert import CASE_AT, SERVED

    cam(
        "pudding",
        [2.78, 1.108, -1.057],
        [2.692, 0.991, -1.378],
        53,
        near=0.008,
        shadowRadius=1.4,
        served=True,
        focus=0.325,
        aperture=0.0059,
    )
    cam(
        "showcase",
        [-1.726, 1.472, -1.382],
        [-2.193, 1.154, -2.666],
        56,
        near=0.024,
        shadowRadius=3,
        focus=1.404,
        aperture=0.011,
    )
    cam("counter", [0.781, 1.67, -0.883], [-0.42, 1.34, -3.82], 64, (5, 4))
    cam("through_glass", [-2.354, 1.377, 0.985], [-2.237, 1.2, -2.673], 20, near=0.015)
    cam("street", [6.18, 1.61, 21.51], [1.235, 2.113, 8.541], 55, (16, 10))
    cam("road", [0.254, 1.591, 12.313], [-4.238, 2.682, 22.831], 67, (4, 5))
    cam("vending", [6.65, 1.344, 5.767], [9.34, 1.217, 2.182], 58)
    cam(
        "cherry",
        [2.666, 1.058, -1.214],
        [2.688, 1.019, -1.378],
        45,
        near=0.006,
        shadowRadius=1,
        served=True,
        focus=0.167,
        aperture=0.0023,
    )
    cam("seating", [-1.183, 1.526, -0.918], [3.646, 1.317, -1.881], 64, (5, 4), served=True)
    cam("sold", [-2.141, 1.35, -1.698], [-2.402, 1.199, -2.602], 47, served=True)
    cam("parking_rule", [0.686, 1.464, 3.855], [1.5, 1.59, 1.165], 56)
    cam("overview", [0.122, 24.318, 12.074], [0, 0, 6.23], 72)
    cam("from_till", [-0.384, 1.706, -3.883], [-0.264, 1.177, 4.675], 48, (16, 10))
    cam("bell", [0.237, 2.004, 1.09], [0.845, 2.056, 0.17], 36, shadowRadius=2.55, aperture=0.012)
    cam("staff_view", [-3.085, 1.73, -3.397], [-0.214, 1.138, 5.812], 44, (4, 5))
    cam("after_parking", [0.013, 13.562, 6.633], [0, 0, 4.726], 60)
    for key, view in cameras.items():
        view["file"] = (
            "views/"
            + key
            + (
                ".png"
                if key in ["overview", "dash", "entrance", "showcase", "pudding", "cast", "window"]
                else ".jpg"
            )
        )
    settings = {
        "unit": "metre",
        "axes": {
            "up": "+Y",
            "right_seen_from_street": "+X",
            "from_cafe_to_road": "+Z",
            "origin": "centre of front door at asphalt level",
            "camera": "Three.js PerspectiveCamera, Y up, lookAt(target), verticalFov in degrees",
        },
        "groundY": 0,
        "paint": {
            "separatorX": [-7.5, -5, -2.5, 0, 2.5, 5, 7.5],
            "width": 0.11,
            "z": [2.3, PAINT_END],
            "leadOut": round(PAINT_END - 7.3, 2),
        },
        "stopSizeUpperBound": [0.62, 0.12, 0.19],
        "terraceY": 0.114,
        "cafeFloorY": 0.145,
        "bays": [
            dict(
                id=i + 1,
                center=[x, 0, 4.8],
                width=2.5,
                depth=5,
                front=[0, 0, 1],
                boundsXZ=[[x - 1.25, 2.3], [x + 1.25, 7.3]],
                wheelStops=[[round(x + d, 3), 0, STOP_Z] for d in (-0.73, 0.73)],
            )
            for i, x in enumerate(BAYS)
        ],
        "blocking": {
            "vehicleAnchor": "ground under centre of footprint, local front +Z, yaw in degrees about Y",
            "straddle": {"position": [0, 0, 4.8], "yaw": 0, "bays": [3, 4]},
            "corrected": {"position": [1.25, 0, 4.8], "yaw": 0, "bay": 4},
            "minaseCar": {"position": [-6.25, 0, 4.45], "yaw": 0, "bay": 1},
            "waiting": {"position": [8.87, 0, 9.2], "yaw": -167},
            "next": {"position": [-1.25, 0, 4.53], "yaw": 0, "bay": 3},
        },
        "actorPlacementNote": "Full-height scale check for the cast view only. Hide cars for this shot. For dialogue, Minase stands outside the right-hand driver door.",
        "minaseAtDriverDoor": {"position": [-1.516, 0, 5.41], "yaw": 90},
        "actors": {
            "minase": {
                "model": "../cpp_avatar/out/minase_v3.vrm",
                "position": [-0.601, 0, 5.518],
                "yaw": 47,
            },
            "kanamori": {
                "model": "../cpp_avatar/kanamori/out/kanamori_v1.vrm",
                "position": [0.595, 0, 5.492],
                "yaw": -42,
            },
        },
        "dessert": {
            "case": CASE_AT,
            "served": SERVED,
            "node": "Dessert",
            "soldOutNode": "Last_card",
            "soldOutRotationY": pi,
        },
        "cameras": cameras,
        "sun": {
            "towards": [round(cos(SUN_ROT + 0.626), 5), 1.107, round(sin(SUN_ROT + 0.626), 5)],
            "hdri": "day.hdr",
            "rotationY": -SUN_ROT,
        },
    }
    parking_layout.add(settings)
    Path("out/layout.json").write_text(json.dumps(settings, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    save()
