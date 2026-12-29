"""Build editable quad meshes with their actual materials, weights and shape keys."""
import sys
from mesh import *
from export import channel, groups, linear, rgb, rough
sys.path.insert(0,str(ROOT/'.work/b51'))
import bpy
from mathutils import Quaternion
if bpy.app.version[:2]!=(5,1):
    raise RuntimeError("Use bpy 5.1.x. See README.md for the local .work/b51 installation.")

def xyz(p):
    x,y,z=np.array(p,dtype=float)*.001
    return x,-z,y

def armature(collection):
    data=bpy.data.armatures.new('Minase')
    data.display_type='STICK'
    obj=bpy.data.objects.new('Minase',data)
    collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for i,b in enumerate(bones):
        joint=data.edit_bones.new(names[i])
        joint.head=xyz(J[i])
        children=b.get('children',[])
        if children:
            target=children[1] if i in (9,33) else children[0]
            d=J[target]-J[i]
        elif i==5:d=[0,146,0]
        else:
            d=unit(J[i]-J[parent[i]])*(17 if i<54 else 12)
        joint.tail=xyz(J[i]+d)
        joint.roll=0.
        if parent[i]>=0:joint.parent=data.edit_bones[names[parent[i]]]
    bpy.ops.object.mode_set(mode='OBJECT')
    obj.select_set(False)
    obj.show_in_front=False
    assert len(data.bones)==len(bones)
    for b in obj.pose.bones:b.rotation_mode='QUATERNION'
    return obj

def material(name,sources):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.diffuse_color=(*linear(rgb(name)),1)
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=rough[name]
    bs.inputs['Metallic'].default_value=float(name=='Metal')
    def node(kind,x,y):
        n=mat.node_tree.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        return n
    link=mat.node_tree.links.new
    for i,(kind,path) in enumerate(sources.items()):
        img=bpy.data.images.load(str(path),check_existing=True)
        if kind!='color':img.colorspace_settings.name='Non-Color'
        if not img.packed_file:img.pack()
        im=node('TexImage',-780,340-335*i)
        im.image=img
        source=im.outputs['Color']
        if kind=='color':
            link(source,bs.inputs['Base Color'])
        elif kind=='normal':
            nm=node('NormalMap',-385,25)
            link(source,nm.inputs['Color']);link(nm.outputs['Normal'],bs.inputs['Normal'])
        else:
            split=node('SeparateColor',-385,-365)
            link(source,split.inputs['Color']);link(split.outputs['Green'],bs.inputs['Roughness'])
    return mat

def make_mesh(group,mat,ps,m,rig,col):
    geo=bpy.data.meshes.new(group+' - '+mat)
    obj=bpy.data.objects.new(geo.name,geo)
    col.objects.link(obj)
    P=[];F=[];UV=[];C=[];W=[];slices=[]
    keys=sorted(set(k for p in ps for k in p.morph))
    for p in ps:
        offset=len(P)
        slices.append([p.name,offset,len(p.p),len(F),len(p.f)])
        P.extend(map(xyz,p.p)); W.extend(p.w)
        F.extend([i+offset for i in f] for f in p.f)
        UV.extend(p.uv)
        C.extend(channel(p))
    geo.from_pydata(P,[],F)
    assert not geo.validate(),geo.name
    geo.update()
    geo.materials.append(m)
    geo.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=bool))
    uv=geo.uv_layers.new(name='UVMap',do_init=False)
    uv.data.foreach_set('uv',np.array([t for f in UV for t in f],np.float32).ravel())
    color=geo.color_attributes.new(name='COLOR_0',type='FLOAT_COLOR',domain='POINT')
    color.data.foreach_set('color',np.asarray(C,np.float32).ravel())
    obj['section']=group
    obj['islands']=json.dumps(slices,ensure_ascii=False)
    # Keep semantic units selectable in Edit Mode using the part_id attribute.
    attr=geo.attributes.new('part_id','INT','FACE')
    attr.data.foreach_set('value',np.repeat(np.arange(1,len(ps)+1),[len(p.f) for p in ps]).astype('i4'))
    vg={b:obj.vertex_groups.new(name=names[b]) for b in sorted({i for w in W for i in w})}
    for v,w in enumerate(W):
        for i,factor in w.items():vg[i].add([v],factor,'REPLACE')
    if keys:
        obj.shape_key_add(name='Basis',from_mix=False)
        for name in keys:
            points=np.array(P,dtype=float)
            for p,(_,start,*_) in zip(ps,slices):
                for v,d in p.morph.get(name,{}).items():points[start+v]+=xyz(d)
            key=obj.shape_key_add(name=name,from_mix=False)
            key.data.foreach_set('co',points.astype('f4').ravel())
            key.value=0
    mod=obj.modifiers.new('Minase','ARMATURE')
    mod.object=rig
    mod.use_deform_preserve_volume=False
    obj.parent=rig
    geo.update()
    if any(p.tile in ('arm','Bodice / rib knit','Collar / stand') for p in ps):
        normals=[(float(x),-float(z),float(y)) for p in ps for x,y,z in p.bind_normals(np.asarray(p.p))]
        geo.normals_split_custom_set_from_vertices(normals)
    return obj

