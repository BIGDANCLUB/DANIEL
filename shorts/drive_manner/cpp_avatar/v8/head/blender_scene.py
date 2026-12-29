"""Create the editable, metre-scale quad source in head.blend with bpy 5.1."""
import sys,os
sys.dont_write_bytecode=True
from mesh import *
import export,expression,paint
import json
from collections import Counter,defaultdict
from mathutils import Vector,Quaternion
import bpy

def zup(p):
    return np.asarray(p)[...,[0,2,1]]*(1,-1,1)

def collection(parent,name):
    child=bpy.data.collections.new(name)
    parent.children.link(child)
    return child

def bones(scene):
    rigdata=bpy.data.armatures.new('v7 rest hierarchy')
    rig=bpy.data.objects.new('Minase',rigdata)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    rigdata.display_type='STICK'
    rig.show_in_front=False
    bpy.ops.object.mode_set(mode='EDIT')
    for i,bone in enumerate(export.BONES):
        ob=rigdata.edit_bones.new(bone['name'])
        ob.head=zup(export.POS[i])
        # Parallel local axes and independent joint positions retain the VRM bind transforms.
        ob.tail=ob.head+Vector((0,.018 if i<6 else .009,0))
        ob.roll=0.
        parent=export.PARENTS[i]
        if parent is not None:ob.parent=rigdata.edit_bones[export.BONES[parent]['name']]
        ob.use_connect=False
    bpy.ops.object.mode_set(mode='OBJECT')
    for k in expression.KEYS+['seatDrape']:
        if not any(k in p.shapes for p in PARTS):continue
        rig[k]=0.
        rig.id_properties_ui(k).update(min=0.,max=1.,default=0.,description='Morph  /  '+k)
    return rig

def material(name,images):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    graph=mat.node_tree
    surface=graph.nodes.get('Principled BSDF')
    mat.diffuse_color=(*export.linear(name),1.)
    surface.inputs['Base Color'].default_value=mat.diffuse_color
    surface.inputs['Metallic'].default_value=.82 if name=='Metal' else 0.
    surface.inputs['Roughness'].default_value=.22 if name in ('Metal','Gem') else .68
    if name in images:
        sampler=graph.nodes.new('ShaderNodeTexImage')
        sampler.location=(-380,340)
        graph.nodes.active=sampler
        sampler.image=bpy.data.images.load(str(images[name]),check_existing=True)
        sampler.image.pack()
        sampler.image.filepath='//textures/'+images[name].name
        sampler.extension='EXTEND'
        coords=graph.nodes.new('ShaderNodeUVMap')
        coords.uv_map='UVMap'
        coords.location=(-870,290)
        # The GLB and the editable UV layer both keep V = 0 at the root.
        uv=graph.nodes.new('ShaderNodeMapping')
        uv.location=(-660,300)
        uv.inputs['Location'].default_value[1]=1.
        uv.inputs['Scale'].default_value[1]=-1.
        graph.links.new(coords.outputs[0],uv.inputs[0])
        graph.links.new(uv.outputs[0],sampler.inputs[0])
        graph.links.new(sampler.outputs['Color'],surface.inputs['Base Color'])
    return mat

def create_part(source,parent,rig,mat):
    P=world(source.p)
    data=bpy.data.meshes.new(source.name)
    data.from_pydata(zup(P).tolist(),[],source.f)
    data.update()
    assert len(data.polygons)==len(source.f)
    ob=bpy.data.objects.new(source.name,data)
    parent.objects.link(ob)
    data.materials.append(mat)
    uv=data.uv_layers.new(name='UVMap',do_init=False)
    uv.data.foreach_set('uv',np.concatenate(source.charts).astype('f').reshape(-1))
    attr=data.color_attributes.new(name='COLOR_0',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.column_stack([source.colors,np.ones(len(P))]).astype('f').reshape(-1))
    if not source.name.startswith('Sapphire'):
        data.polygons.foreach_set('use_smooth',np.ones(len(data.polygons),dtype=bool))
        tri,_=export.flatten([source])
        normal=export.softened(export.batch(source),P,tri)
        data.normals_split_custom_set_from_vertices(zup(normal).tolist())
    groups=defaultdict(list)
    for i,ws in enumerate(export.weights(source)):
        for j,w in ws:
            if w>0:groups[(j,round(w,7))].append(i)
    vg={}
    for (j,w),ids in groups.items():
        if j not in vg:vg[j]=ob.vertex_groups.new(name=export.BONES[j]['name'])
        vg[j].add(ids,w,'REPLACE')
    if source.shapes:
        ob.shape_key_add(name='Basis',from_mix=False)
        for k,q in source.shapes.items():
            sk=ob.shape_key_add(name=k,from_mix=False)
            sk.data.foreach_set('co',zup(world(q)).astype('f').ravel())
            driver=sk.driver_add('value').driver
            driver.type='AVERAGE'
            v=driver.variables.new()
            v.name='weight'
            v.type='SINGLE_PROP'
            v.targets[0].id=rig
            v.targets[0].data_path='["'+k+'"]'
    arm=ob.modifiers.new('Skin','ARMATURE')
    arm.object=rig
    ob.parent=rig
    return ob

