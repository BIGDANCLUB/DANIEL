"""Full portrait hair masks from a separate binary Cycles material pass."""
from compare_faces import *
import cv2
import emily,mike
from PIL import ImageDraw
def reference(k):
    edge=[[(86,437),(91,479),(110,505),(72,539),(74,603),(117,626),(165,611),(141,581),(150,562),(220,524),(243,496),(253,459),(249,408),(250,306),(234,279),(226,256),(210,248),(208,232),(229,213),(249,190),(265,136),(277,97),(306,90),(365,89),(391,110),(406,162),(410,204),(430,220),(418,245),(400,253),(384,309),(382,358),(400,399),(440,422),(484,434),(534,431)],
    [(95,440),(105,482),(137,516),(99,541),(101,608),(115,627),(200,627),(181,593),(201,568),(264,529),(266,478),(254,409),(254,321),(244,266),(230,269),(218,253),(264,230),(289,198),(302,166),(320,97),(349,89),(396,94),(416,115),(425,176),(431,232),(420,280),(407,311),(382,346),(380,382),(394,410),(438,434),(495,444)],
    [(44,626),(122,627),(130,561),(148,521),(182,484),(244,451),(270,421),(281,354),(273,288),(262,243),(297,224),(344,213),(379,179),(401,118),(416,84),(440,97),(470,98)]][k]
    a=np.array(Image.open(ROOT/'turn'/f'emily_face_{views[k]}.png').convert('RGB'))
    m=(a[:,:,0].astype(int)-a[:,:,2]>23).astype(np.uint8)
    if k==0:extra=[(627,431),(627,627),(0,627),(0,437)]
    elif k==1:extra=[(627,444),(627,627),(0,627),(0,440)]
    else:extra=[(627,98),(627,627)]
    cv2.fillPoly(m,[np.array(edge+extra,np.int32)*2],0)
    if k<2:
        # Long front lock over the red fabric.
        m[(a[:,:,1].astype(float)<a[:,:,0]*.41)&(np.arange(1254)[:,None]>856)]=0
    return a,m>0
def prepare(n):
    reset();w=Actor(n);features(w)
    (emily if w.fem else mike).outfit(w)
    details(w);hair.make(w)
    return w,studio()
def shoot(w,cam,size,ns,idmask):
    for k,key in enumerate(views):
        if w.fem and 'loose' not in sys.argv:
            flow=bpy.data.objects['Flow controls'].data.shape_keys.key_blocks
            flow['TuckBack'].value=float(k==2)
            flow['DrapeRight'].value=1 if k==1 else 0
        portrait(w,cam,k)
        render(TMP/f'{w.name}-{"id" if idmask else "rgb"}{k}.jpg',size,size,ns)
def maskpass():
    for o in bpy.context.scene.objects:
        if o.type in ['CURVES','MESH']:
            bright=o.name in ('Hair','Pigmented scalp')
            m=emit[int(bright)]
            o.data.materials.clear()
            o.data.materials.append(m)
def measure():
    rows=[]
    out=Image.new('RGB',(1881,627*3))
    for k,key in enumerate(views):
        a,m=reference(k)
        def im(mode):
            return cv2.resize(np.array(Image.open(TMP/f'emily-{mode}{k}.jpg')),(1254,1254))
        b=im('rgb')
        r=im('id')[:,:,0]>165
        # The background is explicitly black in the ID pass.
        overlap=m&r
        ratio=lambda p: (m[p]&r[p]).sum()/(m[p]|r[p]).sum()
        print(key,'IoU',round(ratio(slice(None)),4),round(ratio(slice(880)),4))
        summary=f'\n## {key}\n\n髪マスクの IoU は全画面 {ratio(slice(None)):.3f}、上880pxでは {ratio(slice(880)):.3f}。\n'
        summary+='\n|成分|百分位|手本|描画|差|\n|---|---:|---:|---:|---:|\n'
        def stats(img,ms):
            lab=cv2.cvtColor(img.astype('f')/255,cv2.COLOR_RGB2LAB)
            return np.percentile(lab[ms],[10,25,50,75,90],axis=0)
        x,y=stats(a,m),stats(b,r)
        print(np.round(np.c_[x,y,y-x],1))
        for j,ch in enumerate('Lab'):
            for p,u,v in zip([10,25,50,75,90],x[:,j],y[:,j]):summary+=f'|{ch}|{p}|{u:.1f}|{v:.1f}|{v-u:+.1f}|\n'
        rows.append(summary)
        c=np.zeros_like(a)+35;c[m]=(255,142,60);c[r]=(59,175,249);c[overlap]=(240,241,242)
        for j,f in enumerate([a,b,c]):
            out.paste(Image.fromarray(f).resize((627,627)),(627*k,627*j))
    suffix='_loose' if 'loose' in sys.argv else ''
    settings='基本の形を全角度で固定。' if suffix else '正面は基本形、斜めは DrapeRight、横は TuckBack。角度ごとの設定画に合わせて髪のシェイプキーを使用。回転映像は基本形で固定。'
    out.save(OUT/f'hair_masks{suffix}.jpg',quality=95)
    (OUT/f'hair{suffix}.md').write_text('# Emily の髪\n\n1254×1254 の原画に合わせたカメラ。手本は背景との色差と手でなぞった顔、服の境目で抽出。モデルは同一カメラの髪と頭皮の二値レンダー。白は共通、橙は手本、青はモデルだけの領域。各画像それぞれの髪全体の画素を D65 の Lab に変換して集計。\n'+settings+'\n'+''.join(rows))
def sheet(n):
    canvas=Image.new('RGB',(2790,1760))
    for k,key in enumerate(views):
        a=Image.open(ROOT/'turn'/f'{n}_face_{key}.png')
        b=Image.open(TMP/f'{n}-rgb{k}.jpg').resize(a.size,Image.Resampling.LANCZOS)
        for j,f in enumerate([a,b]):canvas.paste(f.crop((162,0,1092,880)),(930*k,880*j))
    for name in [f'face_check_{n}',f'{n}_face']:canvas.save(OUT/(name+'.jpg'),quality=96,subsampling=0)
if __name__=='__main__':
    if sys.argv[1]=='stats':measure();sys.exit()
    quick='quick' in sys.argv
    for n in sys.argv[1:]:
        if n in ['quick','loose']:continue
        w,cam=prepare(n)
        shoot(w,cam,502 if quick else 1254,3 if quick else 4,False)
        if w.fem:
            bpy.context.scene.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
            bpy.context.scene.cycles.use_denoising=False
            emit=[]
            for i in [0,1]:
                m=mat('Mask','000000')
                nt=m.node_tree
                e=nt.nodes.new('ShaderNodeEmission')
                e.inputs[1].default_value=2*i
                nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0])
                emit.append(m)
            maskpass()
            shoot(w,cam,627 if quick else 1254,1,True)
            measure()
        if not quick and 'loose' not in sys.argv:sheet(n)
