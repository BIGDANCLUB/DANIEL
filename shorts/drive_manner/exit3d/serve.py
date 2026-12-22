"""Local review server. Expose only the viewer and its art dependencies."""

import re
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "exit3d/viewer.html",
    "exit3d/out/overview.jpg",
    "exit3d/out/motion.mp4",
    "town3d/out/day.hdr",
    "merge3d/out/driver.glb",
    "cars3d/out/van.glb",
    "cars3d/out/kei_mint.glb",
    "cpp_avatar/out/minase_v6.vrm",
    "cpp_avatar/kanamori/out/poses.json",
    "cpp_avatar/kanamori/out/kanamori_v2.vrm",
    "cpp_avatar/staff/.cache/node_modules/@pixiv/three-vrm/lib/three-vrm.module.js",
    "cars3d/rig.js",
    "cars3d/pose.js",
    "highway3d/traffic.mjs",
    "highway3d/studio.mjs",
    "merge3d/mirrors.mjs",
    "merge3d/lights.mjs",
    "merge3d/motion.mjs",
}
FILES.update(f"cpp_avatar/mobs/out/mob{i}_v1.vrm" for i in range(1, 4))
for pattern in (
    "exit3d/*.mjs",
    "exit3d/out/*.glb",
    "exit3d/out/views/*.jpg",
    "cpp_avatar/mobs/*.mjs",
    "highway3d/out/*.glb",
):
    FILES.update(str(f.relative_to(ROOT)) for f in ROOT.glob(pattern))
TYPES = {
    ".html": "text/html; charset=utf-8",
    ".mjs": "text/javascript",
    ".js": "text/javascript",
    ".mp4": "video/mp4",
    ".jpg": "image/jpeg",
    ".json": "application/json",
}


class Review(BaseHTTPRequestHandler):
    timeout = 2

    def log_message(self, *args):
        pass

    def do_GET(self):
        name = urlsplit(self.path).path.lstrip("/")
        if name == "favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if not name:
            self.send_response(302)
            self.send_header("Location", "/exit3d/viewer.html")
            self.end_headers()
            return
        path = (ROOT / name).resolve()
        modules = "cpp_avatar/staff/.cache/node_modules/three/"
        if (
            not path.is_relative_to(ROOT)
            or name != str(path.relative_to(ROOT))
            or not (name in FILES or name.startswith(modules) and name.endswith(".js"))
            or not path.is_file()
        ):
            return self.send_error(404)
        n = path.stat().st_size
        a, b = 0, n - 1
        partial = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        if partial:
            a = int(partial.group(1))
            if partial.group(2):
                b = min(b, int(partial.group(2)))
            if a > b:
                return self.send_error(416)
        self.send_response(206 if partial else 200)
        if partial:
            self.send_header("Content-Range", f"bytes {a}-{b}/{n}")
        self.send_header(
            "Content-Type", TYPES.get(path.suffix, "application/octet-stream")
        )
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(b - a + 1))
        self.end_headers()
        with path.open("rb") as f:
            f.seek(a)
            try:
                while f.tell() <= b:
                    chunk = f.read(min(262144, b + 1 - f.tell()))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass


if __name__ == "__main__":
    with HTTPServer(
        ("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8707), Review
    ) as server:
        print(f"http://127.0.0.1:{server.server_port}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
