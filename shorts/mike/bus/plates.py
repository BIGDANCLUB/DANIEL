"""One Cycles exposure per master frame. An extra matched set pass isolates the embraces."""

from film import build
from stage import *
from reel import indices
import tempfile


def matte(s, root):
    mike = next((o for o in s.objects if o.get("actor") == "mike"), None)
    if not mike:
        return
    from acting import part

    skin = part(mike, "Skin").data.materials[0]
    cloth = {
        m
        for o in mike.children
        if o.type == "MESH"
        for m in o.data.materials
        if m and m.name.startswith("Olive ")
    }
    assert cloth
    aov = bpy.context.view_layer.aovs.add()
    aov.name = "Costume"
    aov.type = "COLOR"
    for m in [*cloth, skin]:
        out = m.node_tree.nodes.new("ShaderNodeOutputAOV")
        out.aov_name = "Costume"
        out.inputs["Color"].default_value = (0, 1, 0, 1) if m == skin else (1, 0, 0, 1)
    s.compositing_node_group = g = bpy.data.node_groups.new("graph", "CompositorNodeTree")
    g.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = g.nodes.new("CompositorNodeRLayers")
    go = g.nodes.new("NodeGroupOutput")
    g.links.new(rl.outputs["Image"], go.inputs[0])
    fo = g.nodes.new("CompositorNodeOutputFile")
    fo.directory = str(root)
    fo.file_name = "mask"
    s.render.compositor_device = "CPU"
    fo.format.media_type = "IMAGE"
    fo.format.file_format = "PNG"
    fo.format.color_depth = "16"
    fo.save_as_render = False
    fo.file_output_items.new("RGBA", "Matte")
    g.links.new(rl.outputs["Costume"], fo.inputs[0])
    return fo


def configure(n):
    s = reset(True)
    animate = build(n)
    if n in ("section", "turn", "plunge"):
        diagram_shader()
        s.cycles.samples = 8
        s.cycles.use_denoising = False
    if n not in ("hug", "react", "porch", "catch", "chase", "circus"):
        s.cycles.glossy_bounces = 3
        s.cycles.diffuse_bounces = 0
        s.cycles.sample_clamp_indirect = 4.0
    if n in ("hug", "react", "hero"):
        s.cycles.samples = 8
    fmt = s.render.image_settings
    fmt.file_format = "PNG"
    fmt.color_mode = "RGBA"
    fmt.compression = 10
    return s, animate


def exposure(s, n, tmp):
    path = tmp / "take.png"
    if n not in ("hug", "catch", "porch"):
        render(path)
        return cv2.imread(str(path))
    # Trace the same camera and lens shift for both. Retain contact shadows and bounce.
    props = {
        o: o.visible_camera for o in s.objects if o.type in ("MESH", "CURVES", "CURVE", "FONT")
    }
    actors = {o for col in s.collection.children for o in col.all_objects}
    assert actors
    dof = s.camera.data.dof
    focus = dof.use_dof
    spp = s.cycles.samples
    for o, v in props.items():
        o.visible_camera = v and o not in actors
    dof.use_dof = False
    s.render.film_transparent = False
    s.render.resolution_percentage = 50
    s.cycles.samples = 2
    render(path)
    garden = cv2.imread(str(path)).astype("f")
    bg = cv2.GaussianBlur(garden, (0, 0), 5.9 if n == "hug" else 3.9)
    if n in ("catch", "porch"):
        floor = np.clip((np.linspace(0, 1, len(bg), dtype="f")[:, None, None] - 0.64) / 0.18, 0, 1)
        bg += (cv2.GaussianBlur(garden, (0, 0), 1.1) - bg) * floor
    bg = cv2.resize(bg, (720, 1280), interpolation=cv2.INTER_CUBIC)
    for o, v in props.items():
        o.visible_camera = v and o in actors
        # Keep the projected contact shadows above. Lower the indirect bounce
        # plane for the foreground only so no part of either shoe is masked
        # or shaded from below the floor during the dip into the catch.
        if n == "catch" and o.get("deck"):
            o.location.z -= .139
        elif o.get("deck"):
            o.visible_camera = True
            o.is_holdout = True
    dof.use_dof = focus
    s.render.film_transparent = True
    s.render.resolution_percentage = 100
    s.cycles.samples = spp
    render(path)
    for o, v in props.items():
        o.visible_camera = v
        if n == "catch" and o.get("deck"):
            o.location.z += .139
        elif o.get("deck"):
            o.is_holdout = False
    fg = cv2.imread(str(path), -1).astype("f")
    alpha = fg[:, :, 3:4] / 255
    assert 0.02 < alpha.mean() < 0.94, alpha.mean()
    return np.clip(np.sqrt(fg[:, :, :3] ** 2 * alpha + bg**2 * (1 - alpha)) + 0.5, 0, 255).astype(
        "uint8"
    )


def draw(n, keys, dst, report=lambda *args: None):
    dst.mkdir(exist_ok=True, parents=True)
    missing = [k for k in keys if not (dst / f"{k}.png").exists()]
    if not missing:
        return
    s, animate = configure(n)
    a, b = SHOTS[n]
    with tempfile.TemporaryDirectory(dir=dst) as tmp:
        tmp = Path(tmp)
        output = matte(s, tmp)
        # Restore procedural rig state as well as time on a resumed production shot.
        # Evaluate earlier poses, without a new exposure or reusing an earlier exposure.
        if isinstance(keys, range) and keys.start == math.ceil(a * 24):
            for j in range(keys.start, missing[0]):
                state.t = t = j / 24
                animate(t, (t - a) / (b - a), n)
        for k in missing:
            start = time.monotonic()
            state.t = t = k / 24
            animate(t, (t - a) / (b - a), n)
            raw = exposure(s, n, tmp)
            assert raw.shape == (1280, 720, 3)
            if output:
                pix = cv2.imread(str(tmp / "maskMatte.png"), -1)
                assert pix.shape[:2] == raw.shape[:2]
                # AOV uses straight colour and coverage in alpha.
                mask = np.rint(pix[:, :, :3].astype("f") * (pix[:, :, 3:4] / 65535.0) / 257).astype(
                    "uint8"
                )
                assert cv2.imwrite(str(dst / f"{k}.matte.png"), mask)
            assert cv2.imwrite(str(tmp / "clean.png"), raw, [cv2.IMWRITE_PNG_COMPRESSION, 1])
            (tmp / "clean.png").replace(dst / f"{k}.png")
            elapsed = time.monotonic() - start
            print("FRAME", n, k, round(elapsed, 2), flush=True)
            with (dst.parent / "cost.tsv").open("a") as f:
                print(n, k, s.cycles.samples, elapsed, file=f)
            report(n, k, elapsed)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        n, *cmd = arg.split(",")
        a, m, b = indices(n)[0]
        keys = range(a, b + 1) if cmd == ["all"] else list(map(int, cmd)) or [m]
        draw(n, keys, W / "review5" / n)
