"""Cycles foreground + one soft-focus background per shot. Frame indices start at 1."""

import argparse
import json
import sys
import tempfile
from math import cos, sin
from math import radians as rad
from pathlib import Path
from time import perf_counter
from uuid import uuid4

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from PIL import Image, ImageFilter

from parts import BOY, DAY, FPS, GIRL, MOM, NIGHT, OUT, ROOF, ease
from timeline import load_shots, script

NARO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(NARO), str(NARO / "design")]
from chars import SPECS, build_character, linear, set_face
from make_sheet import camera, fence, lamp, setup, sunny_sky


def prepare(s, dest, size):
    scene = setup("CYCLES", True)
    scene.render.resolution_x, scene.render.resolution_y = (960, 540)
    scene.cycles.device = "CPU"
    scene.cycles.samples = 3
    scene.view_settings.exposure = -0.48
    cam = camera((0, -5, 2.55), (0, 0, 2.8), 32, False)
    world = scene.world.node_tree.nodes["Background"]
    if s.place == ROOF:
        lamp((-3, -5, 4), 386, 5, "ffe5e2")
        lamp((4, -3, 3), 192, 4, "ffd5c1")
        lamp((4, 3, 4.4), 1560, 2.3, "ffb763")
        lamp((-3, 2, 5.2), 713, 3, "ffcba2")
        fence()
        if s.actor == BOY:
            cam.location.z = 3.55
            cam.rotation_euler = (
                (Vector((0, 0, 2.7)) - cam.location).to_track_quat("-Z", "Y").to_euler()
            )
        bg = sunny_sky((1460 if s.actor == GIRL else 420, 490)).resize((960, 540))
    else:
        from sets import bedroom, kitchen

        if s.place == NIGHT:
            world.inputs[0].default_value = (*linear("6371c5"), 1)
            world.inputs[1].default_value = 0.29
            lamp((-3, 1, 5), 250, 3, "688aff")
            lamp((4, 2, 4), 95, 3, "c793ff")
            bedroom()
            bg = Image.new("RGB", (960, 540), "#191a3b")
        else:
            world.inputs[0].default_value = (*linear("fff4df"), 1)
            world.inputs[1].default_value = 0.62
            lamp((-3, 1, 5), 630, 3, "ffdfaa")
            lamp((3, -4, 5), 425, 5, "fff3ed")
            lamp((-2, -3, 3), 127, 3, "cef2ff")
            kitchen(s.actor == BOY)
            bg = Image.new("RGB", (960, 540), "#fff9cb")
    scene.render.filepath = str(dest / ".background.png")
    bpy.ops.render.render(write_still=True)
    with Image.open(scene.render.filepath) as im:
        bg.paste(im, mask=im.getchannel("A"))
    bg = bg.filter(ImageFilter.GaussianBlur(2.4 if s.actor == MOM else 4))
    for ob in scene.objects:
        if ob.type not in ("CAMERA", "LIGHT"):
            ob.hide_render = True
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.cycles.samples = 2 if size[0] >= 960 else 1
    scene.render.use_persistent_data = True
    if s.actor == MOM:
        from sets import mother

        actor = mother()
    else:
        actor = build_character(SPECS["madoka_c4" if s.actor == GIRL else "you_c"], style="C")
        if s.place == NIGHT:
            from sets import phone

            phone(actor)
            actor["screen"] = lamp((-0.09, -0.77, 2.21), 6, 0.42, "89cfff", (0, 0, 2.68))
        if s.place == ROOF:
            # Put the rotation pivots at the knot and waistband.
            for part in actor.children:
                if part.name in ("tie", "pleats"):
                    pivot = 1.35 if part.name == "pleats" else 2.11 if s.actor == GIRL else 2.01
                    for v in part.data.vertices:
                        v.co.z -= pivot
                    part.location.z += pivot
                    actor[part.name] = part
    return scene, cam, actor, bg


def expression(s, t):
    if any(0 <= t - b < 0.115 for b in s.blinks):
        return "blink"
    for start, end, speaker, _ in s.captions:
        if speaker == s.actor and start <= t < end:
            dt = t - start
            opened = int(dt * FPS / 3) % 2 == 0
            if s.fx == "doubt" and 0.24 < dt < 0.92:
                opened = False
            if s.actor == GIRL:
                return "smile_open" if opened else "smile"
            return "surprised" if opened else "surprised_closed"
    if s.actor == GIRL:
        return "smile" if s.fx != "smile" or t > 0.92 else "neutral"
    return (
        "neutral"
        if (s.fx == "install" and t < 1.12) or (s.fx == "lookup" and t < 0.54)
        else "surprised"
    )


