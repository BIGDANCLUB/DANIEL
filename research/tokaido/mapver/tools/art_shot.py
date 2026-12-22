# art/art.html を画像にする（サムネイル 1280x720／アイコン 800x800／バナー 2560x1440）。
# 使い方: python tools/art_shot.py thumb_a icon_a banner_a ...   （banner_a:guide で安全領域の枠つき）
import sys, functools, http.server, threading
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import render

SIZES = {"thumb": (1280, 720), "icon": (800, 800), "banner": (2560, 1440)}

def main():
    ids = sys.argv[1:]
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(render.Quiet, directory=str(render.ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/art/art.html"
    out = render.ROOT / "art" / "out"
    out.mkdir(parents=True, exist_ok=True)
    for kind, (w, h) in SIZES.items():
        todo = [i for i in ids if i.startswith(kind)]
        if not todo:
            continue
        ch = render.Chrome(w, h)
        try:
            for i in todo:
                name, guide = (i.split(":") + [""])[:2]
                ch.open(base + f"?id={name}" + ("&guide=1" if guide else ""))
                png = ch.call("Page.captureScreenshot", format="png")["data"]
                import base64
                dest = out / (name + ("_guide" if guide else "") + ".png")
                dest.write_bytes(base64.b64decode(png))
                print(dest)
        finally:
            ch.close()

if __name__ == "__main__": main()
