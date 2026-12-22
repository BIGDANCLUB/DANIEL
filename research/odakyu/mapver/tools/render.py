"""3D 画面（graphics/index.html）をヘッドレス Chrome でコマ撮りして動画にする。

  python tools/render.py --still 12.5 300      # 指定した秒の静止画を out/stills/ に（確認用）
  python tools/render.py --range 150 160       # その区間だけ out/parts/ に mp4（確認用。音声付き）
  python tools/render.py --all                 # 全編。60秒ごとに分けて書き出し（作成済みはスキップ）→ out/final.mp4
  python tools/render.py --gpu                 # Chrome が GPU で描いているかを表示

graphics/index.html は window.__ready = true になったら準備完了、window.renderAt(t) で t 秒の絵を描く約束。
graphics/ は http://127.0.0.1:<空きポート>/ で配る（ES modules を file:// で読めないため）。
"""
import argparse
import base64
import functools
import http.server
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"

CHROME_PATHS = [
    "/opt/pw-browsers/chromium",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


GPU = (["--enable-gpu", "--ignore-gpu-blocklist", "--force_high_performance_gpu", "--use-angle=d3d11", "--enable-unsafe-swiftshader"] if os.name == "nt"
       else ["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--disable-dev-shm-usage"])


class WebSocket:
    """CDP 用の最小限の WebSocket クライアント（テキストフレームのみ）。"""

    def __init__(self, url):
        rest = url.split("://", 1)[1]
        hostport, path = rest.split("/", 1)
        host, port = hostport.split(":")
        self.sock = socket.create_connection((host, int(port)))
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall((f"GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\n"
                           f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        head = b""
        while b"\r\n\r\n" not in head:
            head += self.sock.recv(1)
        if b" 101 " not in head.split(b"\r\n")[0]:
            raise RuntimeError(f"WebSocket 接続失敗: {head[:200]!r}")
        self.sock.settimeout(400)  # Chrome が固まったら待ち続けずに失敗させ、呼び出し側でやり直す

    def _read(self, n):
        buf = bytearray(n)
        view = memoryview(buf)
        got = 0
        while got < n:
            k = self.sock.recv_into(view[got:], n - got)
            if not k:
                raise RuntimeError("WebSocket が切断されました")
            got += k
        return bytes(buf)

    def send(self, text):
        data = text.encode()
        n = len(data)
        head = bytes([0x81])
        if n < 126:
            head += bytes([0x80 | n])
        elif n < 65536:
            head += bytes([0x80 | 126]) + struct.pack(">H", n)
        else:
            head += bytes([0x80 | 127]) + struct.pack(">Q", n)
        mask = os.urandom(4)
        m = int.from_bytes((mask * (n // 4 + 1))[:n], "big") if n else 0
        body = (int.from_bytes(data, "big") ^ m).to_bytes(n, "big") if n else b""
        self.sock.sendall(head + mask + body)

    def recv(self):
        parts = []
        while True:
            b0, b1 = self._read(2)
            n = b1 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._read(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._read(8))[0]
            payload = self._read(n)
            op = b0 & 0x0F
            if op == 9:  # ping
                self.sock.sendall(bytes([0x8A, 0x80]) + os.urandom(4))
                continue
            if op in (0, 1):
                parts.append(payload)
                if b0 & 0x80:
                    return b"".join(parts).decode()
            if op == 8:
                raise RuntimeError("WebSocket が閉じられました")


class Chrome:
    def __init__(self, width, height):
        exe = next((p for p in CHROME_PATHS if Path(p).exists()), None) or shutil.which("chrome")
        if not exe:
            sys.exit("Chrome / Edge が見つかりません。")
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        self.profile = tempfile.mkdtemp(prefix="yamanote_render_")
        self.proc = subprocess.Popen([exe, "--headless=new", f"--remote-debugging-port={port}",
                                      f"--user-data-dir={self.profile}", "--no-first-run", "--no-default-browser-check",
                                      "--hide-scrollbars", "--mute-audio", "--force-device-scale-factor=1",
                                      *GPU,
                                      "--disable-background-timer-throttling", "--disable-renderer-backgrounding",
                                      "--allow-file-access-from-files", f"--window-size={width},{height}", "about:blank"],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:
                pages = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=2))
                page = next(p for p in pages if p["type"] == "page")
                break
            except Exception:
                time.sleep(0.2)
        else:
            sys.exit("Chrome のデバッグ接続に失敗しました。")
        self.ws = WebSocket(page["webSocketDebuggerUrl"])
        self.next_id = 0
        self.call("Page.enable")
        self.call("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=False)

    def call(self, method, **params):
        self.next_id += 1
        self.ws.send(json.dumps({"id": self.next_id, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == self.next_id:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})

    def eval(self, expr):
        r = self.call("Runtime.evaluate", expression=expr, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r:
            raise RuntimeError(f"JS エラー: {r['exceptionDetails'].get('exception', {}).get('description', r)}")
        return r.get("result", {}).get("value")

    def open(self, url):
        self.call("Page.navigate", url=url)
        for _ in range(1800):
            time.sleep(0.1)
            try:
                state = self.eval("[window.__ready === true, window.__error || null]")
            except RuntimeError:
                continue  # 読み込み中で実行コンテキストがまだ無い
            if state and state[1]:
                raise RuntimeError(f"図解ページのエラー: {state[1]}")
            if state and state[0]:
                return
        raise RuntimeError(f"ページの準備が終わりません: {url}")

    def shot(self, t, fmt):
        self.eval(f"window.renderAt({t:.5f})")
        opts = {"format": fmt}
        if fmt == "jpeg":
            opts["quality"] = 95
        return base64.b64decode(self.call("Page.captureScreenshot", **opts)["data"])

    def close(self):
        try:
            self.call("Browser.close")
        except Exception:
            pass
        try:
            self.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        shutil.rmtree(self.profile, ignore_errors=True)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def serve():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT / "graphics")))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{srv.server_address[1]}/index.html"


def audio_path():
    """BGM・効果音を混ぜた out/mix.wav があればそれを、なければナレーションだけを使う"""
    m = OUT / "mix.wav"
    b = OUT / "mix_bgm.wav"   # tools/bgm_mix.py が作る BGM 入り。mix.wav より新しいときだけ使う
    if b.exists() and m.exists() and b.stat().st_mtime >= m.stat().st_mtime:
        return b
    return m if m.exists() else OUT / "narration.wav"


def encode(chrome, tl, t0, t1, dest, with_audio=True):
    fps = int(os.environ.get("RENDER_FPS", tl["fps"]))
    tmp = dest.with_name(dest.stem + ".tmp.mp4")
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-"]
    if with_audio:
        cmd += ["-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", str(audio_path()), "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-preset", os.environ.get("RENDER_PRESET", "slow"), "-crf", os.environ.get("RENDER_CRF", "15"), "-pix_fmt", "yuv420p", "-r", str(fps), str(tmp)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round((t1 - t0) * fps))
    started = time.time()
    for i in range(n):
        ff.stdin.write(chrome.shot(t0 + i / fps, "jpeg"))
        if i % fps == 0:
            el = time.time() - started
            print(f"\r    {t0 + i / fps:7.1f} / {t1:.1f} 秒  ({(i + 1) / max(el, 1e-6):.1f} コマ/秒)", end="", flush=True)
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit(f"ffmpeg の書き出しに失敗しました: {dest}")
    tmp.replace(dest)
    print(f"\r    → {dest.name}  ({time.time() - started:.0f} 秒)            ")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", nargs="*", type=float)
    ap.add_argument("--range", nargs=2, type=float)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--gpu", action="store_true")
    ap.add_argument("--chunk", type=float, default=60.0)
    ap.add_argument("--redo", action="store_true", help="--all で作成済みの区間も作り直す")
    ap.add_argument("--part", help="k/m：--all のうち k 番目おきの区間だけ作る（結合しない）。並行して書き出す用")
    a = ap.parse_args()
    part = [int(x) for x in a.part.split("/")] if a.part else None
    sys.stdout.reconfigure(encoding="utf-8")
    tl = json.loads((OUT / "timeline.json").read_text(encoding="utf-8"))
    # GPU の無い環境では、1 コマ 1 露光＋4 倍の輪郭処理、影は街ごとに 1 回
    url = serve() + os.environ.get("RENDER_QUERY", "" if os.name == "nt" else "?samples=1&msaa=4&still=1")
    chrome = Chrome(tl["width"], tl["height"])
    try:
        if a.gpu:
            chrome.call("Page.navigate", url="about:blank")
            print(chrome.eval("(()=>{const c=document.createElement('canvas');const g=c.getContext('webgl2');if(!g)return 'WebGL2 なし';"
                              "const e=g.getExtension('WEBGL_debug_renderer_info');return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'不明'})()"))
            return
        if not a.all:
            chrome.open(url)
        if a.still is not None:
            (OUT / "stills").mkdir(parents=True, exist_ok=True)
            for t in a.still:
                p = OUT / "stills" / f"t_{t:07.2f}.png"
                p.write_bytes(chrome.shot(t, "png"))
                print(p)
        if a.range:
            (OUT / "parts").mkdir(parents=True, exist_ok=True)
            encode(chrome, tl, a.range[0], a.range[1], OUT / "parts" / f"range_{a.range[0]:07.2f}_{a.range[1]:07.2f}.mp4")
        if a.all:
            (OUT / "chunks").mkdir(parents=True, exist_ok=True)
            parts, t = [], 0.0
            while t < tl["duration"] - 1e-6:
                t1 = min(t + a.chunk, tl["duration"])
                p = OUT / "chunks" / f"chunk_{int(round(t)):05d}.mp4"
                if (a.redo or not p.exists()) and (not part or len(parts) % part[1] == part[0]):
                    chrome.open(url + ("&" if "?" in url else "?") + f"lo={t}&hi={t1}&t={t}")
                    encode(chrome, tl, t, t1, p, with_audio=False)
                parts.append(p)
                t = t1
            if part:
                return
            lst = OUT / "chunks" / "list.txt"
            lst.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
            r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                                "-i", str(audio_path()), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                                "-movflags", "+faststart", str(OUT / "final.mp4")])
            if r.returncode != 0:
                sys.exit("結合に失敗しました")
            print(OUT / "final.mp4")
    finally:
        chrome.close()


if __name__ == "__main__":
    main()
