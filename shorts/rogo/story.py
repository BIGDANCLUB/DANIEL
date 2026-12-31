"""老後の失敗談シリーズ：台本（script.txt / slides.json）を読み、VOICEVOX で声を作り、時間割（timeline.json）を作る。

usage: python3 story.py ep01          # 足りない声だけ作って timeline.json を書く
"""
import hashlib, json, os, re, subprocess, sys, urllib.parse, urllib.request, wave

HERE = os.path.dirname(os.path.abspath(__file__))
VV = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")


def parse(ep):
    """script.txt → cuts のリスト。cut = {img, chapter, items:[...]}。item = line / pause / slide"""
    cuts, chapter = [], None
    for raw in open(os.path.join(ep, "script.txt"), encoding="utf-8"):
        s = raw.rstrip("\n").strip()
        if not s or s.startswith("# "):
            continue
        if s.startswith("= "):
            chapter = s[2:].strip()
            continue
        if s.startswith("@"):
            cuts.append({"img": s[1:].strip(), "chapter": chapter, "items": []})
            chapter = None
            continue
        if s.startswith("#SLIDE"):
            cuts.append({"slide": s[1:].strip(), "chapter": chapter, "items": []})
            chapter = None
            continue
        if s.startswith("~"):
            cuts[-1]["items"].append({"pause": float(s[1:])})
            continue
        if s.startswith("! "):                          # 効果音：「! ファイル名 [音量dB]」。次の声と同時に鳴る
            a = s[2:].split()
            cuts[-1]["items"].append({"se": a[0], "db": float(a[1]) if len(a) > 1 else 0.0})
            continue
        m = re.match(r"^([^:：]+)[:：]\s*(.*)$", s)
        if not m:
            sys.exit("読めない行: " + s)
        who, body = m.group(1).strip(), m.group(2)
        tone = None
        mt = re.search(r"\{([^{}]*)\}", body)             # {…} は読み方の指示（Gemini 用）。行のどこに書いても字幕には出さない
        if mt:
            tone, body = mt.group(1).strip(), (body[:mt.start()].rstrip() + " " + body[mt.end():].strip()).strip()
        if "{" in body or "}" in body:
            sys.exit("読み方の指示 {…} の書き方がおかしい行: " + s)
        text, _, say = body.partition("|")
        text = text.strip()
        say = say.strip() or text.replace("/", "")
        say = yomi(say)
        it = {"who": who, "text": text, "say": say}
        if tone:
            it["tone"] = tone
        cuts[-1]["items"].append(it)
    return cuts


YOMI = []           # main() で config の "yomi"（[[正規表現, 読み], …]）を入れる。まちがえて読まれやすい語を、声に出す文だけ直す


def yomi(say):
    for a, b in YOMI:
        say = re.sub(a, b, say)
    return say


def expand_slides(ep, cuts, cfg=None):
    """#SLIDE の cut に、スライドの各行の読み上げを items として入れる。"""
    sl = json.load(open(os.path.join(ep, "slides.json"), encoding="utf-8"))
    for c in cuts:
        if "slide" not in c:
            continue
        d = sl[c["slide"]]
        c["data"] = d
        items = [{"who": "N", "say": yomi(d["intro"]["say"]), "step": 0}]
        rows = d.get("rows") or d.get("items")
        for i, r in enumerate(rows):
            items.append({"who": "N", "say": yomi(r["say"]), "step": i + 1})
        if "total" in d:
            items.append({"who": "N", "say": yomi(d["total"]["say"]), "step": len(rows) + 1})
        items.append({"pause": cfg.get("slide_pause", 1.2) if cfg else 1.2})
        c["items"] = items
    return cuts


def synth(cfg, who, text, out):
    v = cfg["voices"][who]
    q = urllib.request.urlopen(urllib.request.Request(
        f"{VV}/audio_query?speaker={v['id']}&text={urllib.parse.quote(text)}", method="POST")).read()
    q = json.loads(q)
    q["speedScale"] = v.get("speed", 1.0)
    q["pitchScale"] = v.get("pitch", 0.0)
    q["prePhonemeLength"] = 0.05
    q["postPhonemeLength"] = 0.05
    q["outputSamplingRate"] = 48000
    w = urllib.request.urlopen(urllib.request.Request(
        f"{VV}/synthesis?speaker={v['id']}", data=json.dumps(q).encode(),
        headers={"Content-Type": "application/json"}, method="POST")).read()
    open(out, "wb").write(w)


def dur(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def build(ep, upto=None):
    cfg = json.load(open(os.path.join(ep, "config.json"), encoding="utf-8"))
    YOMI[:] = cfg.get("yomi", [])
    cuts = expand_slides(ep, parse(ep), cfg)
    gem = cfg.get("engine") == "gemini"
    vdir = os.path.join(ep, "voice_gemini" if gem else "voice")
    os.makedirs(vdir, exist_ok=True)
    if upto is not None:                      # 確認用：最初の upto 個の章だけ
        k, n_ch = 0, 0
        for k, c in enumerate(cuts):
            if c.get("chapter"):
                n_ch += 1
                if n_ch > upto:
                    break
        else:
            k = len(cuts)
        cuts = cuts[:k]
    if gem:
        import gemini_voice as gv
        gv.ensure(cfg, [(it["who"], it["say"], it.get("tone")) for c in cuts for it in c["items"] if "say" in it], vdir)
    t = 0.0
    prev_img = None
    n = 0
    for ci, c in enumerate(cuts):
        new_img = c.get("img") != prev_img or "slide" in c
        if ci > 0 and new_img:
            t += cfg["gap_cut"] - cfg["gap"]
        c["start"] = round(t, 3)
        c["new_img"] = bool(new_img)
        for it in c["items"]:
            if "pause" in it:
                t += it["pause"]
                continue
            if "se" in it:
                it["t"] = round(t, 3)
                continue
            v = cfg["voices"][it["who"]]
            if gem:
                key = gv.key(v, it["say"], it.get("tone"))
            else:
                key = hashlib.sha1(json.dumps([v, it["say"]], ensure_ascii=False).encode()).hexdigest()[:12]
            path = os.path.join(vdir, f"{key}.wav")
            if not os.path.exists(path):
                synth(cfg, it["who"], it["say"], path)
                n += 1
            it["wav"] = os.path.relpath(path, ep)
            it["t"] = round(t, 3)
            it["d"] = round(dur(path), 3)
            t += it["d"] + cfg["gap"]
        c["end"] = round(t, 3)
        prev_img = c.get("img") if "slide" not in c else None
    tl = {"duration": round(t + 1.0, 3), "cuts": cuts}
    name = "timeline.json" if upto is None else "timeline_sample.json"
    json.dump(tl, open(os.path.join(ep, name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if upto is not None:
        print(f"確認用 {t:.1f} 秒")
        return tl
    print(f"新しく作った声 {n} 本 / 全体 {t/60:.1f} 分 / 絵の切りかえ {sum(c['new_img'] for c in cuts)} 回")
    # 章（YouTube チャプター）
    ch = [(c["start"], c["chapter"]) for c in cuts if c.get("chapter")]
    with open(os.path.join(ep, "chapters.txt"), "w", encoding="utf-8") as f:
        for s, name in ch:
            f.write(f"{int(s//60)}:{int(s%60):02d} {name}\n")
    return tl


if __name__ == "__main__":
    up = int(sys.argv[sys.argv.index("--sample") + 1]) if "--sample" in sys.argv else None
    build(os.path.join(HERE, sys.argv[1]), up)
