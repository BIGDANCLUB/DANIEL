"""Articulation detail plates made with the packed production materials."""

from joint_tests import *


def samples(name='mike', groups=()):
    s = reset()
    r = load(name)
    cam = studio()
    s.render.threads = 4
    s.cycles.max_bounces = 1
    s.render.use_persistent_data = True
    s.cycles_curves.subdivisions = 0
    elbow = r.data.bones['LeftForeArm'].head_local
    wrist = r.data.bones['LeftHand'].head_local
    shoulder = r.data.bones['LeftArm'].head_local
    hand = r.data.bones['LeftHandMiddle1'].head_local
    scale = r.data.bones['LeftArm'].length / 0.275
    tiles = {}
    for group, cases in [
        ('elbow', [(a, t) for a in (0, 45, 90, 135) for t in (-80, 0, 80)]),
        ('shoulder', [(1, 0, 0), (0, -1, 0), (0, 0, 1), (-0.65, -0.76, -0.1)]),
        ('knee', [90, 130]),
        ('hands', HANDS),
        ('wrist', [-80, 80]),
    ]:
        images = []
        for i, c in enumerate(cases):
            neutral(r)
            if group == 'wrist':
                flex(r, 'RightForeArm', 135, c)
                hand_pose(r, 'Right', 'relax')
                update()
                center = r.pose.bones['RightHand'].head
                view(cam, center.z, 0.33 * scale, 61, x=center.x, y=center.y, pitch=15)
                tag = f'R   135°    {c:+}°'
            elif group == 'hands':
                hand_pose(r, 'Left', c)
                center = wrist.lerp(hand, 0.91)
                view(
                    cam,
                    center.z,
                    0.303 * r.data.bones['LeftHand'].length / 0.107,
                    -53 if c not in ('grip', 'fist') else 38,
                    x=center.x,
                    y=center.y,
                    pitch=17,
                )
                tag = c.upper()
            elif group == 'elbow':
                if name != 'mike' and i not in (7, 11):
                    continue
                flex(r, 'LeftForeArm', *c)
                view(cam, elbow.z, 0.48 * scale, -65, x=elbow.x, y=elbow.y - 0.05, pitch=17)
                tag = f'{c[0]}°    {c[1]:+}°'
            elif group == 'shoulder':
                aim_arm(r, 'Left', c)
                view(cam, shoulder.z - 0.015, 0.72 * scale, -22, x=shoulder.x - 0.036, y=-0.04, pitch=7)
                tag = ['SIDE', 'FRONT', 'UP', 'ACROSS'][i]
            else:
                flex(r, 'LeftUpLeg', c)
                flex(r, 'LeftLeg', c)
                update()
                center = r.pose.bones['LeftLeg'].head.lerp(r.pose.bones['LeftUpLeg'].head, 0.4)
                view(cam, center.z, 0.96 * scale, -56, x=center.x, y=center.y, pitch=10)
                tag = f'KNEE / HIP    {c}°'
            path = TMP / f'joint_{name}_{group}_{i}.jpg'
            if not groups or group in groups:
                update()
                render(path, 368, 368, 3)
            images.append((path, tag))
            tiles[group, i] = (path, tag)
        if name == 'mike' and (not groups or group in groups):
            if group == 'elbow':
                tile(images[:6], 3, J / 'elbow_1.jpg', 368, 368)
                images = images[6:]
            tile(images, 3 if group in ('hands', 'elbow') else 2, J / (group + '.jpg'), 368, 368)
    order = (
        [('elbow', 7), ('elbow', 11), ('knee', 0), ('knee', 1)]
        + [('shoulder', j) for j in range(4)]
        + [('hands', j) for j in range(6)]
        + [('wrist', 0), ('wrist', 1)]
    )
    if not all(tiles[a][0].exists() for a in order):
        return
    w = 368
    panel = Image.new('RGB', (4 * w, 4 * (w + 36) + 54), '#17232e')
    draw = ImageDraw.Draw(panel)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 19)
    draw.text((16, 13), f'{name.upper()}     /     RANGE OF MOTION', font=font, fill='#76e6db')
    for j, k in enumerate(order):
        path, tag = tiles[k]
        x = j % 4 * w
        y = 54 + j // 4 * (w + 36)
        panel.paste(Image.open(path), (x, y))
        draw.text(
            (x + 10, y + w + 5), ('ELBOW    ' if k[0] == 'elbow' else '') + tag, font=font, fill='white'
        )
    panel.save(J / f'check_{name}.jpg', quality=95, subsampling=0)


if __name__ == '__main__':
    for arg in sys.argv[1:] or HEIGHT:
        name, *groups = arg.split(',')
        samples(name, groups)
