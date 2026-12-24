"""BUS-001 cold open: a passenger panics at high speed and collapses inside the first four seconds.

The narration of the opening line is unchanged. Only the pictures of `hook` and `button` are replaced.
This file stays outside shorts/mike/bus so that the hash of the finished production does not change.

python bus_open.py draft OUT.mp4    quick half-size version
python bus_open.py final OUT.mp4    full quality (resumes from finished frames)
Add shot names (fall door fumes) to render just those pictures, for running side by side.
"""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bus"))
from plates import *
from acting import *
from script import SHOTS, when, W
from overlay import process, captions
from stability import stream
import subprocess

FPS = 24
LAST = 96
KEYS = []


def lerp(a, b, u):
    return a + (b - a) * min(1, max(0, u))


def source(k):
    """Output frame -> shot and source second. Backward motion repeats a blow or a grab."""
    if k < 11:  # hammers the buckle twice
        return "fall", 20.62 + 0.15 * (1 - math.cos(2 * math.pi * k / 5.5)) + 0.012 * k
    if k < 23:
        return "fall", lerp(21.0, 21.95, (k - 11) / 11)
    if k < 31:
        return "fall", lerp(21.95, 22.55, (k - 23) / 7)
    if k < 45:
        return "door", lerp(22.92, 24.62, (k - 31) / 13)
    if k < 52:
        return "fumes", lerp(25.66, 26.62, (k - 45) / 6)
    if k < 62:  # claws at the windows overhead
        return "fumes", 26.62 - 0.085 * (1 - math.cos(2 * math.pi * (k - 52) / 5))
    if k < 66:
        return "fumes", lerp(26.62, 27.95, (k - 61) / 4)
    if k < 72:
        return "fumes", lerp(28.1, 28.95, (k - 66) / 5)
    return "fumes", lerp(29.05, 29.97, (k - 72) / 7)


def topple(r, k):
    """He tips onto his side and lies still: from a crouch to the floor within ten frames."""
    v = smooth(k, 75, 84)
    r.rotation_euler = (0, 0, 0)  # the shot itself never sets this, so undo the previous frame
    if not v:
        return
    hip = joint(r, "Hips")
    head = joint(r, "Head")
    turn = Q((0, 1, 0), rad(-78 * v * v))
    rest = V((-1.0, -1.93, 0.27))
    goal = hip.lerp(rest, v)
    q0 = r.rotation_euler.to_quaternion()
    r.location = goal + turn @ (V(r.location) - hip)
    r.rotation_euler = (turn @ q0).to_euler()
    update()
    absolute(r, "Head", Q((0, 1, 0), rad(-62 * v * v)) @ xyz(16, 0, 0))
    lids = part(r, "Skin").data.shape_keys.key_blocks["Squint"]
    lids.slider_max = 2
    lids.value = lerp(lids.value, 1.6, smooth(k, 79, 85))
    update()
    for s, i in sides:
        foot = V((-0.42 + 0.1 * i, -2.12 - 0.1 * i, 0.2 + 0.05 * i))
        ankle(r, s, joint(r, s + "Foot").lerp(foot, v), 60 * v, pole=(0.1, -1, 0.15))
        chest = joint(r, "Spine2")
        hand = V((chest.x - 0.02 + 0.2 * i, chest.y - 0.52, 0.17 + 0.03 * i))
        hand = joint(r, s + "Hand").lerp(hand, v)
        contact(r, s, hand, (chest + V((0.25, -0.3, 0.1))), (-0.6, -0.8, 0), (0, 0, -1), 22)


def handheld(n, k, r):
    """A tighter, shakier view than the same action has later in the film. It follows the man."""
    o = bpy.context.scene.camera
    q = o.rotation_euler.to_quaternion()
    if n == "fumes":
        aim, follow, near = joint(r, "Spine2"), 0.8 * smooth(k, 73, 84), 0.2
    else:
        aim, follow, near = joint(r, "Spine1"), 0.72, 0.62 if n == "fall" else 0.42
    forward = q @ V((0, 0, -1))
    q = Q().slerp(forward.rotation_difference(aim - o.location), follow) @ q
    o.location += q @ V((0, 0, -1)) * near
    power = 0.021 if n != "fumes" else 0.014 * (1 - smooth(k, 80, 88))
    o.location += q @ V((sin(k * 1.9), cos(k * 2.3), 0)) * power
    roll = {"fall": -5, "door": 9, "fumes": -7}[n] + 70 * power * sin(k * 1.3)
    o.rotation_euler = (q @ Q((0, 0, 1), rad(roll))).to_euler()
    o.data.lens *= 1.16 if n == "fall" else 1


