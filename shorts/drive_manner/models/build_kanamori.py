"""Build Kanamori. Run beside build_minase.py with Blender's bpy 5.3.
Front is -Y, +X is the actor's left. Heights in the profiles increase
downwards, on the same 1226-unit drawing grid as Minase.
"""

import argparse
import sys
from math import cos, exp, pi, radians, sin, sqrt
from pathlib import Path
from time import perf_counter

import bpy
import numpy as np
from mathutils import Quaternion, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_minase as base  # noqa: E402
from build_minase import (  # noqa: E402
    TAU, bindings, color, ease, groups, loft, mats, orb, paint, pose_sides,
    rows, seam, signpow, spline, tube, xyz,
)

ART = HERE.parent / "art" / "kanamori3d"
WORK = HERE.parent / ".work" / "kanamori"
HEIGHT = 1.84
UNIT = HEIGHT / 1226
MODEL = HERE / "kanamori.blend"


def layer(name, bone):
    base.section, base.binding = name, bone


def setup():
    base.UNIT = UNIT
    base.WORK = WORK
    base.init()
    for old, new in [("Winter coat", "Snakeskin"), ("Skirt", "Shirt"), ("Boots and tights", "Slacks and shoes")]:
        groups[new] = col = groups.pop(old)
        col.name = new
    for row in [
        ("Skin","ffc399","f4af83","ce815e","793f36"),
        ("Ear","e59670","cb7758","a55640"),
        ("Ruby","c93646","a82537","701c2c","421523"),
        ("Rever","ed4955","c73046","891d34","4a1826"),
        ("Merlot","73182b","531329","370f1d"),
        ("Onyx","303039","22222b","16151d","100e15"),
        ("Satin","45444d","2e2c36","1c1a23","0d0c12"),
        ("Worsted","444350","343340","22212d","151420"),
        ("Calfskin","302d37","211e28","100f18","0a080d"),
        ("Gleam","74717d","53505a","35323d"),
        ("Auburn","a94021","802816","4c1b19","341518"),
        ("Copper","c95627","983016","611b12","3d1914"),
        ("Roots","54251e","421c1a","281619","221116"),
        ("Beard","48221b","32191a","211217","1c1014"),
        ("Gold","ffe28a","e5a033","9d521a","753813"),
        ("Bronze","be7921","a15b19","74360e"),
        ("Dial","24304a","182339","0f1323"),
        ("Ink","15121b"), ("Seam","461023"),("Hem","242030"),
        ("Hairline","371416"), ("Honey","f99149"), ("Shine","fffae0"),
        ("Thread","e8595d"), ("Crease","b46b50"),
    ]:
        paint(*row)
    for m in ("Ruby","Rever"):
        scales(m)


def scales(name):
    """Intersecting arcs on the rest garment. Bend with the cloth during poses."""
    tree = mats[name].node_tree
    link = tree.links.new
    def node(kind,x,y):
        n=tree.nodes.new("ShaderNode"+kind)
        n.location=(x,y)
        return n

    def calc(op,a,b,x,y):
        n=node("Math",x,y)
        n.operation=op
        for inp,v in zip(n.inputs,[a,b]):
            if isinstance(v, (int,float)):
                inp.default_value=v
            else:
                link(v,inp)
        return n.outputs[0]

    uv=node("Attribute",-1520,-540)
    uv.attribute_name="Scales"
    sep=node("SeparateXYZ",-1300,-540)
    link(uv.outputs["Vector"],sep.inputs[0])
    u,v,_=sep.outputs
    wave=calc("COSINE",u,0,-1100,-500)
    arc=calc("COSINE",v,0,-1100,-700)
    pattern=calc("ADD",wave,arc,-910,-500)
    edges=calc("ABSOLUTE",pattern,0,-730,-500)
    # Dark edges, a fine reflected rim, two tones inside the scales.
    r=node("ValToRGB",-485,-520)
    link(calc("MULTIPLY",edges,0.5,-740,-720),r.inputs[0])
    cr=r.color_ramp
    cr.elements[0].color=color("792f52")
    cr.elements[1].color=color("e7bcc2")
    for p,c in [(0.048,"b67783"),(0.086,"fffefd"),(0.21,"f6eeef"),(0.7,"f6dddd")]:
        cr.elements.new(p).color=color(c)
    noise=node("TexNoise",-960,-1020)
    link(uv.outputs["Vector"],noise.inputs[0])
    noise.inputs["Scale"].default_value=0.077
    noise.inputs["Detail"].default_value=2
    n=node("ValToRGB",-670,-1040)
    link(noise.outputs["Fac"],n.inputs[0])
    n.color_ramp.elements[0].position=.385
    n.color_ramp.elements[0].color=color("993648")
    n.color_ramp.elements[1].position=.49
    emit=next(n for n in tree.nodes if n.type=="EMISSION")
    src=emit.inputs[0].links[0].from_socket
    for i,factor in enumerate([n,r]):
        mix=node("MixRGB",400+i*200,-410)
        mix.blend_type="MULTIPLY"
        mix.inputs[0].default_value=1
        link(src,mix.inputs[1])
        link(factor.outputs[0],mix.inputs[2])
        src=mix.outputs[0]
    link(src,emit.inputs[0])
    emit.location=(840,0)
    next(n for n in tree.nodes if n.type=="OUTPUT_MATERIAL").location=(1040,0)