def animate(s, a, cam, t, u):
    """Camera framing in world units (width, centre height, horizontal offset)."""
    breath = sin(2.65 * t)
    a.location.z = 0.014 * breath
    yaw = 0
    tilt = 1.4 * breath
    pitch = 1.1 * sin(t * 2.4)
    turn = 0
    orbit = 0
    x = 0
    if s.actor != MOM:
        face = expression(s, t)
        if a["expression"] != face:
            set_face(a, face)
        for sg, k in [(-1, "R"), (1, "L")]:
            a["arm." + k].rotation_euler.x = rad(4 * sg * sin(t * 2.3) + 2)
    if s.place == ROOF:
        wind = sin(3.9 * t) + 0.43 * sin(7.1 * t)
        a["tie"].rotation_euler = (rad(-7 - 4 * wind), rad(7 * wind), 0)
        if s.actor == GIRL:
            a["pleats"].rotation_euler.y = rad(2 * wind)
            for j in range(-3, 4):
                lock = a[f"flow{j}"]
                lock.rotation_euler.y = rad(8 + 6 * sin(t * 4 + j * 0.38) + 2 * sin(7 * t + j))
                lock.rotation_euler.x = rad(3 + 2 * sin(t * 3 + j))
            for j in (-1, 1):
                a[f"side{j}"].rotation_euler.y = rad(2 + 2.5 * sin(4 * t + j))
    if s.fx == "gold":
        yaw = 170 - 122 * ease((t - 0.68) / 2.78)
        turn = -24 * ease((t - 0.36) / 1.74)
        orbit = -9 + 19 * u
        width, z, x = 5.25 - 1.24 * u, 2.76 + 0.23 * u, 0.48 - 0.29 * u
    elif s.fx == "lookup":
        yaw = -24
        pitch -= 15 * ease((t - 0.26) / 0.75)
        tilt += 4 * ease(t / 2)
        width, z, x = 3.85 - 0.77 * u, 2.57 + 0.22 * u, -0.38 + 0.21 * u
        orbit = -8 * u
    elif s.fx == "doubt":
        yaw = -19
        tilt -= 8 * ease((t - 0.52) / 1.4)
        pitch -= 10 - 5 * ease(t / 2)
        width, z, x = 2.66 - 0.34 * u, 2.75, -0.22 + 0.12 * u
    elif s.fx == "infinity":
        r = ease((t - 0.07) / 4.7)
        yaw = 48 - 18 * r
        turn = -24 + 8 * r
        width, z, x = 2.85 + 3.73 * r, 3.98 - 1.49 * r, 0.21 * r
        orbit = 10 - 13 * r
    elif s.fx == "smile":
        yaw = 41
        turn = -20 - 8 * ease(u)
        tilt -= 6 * ease((t - 0.6) / 1.3)
        pitch += 3 * sin(t * 2) * ease(t / 1.2)
        width, z, x = 3.19 - 0.50 * u, 2.59, 0.24 - 0.19 * u
        orbit = -4 + 9 * u
    elif s.fx == "install":
        r = ease((t - 0.62) / 0.48)
        pitch += 12 - 7 * r + 3 * ease((t - 3.7) / 1.3)
        tilt += 5 * ease((t - 3.7) / 1.4)
        a["arm.L"].rotation_euler = (rad(-85 - 6 * r + 2 * breath), 0, rad(-29))
        a["screen"].data.energy = 2 + 3 * r
        width, z, x = 3.86 - 0.58 * u, 2.44, -0.52
        orbit = 39 - 11 * u
    elif s.fx == "explain":
        yaw = 24
        turn = -7 + 11 * ease(t / 2) - 9 * ease((t - 5) / 2)
        tilt += 6 * ease((t - 2) / 2)
        width, z, x = 3.86 - 0.58 * u, 2.63, 0.255 * (3.86 - 0.58 * u)
        orbit = 5 * u
    else:
        r = ease((t - 1.7) / 3.8) if s.fx == "sway" else 0
        yaw = 180 - 13 * r
        turn = -27 * r
        tilt += 4 * r
        a["arm.L"].rotation_euler.x = rad(-32 + 9 * sin(t * 3))
        a["arm.R"].rotation_euler.x = rad(-38 + 8 * cos(t * 3))
        if s.fx == "pop":
            width, z, x = 7.7 - 1.62 * u, 3.08 + 0.15 * u, 0.64 - 0.39 * u
        else:
            width, z, x = 5.65 - 0.83 * u, 3.34 + 0.13 * u, 0.26 - 0.55 * u
        orbit = 7 - 9 * u
    a.rotation_euler.z = rad(yaw)
    a["head"].rotation_euler = tuple(map(rad, (pitch, tilt, turn)))
    angle = rad(orbit)
    centre = Vector((x * cos(angle), x * sin(angle), z))
    cam.location = centre + Vector((sin(angle), -cos(angle), 0)) * (width * 1.57)
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 36 * 1.57
    bpy.context.view_layer.update()
    top = a["head"].matrix_world @ Vector((0, 0, 1.64 if s.actor == MOM else 1.30))
    p = world_to_camera_view(bpy.context.scene, cam, top)
    return {"x": p.x, "y": 1 - p.y, "width": width}


def sample_frames(s):
    return [round(s.frames * k) for k in (0.22, 0.76)]


