"""Cycles stills of the final embrace, using only appended copies of the film rigs."""

from pathlib import Path
import sys, os

OUT = Path(__file__).resolve().parent
WORK = OUT.parents[2] / "_work/mike/channel"
WORK.mkdir(exist_ok=True)
sys.dont_write_bytecode = True
os.environ.update(
    PYTHONDONTWRITEBYTECODE="1",
    TMPDIR=str(WORK),
    XDG_CACHE_HOME=str(WORK / "cache"),
    OPENBLAS_NUM_THREADS="1",
)
if os.nice(0) < 15:
    os.nice(15 - os.nice(0))
sys.path.insert(0, str(OUT.parent / "bus"))
import stage

stage.THREADS = 2
os.environ["OMP_NUM_THREADS"] = "2"
from acting import (
    bpy,
    V,
    cam,
    lamp,
    reset,
    render,
    rad,
    sin,
    cos,
    cast,
    part,
    joint,
    update,
    rig,
    np,
)
from home import wardrobe, foyer
from embrace6 import posture, hair
from fabric6 import Contact


def eyes(r):
    return joint(r, "LeftEye").lerp(joint(r, "RightEye"), 0.5)


def comb(e, full, icon):
    # Preserve each root and the fine offsets of the existing curls. Work on
    # the posed 3D guides, then bake their offsets into the appended hair.
    ob = part(e, "Hair" if full else "Hair.preview")
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    points = np.empty((len(ev.points), 3), "f")
    ev.position_data.foreach_get("vector", points.ravel())
    idx = np.empty(len(points), "i")
    ev.attributes["guide"].data.foreach_get("value", idx)
    R = np.array(ob.matrix_world)[:3, :3]
    count = np.maximum(1, np.bincount(idx))
    track = np.array([np.bincount(idx, weights=c) for c in points.T]).T / count[:, None]
    delta = np.zeros_like(track)
    for first, n, length in [(0, 58, 40), (2320, 24, 50), (3520, 14, 36)]:
        span = slice(first, first + n * length)
        locks = track[span].reshape(n, length, 3) @ R.T
        target = locks.copy()
        t = np.linspace(0, 1, length)

        def ease(a, b):
            x = np.clip((t - a) / (b - a), 0, 1)
            return (x * x * (3 - 2 * x))[None, :, None]

        if first == 0:
            target[:12] += ease(0.28, 0.51) * (1 - ease(0.55, 0.76)) * [0.044, 0.012, 0.011]
        target += ease(0.74, 1) * [-0.018, 0.0, 0.037]
        if first == 2320:
            target += ease(0.34, 0.61) * (1 - ease(0.67, 0.91)) * [0.062, 0.022, 0.036]
        if first == 3520:
            # Wrap the four narrow face-framing locks diagonally behind
            # the shoulder. The other ten locks form the lower wave.
            target[:4] += ease(0.39, 0.59) * [0.022, 0.012, -0.035]
            target[:4] += ease(0.57, 0.90) * [0.073, 0.083, 0.061]
            if not icon:
                # In the wide shot, carry the ends behind the shoulder.
                target[:4] += ease(0.53, 0.86) * [-0.010, 0.046, -0.072]
        # Round the tight bends made by the film's contact correction.
        for _ in range(8):
            target[:, 1:-1] += 0.24 * (target[:, :-2] + target[:, 2:] - 2 * target[:, 1:-1])
        delta[span] = ((target - locks) * ease(0.30, 0.49)).reshape(-1, 3) @ np.linalg.inv(R.T)
    points += delta[idx]
    ob.modifiers.clear()
    ob.data.position_data.foreach_set("vector", points.ravel())
    ob.data.update_tag()