def frantic(n, k, r):
    if n == "fall" and k < 23 or n == "fumes" and 48 < k < 66:
        rotate(r, "Neck", xyz(0, 6 * sin(k * 1.7), 15 * sin(k * 1.25)))
        update()
    if n == "fall" and k < 17:  # kicks in the empty air
        for s, i in sides:
            wave = sin(k * 1.35 + (i > 0) * pi)
            foot = joint(r, s + "Foot") + V((0.1 * wave, -0.13 * abs(wave), 0.15 * wave))
            ankle(r, s, foot, 18 * wave, pole=(0.3 * i, -1, 0.25))


def shoot(folder, draft, shots=("fall", "door", "fumes"), parts=(0, 1)):
    folder.mkdir(parents=True, exist_ok=True)
    for n in shots:
        keys = [k for k in KEYS or range(LAST) if source(k)[0] == n]
        if all((folder / f"{k:03d}.png").exists() for k in keys):
            continue
        s, animate = configure(n)
        if draft:
            s.render.resolution_percentage = 40
            s.cycles.samples = min(4, s.cycles.samples)
            s.render.threads = 1
        s.render.film_transparent = False
        a, b = SHOTS[n]
        for k in keys:
            t = source(k)[1]
            state.t = t
            animate(t, (t - a) / (b - a), n)
            r = next(o for o in s.objects if o.get("actor") == "npc_man")
            frantic(n, k, r)
            if n == "fumes":
                topple(r, k)
            handheld(n, k, r)
            path = folder / f"{k:03d}.png"
            if path.exists() or k % parts[1] != parts[0]:
                continue
            start = time.monotonic()
            take = folder / f"take_{n}{parts[0]}.png"
            render(take)
            take.replace(path)
            print("FRAME", n, k, round(t, 2), round(time.monotonic() - start, 1), flush=True)


def write(folder, target):
    pending = target.with_suffix(".partial.mp4")
    cmd = "ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -s 1080x1920 -framerate 24 -i - -c:v libx264"
    cmd += " -threads 2 -pix_fmt yuv420p -preset fast -crf 14 -video_track_timescale 24000 -movflags +faststart"
    with subprocess.Popen(cmd.split() + [str(pending)], stdin=subprocess.PIPE) as pipe:
        for n in ("fall", "door", "fumes"):
            keys = [k for k in range(LAST) if source(k)[0] == n]

            def load():
                for k in keys:
                    pic = cv2.cvtColor(cv2.imread(str(folder / f"{k:03d}.png")), cv2.COLOR_BGR2RGB)
                    yield pic if pic.shape[0] == 1280 else cv2.resize(pic, (720, 1280))

            for k, pic in zip(keys, stream(load()), strict=True):
                frame = process(pic, source(k)[1], False, False)
                frame = captions(frame, k / FPS, "hook", k / LAST)
                pipe.stdin.write(frame.tobytes())
        pipe.stdin.close()
        assert pipe.wait() == 0
    pending.replace(target)


if __name__ == "__main__":
    mode, target = sys.argv[1], Path(sys.argv[2])
    folder = W / "coldopen" / mode
    if sys.argv[3:]:  # render only the named shots, so that several can run side by side
        for arg in sys.argv[3:]:  # fumes, or fumes:0/2 for every second frame
            n, _, rest = arg.partition(":")
            if n == "stills":  # stills:78,86 for a quick look
                KEYS[:] = map(int, rest.split(","))
                shoot(folder, True)
                continue
            parts = tuple(map(int, rest.split("/"))) if rest else (0, 1)
            shoot(folder, mode == "draft", [n], parts)
    else:
        shoot(folder, mode == "draft")
        write(folder, target)
        print("DONE", target)