def tailor():
    for ob in groups["Snakeskin"].objects:
        if ob.data.materials[0].name not in ("Ruby","Rever"):
            continue
        attr=ob.data.attributes.new("Scales","FLOAT_VECTOR","POINT")
        for v in ob.data.vertices:
            x,y,z=v.co/UNIT
            h=1238-z
            if bindings[ob].startswith("arm"):
                u,vv=x, y+.55*(h-260)
                depth=h
            else:
                u,vv=x+.51*y,h
                depth=y
            attr.data[v.index].vector=(u*.51,vv*.78,depth*.41)


def hands(arm):
    # Preserve the original hand topology and the full curl at Grip=1.
    mats["Porcelain"]=mats["Skin"]
    base.hands()
    for s,side in pose_sides:
        hand=arm.pose.bones["Hand"+side]
        hand["Point"]=0.
        hand.id_properties_ui("Point").update(min=0.,max=1.,description="Keep index finger extended during Grip")
    base.grips(arm)
    for ob in groups["Hands"].objects:
        side=bindings[ob][-2:]
        s=1 if side==".L" else -1
        keys=ob.data.shape_keys
        if ob.name.startswith(("Digit 0","Nail"+side)) and (not ob.name.startswith("Nail") or ob.name.endswith(side)):
            d=keys.animation_data.drivers[0].driver
            d.variables[0].name="curl"
            var=d.variables.new()
            var.name="point"
            var.type="SINGLE_PROP"
            var.targets[0].id=arm
            var.targets[0].data_path=arm.pose.bones["Hand"+side].path_from_id('["Point"]')
            d.type="SCRIPTED"
            d.expression="curl*(1-point)"
        for verts in [ob.data.vertices]+([key.data for key in keys.key_blocks] if keys else []):
            for v in verts:
                x,y,z=v.co/UNIT
                v.co=xyz((s*(454+(s*x-421)*1.09),y*1.23,267+(1238-z-266)*1.25))
    for s,side in pose_sides:
        layer("Hands","Forearm"+side)
        tube("Wrist"+side,[(s*x,0,267,r) for x,r in [(407,21),(434,20),(451,18),(466,17)]],1,"Skin",18,2,.79,(0,1,0))


def watch():
    layer("Jewelry","Forearm.L")
    for i in range(18):
        t=TAU*i/18
        for offset,hw,r,mat in [(0,5.9,23,"Gold"),(-9,3.4,22,"Bronze"),(9,3.4,22,"Bronze")]:
            a,b=t-.163,t+.163
            grid=[[(440+x+offset,rad*sin(u),267-.83*rad*cos(u))
                   for u,rad in [(a,r-4),(a,r),(b,r),(b,r-4)]] for x in (-hw,hw)]
            rows("Link",grid,mat,smooth=False)
    loft("Case",[(237,15,15,0,440),(240,18,18,0,440),(248,17,17,0,440),(251,14,14,0,440)],"Gold",32,1)
    loft("Midnight dial",[(236.7,14.4,14.4,0,440),(238,14.5,14.5,0,440)],"Dial",32,1)
    seam("Bezel",[(440+15*cos(t),15*sin(t),237) for t in np.linspace(0,TAU,33)],"Shine",.7,1)
    for i in range(12):
        seam("Index",[(440+r*cos(i*pi/6),r*sin(i*pi/6),236) for r in (10,13)],"Gold",.8,1)
    seam("Hands",[(434,-6,236),(440,0,236),(450,-5,236)],"Shine",.75,1)
    orb("Crown",(459,0,243),(2,3,3),"Gold",8,4)


