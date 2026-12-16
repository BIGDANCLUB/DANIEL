"""DM-003. All generated files stay in slope3d. Metres, Y up, travel towards +Z."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'highway3d'))
from common import pic, original, noise, photo, cv2
from mesh import *  # shared town3d mesh writer and cached CC0 photo readers

OUT = HERE / 'out'
OUT.mkdir(exist_ok=True)
(HERE / '.tmp').mkdir(exist_ok=True)
GRADE = 0.075
EASE = 6.0
LANE = 1.75
RAIL = 7.94
STOP = -6.4


def level(z):
    """The last six metres are a vertical curve tangent to both decks."""
    u = np.maximum(0., -np.asarray(z))
    return GRADE * np.where(u < EASE, u*u/(2*EASE), u-EASE/2)


def save_asset(name, samples, info):
    tmp = HERE / '.tmp' / name
    tmp.mkdir(exist_ok=True)
    file = name + '.glb'
    export(tmp / file, samples)
    b = (tmp / file).read_bytes()
    end = 20 + int.from_bytes(b[12:16], 'little')
    doc = json.loads(b[20:end])
    doc['asset']['generator'] = 'DM-003 / slope3d + town3d mesh'
    doc['nodes'][0]['extras'] = info
    data = json.dumps(doc, separators=(',', ':'), ensure_ascii=False).encode()
    data += b' ' * (-len(data) % 4)
    (OUT / file).write_bytes(struct.pack('<4sIIII', b'glTF', 2, 20 + len(data) + len(b) - end,
                                         len(data), 0x4e4f534a) + data + b[end:])
    S.reset()


def palette():
    for name, source, coverage, tint, strength, size in [
        ('Cement', 'concrete_floor_01', 2.75, 'eeece7', .4, 1024),
        ('Block', 'concrete_block_wall', 3.19, 'dbd7cc', .7, 1024),
        ('Plaster', 'white_plaster_02', 2.4, 'ffffff', .52, 512),
        ('Roof', 'grey_roof_tiles', 2.93, 'c6cdda', .9, 1024),
        ('Bark', 'japanese_zelkova_bark', 1.73, 'c5b59b', .65, 512),
        ('OakDark', 'oak_wood_planks', 2.12, '815539', .47, 512),
    ]:
        photo(name, source, coverage, tint, strength, size)
    for name, tint, rough, metal in [
        ('Metal', 'fafafd', .35, .36), ('Grate', '434746', .53, .39),
        ('Zinc', '929996', .39, .47), ('Iron', '2f3338', .49, .5),
        ('Rail', 'f2f0df', .36, .24), ('Paint', 'ffffff', .43, .14),
        ('Nickel', 'c9d4db', .067, 1.), ('Rubber', '25252a', .86, 0),
        ('Black', '1e2022', .68, .035), ('White', 'e7e7de', .46, .03),
        ('Ivory', 'bbbcb5', .29, .05), ('Trim', '443732', .39, .21),
        ('Tint', '476577', .122, .62), ('Pole', '678da1', .64, .03),
        ('Caution', 'f89627', .46, .1), ('Tar', '393739', .83, .05),
    ]:
        mat(name, tint, rough, metal)
    mat('Stud', 'ff8c0a', .28, .27, em='ff7805', glow=.35)
    mat('Optic', '191e26', .19, .44, coat=.64)
