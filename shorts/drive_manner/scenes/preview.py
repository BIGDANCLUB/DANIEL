"""Local software preview of the evaluated Blender geometry using OpenGL 3.3.
Uses the same animation, shot lens, UVs and expression switches as the EEVEE master.
Run via xvfb-run on a machine without a display.
"""

import argparse
import io
import sys
import time
from itertools import pairwise
from pathlib import Path

import bpy
import moderngl as gl
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".work/d1"
sys.path.insert(0, str(ROOT / "colab"))
from finish import overlay

VERT = """
#version 330
uniform mat4 vp, model, sun;
in vec3 pos, normal, extras;
in vec2 uv;
out vec3 P,N,G;
out vec2 tc;
out vec3 shadow;
void main(){
 vec4 world=model*vec4(pos,1.);
 gl_Position=vp*world;
 P=world.xyz; N=mat3(model)*normal;
 G=extras;tc=uv; shadow=(sun*world).xyz*.5+.5;
}
"""
FRAG = """
#version 330
in vec3 P,N,G,shadow;
in vec2 tc;
out vec4 color;
uniform vec4 dye;
uniform vec3 eye;
uniform sampler2D tex;
uniform sampler2DShadow shade;
uniform int kind, mood;
uniform vec4 feet[4];
float light(float incidence){
 if(any(greaterThan(abs(shadow-.5),vec3(.497))))return 1.;
 float sum=0.;
 float z=shadow.z-.00032-.00075*(1.-incidence);
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
    sum+=texture(shade,vec3(shadow.xy+vec2(i,j)*.00064,z));
 }
 return sum/9.;
}
float hash(vec2 p){return fract(sin(dot(mod(p,631.),vec2(17.237,69.17)))*4183.263);}
vec3 env(vec3 v){
 float h=v.z+.021*sin(v.x*18.+v.y*9.);
 vec3 sky=mix(vec3(1.,.99,.89),vec3(.23,.57,1.),smoothstep(.0,.58,h));
 vec3 city=mix(vec3(.09,.14,.21),vec3(.31,.42,.55),smoothstep(-.16,.12,h));
 vec3 road=mix(vec3(.13,.16,.23),vec3(.63,.64,.67),smoothstep(-.96,-.27,h));
 return mix(mix(road,city,smoothstep(-.22,-.14,h)),sky,smoothstep(.11,.146,h));
}
void main(){
 vec3 n=normalize(N);
 vec3 v=normalize(eye-P);
 if(dot(v,n)<0.)n=-n;
 vec3 key=normalize(vec3(-5.,-4.,8.));
 vec3 halfv=normalize(key+v);
 float lam=max(0.,dot(n,key));
 float edge=pow(1.-max(0.,dot(n,v)),3.);
 vec3 refl=reflect(-v,n);
 float spec=max(0.,dot(n,halfv));
 vec3 c=dye.rgb;
 float sh=light(lam);
 float outside=1.-smoothstep(4.2,4.7,P.y);
 float brightness=.79+.11*n.z+.32*lam*sh;
 vec3 warm=mix(vec3(1.12,1.01,.94),vec3(.98,1.,1.06),outside);
 vec3 envc=env(refl);
 if(kind==1 || kind==2 || kind==3 || kind==4){
    // Cel tones and fine edge treatment on the two rigs.
    float face=clamp(dot(n,normalize(v+vec3(-.36,-.26,.51))),0.,1.);
    float k=.83+.085*smoothstep(.01,.145,face)+.085*smoothstep(.16,.39,face);
    c*=k*(1.-.23*edge);
    if(kind==2)c*=texture(tex,tc).rgb;
    if(kind==3)c=mix(c,vec3(1),G[mood])*texture(tex,tc).rgb;
    if(kind==4){
        float a=cos(G.x);
        float d=.5*abs(a+cos(G.y+.47*a*a));
        c*=mix(vec3(.74,.56,.61),vec3(1.),smoothstep(.01,.13,d));
        c+=vec3(.64,.30,.27)*pow(spec,94.)+.115*pow(max(0.,dot(n,normalize(vec3(-.4,.8,.45)+v))),75.);
    }
 }else if(kind==5){
    c=texture(tex,tc).rgb;
 }else if(kind==6){
    c=(c*.63+envc*.55)*(1.+.22*sh)+.45*edge+1.05*pow(spec,135.);
 }else if(kind==7){
    c=c*(.76+.32*lam)+envc*vec3(.19,.219,.246)*(.8+edge)+.57*edge+pow(spec,87.)*.86;
 }else if(kind==8){
    c=c*.73+envc*.39+.27*edge;
 }else if(kind==9){
    c*=warm*(brightness+.025);
    c+=.16*envc+.14*edge+pow(spec,68.)*.53;
 }else if(kind==10){
    c*=brightness*warm;
    c+=.057*(hash(floor(P.xy*213.))-.5);
 }else if(kind!=11){
    c*=brightness*warm;
    c+=pow(spec,27.)*.036*sh;
    if(kind==12)c+=vec3(.04,.055,0.)*hash(floor(P.xy*11.));
    if(kind==13)c*=.89+.074*sin(209.*P.y+112.*P.z+3.*sin(6.*P.x+7.*P.z));
 }
 if(P.z<.055){
   for(int i=0;i<4;i++){
    vec2 r=abs(P.xy-feet[i].xy)/feet[i].zw;
    c*=.5+.5*smoothstep(.81,1.14,max(r.x,r.y));
   }
 }
 float mist=smoothstep(5.,34.,length(P-eye))*.52;
 color=vec4(mix(c,vec3(.78,.88,1.),mist),dye.a);
}
"""
DEPTH = """
#version 330
uniform mat4 model,sun;
in vec3 pos;
void main(){gl_Position=sun*model*vec4(pos,1.);}
"""