# Width and depth stations measured from the front and side drawings.
skull=spline([
    (40,5,0,13),(48,35,-28,51),(65,54,-54,67),(84,63,-64,73),
    (102,65,-69,77),(116,65,-68,75),(126,64,-67,73),(135,63,-68,71),
    (141,62,-69,68),(146,61,-69,64),(153,60,-70,59),(161,59,-71,53),
    (171,57,-70,44),(180,54,-69,31),(187,48,-70,11),
    (194,36,-70,-16),(200,21,-68,-42),(203,6,-62,-52)
],3).T


def cheek(x,h):
    hh,w,f,b=skull
    w,f,b=[np.interp(h,hh,a) for a in (w,f,b)]
    p=2.55 if h<180 else 2.55-(h-180)*.017
    d=max(0,1-(abs(x)/w)**p)**(1/p)
    nose=(16*exp(-((h-141)/6)**2)+8*exp(-((h-133)/13)**2))*exp(-(x/9)**2)
    return (b+f-(b-f)*d)/2-nose-1.8*exp(-((h-164)/7)**2-(x/19)**2)


def head(arm):
    layer("Face","Head")
    grid=[]
    for h,w,f,b in skull.T:
        ring=[]
        for t in np.arange(88)*TAU/88:
            x=w*sin(t)
            y=cheek(x,h) if cos(t)>=0 else (f+b-(b-f)*cos(t))/2
            ring.append((x,y,h))
        grid.append(ring)
    ob=rows("Kanamori • face",grid,"Skin")
    normals=[]
    for vert in ob.data.vertices:
        x,y,z=vert.co/UNIT
        h=1238-z
        w=np.interp(h,skull[0],skull[1])
        ideal=Vector((x/w,-sqrt(max(0,1-(x/w)**2)),(127-h)/104)).normalized()
        normals.append(vert.normal.lerp(ideal,.69*ease(-y,18,47)*ease(h,78,109)*ease(h,203,184)).normalized())
    ob.data.normals_split_custom_set_from_vertices(normals)
    expressions(ob,arm)
    for s,side in pose_sides:
        orb("Ear"+side,(s*62,0,155),(11,14,21),"Skin",14,10)
        orb("Concha"+side,(s*69,-5,155),(3.7,7.5,12),"Ear")
        tube("Helix"+side,[(s*x,y,h,r) for x,y,h,r in [
            (67,-10,164,1),(69,-12,148,2),(71,-4,141,2),(72,5,148,2),(71,3,157,.6)]],1,"Skin")
        seam("Smile line",[(s*x,cheek(x,h)-.36,h) for x,h in [(32,149),(37,155),(36,161)]],"Crease",.48)
    layer("Face","neck")
    loft("Neck",[(148,42,41,12),(181,45,47,9),(211,46,49,6),(239,52,62,-1),(266,69,70,-7)],"Skin",32)
    layer("Hair","Head")
    for i in range(-10,11):
        x=i*2.1
        h=186+abs(i)*.93+sin(i*7)*2
        end=206-abs(i)*.75
        tube("Chin tuft",[(x*.95,cheek(x*.95,h),h,.17),(x,cheek(x,195)-.7,195,2.1),
                           (x*.89,cheek(x*.89,min(end-3,201))-2,end-3,2.5),(x*.74,-58,end,.22)],
             1,"Beard" if i%4 else "Roots",6,2)
    for i in range(-2,3):
        tube("Soul patch",[(i*2,cheek(i*2,179)-.6,179,1.45),(i*1.5,cheek(i*1.5,182)-.8,182,1.25),
                           (i,cheek(i,188)-1,188,.1)],1,"Beard",5,2)
    glasses()


def control(socket,arm,index):
    d=socket.driver_add("default_value").driver
    var=d.variables.new()
    var.name="mood"
    var.type="SINGLE_PROP"
    var.targets[0].id=arm
    var.targets[0].data_path='pose.bones["Head"]["Expression"]'
    d.expression=f"mood == {index}"


