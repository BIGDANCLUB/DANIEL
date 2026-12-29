"""Editable 5.1 source. Preserve the v7 rest hierarchy used by head/blender_scene.py."""
import numpy as np
from collections import defaultdict,Counter
import bpy
from mathutils import Quaternion,Vector

def zup(p):
    return np.asarray(p)[...,[0,2,1]]*(1,-1,1)

def armature(B,root):
    bones=bpy.data.armatures.new('Minase v7')
    rig=bpy.data.objects.new('Minase',bones)
    root.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bones.display_type='STICK'
    bpy.ops.object.mode_set(mode='EDIT')
    for i,item in enumerate(B.BONES):
        ob=bones.edit_bones.new(item['name'])
        ob.head=zup(B.POS[i])
        ob.tail=ob.head+Vector((0,.018 if i<6 else .009,0))
        ob.roll=0.
        if i in B.PARENTS:ob.parent=bones.edit_bones[B.BONES[B.PARENTS[i]]['name']]
        ob.use_connect=False
    bpy.ops.object.mode_set(mode='OBJECT')
    rig['seatDrape']=0.
    rig.id_properties_ui('seatDrape').update(min=0.,max=1.,default=0.)
    return rig

def material(name,img):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    tree=mat.node_tree
    shader=tree.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value=.65
    mat.diffuse_color=(.019,.015,.026,1.)
    uv=tree.nodes.new('ShaderNodeUVMap')
    uv.uv_map='UVMap'
    uv.location=(-1060,180)
    flip=tree.nodes.new('ShaderNodeMapping')
    flip.location=(-840,180)
    # V=0 at the root in the GLB and the editable charts.
    flip.inputs['Location'].default_value[1]=1.
    flip.inputs['Scale'].default_value[1]=-1.
    sample=tree.nodes.new('ShaderNodeTexImage')
    sample.location=(-590,180)
    sample.image=img
    sample.extension='EXTEND'
    tree.links.new(uv.outputs[0],flip.inputs[0])
    tree.links.new(flip.outputs[0],sample.inputs[0])
    tint=tree.nodes.new('ShaderNodeMixRGB')
    tint.blend_type='MULTIPLY'
    tint.location=(-240,200)
    tint.inputs[0].default_value=1
    tint.inputs[2].default_value=(.68,.67,.77,1.) if name=='HairInner' else (1.,1.,1.,1.)
    tree.links.new(sample.outputs['Color'],tint.inputs[1])
    tree.links.new(tint.outputs[0],shader.inputs['Base Color'])
    tree.nodes.active=sample
    return mat

def create(B,m,group,mat,rig):
    P=B.world(m.p.reshape(-1,3))
    mesh=bpy.data.meshes.new(m.name)
    faces=m.faces()
    mesh.from_pydata(zup(P).tolist(),[],faces.tolist())
    mesh.update()
    ob=bpy.data.objects.new(m.name,mesh)
    group.objects.link(ob)
    mesh.materials.append(mat)
    uv=mesh.uv_layers.new(name='UVMap',do_init=False)
    uv.data.foreach_set('uv',m.uv.reshape(-1,2)[faces].astype('f').ravel())
    attr=mesh.color_attributes.new(name='COLOR_0',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.column_stack((m.col.reshape(-1,3),np.ones(len(P)))).astype('f').ravel())
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    mesh.normals_split_custom_set_from_vertices(zup(m.n.reshape(-1,3)*(1,-1,1)).tolist())
    idx,ws=B.weights(P)
    joint={}
    bins=defaultdict(list)
    for (i,k) in np.argwhere(ws>0):
        bins[idx[i,k],float(ws[i,k])].append(int(i))
    for (j,w),ids in bins.items():
        if j not in joint:joint[j]=ob.vertex_groups.new(name=B.BONES[j]['name'])
        joint[j].add(ids,w,'REPLACE')
    delta=B.seated(P)
    if delta.any():
        ob.shape_key_add(name='Basis',from_mix=False)
        sk=ob.shape_key_add(name='seatDrape',from_mix=False)
        sk.data.foreach_set('co',zup(P+delta).astype('f').ravel())
        driver=sk.driver_add('value').driver
        driver.type='AVERAGE'
        v=driver.variables.new()
        v.type='SINGLE_PROP'
        v.name='weight'
        v.targets[0].id=rig
        v.targets[0].data_path='["seatDrape"]'
    ob.modifiers.new('Skin','ARMATURE').object=rig
    ob.parent=rig

