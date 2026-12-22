"""Character collection and deform rig. No runtime add-ons required."""
from studio import *

def rig(w):
    col=bpy.data.collections.new(w.name)
    bpy.context.scene.collection.children.link(col)
    objects=list(bpy.context.scene.objects)
    data=bpy.data.armatures.new(w.name)
    root=bpy.data.objects.new(w.name,data)
    root['actor']=w.name
    col.objects.link(root)
    data.display_type='OCTAHEDRAL'
    bpy.context.view_layer.objects.active=root
    root.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb=data.edit_bones
    for k in bones:
        b=eb.new(k)
        b.head=joint(w.v,k)*.01
        b.tail=joint(w.v,k,'tail')*.01
        b.roll=bones[k].get('roll',0)
    for k,d in bones.items():
        if d['parent']:
            b=eb[k]
            b.parent=eb[d['parent'][10:]]
            if (b.head-b.parent.tail).length<.0005:b.use_connect=True
    for k,p in w.pivots.items():
        b=eb.new(k)
        b.head=p*.01
        b.tail=(p+[0,-2.15,0])*.01
        b.parent=eb['Head']
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update()
    for ob in objects:
        ob['part']=ob.name
        for c in list(ob.users_collection):c.objects.unlink(ob)
        col.objects.link(ob)
        if ob.type=='CURVES':
            rest=ob.matrix_world.copy()
            ob.parent=root;ob.parent_type='BONE'
            ob.parent_bone='Head'
            ob.matrix_world=rest
        elif ob.type=='MESH':
            ob.parent=root
            if len(ob.vertex_groups)==1 and ob.name!='Flow controls':
                k=ob.vertex_groups[0].name
                if k in data.bones:
                    rest=ob.matrix_world.copy()
                    ob.parent_type='BONE';ob.parent_bone=k
                    ob.matrix_world=rest
                    continue
            a=ob.modifiers.new('Skeleton','ARMATURE')
            a.object=root
            a.use_deform_preserve_volume=True
            ob.modifiers.move(len(ob.modifiers)-1,0)
    bpy.context.view_layer.update()
    w.rig=root
    return root

def export(w):
    # Keep textures local to the .blend, including the two generated atlases.
    bpy.ops.file.pack_all()
    counts=sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type=='MESH')
    print('ASSET',w.name,len(bpy.context.scene.objects),counts,flush=True)
    w.rig['base_faces']=counts
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            s=area.spaces.active
            s.region_3d.view_distance=3.2
            s.region_3d.view_location=(0,0,.96)
            s.region_3d.view_rotation=(.707107,.707107,0,0)
            s.region_3d.view_perspective='ORTHO'
            s.shading.color_type='MATERIAL'
            s.overlay.show_overlays=False
    cam=studio()
    view(cam,HEIGHT[w.name]*.005,HEIGHT[w.name]*.01+.2)
    s=bpy.context.scene
    s.render.resolution_x=880;s.render.resolution_y=1280
    s.cycles.samples=6
    s.render.filepath='//'+w.name+'-frame.jpg'
    temp=OUT/('.'+w.name+'.build.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True,relative_remap=True)
    import subprocess
    subprocess.run(['mv','-f',str(temp),str(OUT/(w.name+'.blend'))],check=True)