def expressions(ob,arm):
    """Three packed decals share an anchor for the nose and a switch on Head."""
    head=arm.pose.bones["Head"]
    head["Expression"]=0
    head.id_properties_ui("Expression").update(min=0,max=2,description="0 Smirk / 1 Shock / 2 Downcast")
    mat=mats["Skin"].copy()
    mat.name="Kanamori | Expression"
    ob.data.materials[0]=mat
    tree=mat.node_tree
    link=tree.links.new
    def add(typ,x,y):
        node=tree.nodes.new("ShaderNode"+typ)
        node.location=(x,y)
        return node

    emit=next(n for n in tree.nodes if n.type=="EMISSION")
    skin=emit.inputs[0].links[0].from_socket
    masks=ob.data.attributes.new("Whites","FLOAT_VECTOR","POINT")
    read=add("Attribute",-200,-500)
    read.attribute_name="Whites"
    sep=add("SeparateXYZ",0,-450)
    link(read.outputs["Vector"],sep.inputs[0])
    # Coordinates below refer to an 850-square proof of each decal.
    names=("face","surprise","sad")
    for j,name in enumerate(names):
        uv=ob.data.uv_layers.new(name=name)
        for loop in ob.data.loops:
            i=loop.vertex_index
            x,y,z=ob.data.vertices[i].co/UNIT
            h=1238-z
            u=425+x/.124
            t=np.interp(h,[80,120,143,176,186],
                        [[-40,331,493,760,850],[-25,328,493,803,870],[-20,384,493,745,850]][j])
            # Project only the front, clipping off the back of the head.
            uv.data[loop.index].uv=(max(.002,min(.998,u/850)),1-max(.002,min(.998,t/850))) if y<-22 else (0,0)
        # Vary the base from skin to white inside the eye and teeth outlines.
        for i,v in enumerate(ob.data.vertices):
            x,y,z=v.co/UNIT
            h=1238-z
            if y>-25:continue
            a=abs(x)
            if j==1:
                eye=((a-22)/16)**2+((h-120)/12.8)**2
                mouth=(x/17)**2+((h-163)/13)**2
            elif j==0:
                eye=((a-23)/15.5)**4+((h-121+.076*(a-23))/3.65)**2
                mouth=(x/24)**4+((h-163+.20*x)/10.5)**2
            else:
                eye=((a-23)/14.2)**4+((h-121.3)/3.8)**2
                mouth=4
            ob.data.attributes["Whites"].data[i].vector[j]=ease(min(eye,mouth),1.6,.52)
        height=-350-j*410
        coords=add("UVMap",225,height-160)
        coords.uv_map=name
        img=add("TexImage",426,height-100)
        img.image=bpy.data.images.load(str(ART/(name+".png")))
        img.image.pack()
        img.extension="EXTEND"
        link(coords.outputs[0],img.inputs[0])
        whites=add("MixRGB",480,height+90)
        link(sep.outputs[j],whites.inputs[0])
        link(skin,whites.inputs[1])
        whites.inputs[2].default_value=(1,1,1,1)
        ink=add("MixRGB",790,height)
        ink.blend_type="MULTIPLY"
        ink.inputs[0].default_value=1
        link(whites.outputs[0],ink.inputs[1])
        link(img.outputs[0],ink.inputs[2])
        if not j:
            result=ink.outputs[0]
        else:
            switch=add("MixRGB",850+j*230,height+180)
            control(switch.inputs[0],arm,j)
            link(result,switch.inputs[1])
            link(ink.outputs[0],switch.inputs[2])
            result=switch.outputs[0]
    link(result,emit.inputs[0])
    emit.location=(1550,-300)
    next(n for n in tree.nodes if n.type=="OUTPUT_MATERIAL").location=(1780,-300)


def glasses():
    layer("Jewelry","Head")
    paint("Amber","d77b13")
    mat=mats["Amber"]
    mat.surface_render_method="BLENDED"
    tree=mat.node_tree
    mix=tree.nodes.new("ShaderNodeMixShader")
    clear=tree.nodes.new("ShaderNodeBsdfTransparent")
    emit=next(n for n in tree.nodes if n.type=="EMISSION")
    out=next(n for n in tree.nodes if n.type=="OUTPUT_MATERIAL")
    mix.inputs[0].default_value=.30
    tree.links.new(clear.outputs[0],mix.inputs[1])
    tree.links.new(emit.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],out.inputs[0])
    for s,side in pose_sides:
        def lens(x,h):
            return (s*x,-81+.185*(x-8)-.11*(h-132),h-.07*(x-30))
        path=[lens(31+22*signpow(cos(t),.36),132+7.8*signpow(sin(t),.38)) for t in np.arange(32)*TAU/32]
        frame=path+[path[0]]
        tube("Gold rim"+side,frame,1.14,"Gold",7,1)
        rows("Amber lens"+side,[[lens(31,132)]*32,path],"Amber",True,False)
        seam("Reflection",[lens(10,128),lens(14,126),lens(21,126)],"Shine",.51)
        tube("Temple"+side,[lens(52,129),(s*59,-69,128),(s*65,-55,130),(s*68,-20,135),(s*67,5,138),(s*65,12,147)],1.42,"Gold",7,2)
        orb("Hinge"+side,lens(54,130),(2.2,2,2.3),"Gold",8,5)
    tube("Bridge",[(-10,-81,131),(-6,-84,128),(0,-85,127),(6,-84,128),(10,-81,131)],1.1,"Gold",7,2)
