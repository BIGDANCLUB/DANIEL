"""DM-004. Keep the other carriageway and extend the left edge of DM-002."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'highway3d'))
import itertools

import road
from common import (
    Image,
    ImageDraw,
    ImageFont,
    S,
    V,
    Y,
    box,
    cyl,
    ell,
    export,
    json,
    mat,
    node,
    noise,
    np,
    panel,
    pi,
    pic,
    pose,
    quad,
    ry,
    rz,
    struct,
    surface,
    tube,
    unit,
)
from landscape import landscape

# Piecewise-linear stationing shared with the camera/traffic code via World.extras.
# Beam joints are on the same four-metre grid. Extra width includes the striped gore.
stations = np.arange(-96, 41, 4)


def ease(a):
    u = np.clip(a, 0, 1)
    return (3 - 2 * u) * u * u


widths = 8.4 * ease((-16 - stations) / 80) + 3.5 * ease((40 - stations) / 32)


def offset(z):
    return np.interp(z, stations, widths)


def save(name, extras, ao=0):
    tmp = HERE / '.tmp' / (name + '.glb')
    export(tmp, ao)
    data = tmp.read_bytes()
    end = 20 + int.from_bytes(data[12:16], 'little')
    desc = json.loads(data[20:end])
    desc['asset']['generator'] = 'DM-004 | merge3d, highway3d, town3d'
    desc['nodes'][0]['extras'] = extras
    for key in ['textures', 'images']:
        if not desc[key]:
            del desc[key]
    doc = json.dumps(desc, separators=(',', ':'), ensure_ascii=False).encode()
    doc += b' ' * (-len(doc) % 4)
    header = struct.pack('<4sIIII', b'glTF', 2, 20 + len(doc) + len(data) - end, len(doc), 0x4E4F534A)
    (HERE / 'out' / (name + '.glb')).write_bytes(header + doc + data[end:])
    tmp.unlink()
    S.reset()


def apron():
    road.pavement()
    # Preserve the opposing pavement, longitudinal wear and normals. Re-map a
    # second pair of wheel tracks independently of the shrinking shoulder line.
    key = ('Road', 'Asphalt')
    S.objects[key] = [item for item in S.objects[key] if item[0][:, 0].max() < -4.7]
    zs = np.r_[584, np.arange(216, -217, -2), -584]
    delta = offset(zs)
    gap = np.maximum(delta - 3.5, 0)
    lane = delta - gap

    def ribbon(xs, tex):
        x = np.column_stack([v + 0 * zs for v in xs])
        z = np.broadcast_to(zs[:, None], x.shape)
        u = np.column_stack([v + 0 * zs for v in tex])
        surface(
            'Asphalt',
            np.stack([x, x * 0, z], 2),
            np.stack([(u + 4.75) / 11.5, z / 40], 2),
            norm=Y,
            uv2=np.stack([x / 2.36, z / 2.36], 2),
        )

    with node('Road'):
        ribbon([-4.75, 3.36], [-4.75, 3.36])
        ribbon([3.36, 3.5 + gap], [3.62, 6.05])
        ribbon([3.5 + gap, 3.5 + delta], [-3.35, -3.35 + 0.91 * lane])
        ribbon([3.5 + delta, 6.75 + delta], [3.64, 6.75])
    # Move the shoulder repairs away from the changing lane boundary.
    for (group, material), chunks in S.objects.items():
        if group != 'Maintenance':
            continue
        for p, *_ in chunks:
            if p[:, 0].min() > 3.38:
                if material in ('Bead', 'Line stud'):
                    p[:, 0] += offset(p[:, 2].mean())
                else:
                    p[:, 0] += offset(p[:, 2])


def edge_furniture():
    road.barriers()
    landscape()
    for (group, material), chunks in S.objects.items():
        if group not in ('Rail', 'Verge0'):
            continue
        for i, (p, n, f, uv, c, uv2) in enumerate(chunks):
            # Shift entire trees rigidly. Interpolate long surfaces and the
            # folded W profile at their actual vertices. Transform normals by J^-T.
            z = p[:, 2]
            if material in ('Trunk', 'Summer foliage'):
                p[:, 0] += offset(z.mean())
                continue
            p[:, 0] += offset(z)
            normals = n.copy()
            normals[:, 2] -= normals[:, 0] * (offset(z + 0.01) - offset(z - 0.01)) / 0.02
            chunks[i] = (p, unit(normals), f, uv, c, uv2)


def paint():
    # Separate paint geometry so that the same line can end, split and taper.
    rng = np.random.default_rng(392)
    flakes = noise(rng, 512, 1024, 1.85) + 0.44 * noise(rng, 512, 1024, 6)
    w = np.where(flakes < -1.93, 104, 205 + 11 * flakes + rng.normal(0, 8, flakes.shape))
    mat(
        'Painted stripe',
        diff=pic('Thermoplastic', np.stack([w, w, w * 0.964], 2)),
        rough=0.79,
        nor='Chippings',
        strength=0.48,
        tile=2.36,
        ao=0,
        cast=False,
    )

    def strip(a, b, left, right, y=0.002):
        z = np.r_[b, stations[(stations > a) & (stations < b)][::-1], a]
        x = np.stack([left(z) + z * 0, right(z) + z * 0], 1)
        zz = np.broadcast_to(z[:, None], x.shape)
        surface('Painted stripe', np.stack([x, x * 0 + y, zz], 2), np.stack([x, zz], 2) / 2.36, norm=Y)

    def patch(pts, y=0.0025):
        v = V([(x, y, z) for x, z in pts])
        if np.cross(v[1] - v[0], v[3] - v[0])[1] < 0:
            v = v[::-1]
        quad('Painted stripe', *v, norm=Y, uv=v[:, [0, 2]] / 2.36)

    with node('EdgeLine'):
        strip(-584, 584, lambda z: 3.41 + offset(z), lambda z: 3.59 + offset(z))
    with node('Gore'):
        strip(-584, -16, lambda z: 3.41, lambda z: 3.59)
        strip(-584, -23.5, lambda z: offset(z) - 0.09, lambda z: offset(z) + 0.09, 0.0023)
        for z in np.arange(-62, -25, 2.45):
            # Diagonal hatching only inside the two approach lines.
            x = offset(z + 0.58) - 0.072
            a = z - 0.56 * (x - 3.58)
            patch([(3.58, a), (x, z), (x, z + 0.52), (3.58, a + 0.52)])
    with node('MergeDashes'):
        for z in range(-15, 22, 4):
            strip(z, z + 2.15, lambda z: 3.355, lambda z: 3.645)
    with node('Arrows'):
        # Bent stem followed by a broad swept head. -X is right for +Z traffic.
        for z in (-38, -23, -10, 3, 14, 21):
            x = 1.75 + offset(z) if z <= 8 else 3.5 + 0.5 * offset(z)
            scale = min(1, offset(z) * 0.336)
            for row in [
                [(0.23, -2.64), (0.62, -2.64), (0.62, -0.58), (0.23, -0.72)],
                [(0.23, -0.72), (0.62, -0.58), (-0.12, 1.19), (-0.51, 1.03)],
                [(-0.98, 2.72), (-0.79, 0.37), (-0.51, 1.03), (-0.12, 1.19)],
                [(-0.98, 2.72), (-0.12, 1.19), (0.65, 1.0), (0.01, 1.67)],
            ]:
                patch([(x + dx * scale, z + dz * scale) for dx, dz in row])


def boards():
    # Sign face and a drawn junction symbol. U increases toward the driver's right.
    sign = Image.new('RGB', (1536, 448), '#007557')
    draw = ImageDraw.Draw(sign)
    ink = '#f6fff8'
    draw.rounded_rectangle((13, 13, 1522, 434), radius=33, outline=ink, width=10)
    font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 250, index=0)
    draw.text((935, 203), '合流注意', ink, font=font, anchor='mm')
    draw.line([(276, 361), (276, 133)], fill=ink, width=39)
    draw.polygon([(209, 158), (276, 66), (343, 158)], fill=ink)
    draw.line([(128, 359), (128, 309), (276, 194)], fill=ink, width=39, joint='curve')
    mat('Guide', diff=pic('Merge', sign, 98), rough=0.49)
    draw.rectangle((61, 38, 1478, 410), fill='#007557')
    draw.text((768, 203), '車間注意', ink, font=font, anchor='mm')
    mat('Distance', diff=pic('Spacing', sign, 98), rough=0.49)
    mat('Yellow', 'ffb91b', 0.42, 0.14, em='ffc53a', glow=0.15)
    mat('Ink', '202324', 0.49)
    mat('Lamp', 'ebeddf', 0.35, 0.3)
    mat('Optics', 'c9d5d3', 0.21, 0.6)
    for z in (-117, -39, 24, 139):
        with node('Gantry' + str(z), (0, 0, z)):
            outer = 6.99 + offset(z)
            for x in [-4.75, outer]:
                cyl('Post', x, 3.9, 0, 0.148, 7.8, 16)
                cyl('Base', x, 0.3, 0, 0.187, 0.6, 16)
                for y in (6.15, 7.44):
                    cyl('Steel', x, y, 0, 0.177, 0.31, 16)
            for y in (6.15, 7.44):
                tube('Post', [(-4.75, y, 0), (outer, y, 0)], 0.095, 12)
            spans = np.linspace(-4.75, outer, round(outer + 5.75))
            for i, (a, b) in enumerate(itertools.pairwise(spans)):
                tube('Post', [(a, 6.15 if i % 2 else 7.44, 0), (b, 7.44 if i % 2 else 6.15, 0)], 0.046, 8)
            mid = 2.65 if z in (-39, 24) else 1.1
            box('Post', mid, 6.86, -0.248, 6.23, 1.84, 0.11, 0.03)
            with pose((mid, 6.86, -0.305), ry(pi)):
                panel('Distance' if z == 139 else 'Guide', 0, 0, 0.002, 6.18, 1.8)
            for dx in (-2.95, -1.57, 0, 1.57, 2.95):
                box('Steel', mid + dx, 6.86, -0.147, 0.08, 1.77, 0.1)
                for y in (6.15, 7.44):
                    box('Base', mid + dx, y, 0.05, 0.12, 0.23, 0.14, 0.01)
    # Reuse the DM-002 pole profile. These poles are beyond the shifted rail.
    with node('Lighting'):
        for z in range(-207, 208, 36):
            for k in (0, 1):
                x = -16.56 if k else 7.06 + offset(z)
                with pose((x, 0, z + 14 * k), ry(k * pi)):
                    cyl('Base', 0, 0.41, 0, 0.193, 0.82, 10)
                    tube(
                        'Post',
                        [
                            (0, 0.2, 0),
                            (0, 8.94, 0),
                            (-0.06, 9.31, 0),
                            (-0.25, 9.59, 0),
                            (-0.68, 9.78, 0),
                            (-1.34, 9.9, 0),
                            (-3.19, 10.17, 0),
                        ],
                        [0.136, 0.076, 0.073, 0.068, 0.064, 0.061, 0.05],
                        12,
                    )
                    with pose((-3.48, 10.17, 0), rz(-0.079)):
                        box('Post', 0, 0, 0, 1.01, 0.167, 0.471, 0.071)
                        box('Optics', -0.12, -0.083, 0, 0.62, 0.052, 0.382, 0.019)
                        for dx in (-0.26, -0.13, 0, 0.13):
                            box('Lamp', dx, -0.11, 0, 0.105, 0.01, 0.32)
    # Yellow diamond, and black-on-yellow chevrons following the taper.
    for name, places in [
        ('MainWarning', [(-4.75, -12, -0.2)]),
        ('MergeWarning', [(7.02 + offset(z), z, 0.16) for z in (-21, 6)]),
    ]:
        for x, z, angle in places:
            with node(name), pose((x, 0, z), ry(angle)):
                cyl('Post', 0, 1.63, 0, 0.063, 3.26, 12)
                with pose((0, 2.82, -0.115), rz(pi / 4)):
                    box('Steel', 0, 0, 0, 1.23, 1.23, 0.071, 0.032)
                    box('Ink', 0, 0, -0.04, 1.191, 1.191, 0.016)
                    box('Yellow', 0, 0, -0.051, 1.114, 1.114, 0.012)
                box('Ink', -0.092, 2.82, -0.18, 0.111, 0.968, 0.018)
                with pose((0.088, 2.782, -0.182), rz(0.82)):
                    box('Ink', 0, 0, 0, 0.115, 0.461, 0.016)
                box('Ink', 0.242, 2.529, -0.18, 0.115, 0.256, 0.018)
    with node('Chevrons'):
        for z in (13, 19, 25, 31, 37):
            with pose((6.93 + offset(z), 0, z), ry(0.37)):
                cyl('Post', 0, 0.844, 0, 0.053, 1.69, 12)
                box('Steel', 0, 1.61, -0.08, 0.55, 0.83, 0.045, 0.019)
                box('Yellow', 0, 1.61, -0.11, 0.528, 0.804, 0.021)
                for side in (-1, 1):
                    with pose((0, 1.61 + side * 0.14, -0.13), rz(-side * 0.79)):
                        box('Ink', 0, 0, 0, 0.156, 0.47, 0.014)


def island():
    # A narrow island and a rounded divider end split the incoming ramp from the main line.
    with node('Island'):
        z = np.r_[-64, np.arange(-68, -217, -4), -584]
        x = np.stack([z * 0 + 5.09, offset(z) - 1.38], 1)
        zz = np.broadcast_to(z[:, None], x.shape)
        surface('Grass', np.stack([x, x * 0 + 0.093, zz], 2), np.stack([x, zz], 2) / 3.79)
        for col in range(2):
            for a, b in itertools.pairwise(z[:39]):
                xx = (lambda d: 5.08) if not col else (lambda d: offset(d) - 1.38)
                with pose(((xx(a) + xx(b)) / 2, 0, (a + b) / 2), ry(np.arctan2(xx(a) - xx(b), a - b))):
                    length = np.hypot(xx(a) - xx(b), a - b)
                    box('Cast concrete', 0, 0.057, 0, 0.24, 0.113, length + 0.001)
                    box('Galvanised', 0, 0.565, 0, 0.099, 0.321, length + 0.001)
                    cyl('Post', 0, 0.416, 0, 0.063, 0.773, 9)
        mid = (5.08 + offset(-64) - 1.38) / 2
        box('Cast concrete', mid, 0.06, -64, 2 * (mid - 5.08) + 0.22, 0.12, 0.2)
        for i in range(3):
            x = mid + 0.747 * (i - 1)
            cyl('Yellow', x, 0.48, -63.69, 0.361, 0.94, 20, b=0.04)
            for y in (0.37, 0.69):
                cyl('Ink', x, y, -63.69, 0.363, 0.156, 20)


def driver():
    """Window-distance insert. Front seat, hip height ~0.58, steering wheel z=0.56."""
    mat('Shirt', '727d8f', 0.93)
    mat('Hair', '292424', 0.88)
    mat('Skin', 'c78865', 0.88)
    mat('Belt', '272932', 0.84)
    with node('Seated'):
        ell('Shirt', 0, 0.79, 0.089, 0.179, 0.263, 0.121)
        ell('Shirt', 0, 0.924, 0.074, 0.218, 0.113, 0.129)
        cyl('Skin', 0, 1.047, 0.066, 0.063, 0.162, 11)
        ell('Skin', 0, 1.169, 0.1, 0.094, 0.126, 0.109)
        ell('Skin', 0, 1.149, 0.198, 0.019, 0.028, 0.018, 8, 5)
        ell('Hair', 0, 1.198, 0.071, 0.105, 0.13, 0.112)
        ell('Hair', 0, 1.244, 0.133, 0.094, 0.067, 0.083)
        for s in [-1, 1]:
            ell('Skin', 0.094 * s, 1.152, 0.08, 0.019, 0.035, 0.021, 8, 5)
            ell('Hair', 0.041 * s, 1.179, 0.198, 0.016, 0.005, 0.005, 8, 5)
            tube(
                'Shirt',
                [(s * 0.165, 0.927, 0.07), (s * 0.211, 0.887, 0.132), (s * 0.217, 0.782, 0.252)],
                [0.079, 0.068, 0.051],
                10,
            )
            tube(
                'Skin',
                [(s * 0.217, 0.79, 0.238), (s * 0.214, 0.766, 0.297), (s * 0.158, 0.865, 0.504)],
                [0.046, 0.043, 0.032],
                10,
            )
            ell('Skin', s * 0.148, 0.881, 0.534, 0.042, 0.049, 0.065, 9, 6)
        tube(
            'Belt',
            [
                (-0.211, 1.036, -0.091),
                (-0.161, 1.008, 0.101),
                (-0.062, 0.951, 0.202),
                (0.066, 0.797, 0.207),
                (0.18, 0.588, 0.179),
            ],
            0.022,
            6,
        )
    save('driver', {'wheel': [0, 0.814, 0.557], 'role': 'background'}, 16)


def triangle():
    """Freestanding reflector. The painted face looks back along -Z."""
    mat('Rubber', '231f22', 0.71)
    mat('Metal', 'adaeb1', 0.38, 0.66)
    mat('Edge', '850912', 0.28, 0.11)
    mat('Prism', 'ed0620', 0.23, 0.14, coat=0.6, em='ff0618', glow=0.32)
    mat('Inner', 'ff4314', 0.49, em='ff1c05', glow=0.82)
    with node('Base'):
        box('Rubber', 0, 0.036, 0, 0.469, 0.055, 0.077, 0.009)
        box('Metal', 0, 0.063, 0.013, 0.434, 0.013, 0.03, 0.002)
        for s in (-1, 1):
            with pose((0.161 * s, 0, 0), ry(0.32 * s)):
                box('Metal', 0, 0.012, 0, 0.022, 0.014, 0.374, 0.003)
                for end in (-1, 1):
                    box('Rubber', 0, 0.011, 0.181 * end, 0.034, 0.022, 0.046, 0.004)
    with node('Reflector'):
        center = V([0, 0.223, 0])
        corners = V([[-0.279, 0.063, 0], [0.279, 0.063, 0], [0, 0.546, 0]])
        for a, b in zip(corners, np.roll(corners, 1, axis=0)):

            def pt(p, factor, z):
                return center + factor * (p - center) + V([0, 0, z])

            for m, r0, r1, z in [
                ('Edge', 1, 0.53, -0.009),
                ('Prism', 0.977, 0.735, -0.012),
                ('Inner', 0.724, 0.549, -0.011),
            ]:
                quad(m, pt(a, r0, z), pt(b, r0, z), pt(b, r1, z), pt(a, r1, z))
            quad('Edge', pt(a, 0.53, 0.009), pt(b, 0.53, 0.009), pt(b, 1, 0.009), pt(a, 1, 0.009))
            for x, y, r in [(a, b, 1), (b, a, 0.53)]:
                quad('Edge', pt(x, r, -0.009), pt(x, r, 0.009), pt(y, r, 0.009), pt(y, r, -0.009))
            tube('Metal', [pt(a, 0.851, -0.015), pt(a, 0.851, 0.011)], 0.006, 12)
            for i in range(1, 27):
                q = a + (b - a) * (i / 27)
                tube('Prism', [pt(q, 0.769, -0.012), pt(q, 0.948, -0.012)], 0.00088, 4)
    save('triangle', {'face': '-Z', 'size': [0.558, 0.546, 0.42]}, 16)


if __name__ == '__main__':
    (HERE / '.tmp').mkdir(exist_ok=True)
    (HERE / 'out').mkdir(exist_ok=True)
    apron()
    paint()
    edge_furniture()
    boards()
    island()
    save(
        'merge',
        {
            'length': 432,
            'laneX': [1.75, -1.75],
            'auxX': 5.25,
            'shoulderX': 5.05,
            'railX': 6.45,
            'grassX': 8.15,
            'goreEnd': -16,
            'taper': [8, 40],
            'dashes': [-15, 23.15],
            'offset': list(zip(stations.tolist(), widths.tolist())),
        },
    )
    driver()
    triangle()