def couple(scene, icon, full):
    m, e = cast("mike", True), cast("emily")
    wardrobe(e, True)
    for r in [m, e]:
        rig.lite(r, not full)
    contact = Contact(m, e)
    flow = hair(e)
    for o in e.children:
        keys = getattr(o.data, "shape_keys", None)
        if keys and "Wake" in keys.key_blocks:
            keys.key_blocks["Wake"].value = 0
    flow["Drape"].value = 1
    flow["FallForward"].value = 0.045
    # The last frame uses pull=.72 and lean=1+.045*pull.
    posture(m, e, 1.0324, 1, 0.72)
    for r in [m, e]:
        k = part(r, "Skin").data.shape_keys.key_blocks
        k["Smile"].value = 0.20
        k["Relief"].value = 0.40
        k["CloseEyes"].value = 1
        k["OpenMouth"].slider_min = -0.2
        k["OpenMouth"].value = -0.085
    contact.solve(1)
    comb(e, full, icon)
    at = eyes(m).lerp(eyes(e), 0.5)
    at.z -= 0.014 if icon else 0.037
    at.x += 0.003
    az = rad(12)
    dist = 1.36 if icon else 3.25
    height = 0.377 if icon else 1.529
    cam(
        at + V((sin(az), -cos(az), 0.04 if icon else -0.118)) * dist,
        at,
        36 * dist / height,
        shake=0,
    )
    scene.camera.data.sensor_fit = "VERTICAL"
    scene.camera.data.sensor_height = 36

    def soft(offset, power, h, size):
        lamp(at + V(offset), power, h, size, at)

    soft((0.76, 0.49, 0.34), 54, "ffa044", 0.86)
    soft((-0.96, 0.26, 0.38), 20, "ffa351", 1.12)
    soft((-0.72, -1.18, 0.36), 91, "ffe2c7", 1.28)
    soft((0.74, -1.18, 0.08), 38, "ffe9d6", 1.19)
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.063, 0.074, 0.100, 1)
    scene.view_settings.exposure = -0.93
    scene.render.film_transparent = True
    update()


def porch():
    from stage import box, mat

    foyer()
    for o in bpy.context.scene.objects:
        if abs(o.location.x - 1.93) < 0.001 and abs(o.location.y - 1.63) < 0.001:
            o.location.x += 0.64
    trim = mat("b5b6bd", grain=14)
    box((2.91, 0.27, 3.255), (1.8, 4.3, 0.28), "324052", 0.02)
    box((2.1, 2.42, 3.35), (4.05, 0.8, 0.29), "273445", 0.016)
    box((2.1, 2.02, 3.38), (4.14, 0.115, 0.173), trim, 0.009)
    box((2.02, 0.27, 3.265), (0.10, 4.36, 0.164), trim, 0.009)
    for o in bpy.context.scene.objects:
        if o.location.z > 3.46 and (
            abs(o.location.y - 2.53) < 0.001 or abs(o.location.x - 3.7) < 0.001
        ):
            o.hide_render = True
    lamp((0.86, 1.72, 1.84), 21, "ffad47", 0.39)
    cam((-1.34, -3.27, 1.37), (-0.23, 1.7, 1.67), 24, shake=0)


def draw(name, full):
    s = reset(True)
    s.render.threads = 2
    s.render.use_persistent_data = False
    if name == "porch":
        porch()
    else:
        couple(s, name == "icon", full)
    w, h, n = {"icon": (800, 800, 40), "hug": (1312, 1440, 32), "porch": (2048, 1152, 12)}[name]
    scale = 1 if full else (0.65 if name == "icon" else 0.5)
    s.render.resolution_x = round(w * scale)
    s.render.resolution_y = round(h * scale)
    s.cycles.samples = n if full else 4
    s.cycles.use_denoising = True
    s.cycles.denoising_prefilter = "ACCURATE"
    s.cycles.use_adaptive_sampling = full
    s.cycles.adaptive_threshold = 0.023
    s.cycles.adaptive_min_samples = 7
    s.cycles.max_bounces = 3 if full else 1
    s.cycles.sample_clamp_indirect = 3
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA" if s.render.film_transparent else "RGB"
    s.render.image_settings.color_depth = "8"
    path = WORK / (("art_" if full else "test_") + name + ".png")
    print(path, s.cycles.samples, "samples", s.render.threads, "threads", flush=True)
    print(name, round(render(path), 1), "seconds", flush=True)


if __name__ == "__main__":
    assert sys.argv[1] in ("rough", "final")
    for name in sys.argv[2:]:
        draw(name, sys.argv[1] == "final")
