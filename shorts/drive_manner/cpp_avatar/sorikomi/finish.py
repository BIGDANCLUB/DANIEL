"""Package custom VRM expressions separately from the standard presets."""
import json, struct
from pathlib import Path

src = Path('.tmp/model.vrm')
with src.open('rb') as f:
    f.seek(12)
    size, kind = struct.unpack('<II', f.read(8))
    data = json.loads(f.read(size))
    binary = f.read()
data['skins'][0]['name'] = 'Sorikomi'
ext = data['extensions']['VRMC_vrm']
ext['meta']['name'] = 'あおる男'
expressions = ext['expressions']
preset = expressions['preset']
expressions['custom'] = {k: preset.pop(k) for k in ('smug', 'laugh', 'pale', 'sweat')}
for key in ('laugh','pale'):
    expressions['custom'][key]['overrideBlink'] = 'blend'
for mat in data['materials']:
    mat['name'] = mat['name'].replace('Kanamori', 'Sorikomi').replace('skin and goatee','skin and complexion')
    # Adjacent skin and stubble triangles share the same baked lighting.
    if 'skin and complexion' in mat['name']:
        mat['extensions'].pop('VRMC_materials_mtoon', None)
        mat.pop('emissiveFactor', None)
        mat.pop('emissiveTexture', None)
    if 'VRMC_materials_mtoon' in mat['extensions']:
        mat['extensions'].pop('KHR_materials_unlit',None)
s = json.dumps(data, ensure_ascii=False, separators=(',',':')).encode()
s += b' ' * (-len(s) % 4)
size = 20 + len(s) + len(binary)
assert size < 25_000_000
with src.open('wb') as f:
    f.write(struct.pack('<4sIIII', b'glTF',2,size,len(s),kind))
    f.write(s)
    f.write(binary)
src.replace('.tmp/preview.vrm')
