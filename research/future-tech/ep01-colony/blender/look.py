"""Scene materials and camera-space typography for Blender 5.3."""

from functools import lru_cache
import os
import re
from pathlib import Path
import bpy
from mathutils import Vector as V


def composite(scene):
    scene.render.compositor_device = 'CPU'
    tree = bpy.data.node_groups.new('Optical bloom', 'CompositorNodeTree')
    tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    source = tree.nodes.new('CompositorNodeRLayers')
    glow = tree.nodes.new('CompositorNodeGlare')
    glow.inputs['Type'].default_value = 'Fog Glow'
    glow.inputs['Threshold'].default_value = 3.5
    glow.inputs['Strength'].default_value = 0.32
    glow.inputs['Size'].default_value = 0.45
    output = tree.nodes.new('NodeGroupOutput')
    source.location.x, output.location.x = -300, 300
    tree.links.new(source.outputs['Image'], glow.inputs[0])
    tree.links.new(glow.outputs[0], output.inputs[0])
    scene.compositing_node_group = tree


def finish(scene, mats, planets):
    composite(scene)
    bpy.data.lights['Solar key'].energy = 7.5
    bpy.data.lights['Solar key'].angle = 0.006
    bpy.data.lights['Blue limb'].energy = 0.59
    for mat in mats:
        if not mat.node_tree:
            continue
        t = mat.node_tree
        bs = t.nodes.get('Principled BSDF')
        for n in t.nodes:
            if n.type == 'EMISSION' and abs(n.inputs[0].default_value[0] - 0.23) < 0.001:
                n.inputs[0].default_value = (0.55, 0.685, 0.82, 1)
        if not bs or not mat.name.startswith(
            ('Ablative', 'Aluminum', 'Pale ceramic', 'Graphite', 'Oxidised', 'Mare')
        ):
            continue
        brick = t.nodes.new('ShaderNodeTexBrick')
        brick.inputs['Scale'].default_value = 1.7
        brick.inputs['Mortar Size'].default_value = 0.009
        brick.inputs['Mortar Smooth'].default_value = 0.65
        t.links.new(t.nodes.new('ShaderNodeTexCoord').outputs['Object'], brick.inputs[0])
        bump = t.nodes.new('ShaderNodeBump')
        bump.inputs['Distance'].default_value = 0.002
        bump.inputs['Strength'].default_value = 0.42
        bump.invert = True
        t.links.new(brick.outputs['Fac'], bump.inputs['Height'])
        if bs.inputs['Normal'].is_linked:
            t.links.new(bs.inputs['Normal'].links[0].from_socket, bump.inputs['Normal'])
        t.links.new(bump.outputs[0], bs.inputs['Normal'])
    for body in planets:
        t = mats[body.name].node_tree
        bs = t.nodes.get('Principled BSDF')
        for folder in [Path(__file__).parent / 'assets', Path(__file__).parents[1] / 'assets']:
            path = folder / (body.name.lower() + '.jpg')
            if path.is_file():
                tex = t.nodes.new('ShaderNodeTexImage')
                tex.image = bpy.data.images.load(str(path))
                t.links.new(tex.outputs[0], bs.inputs[0])
                break
        if body.name == 'Moon':
            vc = t.nodes.new('ShaderNodeTexVoronoi')
            vc.inputs['Scale'].default_value = 41
            ramp = t.nodes.new('ShaderNodeValToRGB')
            r = ramp.color_ramp
            r.elements[0].position, r.elements[1].position = 0.09, 0.17
            r.elements.new(0.24).color = (0.43, 0.43, 0.43, 1)
            t.links.new(vc.outputs[0], ramp.inputs[0])
            bump = t.nodes.new('ShaderNodeBump')
            bump.inputs['Distance'].default_value = 0.045
            t.links.new(ramp.outputs[0], bump.inputs['Height'])
            t.links.new(bump.outputs[0], bs.inputs['Normal'])
        else:
            for n in t.nodes:
                if n.type == 'TEX_NOISE':
                    n.inputs['Detail'].default_value = 10
                    if n.inputs['Scale'].default_value > 6:
                        n.inputs['Distortion'].default_value = 1.1
                if n.type == 'LAYER_WEIGHT':
                    n.inputs['Blend'].default_value = 0.32


