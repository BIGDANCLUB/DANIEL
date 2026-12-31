"""円筒の街の静止画を SwiftShader で撮影する。"""
import argparse
import base64
import io
import os
import tempfile
import time
import subprocess
from PIL import Image
from render_ref import Chrome, OUT, serve


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--still', nargs='+', type=float, required=True)
    times = parser.parse_args().still
    dest = OUT / 'stills'
    dest.mkdir(parents=True, exist_ok=True)
    tempfile.tempdir = os.environ['TMPDIR'] = str(OUT)
    try:
        url = serve()
    except PermissionError:
        print("Local sockets unavailable. Using Node CPU preview without WebGL.", flush=True)
        subprocess.run(['node', str(OUT.parent/'tools/preview.mjs'), *map(str, times)], check=True)
        for t in times:
            with Image.open(dest / f'{t:g}.png') as image:
                lo, hi = image.convert('L').getextrema()
                if image.size != (1920, 1080) or hi - lo < 10:
                    raise RuntimeError(f'Invalid frame at {t}s')
                print(f'{t:g}.png luminance {lo}-{hi}')
        return
    browser = Chrome(1920, 1080)
    try:
        browser.open(url)
        for t in times:
            start = time.perf_counter()
            data = browser.eval(f'window.renderAt({t}).then(()=>document.querySelector("canvas").toDataURL())')
            png = base64.b64decode(data.split(',')[1])
            elapsed = time.perf_counter() - start
            error = browser.eval('window.__error')
            if error:
                raise RuntimeError(error)
            image = Image.open(io.BytesIO(png))
            lo, hi = image.convert('L').getextrema()
            if image.size != (1920, 1080) or hi - lo < 10:
                raise RuntimeError(f'Invalid frame at {t}s')
            path = dest / f'{t:g}.png'
            path.write_bytes(png)
            print(f'{path.name} {elapsed:.3f}s luminance {lo}-{hi}', flush=True)
    finally:
        browser.close()


if __name__ == '__main__':
    main()