def array(collection, field, n, dtype="f4"):
    a = np.empty(len(collection) * n, dtype)
    collection.foreach_get(field, a)
    return a.reshape(-1, n)


def matrix(m):
    return np.array(m, dtype="f4").T.tobytes()


def surface(o):
    mat = o.active_material
    name = mat.name.split(".")[0]
    color = tuple(float(max(0, x) ** (1 / 2.2)) for x in mat.diffuse_color[:3]) + (
        mat.diffuse_color[3],
    )
    mode = 0
    if name in ["Expression", "Eyes"]:
        mode = 2
    elif name == "Kanamori | Expression":
        mode = 3
    elif name in ["Ruby", "Rever"]:
        mode = 4
    elif name in ["Limited", "Sold", "Parking"]:
        mode = 5
    elif name in ["Brightwork", "Satin alloy", "Metal", "Brass", "Gold", "Bronze"]:
        mode = 6
    elif name in ["Obsidian", "Piano"]:
        mode = 7
    elif name in [
        "Privacy",
        "Screen",
        "Glass edge",
        "Cafe glass",
        "Glass rim",
        "Distant windows",
    ]:
        mode = 8
    elif name in [
        "Sorbet",
        "Waiting paint",
        "Parked paint",
        "Cream",
        "Cherry",
        "Caramel",
        "Custard",
        "Stop",
        "Ceramic",
    ]:
        mode = 9
    elif name == "Road":
        mode = 10
    elif name in ["Lamp", "Lamp light", "Gauge", "Sugar glint", "Marking"]:
        mode = 11
    elif name in ["Leaf", "Fern", "Lime", "Ivy"]:
        mode = 12
    elif name in ["Oak", "Panel"]:
        mode = 13
    elif o.find_armature():
        mode = 1
    if name == "Amber":
        color = (*color[:3], 0.39)
    if name == "Screen":
        color = (*color[:3], color[3] * 0.79)
    if name == "Privacy":
        color = (*color[:3], 0.9)
    if name == "Cafe glass":
        color = (*color[:3], 0.056)
    return mode, color


def texture(img):
    if img.name not in images:
        p = (
            Image.open(io.BytesIO(img.packed_file.data))
            .convert("RGB")
            .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        )
        tex = ctx.texture(p.size, 3, p.tobytes())
        tex.build_mipmaps()
        tex.repeat_x = tex.repeat_y = False
        images[img.name] = tex
    return images[img.name]


class Part:
    def __init__(self, o, dg):
        self.o = o
        self.kind, self.tint = surface(o)
        self.static = o.find_armature() is None
        self.fixed = self.static and not (o.parent or o.animation_data)
        self.textures = []
        e = o.evaluated_get(dg)
        d = e.data
        indices = array(d.loop_triangles, "loops", 3, "i4")
        ib = ctx.buffer(indices.tobytes())
        self.ix = array(d.loops, "vertex_index", 1, "i4").ravel()
        self.arr = np.zeros((len(d.loops), 11), "f4")
        self.buf = ctx.buffer(reserve=self.arr.nbytes)
        self.mesh = ctx.vertex_array(
            shader, [(self.buf, "3f 3f 2f 3f", "pos", "normal", "uv", "extras")], ib
        )
        self.depth = ctx.vertex_array(depth, [(self.buf, "3f 32x", "pos")], ib)
        if self.kind in (2, 3, 5):
            self.textures = [
                texture(n.image)
                for n in o.active_material.node_tree.nodes
                if n.type == "TEX_IMAGE"
            ]
            self.uv = [array(layer.data, "uv", 2) for layer in d.uv_layers]
            self.arr[:, 6:8] = self.uv[0]
        if self.kind == 3:
            self.arr[:, 8:] = array(d.attributes["Whites"].data, "vector", 3)[self.ix]
        if self.kind == 4 and d.attributes.get("Scales"):
            self.arr[:, 8:] = array(d.attributes["Scales"].data, "vector", 3)
        self.update(dg, 0, True)

    def update(self, dg, mood, initial=False):
        if self.fixed and not initial:
            return
        e = self.o.evaluated_get(dg)
        self.model = matrix(e.matrix_world)
        self.center = e.matrix_world @ Vector(e.bound_box[0]).lerp(
            Vector(e.bound_box[6]), 0.5
        )
        if not self.static or initial:
            d = e.data
            self.arr[:, :3] = array(d.vertices, "co", 3)[self.ix]
            self.arr[:, 3:6] = array(d.corner_normals, "vector", 3)
            if self.kind == 3:
                self.arr[:, 6:8] = self.uv[mood]
            self.buf.write(self.arr)

    def draw(self, mood):
        shader["kind"] = self.kind
        shader["dye"] = self.tint
        shader["model"].write(self.model)
        if self.textures:
            self.textures[mood if self.kind == 3 else 0].use(0)
        self.mesh.render()