@lru_cache
def fonts():
    roots = [Path(os.environ.get('COLONY_FONT', '')), Path('/root/.fonts/NotoSansJP.ttf')]
    roots += sorted(
        p
        for p in Path('/usr/share/fonts').rglob('NotoSans*CJK*')
        if p.suffix.lower() in {'.otf', '.ttc', '.ttf'}
    )
    return [p for p in roots if os.access(p, os.R_OK) and p.is_file()]


def label_cards(shot, cam, make_object, surface, Mesh):
    if not shot.labels:
        return
    font = None
    for path in fonts():
        try:
            font = bpy.data.fonts.load(str(path))
            break
        except RuntimeError:
            continue
    if not font:
        print('WARNING: no Japanese font; ASCII labels only', flush=True)
    white = surface('Type white', (0.95, 0.98, 1), 2.7)
    orange = surface('Type orange', (1, 0.265, 0.019), 2.6)
    cyan = surface('Keyline', (0.04, 0.71, 1), 2)
    backing = surface('Smoked glass', (0.002, 0.006, 0.012), 1)
    t = backing.node_tree
    mix = t.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = 0.86
    t.links.new(t.nodes.new('ShaderNodeBsdfTransparent').outputs[0], mix.inputs[1])
    t.links.new(t.nodes.get('Emission').outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], t.nodes.get('Material Output').inputs[0])

    def screen(o, depth):
        o.parent = cam
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        o.location.z = -depth
        return depth * 36 / cam.data.lens / 640

    # Work in a 640 x 360 gate. Keep text faces in front of the backing
    # and measure actual glyph bounds, including the font's baseline.
    depth = (
        0.003
        if shot.animation in ('stand', 'ball', 'run', 'axis', 'fly', 'recycle', 'sealed', 'monitor')
        else 0.029
        if shot.scene == 'city'
        else 0.5
    )
    cards = []
    for i, caption in enumerate(shot.labels):
        data = bpy.data.curves.new('Annotation', 'FONT')
        if font:
            data.font = font
        else:
            caption = re.sub('[^a-zA-Z0-9 ./%]', '', caption).strip() or shot.animation.upper()
        data.body = caption
        data.resolution_u = 5
        data.materials.append(white)
        data.materials.append(orange)
        for j, ch in enumerate(caption):
            if ch.isdecimal() or (ch in './' and j and caption[j - 1].isdecimal()):
                data.body_format[j].material_index = 1
        obj = make_object(caption, data)
        cards.append((obj, screen(obj, depth)))
    bpy.context.view_layer.update()
    for i, (obj, unit) in enumerate(cards):
        low, high = V(obj.bound_box[0]), V(obj.bound_box[6])
        size = high - low
        scale = min(18 / max(0.01, size.y), 262 / max(0.01, size.x))
        w = size.x * scale + 29
        x = (294 - w * 0.5) if i or len(cards) == 1 else (-294 + w * 0.5)
        y = 136 if len(cards) == 1 else -84
        obj.scale = (unit * scale,) * 3
        obj.location.x = unit * (x + 2 - scale * (low.x + high.x) * 0.5)
        obj.location.y = unit * (y - scale * (low.y + high.y) * 0.5)
        b = Mesh()
        for m, left, right in [(backing, x - w / 2 + 3, x + w / 2), (cyan, x - w / 2, x - w / 2 + 3)]:
            b.panel(m, (left, y - 18, 0), (right, y - 18, 0), (right, y + 18, 0), (left, y + 18, 0))
        plate = b.make('Caption backing')
        plate.scale = (screen(plate, depth * 1.04),) * 3
