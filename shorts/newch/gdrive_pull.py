"""Google ドライブの「リンクを知っている全員」フォルダから、絵を images/、動画（.mp4）を clips/ に取りこむ（新しいもの・変わったものだけ）。

usage: python3 gdrive_pull.py ep01 <フォルダのURLかID>
"""
import html, json, os, re, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))


def list_folder(fid):
    """公開フォルダの中身（名前と ID）を、埋めこみ表示のページから読む。"""
    req = urllib.request.Request(f"https://drive.google.com/embeddedfolderview?id={fid}#list",
                                 headers={"User-Agent": "Mozilla/5.0"})
    s = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    out = []
    for m in re.finditer(r'<div class="flip-entry" id="entry-([\w-]+)".*?<div class="flip-entry-title">(.*?)</div>', s, re.S):
        out.append((m.group(1), html.unescape(m.group(2)).strip()))
    if not out and "flip-entry" not in s:
        sys.exit("フォルダの中身を読めませんでした。共有が「リンクを知っている全員」になっているか確認してください。")
    return out


def main():
    ep = os.path.join(HERE, sys.argv[1])
    m = re.search(r"folders/([\w-]+)", sys.argv[2])
    fid = m.group(1) if m else sys.argv[2]
    dst = os.path.join(ep, "images")
    os.makedirs(dst, exist_ok=True)
    logp = os.path.join(dst, ".gdrive.json")
    log = json.load(open(logp)) if os.path.exists(logp) else {}
    files = list_folder(fid)
    new = 0
    for gid, name in files:
        is_clip = bool(re.search(r"\.mp4$", name, re.I))
        if not is_clip and not re.search(r"\.(png|jpe?g|webp)$", name, re.I):
            print("  とばす（絵・動画ではない）:", name)
            continue
        if log.get(name) == gid and (os.path.exists(os.path.join(dst, name)) or os.path.exists(os.path.join(ep, "clips", name))):
            continue
        d2 = os.path.join(ep, "clips") if is_clip else dst
        os.makedirs(d2, exist_ok=True)
        out = os.path.join(d2, name)
        url = f"https://drive.usercontent.google.com/download?id={gid}&export=download&confirm=t"
        r = subprocess.run(["curl", "-sL", "-m", "300", "-o", out + ".part", "-w", "%{http_code}", url], capture_output=True, text=True)
        head = open(out + ".part", "rb").read(16) if os.path.exists(out + ".part") else b""
        if r.stdout != "200" or head.startswith(b"<"):
            print("  取りこめませんでした:", name, r.stdout)
            if os.path.exists(out + ".part"):
                os.remove(out + ".part")
            continue
        os.replace(out + ".part", out)
        log[name] = gid
        new += 1
        print("  取りこみ:", name, os.path.getsize(out) // 1024, "KB")
    json.dump(log, open(logp, "w"), ensure_ascii=False, indent=1)
    print(f"フォルダ内 {len(files)} 件 / 新しく取りこみ {new} 枚")


if __name__ == "__main__":
    main()