def measure(geo):
    roots=list(range(len(geo.vertices)))
    def root(i):
        while roots[i]!=i:
            roots[i]=roots[roots[i]];i=roots[i]
        return i
    for e in geo.edges:
        a,b=e.vertices
        roots[root(a)]=root(b)
    polys=Counter(f.loop_total for f in geo.polygons)
    assert all(n in (3,4) for n in polys),polys
    return Counter(parts=len({root(i) for i in range(len(roots))}),quads=polys[4],triangles=polys[3],
                   triangulated=polys[4]*2+polys[3])

def counts():
    objects=sorted((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:o.name)
    total=Counter()
    mats=defaultdict(Counter);sections=defaultdict(Counter)
    used=set();keys=set()
    for obj in objects:
        geo=obj.data
        actual=measure(geo)
        assert actual['parts']==len(json.loads(obj['islands'])),obj.name
        total.update(actual)
        mats[geo.materials[0].name].update(actual)
        sections[obj['section']].update(actual)
        used.update(v.name for v in obj.vertex_groups)
        if geo.shape_keys:keys.update(k.name for k in list(geo.shape_keys.key_blocks)[1:])
        assert len(geo.uv_layers)==1 and geo.color_attributes.get('COLOR_0')
        for v in geo.vertices:
            assert 1<=len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<1e-5
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    assert set(names)==set(rig.data.bones.keys())
    for i,n in enumerate(names):
        b=rig.data.bones[n]
        assert np.linalg.norm(np.array(b.head_local)-xyz(J[i]))<1e-6
        assert (b.parent.name if b.parent else None)==(names[parent[i]] if i else None)
        assert abs(rig.pose.bones[n].rotation_quaternion.w-1)<1e-7
    return {'total':total,'materials':mats,'groups':sections,'source':'body.blend','bpy':bpy.app.version_string,
            'meshObjects':len(objects),'bones':len(rig.data.bones),'weightedBones':len(used),'shapeKeys':sorted(keys),
            'packedImages':sum(bool(i.packed_file) for i in bpy.data.images)}

def write_blend(tex):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.view_settings.view_transform='Standard'
    col=bpy.data.collections.new('Minase v8 | Body')
    scene.collection.children.link(col)
    rig=armature(col)
    materials={mat:material(mat,maps) for mat,maps in tex.items()}
    for (g,m),ps in groups().items():make_mesh(g,m,ps,materials[m],rig,col)
    for area in bpy.context.screen.areas:
        if area.type!='VIEW_3D':continue
        space=area.spaces.active
        space.shading.color_type='TEXTURE'
        space.shading.light='STUDIO'
        space.overlay.show_overlays=False
        rv=space.region_3d
        rv.view_perspective='ORTHO';rv.view_rotation=Quaternion((1,0,0),pi/2)
        rv.view_distance=2.15;rv.view_location=(0,0,.701)
    bpy.context.view_layer.objects.active=None
    bpy.context.view_layer.update()
    path=ROOT/'body.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    report=counts()
    (OUT/'counts.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print('Reopened',path.name,'in',report['bpy'],dict(report['total']))
