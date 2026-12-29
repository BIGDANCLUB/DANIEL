"""Rebuild just the head, using the reference skeleton without editing any shared files."""
from mesh import *
import sys
import face,hair,detail,paint,export

def create(draft=False):
    reset()
    OUT.mkdir(exist_ok=True)
    face.make_face()
    face.eyes()
    face.mouth()
    detail.ears()
    hair.make_hair()
    finish()
    images=paint.textures(draft)
    export.count()
    export.glb(images)

if __name__=='__main__':create('--draft' in sys.argv)
