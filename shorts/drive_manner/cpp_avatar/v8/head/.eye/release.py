import sys
from pathlib import Path
import check_glb
from eye_check import validator,unchanged,read
tag=sys.argv[1]
glb=Path('out/.preview.glb')
assert tag.startswith('F') and tag[1:].isnumeric()
check_glb.MODEL=glb.with_suffix('')
doc=check_glb.check()
print(validator(glb))
print(unchanged(Path('.eye/F1.glb'),doc))
assert Path('out/.preview.json').read_bytes()==Path('out/.edges_b.json').read_bytes()
glb.replace('head_b.glb')
Path('out/.preview.json').unlink()
Path('.eye/ready').write_text(tag+'\n')
Path('.eye/ready').replace('READY.md')
