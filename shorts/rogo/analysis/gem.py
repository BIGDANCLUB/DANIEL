"""Gemini に画像・動画（YouTube URL / ローカル mp4）とテキストを渡して答えを保存する小道具。
usage: python3 gem.py out.md prompt.txt [img:path] [yt:URL] [mp4:path] [file:URI] ...
"""
import base64, json, os, sys, time, urllib.request, mimetypes
K = os.environ["GEMINI_API_KEY"]
MODEL = os.environ.get("GEM_MODEL", "gemini-pro-latest")
B = "https://generativelanguage.googleapis.com"

def req(url, data=None, headers=None, method=None):
    h = {"x-goog-api-key": K, **(headers or {})}
    r = urllib.request.Request(url, data=data, headers=h, method=method)
    return urllib.request.urlopen(r, timeout=1800)

def upload(path):
    cache = path + ".gemfile"
    if os.path.exists(cache):
        uri = open(cache).read().strip()
        try:
            st = json.load(req(f"{B}/v1beta/{uri.split('/v1beta/')[1]}"))
            if st.get("state") == "ACTIVE": return uri
        except Exception: pass
    size = os.path.getsize(path)
    r = req(f"{B}/upload/v1beta/files", json.dumps({"file": {"display_name": os.path.basename(path)}}).encode(),
            {"X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
             "X-Goog-Upload-Header-Content-Length": str(size), "X-Goog-Upload-Header-Content-Type": "video/mp4",
             "Content-Type": "application/json"})
    up = r.headers["X-Goog-Upload-URL"]
    f = json.load(req(up, open(path, "rb").read(), {"X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"}))["file"]
    while f.get("state") == "PROCESSING":
        time.sleep(10); f = json.load(req(f"{B}/v1beta/{f['name']}"))
    open(cache, "w").write(f["uri"]); return f["uri"]

out, pf = sys.argv[1], sys.argv[2]
parts = []
for a in sys.argv[3:]:
    k, v = a.split(":", 1)
    if k == "img":
        parts.append({"inlineData": {"mimeType": mimetypes.guess_type(v)[0] or "image/jpeg", "data": base64.b64encode(open(v, "rb").read()).decode()}})
    elif k == "txt":
        parts.append({"text": v})
    elif k == "yt":
        parts.append({"fileData": {"fileUri": v, "mimeType": "video/*"}})
    elif k == "mp4":
        parts.append({"fileData": {"fileUri": upload(v), "mimeType": "video/mp4"}})
parts.append({"text": open(pf).read()})
body = {"contents": [{"parts": parts}], "generationConfig": {"temperature": 0.4, "mediaResolution": "MEDIA_RESOLUTION_LOW"}}
for t in range(4):
    try:
        d = json.load(req(f"{B}/v1beta/models/{MODEL}:generateContent", json.dumps(body).encode(), {"Content-Type": "application/json"}))
        txt = "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"])
        open(out, "w").write(txt); print("ok", out, len(txt), d.get("usageMetadata", {}).get("promptTokenCount")); break
    except urllib.error.HTTPError as e:
        print("err", e.code, e.read()[:400]); time.sleep(30)
