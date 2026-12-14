"""Pack the staff folder only. Keep caches and generated intermediates local."""
import hashlib
import json
from pathlib import Path
import zipfile

out = Path('out')
checks = json.loads((out/'checks.json').read_bytes())
for kind in ('vrm','glb'):
    file = out / ('staff_v1.' + kind)
    assert hashlib.sha256(file.read_bytes()).hexdigest() == checks[kind]['sha256']
for name in ('views.jpg','comparison.jpg','face_comparison.jpg','lineup.jpg','motion.jpg',
             'expressions.jpg','scenes.jpg','service.jpg','draft2.jpg','service.mp4','preview.html'):
    assert (out/name).stat().st_size > 1024
files = [Path('Makefile'), Path('README.md'), Path('preview.html'), Path('.gitignore')]
for pattern in ('*.py','*.mjs','*.cjs','ref/*.txt','ref/*.png','src/*.h','src/*.cpp','src/*.inc',
                'out/*.jpg','out/*.png','out/*.json','out/*.mp4','out/*.vrm','out/*.glb','out/*.html'):
    files.extend(Path('.').glob(pattern))
assert len(files) == len(set(files))
archive = out/'staff_v1.zip'
temp = Path('.tmp/staff_v1.zip')
with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for file in sorted(files):
        z.write(file,Path('staff')/file)
with zipfile.ZipFile(temp) as z:
    assert z.testzip() is None
    for file in files:
        assert z.read(str(Path('staff')/file)) == file.read_bytes()
temp.replace(archive)
print(archive,archive.stat().st_size,'bytes,',len(files),'files checked')