def prepare(scale):
    global ctx, shader, depth, sc, dg, items, images, frame, shadow, depthmap, sz
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "scenes/scene_01.blend"))
    sc = bpy.context.scene
    ctx = gl.create_standalone_context(libgl="libGL.so.1")
    shader = ctx.program(vertex_shader=VERT, fragment_shader=FRAG)
    depth = ctx.program(
        vertex_shader=DEPTH, fragment_shader="#version 330\nvoid main(){}"
    )
    sz = (540 * scale, 960 * scale)
    frame = ctx.simple_framebuffer(sz, components=3)
    depthmap = ctx.depth_texture((2048, 2048))
    depthmap.compare_func = "<="
    depthmap.repeat_x = depthmap.repeat_y = False
    shadow = ctx.framebuffer(depth_attachment=depthmap)
    shader["tex"] = 0
    shader["shade"] = 1
    light = Vector((-5, -4, 8)).normalized()
    sun = (
        Matrix.Diagonal(Vector((1 / 12, 1 / 12, -1 / 35, 1)))
        @ light.to_track_quat("Z", "Y").to_matrix().to_4x4().inverted()
        @ Matrix.Translation((0, -1.5, 0))
    )
    for p in (shader, depth):
        p["sun"].write(matrix(sun))
    images = {}
    dg = bpy.context.evaluated_depsgraph_get()
    items = [Part(o, dg) for o in sc.objects if o.type == "MESH" and not o.hide_render]
    ctx.enable(gl.DEPTH_TEST)
    ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
    print("geometry", len(items), flush=True)


def render(f):
    sc.frame_set(f)
    c = sc.camera
    mood = round(bpy.data.objects["Kanamori | Pose"].pose.bones["Head"]["Expression"])
    cam = c.matrix_world.translation
    vp = c.calc_matrix_camera(dg, x=540, y=960) @ c.matrix_world.inverted()
    shader["vp"].write(matrix(vp))
    shader["eye"] = tuple(cam)
    shader["mood"] = mood
    shader["feet"] = [
        (*bpy.data.objects[k].location.xy, w, h)
        for k, w, h in [
            ("Van", 1.087, 2.72),
            ("Kei", 0.84, 1.91),
            ("Waiting", 0.84, 1.91),
            ("Parked", 0.84, 1.91),
        ]
    ]
    shadow.use()
    shadow.clear(depth=1)
    clear = []
    solid = []
    for part in items:
        part.update(dg, mood)
        if part.tint[3] < 0.995:
            clear.append(part)
        else:
            solid.append(part)
            depth["model"].write(part.model)
            part.depth.render()
    frame.use()
    frame.clear(0.45, 0.75, 0.99, depth=1)
    depthmap.use(1)
    for part in solid:
        part.draw(mood)
    ctx.enable(gl.BLEND)
    frame.depth_mask = False
    for part in sorted(
        clear, key=lambda p: (p.center - cam).length_squared, reverse=True
    ):
        part.draw(mood)
    frame.depth_mask = True
    ctx.disable(gl.BLEND)
    im = Image.frombytes("RGB", sz, frame.read(components=3)).transpose(
        Image.Transpose.FLIP_TOP_BOTTOM
    )
    if sz[0] != 540:
        im = im.resize((540, 960), Image.Resampling.LANCZOS)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", action="store_true")
    ap.add_argument("--times", nargs="+", type=float)
    ap.add_argument("--scale", type=int, default=1)
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=1500)
    ap.add_argument("--replace", action="store_true")
    args = ap.parse_args()
    prepare(args.scale)
    still = args.sample or args.times
    out = WORK / ("samples" if still else "frames")
    out.mkdir(exist_ok=True)
    if args.times:
        fs = [round(t * 30) + 1 for t in args.times]
    elif args.sample:
        ticks = sorted(m.frame for m in sc.timeline_markers) + [1501]
        fs = [(a + b) // 2 for a, b in pairwise(ticks)] + [
            0 + 1,
            390,
            1097,
            1424,
            1499,
        ]
    else:
        fs = range(args.start, args.end + 1, 2)
    begin = time.perf_counter()
    for i, f in enumerate(fs):
        path = out / f"{f:04d}.png"
        if path.exists() and not args.replace and not still:
            continue
        im = render(f)
        if still:
            im = overlay(im, f)
        im.save(path, compress_level=1)
        if still or i % 10 == 0:
            print(f, round(time.perf_counter() - begin, 2), flush=True)


if __name__ == "__main__":
    main()
