"""Film sets photographed through wide, level lenses."""

from stage import bpy, pi, lamp, cam, panorama
from shots import road, blaze
from set_bus import coach, coach_detail
from home import foyer
from crash import light_street


def environment(name):
    if name == "road":
        road("wreck")
        panorama(city=True)
        light_street("wreck")
        for o in bpy.context.scene.objects:
            if (o.type == "EMPTY" and o.location.x < 0) or (
                o.type == "MESH"
                and (
                    o.location.x < -5
                    or (5 < o.location.x < 10 and -8 < o.location.y < 15 and o.location.z < 1)
                )
            ):
                o.hide_render = True
                for child in o.children:
                    child.hide_render = True
        bus = coach()
        coach_detail(bus)
        bus.location.z = 1.36
        bus.rotation_euler.y = -pi / 2
        for o in bus.children:
            if o.type == "FONT":
                o.hide_render = True
        lamp((-6, -8, 5), 1300, "a9d5ff", 5, (0, -4, 1))
        for j, (x, y, z, w, h) in enumerate(
            [
                (-0.97, -1.4, 1.96, 4.53, 5.6),
                (-1.35, 1.1, 2.07, 4.8, 6.35),
                (-1.86, 4, 1.74, 4.2, 6.99),
                (-3.76, 4.32, 0.13, 3.51, 4.9),
                (-3.8, 2.0, 0.2, 2.12, 2.58),
            ]
        ):
            first = set(bpy.context.scene.objects)
            blaze((x, y, z), w, h, -0.89, seed=j + 3, jets=True)(3.73)
            if j >= 3:
                for ob in set(bpy.context.scene.objects) - first:
                    if ob.type == "MESH" and ob.location.z > 1:
                        ob.hide_render = True
        cam((-9.31, -13.82, 7.55), (-1.7, -1.62, 0.45), 38, shake=0)
        bpy.context.scene.view_settings.exposure = -1.12
        return 1440, 1440, 12
    foyer()
    if name == "door":
        lamp((2.99, -1.15, 1.99), 39, "ff9d45", 0.39)
        lamp((2.99, 1.15, 1.99), 39, "ff9d45", 0.39)
        cam((-1.03, -1.63, 1.33), (3.38, 0.47, 1.68), 46, shake=0)
        return 1440, 1440, 10
    assert name == "garden"
    lamp((0.86, 1.72, 1.84), 21, "ffad47", 0.39)
    cam((-1.34, -3.27, 1.37), (-0.23, 1.7, 1.67), 24, shake=0)
    return 2048, 1152, 10
