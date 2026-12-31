"""ROM playblasts from evaluated Blender geometry and depth-tested hair ribbons."""

from joint_tests import *
from bake import raster
import cv2, subprocess

cv2.setNumThreads(1)
FPS = 12
W, H = 480, 854


def arc(t, a, b):
    return sin(pi * max(0, min(1, (t - a) / (b - a)))) ** 2


def exercise(r, t):
    neutral(r)
    lift = arc(t, 0, 1.62)
    elbow = arc(t, 1.28, 2.73)
    twist = 80 * sin(2 * pi * max(0, min(1, (t - 2) / 1.4)))
    hold = arc(t, 1.63, 3.5)
    squat = arc(t, 3.22, 4.72)
    walk = arc(t, 4.38, 6) ** 0.35
    phase = 2 * pi * (t - 4.38) / 1.13
    fist = max(arc(t, 1.55, 2.72), arc(t, 2.77, 3.58), arc(t, 4.79, 5.83))
    rotate(r, 'Spine', xyz_rotation(19 * squat))
    rotate(r, 'Spine1', xyz_rotation(9 * squat))
    rotate(r, 'Neck', xyz_rotation(-12 * squat - 9 * lift))
    for side, s in [('Left', 1), ('Right', -1)]:
        stride = s * cos(phase) * walk
        swing = max(0, s * sin(phase)) * walk
        thigh = radians(4 + 62 * squat + 19 * stride + 14 * swing)
        calf = radians(4 + 32 * squat - 15 * stride + 24 * swing)
        point(r, side + 'UpLeg', (s * (0.034 + 0.13 * squat), -sin(thigh), -cos(thigh)))
        point(r, side + 'Leg', (s * 0.04, sin(calf), -cos(calf)))
        absolute(r, side + 'Foot', xyz_rotation(17 * swing))
        angle = radians(2 + 166 * lift + 62 * squat - 22 * stride)
        v = Vector((s * (0.245 + 0.04 * lift), -sin(angle), -cos(angle))).normalized()
        aim_arm(r, side, v)
        # A forearm moves in the plane of the upper arm, then pronates about its own axis.
        bend = radians(11 + 112 * elbow + 55 * hold + 18 * squat + 13 * walk)
        fore = Quaternion((1, 0, 0), -bend) @ v
        base = rotation(r, side + 'Arm')
        b = r.data.bones[side + 'ForeArm']
        old = base @ (b.tail_local - b.head_local)
        absolute(r, b.name, Quaternion(fore, radians(twist * s)) @ old.rotation_difference(fore) @ base)
        hand_pose(r, side, 'fist', fist)
    errors = limit_joints(r)
    assert not limit_joints(r, False, False)
    return errors


def attr(data, k, size, dtype='f'):
    a = np.empty((len(data), size), dtype)
    data.foreach_get(k, a.ravel())
    return a


def pigment(o, me, name):
    label = o.get('part', '')
    c = np.ones((len(me.vertices), 3), 'f')
    if me.materials and me.materials[0]:
        c *= np.array(me.materials[0].diffuse_color[:3]) ** 0.4545
    if 'Iris' in me.color_attributes:
        c = attr(me.color_attributes['Iris'].data, 'color', 4)[:, :3].clip(0, 1) ** 0.45
    if label == 'Skin':
        idx = attr(me.loops, 'vertex_index', 1, 'i').ravel()
        for node in me.materials[0].node_tree.nodes:
            if node.type != 'TEX_IMAGE' or not node.image:
                continue
            im = node.image
            if 'relief' in im.name:
                continue
            portrait = '-skin' in im.name
            uv = attr((me.uv_layers['Portrait'] if portrait else me.uv_layers[0]).data, 'uv', 2)
            a = np.empty((im.size[1], im.size[0], 4), 'f')
            im.pixels.foreach_get(a.ravel())
            x, y = np.floor(uv * im.size).astype(int).T
            tex = a[y.clip(0, len(a) - 1), x.clip(0, a.shape[1] - 1)]
            if portrait:
                mask = (tex[:, 3] > 0.5) & (uv.min(1) > 0) & (uv.max(1) < 1)
                c[idx[mask]] = tex[mask, :3]
            else:
                if name == 'npc_a':
                    c[:] = [0.46, 0.34, 0.3]
                c[idx] *= tex[:, :3]
        if 'Rouge' in me.color_attributes:
            c *= attr(me.color_attributes['Rouge'].data, 'color', 4)[:, :3] ** 0.45
    return np.clip(c * 255, 0, 255)


def mesh(r, cache):
    dg = update()
    pts = []
    tri = []
    cols = []
    norms = []
    start = 0
    hair = []
    for src in r.children:
        if src.hide_render or src.get('part', '').split('.')[0] in (
            'Briefcase',
            'Brass',
            'Handle',
            'Flap',
            'Flow controls',
        ):
            continue
        o = src.evaluated_get(dg)
        me = o.data
        m = np.array(o.matrix_world, 'f')
        if o.type == 'CURVES':
            if o.name not in cache:
                ids = np.array([c.first_point_index for c in me.curves])
                end = np.diff(np.r_[ids, len(me.points)])
                pick = np.where(end > 1)[0][::3]
                valid = np.zeros(len(me.points), bool)
                for i in pick:
                    valid[ids[i] : ids[i] + end[i] - 1] = True
                j = np.flatnonzero(valid)
                f = np.stack([2 * j, 2 * j + 1, 2 * j + 2, 2 * j + 1, 2 * j + 3, 2 * j + 2], 1).reshape(-1, 3)
                cache[o.name] = f, np.array(me.materials[0].diffuse_color[:3]) ** 0.45 * 255
            hair.append((attr(me.position_data, 'vector', 3) @ m[:3, :3].T + m[:3, 3], *cache[o.name]))
        if o.type != 'MESH' or not me.vertices:
            continue
        if o.name not in cache or (o.type == 'MESH' and len(cache[o.name][1]) != len(me.vertices)):
            me.calc_loop_triangles()
            cache[o.name] = attr(me.loop_triangles, 'vertices', 3, 'i'), pigment(o, me, r['actor'])
        f, c = cache[o.name]
        p = attr(me.vertices, 'co', 3) @ m[:3, :3].T + m[:3, 3]
        assert len(p) == len(c) and np.isfinite(p).all()
        pts.append(p)
        cols.append(c)
        tri.append(f + start)
        norms.append(attr(me.vertices, 'normal', 3) @ m[:3, :3].T)
        start += len(p)
    return np.vstack(pts), np.vstack(tri), np.vstack(cols), np.vstack(norms), hair


