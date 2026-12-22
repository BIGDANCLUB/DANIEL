# サムネイル・バナー用の素の絵（文字・パネルなし）を out ではなく art/plates に書く。
# 使い方: python tools/plate.py 2.5 92.5 ...
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import render

def main():
    ts = [float(x) for x in sys.argv[1:]]
    out = render.ROOT / "art" / "plates"
    out.mkdir(parents=True, exist_ok=True)
    url = render.serve()
    ch = render.Chrome(1920, 1080)
    try:
        ch.open(url + f"?plate=1&t={ts[0]:.3f}")
        for t in ts:
            (out / f"plate_{t:07.2f}.png").write_bytes(ch.shot(t, "png"))
            print(out / f"plate_{t:07.2f}.png")
    finally:
        ch.close()

main()