def inspect(B,stats,img):
    rig=bpy.context.scene.objects['Minase']
    assert len(rig.data.bones)==len(B.BONES)
    for k,i in B.BI.items():
        b=rig.data.bones[k]
        assert np.allclose(b.head_local,zup(B.POS[i]),atol=2e-7),k
        assert np.allclose(b.matrix_local.to_3x3(),np.eye(3),atol=2e-7),k
    assert bpy.data.images[img].packed_file
    rig['seatDrape']=.652
    rig.update_tag()
    bpy.context.view_layer.update()
    measured=defaultdict(Counter)
    morphs=0
    for obj in bpy.context.scene.objects:
        if obj.type!='MESH':continue
        data=obj.data
        assert data.uv_layers.get('UVMap') and data.color_attributes.get('COLOR_0')
        assert obj.modifiers['Skin'].object==rig
        ids=list(range(len(data.vertices)))
        def root(i):
            while ids[i]!=i:
                ids[i]=ids[ids[i]]
                i=ids[i]
            return i
        for edge in data.edges:
            i,j=edge.vertices
            ids[root(i)]=root(j)
        c=Counter(p.loop_total for p in data.polygons)
        assert set(c)=={4},(obj.name,c)
        parts=len(set(root(i) for i in range(len(ids))))
        measured[data.materials[0].name].update(parts=parts,quads=c[4],triangles=0,triangulated=c[4]*2)
        if data.shape_keys:
            assert abs(data.shape_keys.key_blocks['seatDrape'].value-.652)<1.e-6
            morphs+=1
    assert morphs>0
    assert dict(measured)==stats['materials']
    stats.update(blender=bpy.app.version_string,source='hair.blend',bones=len(rig.data.bones),seatDrape=morphs)
    rig['seatDrape']=0.
    rig.update_tag()
    bpy.context.view_layer.update()

def scene(B,tex,stats):
    assert bpy.app.version[:2]==(5,1)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene
    s.name='Minase • Hair'
    s.unit_settings.system='METRIC'
    s.render.threads_mode='FIXED'
    s.render.threads=1
    s.view_settings.view_transform='Standard'
    root=s.collection
    rig=armature(B,root)
    tex_path=B.HERE/'.Hair.png'
    tex_path.write_bytes(tex)
    try:
        img=bpy.data.images.load(str(tex_path))
        img.name='Hair.png'
        img.pack()
        img.filepath='//Hair.png'
    finally:
        tex_path.unlink()
    mats={n:material(n,img) for n in stats['materials']}
    groups={}
    for m in B.PARTS.values():
        k=B.batch(m)
        if k not in groups:
            groups[k]=bpy.data.collections.new(k)
            root.children.link(groups[k])
        create(B,m,groups[k],mats[m.mat],rig)
    bpy.context.view_layer.update()
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.shading.type='MATERIAL'
                space.overlay.show_overlays=False
                space.clip_start=.001
                view=space.region_3d
                view.view_distance=.82
                view.view_location=(0,0,1.332)
                view.view_rotation=Quaternion((.70710678,.70710678,0,0))
                view.view_perspective='ORTHO'
    tmp=B.HERE/'.hair.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,check_existing=False)
    bpy.ops.wm.open_mainfile(filepath=str(tmp),load_ui=False)
    inspect(B,stats,'Hair.png')
    tmp.replace(B.HERE/'hair.blend')
    print('Reopened hair.blend',stats)