def preview(r, t, cache):
    p, f, c, n, hair = mesh(r, cache)
    a = radians(-36 - 20 * arc(t, 1.43, 3.49) - 19 * arc(t, 3.4, 6))
    rotation = np.array([[cos(a), -sin(a), 0], [0, 0, -1], [sin(a), cos(a), 0]], 'f')
    h = HEIGHT[r['actor']] * 0.01
    span = h * (1.16 + 0.23 * arc(t, 0, 1.79) + 0.07 * arc(t, 3.25, 4.74))
    scale = H / span
    center = np.array([0, -0.038, p[:, 2].min() + span * 0.47], 'f')
    # Lead the moving hands through the frame and keep the shoes grounded.
    extent = (p - center) @ rotation[0]
    xshift = np.clip(0, 15 - W / 2 - scale * extent.min(), W / 2 - 15 - scale * extent.max())

    def project(v):
        return ((v - center) @ rotation.T) * scale + [W / 2 + xshift, H / 2, 0]

    q = project(p)
    n = n @ rotation.T
    lighting = (
        0.61
        + 0.55 * np.maximum(0, n @ np.array([-0.54, -0.64, -0.54], 'f'))
        + 0.29 * np.maximum(0, n @ np.array([0.85, -0.46, 0.29], 'f'))
    )
    shade = c * lighting[:, None]
    ids, uv, depth = raster(W, H, q, f)
    hit = ids >= 0
    a, b, d = f[ids[hit]].T
    u, v = uv[hit].T
    color = shade[a] * (1 - u - v)[:, None] + shade[b] * u[:, None] + shade[d] * v[:, None]
    # Screen-space contact shadow on the actual occluded surface.
    ao = np.zeros_like(depth)
    for dx, dy in [(4, 0), (-4, 0), (0, 4), (0, -4), (10, 8), (-10, 8), (10, -8), (-10, -8)]:
        delta = depth - np.roll(depth, (dy, dx), (0, 1))
        ao += np.clip((delta - 3) * 0.07, 0, 1) * np.clip((89 - delta) * 0.02, 0, 1)
    img = np.full((H, W, 3), [198, 207, 213], np.uint8)
    cv2.ellipse(
        img, (int(W // 2 + xshift), int(H * 0.967)), (87, 7), 0, 0, 360, (163, 174, 184), -1, cv2.LINE_AA
    )
    img[hit] = np.clip(color * (1 - 0.059 * ao[hit, None]), 0, 255)
    for hp, hf, hc in hair:
        q = project(hp)
        verts = np.repeat(q, 2, axis=0)
        delta = np.gradient(q, axis=0)
        width = unit(np.c_[delta[:, 1], -delta[:, 0]]) * 0.53
        verts[::2, :2] -= width
        verts[1::2, :2] += width
        which, _, z = raster(W, H, verts, hf)
        take = z < depth
        factors = 0.88 + 0.23 * np.sin(which[take] * 0.13) + 0.14 * np.cos(z[take] * 0.16)
        img[take] = np.clip(hc * factors[:, None], 0, 255)
    return img


def movie(name):
    reset()
    r = load(name)
    cache = {}
    checks = []
    path = J / f'rom_{name}.mp4'
    proc = subprocess.Popen(
        [
            'ffmpeg',
            '-v',
            'error',
            '-y',
            '-f',
            'rawvideo',
            '-pix_fmt',
            'rgb24',
            '-s',
            f'{W}x{H}',
            '-r',
            str(FPS),
            '-i',
            '-',
            '-c:v',
            'libx264',
            '-threads',
            '2',
            '-crf',
            '16',
            '-preset',
            'veryfast',
            '-pix_fmt',
            'yuv420p',
            '-movflags',
            '+faststart',
            str(path),
        ],
        stdin=subprocess.PIPE,
    )
    strip = Image.new('RGB', (8 * 190, 3 * 338))
    for i in range(6 * FPS):
        t = i / FPS
        errors = exercise(r, t)
        checks.append(errors)
        img = preview(r, t, cache)
        proc.stdin.write(img.tobytes())
        if i % 3 == 0:
            j = i // 3
            strip.paste(
                Image.fromarray(img).resize((190, 338), Image.Resampling.LANCZOS), (j % 8 * 190, j // 8 * 338)
            )
        if i % 12 == 0:
            print(name, i, time.monotonic(), flush=True)
    proc.stdin.close()
    assert proc.wait() == 0
    strip.save(J / f'rom_{name}.jpg', quality=94)
    (J / f'rom_{name}.json').write_text(json.dumps(checks))


if __name__ == '__main__':
    for n in sys.argv[1:] or HEIGHT:
        movie(n)