def shoot(s, args):
    renderer = None
    if s.part != "p01":
        from importlib import import_module

        renderer = import_module(script(s.part).RENDERER)
    signature = s.timing

    if not s.actor:
        print(s.name, "2D (compose.py)")
        return
    size = tuple(round(v * args.scale) for v in (1920, 1080))
    folder = (
        "frames"
        if args.scale == 1
        else "frames_preview"
        if args.scale == 0.25
        else f"frames_{size[0]}"
    )
    dest = OUT / folder / s.name
    dest.mkdir(parents=True, exist_ok=True)
    ready = False
    held_frame = None
    frames = range(args.start, min(args.to, s.frames) + 1, args.step)
    if args.samples:
        frames = sample_frames(s)
    for n in frames:
        png = dest / f"{n:04}.png"
        info = png.with_suffix(".json")
        if (
            png.exists()
            and info.exists()
            and not args.force
            and (not renderer or json.loads(info.read_text()).get("timing") == signature)
        ):
            continue
        if not ready:
            start = perf_counter()
            build = renderer.stage if renderer and s.place != DAY else prepare
            with tempfile.TemporaryDirectory(dir=dest) as scratch:
                scene, cam, a, bg = build(s, Path(scratch), size)
            print(s.name, "setup", round(perf_counter() - start, 3), flush=True)
            ready = True
        start = perf_counter()
        u = (n - 1) / (s.frames - 1)
        t = (n - 1) / FPS
        if renderer:
            track = renderer.perform(s, a, cam, t, u, animate)
            track["timing"] = signature
        else:
            track = animate(s, a, cam, t, u)
        tmp = dest / f".render-{uuid4().hex}.png"
        if held_frame is not None and track.get("held"):
            frame = held_frame
        elif callable(bg):
            frame = bg(t, u, track)
        else:
            # Move the distant layer by a smaller amount than the subject.
            k = 1 - u if s.fx == "infinity" else u
            w = 890 - 60 * k
            left = (960 - w) * (0.19 + 0.61 * u)
            top = (540 - w * 9 / 16) * 0.5
            if "crop" in track:
                left, top, w = track["crop"]
            frame = bg.resize(
                size, Image.Resampling.BICUBIC, box=(left, top, left + w, top + w * 9 / 16)
            )
        if scene is not None and frame is not held_frame:
            scene.render.filepath = str(tmp)
            bpy.ops.render.render(write_still=True)
            with Image.open(tmp) as im:
                frame.paste(im, mask=im.getchannel("A"))
        # A held pose keeps the Cycles plate. The composite and subtitles still advance.
        if track.get("held") and not args.samples:
            held_frame = frame
        frame.save(tmp, compress_level=1)
        tmpinfo = tmp.with_suffix(".json")
        tmpinfo.write_text(json.dumps(track))
        tmpinfo.replace(info)
        tmp.replace(png)
        print("FRAME", s.name, n, round(perf_counter() - start, 3), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--list", action="store_true")
    group.add_argument("--shot")
    ap.add_argument("--part", default="p01")
    group.add_argument("--still", metavar="s01:40")
    ap.add_argument("--from", dest="start", type=int, default=1)
    ap.add_argument("--to", type=int, default=10**6)
    ap.add_argument("--scale", type=float, default=1)
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--samples", action="store_true", help="render two frames per cut")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    shots = load_shots(args.part)
    by_name = {s.name: s for s in shots}
    if args.shot and args.shot != "all" and args.shot not in by_name:
        ap.error("unknown shot")
    if args.list:
        for s in shots:
            print(s.name, s.frames, s.place, s.fx)
        return
    if args.samples and not args.shot:
        ap.error("--samples requires --shot")
    if args.still:
        args.shot, _, n = args.still.partition(":")
        if (
            args.shot not in by_name
            or not n.isdigit()
            or not 1 <= int(n) <= by_name[args.shot].frames
        ):
            ap.error("invalid still")
        args.start = args.to = int(n)
    if args.start < 1 or args.to < args.start or args.step < 1 or not 0.01 <= args.scale <= 1:
        ap.error("invalid frame range, step or scale")
    for s in shots if args.shot == "all" else [by_name[args.shot]]:
        shoot(s, args)
        if not (args.still or args.samples) or args.scale not in (1, 0.25):
            continue
        for index in sample_frames(s) if args.samples else [args.start]:
            from compose import picture

            preview = args.scale == 0.25
            dest = OUT / ("stills_preview" if preview else "stills")
            dest.mkdir(exist_ok=True, parents=True)
            png = dest / f"{s.name}_{index:04}.png"
            if s.part != "p01" or args.force or not png.exists():
                start = perf_counter()
                frame = picture(s, index, preview)
                temp = png.with_suffix(".part.png")
                frame.save(temp, compress_level=1)
                temp.replace(png)
                print("STILL", s.name, index, round(perf_counter() - start, 3), png)


if __name__ == "__main__":
    main()
