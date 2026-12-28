"""細かい車を、並べて使える重さにする。 fleet.py 元.glb 先.glb 目標の三角形数。外側は細かく、車内は粗く。"""
import bpy, sys, os
src, out, goal = sys.argv[1], sys.argv[2], int(sys.argv[3]); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
IN = {'Hide', 'Fascia', 'Thread', 'Plinth', 'Liner', 'Ruby', 'Piano', 'Ribbon', 'Well', 'Machine', 'Rose', 'Leather', 'Twill', 'Piping', 'Stitch', 'Clip', 'Gauge', 'Needle', 'LCD', 'Dim', 'Notches', 'Barrel'}
TINY = {'Thread', 'Stitch', 'Piping', 'Rose', 'Needle', 'LCD', 'Notches', 'Dim', 'Clip'}
objs = [o for o in bpy.data.objects if o.type == 'MESH']
for o in objs:      # 素材ごとに分ける
    bpy.ops.object.select_all(action='DESELECT'); o.data = o.data.copy(); o.select_set(True); bpy.context.view_layer.objects.active = o
    if len(o.data.materials) > 1: bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT')
tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); parts = [o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.polygons)]; name = lambda o: (o.active_material.name if o.active_material else '').split('.')[0]; tot = {}
for o in parts: tot[name(o)] = tot.get(name(o), 0) + tri(o)
print(sorted(tot.items(), key=lambda x: -x[1])[:30]); inside = sum(v for k, v in tot.items() if k in IN); outer = sum(tot.values()) - inside; r1 = min(1, goal * .84 / outer); r2 = min(1, goal * .16 / max(1, inside))
for o in parts:
    m = name(o)
    if m in TINY: bpy.data.objects.remove(o); continue
    r = r2 if m in IN else max(r1, .55) if m in ('Body', 'Paint', 'Roof') and tot[m] < goal * .5 else r1
    if r < .97 and tri(o) > 60:
        bpy.context.view_layer.objects.active = o; w = o.modifiers.new('W', 'WELD'); w.merge_threshold = 1e-5; d = o.modifiers.new('D', 'DECIMATE'); d.ratio = r; d.use_collapse_triangulate = True
        for q in ('W', 'D'): bpy.ops.object.modifier_apply(modifier=q)
        for p in o.data.polygons: p.use_smooth = True
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=.65)
for i in bpy.data.images:
    if max(i.size) > 1024: k = 1024 / max(i.size); i.scale(int(i.size[0] * k), int(i.size[1] * k))
print('三角形', sum(tri(o) for o in bpy.data.objects if o.type == 'MESH')); bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_extras=True, export_image_format='AUTO', export_apply=True); print(out, os.path.getsize(out) // 1024, 'KB')
