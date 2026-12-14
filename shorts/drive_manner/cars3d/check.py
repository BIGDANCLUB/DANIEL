"""Check the generated files, including the geometry totals in the exported GLBs."""
from pathlib import Path
from PIL import Image, ImageStat
import json

out = Path('out')
def report(stem):
    return json.loads((out / (stem + '.json')).read_text())

def inspect(path, size=None):
    with Image.open(path) as picture:
        if size and picture.size != size:
            raise ValueError(f'{path} has size {picture.size}, expected {size}')
        picture.load()
        if max(ImageStat.Stat(picture).stddev[:3]) < 3:
            raise ValueError(f'{path} looks blank')

models = report('seats')['cars']
geometry = report('geometry_checks')
common = 'front angle side rear back top interior rows seats door'.split()
extra = {
    'van': 'wheel paint close driver ride seat through hero lineup before after'.split(),
    'kei_mint': 'wheel driver ride seat'.split(),
    'kei_yellow': [],
}
count = 0
for name, views in extra.items():
    car = models[name]
    rig = report(name + '_fit')
    validation = report(name + '_validation')
    mesh = car['mesh']
    assert (out / (name + '.glb')).stat().st_size == mesh['bytes']
    assert validation['issues']['numErrors'] == validation['issues']['numWarnings'] == 0
    assert validation['info']['totalTriangleCount'] == mesh['unique_triangles']
    assert validation['info']['totalVertexCount'] == mesh['unique_vertices']
    assert geometry[name]['wheel_clearance_test']['approximate_intrusions'] == 0
    assert rig['controls']['pass']
    if 'driver' in views:
        fit = rig['fit']
        assert fit['scale'] == [1, 1, 1] and fit['bones']['hips'] == car['driver_hip']
        assert fit['verticalClearanceAtCrown'] > 0
        assert max(fit['nearestGripVertexDistance'].values()) < .01
        assert abs(fit['clearanceToFloor']) < .01 and fit['clearanceToNominalRoof'] > 0
    for view in common + views:
        filename = out / 'views' / (name + '_' + view + '.png')
        inspect(filename, (1080, 1920) if view == 'hero' else (1800, 1200))
        count += 1
    print(name, mesh['triangles'], 'triangles,', len(common) + len(views), 'views')
for filename in ['overview.jpg', 'comparison.png', 'parking.jpg', 'drivers.jpg']:
    inspect(out / filename)
print(f'Checked {count} views, four sheets and all three cars.')
