"""Static inspection copy of the meshes. The animated rig lives in dog.py."""

from math import pi

import bpy
import numpy as np
from dog import dog, pose
from house import House, build
from look import WORK, Scene, vec
from mathutils import Vector
from yard import bowl, yard


def snapshot(name, source):
    v, f, m = source.arrays()
    data = bpy.data.meshes.new(name)
    data.vertices.add(len(v))
    data.vertices.foreach_set("co", v[:, :3].copy().ravel())
    data.loops.add(3 * len(f))
    data.loops.foreach_set("vertex_index", f[:, :3].copy().ravel())
    data.polygons.add(len(f))
    data.polygons.foreach_set("loop_start", np.arange(len(f), dtype=np.int32) * 3)
    data.update()
    data.validate()
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    palette = np.vstack([m[:, :3], m[:, 6:9]])
    for i, color in enumerate(palette):
        paint = bpy.data.materials.new(f"{name} {i:03d}")
        paint.diffuse_color = (*((color.clip(0, 255) / 255) ** 2.2), 1)
        data.materials.append(paint)
    ids = f[:, 3] + (v[f[:, :3], 6].mean(1) > 0).astype(np.int32) * len(m)
    data.polygons.foreach_set("material_index", ids)
    data.polygons.foreach_set("use_smooth", np.ones(len(ids), bool))
    data.normals_split_custom_set_from_vertices(v[:, 3:6].tolist())
    data.update()
    return ob


def save():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = 30
    scene.display.shading.color_type = "MATERIAL"
    scene.unit_settings.system = "METRIC"
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.shading.color_type = "MATERIAL"
            view.overlay.show_overlays = False
            view.region_3d.view_location = Vector((0, -0.86, 0.42))
            view.region_3d.view_distance = 3.55
            view.region_3d.view_rotation = Vector((-0.52, 1, -0.51)).to_track_quat(
                "-Z", "Y"
            )
    sc = Scene()
    yard(sc)
    snapshot("Garden", sc)
    sc = Scene()
    p = vec(0.04, -1.29, 0)
    build(sc, House(), p)
    snapshot("Kennel", sc)
    sc = Scene()
    bowl(sc, p + [0.50, -0.238, 0], 1.17)
    snapshot("Bowl", sc)
    sc = Scene()
    dog(sc, pose("sit"), p + [-0.31, -0.26, 0], pi + 0.19, h=0.0031)
    snapshot("Corgi", sc)
    bpy.ops.object.camera_add(location=(2.33, -5.94, 1.861))
    cam = bpy.context.object
    cam.rotation_euler = (
        (Vector((0.04, -0.94, 0.266)) - cam.location)
        .to_track_quat("-Z", "Y")
        .to_euler()
    )
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2.71 * 16 / 9
    scene.camera = cam
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.view_settings.view_transform = "Standard"
    bpy.context.preferences.filepaths.save_version = 0
    path = str(WORK / "garden.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    bpy.ops.wm.open_mainfile(filepath=path)
    assert all(
        len(bpy.data.objects[n].data.polygons) > 0
        for n in ["Garden", "Kennel", "Bowl", "Corgi"]
    )


if __name__ == "__main__":
    save()
