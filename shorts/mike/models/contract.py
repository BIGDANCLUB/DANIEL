"""Compare public interfaces with the last published set before replacement."""
import inspect, pose,gallery
from studio import *
def signature():
    result={}
    for mod in [pose,gallery]:
        for k,f in vars(mod).items():
            if inspect.isfunction(f) and f.__module__==mod.__name__:
                result[mod.__name__+'.'+k]=str(inspect.signature(f))
    return result
def model(folder,n):
    reset()
    with bpy.data.libraries.load(str(folder/(n+'.blend'))) as (src,dst):
        dst.collections=[n]
    col=dst.collections[0]
    bpy.context.scene.collection.children.link(col)
    root=next(o for o in col.objects if o.type=='ARMATURE')
    def info(ob):
        keys=getattr(ob.data,'shape_keys',None)
        return [ob.name,ob.type]+(list(keys.key_blocks.keys()) if keys else [])
    return dict(rig=root.name,bones=list(root.data.bones.keys()),parts={o['part']:info(o) for o in root.children})
if __name__=='__main__':
    file=TMP/'contract.json'
    if 'record' in sys.argv:
        file.write_text(json.dumps([signature(),{n:model(ROOT/'models',n) for n in HEIGHT}]))
    else:
        s,d=json.loads(file.read_text())
        assert all(signature()[k]==v for k,v in s.items())
        for n in sys.argv[1:] or HEIGHT:
            o=model(OUT,n)
            assert d[n]['rig']==o['rig'] and d[n]['bones']==[b for b in o['bones'] if b in d[n]['bones']]
            for k,v in d[n]['parts'].items():
                assert k in o['parts'] and o['parts'][k][:len(v)]==v,(n,k,v,o['parts'].get(k))
            print(n,len(d[n]['parts']),'parts verified')
