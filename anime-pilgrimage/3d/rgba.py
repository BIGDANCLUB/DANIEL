"""All caption frames must have the same pixel format, or ffmpeg rebuilds its filter at every change and loses frames: python3 rgba.py <folder>"""
import glob, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
def fix(f):
    if open(f, 'rb').read(26)[25] == 6: return 0
    im = Image.open(f).convert('RGBA'); im.save(f, compress_level=1); return 1
if __name__ == '__main__':
    with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as ex: print('converted', sum(ex.map(fix, sorted(glob.glob(sys.argv[1] + '/*.png')), chunksize=64)))
