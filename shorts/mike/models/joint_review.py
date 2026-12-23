"""Replay frozen BUS-001 transforms in a common studio for side-by-side inspection."""
import gallery
from gallery import *
J=ROOT/'joints'
groups={'stage1_mike':[73.,81.,83.,103.5],'stage2_emily':[99.5,101.,103.5],
        'stage2_npc':[27.5,57.5,65.,79.8,87.,92.5],'coat':[59.8,90.]}
# Portrait crop bounds as fractions of the height. Keep the lens and parallax.
bounds={73.:(.21,.86),81.:(.46,1),83.:(.12,.79),103.5:(.41,.96),
        99.5:(.26,.9),101.:(.075,.66),27.5:(.12,.69),57.5:(.24,.8),
        65.:(.21,.86),79.8:(.17,.73),87.:(.17,.84),92.5:(.22,.91),
        59.8:(.2,.85),90.:(.19,.81)}
def restore(c):
    r=load(c['actor'])
    r.matrix_world=Matrix(c['world'])
    for name,m in c['bones'].items():
        r.pose.bones[name].matrix_basis=Matrix(m)
    for k,v in c['face'].items():
        if k not in ('Basis','Flex.Left','Flex.Right') and part(r,'Skin').data.shape_keys and k in part(r,'Skin').data.shape_keys.key_blocks:part(r,'Skin').data.shape_keys.key_blocks[k].value=v
    for o in r.children:
        if o.get('part','').split('.')[0] in ('Briefcase','Brass','Flap','Handle'):o.hide_render=True
    return r

def frame(t,old):
    path=TMP/f'joint_{t}_{old}.jpg'
    gallery.OUT=J/'old_models' if old else OUT
    s=reset()
    d=json.loads((J/f'pose_{t}.json').read_text())
    actors=[restore(c) for c in d['cast']]
    cam=studio()
    cam.matrix_world=Matrix(d['camera'])
    for k,v in d['lens'].items():setattr(cam.data,k,v)
    cam.data.clip_start=.012
    # Lights follow the lens for comparable illumination on the inverted bus.
    for o in s.objects:
        if o.type=='LIGHT':
            v=o.location.copy()
            o.location=cam.matrix_world@Vector((v.x,v.z-1.3,-v.y-1.7))
            aim(o,cam.matrix_world@Vector((0,0,-1.65)))
            o.data.energy*=1.65
    s.render.threads=4
    s.render.use_border=s.render.use_crop_to_border=True
    lo,hi=bounds[t]
    s.render.border_min_y=1-hi;s.render.border_max_y=1-lo
    s.cycles.max_bounces=1;s.cycles_curves.subdivisions=0
    bpy.context.view_layer.update()
    render(path,648,1152,4)
    return path

def sheet(name):
    ts=groups[name]
    w,h=648,800
    sheet=Image.new('RGB',(2*w+4,len(ts)*h),(26,37,48))
    pen=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',23)
    for i,t in enumerate(ts):
        for col,key in enumerate([1,0]):
            im=Image.open(TMP/f'joint_{t}_{key}.jpg')
            im.thumbnail((w,h-43))
            x=col*(w+4);y=h*i
            sheet.paste(im,(x+(w-im.width)//2,y+41))
            pen.text((x+16,y+5),f'{t:.1f} s     '+('BEFORE' if key else 'AFTER'),font=font,fill='#ffcf93' if key else '#83eedf')
    sheet.save(J/(name+'.jpg'),quality=96,subsampling=0)
if __name__=='__main__':
    for name in sys.argv[2:]:
        if sys.argv[1]=='sheet':sheet(name)
        else:
            for t in groups[name] if name in groups else [float(name)]:
                frame(t,int(sys.argv[1]))
