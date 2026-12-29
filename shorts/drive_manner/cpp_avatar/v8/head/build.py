"""Rebuild Minase's head. All output, including the two 3D files, stays here."""
import sys,os
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from mesh import *
import face,hair,detail,paint,export

def create(draft=False):
    reset()
    OUT.mkdir(exist_ok=True)
    face.sculpt([] if '--rest' in sys.argv else face.KEYS)
    detail.ears()
    hair.make_hair()
    finish()
    hair.seated()
    images=paint.textures(draft)
    preview='--preview' in sys.argv or draft or '--rest' in sys.argv
    if not preview:export.count()
    export.glb(images,preview)
    if not preview and '--glb-only' not in sys.argv:
        for root in (HERE/'.bpy51',HERE/'../body/.work/b51'):
            if (root/'bpy/5.1').is_dir():
                sys.path.insert(0,str(root))
                break
        import bpy
        assert bpy.app.version[:2]==(5,1),'Run with bpy 5.1.x'
        import blender_scene
        blender_scene.save(images)

if __name__=='__main__':create('--draft' in sys.argv)