def summarize(scene):
    totals=defaultdict(Counter)
    skin={}
    for ob in scene.objects:
        if ob.type!='MESH':continue
        m=ob.data
        # Count connected mesh islands, even if a future build joins objects for editing.
        ids=list(range(len(m.vertices)))
        def root(x):
            while ids[x]!=x:
                ids[x]=ids[ids[x]]
                x=ids[x]
            return x
        for e in m.edges:
            a,b=e.vertices
            ids[root(a)]=root(b)
        parts=len(set(root(i) for i in range(len(ids))))
        count=Counter(p.loop_total for p in m.polygons)
        assert set(count)<={3,4},(ob.name,count)
        assert len(m.uv_layers) and m.color_attributes.get('COLOR_0')
        if m.materials[0].name=='FaceSkin':skin[ob.name]=count[4]
        totals[m.materials[0].name].update(parts=parts,quads=count[4],triangles=count[3],triangulated=2*count[4]+count[3])
    count=skin['Face']+skin['Neck']
    return dict(total=sum(totals.values(),Counter()),materials=totals,skin_quads=skin,
                face_and_neck=count,face_and_neck_relative_to_S1=round(count/8030,4))

def save(images):
    assert bpy.app.version[:2]==(5,1),bpy.app.version
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    scene.name='Minase • v8 '+('B' if SOFT else 'A')
    scene.unit_settings.system='METRIC'
    scene.render.threads_mode='FIXED'
    scene.render.threads=1
    scene.view_settings.view_transform='Standard'
    rig=bones(scene)
    mats={n:material(n,images) for n in dict.fromkeys(m.mat for m in PARTS)}
    lib={}
    for m in PARTS:
        label=export.batch(m)
        if label not in lib:lib[label]=collection(scene.collection,label)
        create_part(m,lib[label],rig,mats[m.mat])
    bpy.context.view_layer.update()
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.shading.type='MATERIAL'
                space.overlay.show_overlays=False
                space.clip_start=.001
                reg=space.region_3d
                reg.view_distance=.42
                reg.view_location=(0,-.013,1.511)
                reg.view_rotation=Quaternion((.70710678,.70710678,0,0))
                reg.view_perspective='ORTHO'
    tmp=HERE/'.build.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,check_existing=False)
    # Count from the saved file, and verify that all animation controls survived serialization.
    bpy.ops.wm.open_mainfile(filepath=str(tmp),load_ui=False)
    saved=bpy.context.scene
    arm=saved.objects['Minase']
    assert len(arm.data.bones)==len(export.BONES)
    assert set(expression.KEYS+['seatDrape'])<=set(arm.keys())
    for i,b in enumerate(export.BONES):
        bone=arm.data.bones[b['name']]
        assert np.allclose(bone.head_local,zup(export.POS[i]),atol=2.e-7),b
    for name in images:
        assert bpy.data.images[images[name].name].packed_file,name
    # Check every driver in a single dependency-graph update on the reopened file.
    for i,key in enumerate(expression.KEYS+['seatDrape']):
        arm[key]=(i+1.)/31.
    arm.update_tag()
    bpy.context.view_layer.update()
    controlled=0
    for ob in saved.objects:
        if ob.type!='MESH' or not ob.data.shape_keys:continue
        for key in list(ob.data.shape_keys.key_blocks)[1:]:
            assert abs(key.value-arm[key.name])<1.e-6,(ob.name,key.name,key.value,arm[key.name])
            controlled+=1
    assert controlled==sum(len(m.shapes) for m in PARTS)
    print('Validated drivers',controlled,'on reopened scene')
    for key in expression.KEYS+['seatDrape']:arm[key]=0.
    arm.update_tag()
    bpy.context.view_layer.update()
    info=summarize(saved)
    expected=json.loads(report('counts').read_text())
    assert info==expected,(info,expected)
    info.update(blender=bpy.app.version_string,source=MODEL.name+'.blend')
    report('counts').write_text(json.dumps(info,indent=2)+'\n')
    tmp.replace(MODEL.with_suffix('.blend'))
    print('Blender',bpy.app.version_string,info['total'])
