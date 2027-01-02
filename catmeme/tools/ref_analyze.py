"""参考動画（画面録画でもよい）を、項目ごとに数字で分析する（1/2 ユーザー指定：間・各シーンの秒数・セリフの速さ・映像の作り）。
python3 catmeme/tools/ref_analyze.py <動画> <作業フォルダ> [crop x,y,w,h]
やること：①動画の場所を見つけて切り出す ②字幕・場面の変わり目を全部ひろう ③番号つきの見本にして Gemini で字を読む ④同じ字の続きをまとめて「1行」にする
⑤音：無音の場所・音の立ち上がり ⑥Gemini に音と感情の流れを聞く。結果は 作業フォルダ/lines.json・stats.txt・gem_audio.txt"""
import base64, collections, glob, json, os, re, subprocess, sys, time, urllib.request
import cv2, numpy as np
src, W = sys.argv[1], sys.argv[2]; os.makedirs(W, exist_ok=True)
K = os.environ["GEMINI_API_KEY"]; MODEL = "gemini-3.8-flash"; H = {"x-goog-api-key": K}
def sh(*a): subprocess.run(a, check=True)
# ① 動画の場所
cap = cv2.VideoCapture(src); n = int(cap.get(7)); fps0 = cap.get(5); acc = None
for i in range(0, n, max(1, int(fps0 * 2))):
    cap.set(1, i); ok, x = cap.read()
    if not ok: break
    g = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.float32); acc = g if acc is None else np.maximum(acc, g)
if len(sys.argv) > 3: x0, y0, w, h = map(int, sys.argv[3].split(","))
else:
    ys, xs = np.nonzero(acc > 40); x0, y0 = int(xs.min()), int(ys.min()); w, h = int(xs.max()) - x0 + 1, int(ys.max()) - y0 + 1
w -= w % 2; h -= h % 2
print("動画の場所", x0, y0, w, h, "/", acc.shape[::-1], flush=True)
V = os.path.join(W, "v.mp4")
sh("ffmpeg", "-nostdin", "-v", "fatal", "-y", "-i", src, "-vf", f"crop={w}:{h}:{x0}:{y0},scale=1280:720:flags=lanczos,fps=30", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-c:a", "aac", "-b:a", "128k", V)
# ② 変わり目
cap = cv2.VideoCapture(V); prev = None; capd = []
while True:
    ok, x = cap.read()
    if not ok: break
    c = cv2.resize(x, (320, 180), interpolation=cv2.INTER_AREA).astype(np.float32)
    if prev is not None: capd.append(float((np.abs(c - prev).max(2) > 90).mean()))
    prev = c
capd = np.array(capd); fps = 30.0; cuts = []
for i in np.nonzero(capd > 0.012)[0]:
    if not cuts or i - cuts[-1] > int(0.4 * fps): cuts.append(int(i))
edges = [0.0] + [(c + 1) / fps for c in cuts] + [len(capd) / fps + 1 / fps]
beats = [(round(a, 2), round(b, 2)) for a, b in zip(edges[:-1], edges[1:]) if b - a > 0.25]
T = beats[-1][1]; print("変わり目", len(beats), "全体 %.0f秒" % T, flush=True)
# ③ 見本と読み取り
ims = []
for k, (a, b) in enumerate(beats):
    cap.set(1, int((a + min(b - a - 0.1, max(0.3, (b - a) * 0.7))) * fps)); ok, x = cap.read()
    x = cv2.resize(x, (480, 270), interpolation=cv2.INTER_AREA)
    cv2.rectangle(x, (0, 236), (150, 270), (0, 0, 0), -1); cv2.putText(x, "#%d %.1fs" % (k, b - a), (4, 262), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 255), 2); ims.append(x)
for f in glob.glob(os.path.join(W, "sheet_*.jpg")): os.remove(f)
for s in range(0, len(ims), 30):
    ch = ims[s:s + 30]
    while len(ch) % 5: ch.append(np.zeros((270, 480, 3), np.uint8))
    cv2.imwrite(os.path.join(W, "sheet_%02d.jpg" % (s // 30)), np.vstack([np.hstack(ch[r:r + 5]) for r in range(0, len(ch), 5)]), [cv2.IMWRITE_JPEG_QUALITY, 82])
P1 = """この画像は、猫ミームの解説動画のコマを番号つき（左下の黄色い字 #番号 と秒数）で並べたものです。各コマについて、画面の字をそのまま読み取って、JSONの配列だけを返してください。
各要素：{"i": 番号(整数), "place": 左上の場所の札（なければ ""）, "left": 左下の名札（なければ ""）, "right": 右下の名札（なければ ""。名札が3つある時は "a/b" のように / でつなぐ）,
"text": 字幕やセリフの字（改行は入れずにつなぐ。なければ ""）, "side": 字幕が画面の左寄りなら "L"、右寄りなら "R"、まん中なら "C",
"style": "normal"（ふつうの字幕）/ "shout"（赤や太い筆文字の大きな字）/ "sfx"（ドカーンなどの効果音の字）/ "title"（黒い画面にまん中の字）/ "none",
"insert": 画面に入っている絵や写真（"map" 地図 / "portrait" 肖像画 / "picture" 写真や絵 / "effect" 炎・爆発・雷などの演出 / "none"）, "bg": 背景をひとことで}
左下の名札は番号の黒い札で一部かくれています。読める範囲で推測してください。動画ではない画面（広告・再生ボタンなど）は "text": "広告" としてください。"""
def gem(parts, js=False, timeout=600):
    body = {"contents": [{"parts": parts}], "generationConfig": {"temperature": 0.1, **({"responseMimeType": "application/json"} if js else {})}}
    for _ in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent", data=json.dumps(body).encode(), headers={**H, "Content-Type": "application/json"}), timeout=timeout)
            return "".join(p.get("text", "") for p in json.load(r)["candidates"][0]["content"]["parts"])
        except Exception as e:
            print("ERR", type(e).__name__, (e.read().decode()[:200] if hasattr(e, "read") else str(e)[:200]).replace(K, "***"), flush=True); time.sleep(8)
    return ""
o = {}
for f in sorted(glob.glob(os.path.join(W, "sheet_*.jpg"))):
    t = gem([{"text": P1}, {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(open(f, "rb").read()).decode()}}], js=True, timeout=240)
    try:
        for a in json.loads(t): o[int(a["i"])] = a
    except Exception as e: print("読めない", f, e)
print("読めた", len(o), "/", len(beats), flush=True)
# ④ 1行にまとめる
norm = lambda s: re.sub(r"[\s　]", "", s or "")
L = []
for k, (a, b) in enumerate(beats):
    r = o.get(k, {}); t = norm(r.get("text"))
    if t == "広告": continue
    if L and L[-1]["text"] == t and t and L[-1]["place"] == norm(r.get("place")): L[-1]["b"] = b; continue
    L.append(dict(a=a, b=b, text=t, place=norm(r.get("place")), left=norm(r.get("left")), right=norm(r.get("right")), side=r.get("side"), style=r.get("style"), insert=r.get("insert"), bg=r.get("bg", "")))
json.dump(L, open(os.path.join(W, "lines.json"), "w"), ensure_ascii=False)
out = []
def P(*a): s = " ".join(str(x) for x in a); print(s, flush=True); out.append(s)
txt = [x for x in L if x["text"] and x["style"] in ("normal", "shout")]
dd = np.array([x["b"] - x["a"] for x in txt]); cc = np.array([len(x["text"]) for x in txt])
P("全体 %.0f秒 ／ 1行 %d ／ うちセリフ %d" % (T, len(L), len(txt)))
P("1行の長さ：平均 %.2f秒 中央 %.2f 10%% %.2f 25%% %.2f 75%% %.2f 90%% %.2f 最長 %.1f" % (dd.mean(), np.median(dd), *np.percentile(dd, [10, 25, 75, 90]), dd.max()))
P("1行の字数：平均 %.1f 中央 %.0f 90%% %.0f 最大 %d" % (cc.mean(), np.median(cc), np.percentile(cc, 90), cc.max()))
P("読む速さ：中央 %.1f字/秒 ／ 全体 %d字 ÷ %.0f秒 ＝ %.1f字/秒" % (np.median(cc / dd), cc.sum(), T, cc.sum() / T))
for lo, hi in ((1, 5), (6, 10), (11, 15), (16, 20), (21, 60)):
    m = (cc >= lo) & (cc <= hi)
    if m.sum(): P("  字数 %2d〜%2d：%3d行 平均 %.2f秒" % (lo, hi, m.sum(), dd[m].mean()))
P("長さの分布：", {k: int(((dd >= a) & (dd < b)).sum()) for k, (a, b) in {"〜1秒": (0, 1), "1〜1.5": (1, 1.5), "1.5〜2": (1.5, 2), "2〜3": (2, 3), "3〜4": (3, 4), "4秒〜": (4, 99)}.items()})
P("種類：", dict(collections.Counter(x["style"] for x in L)), "／入れた絵：", dict(collections.Counter(x["insert"] for x in L)))
sc = []
for x in L:
    k = (x["place"], x["bg"][:3])
    if sc and sc[-1][0] == k: sc[-1][2] = x["b"]; sc[-1][3] += 1
    else: sc.append([k, x["a"], x["b"], 1])
sd = np.array([s[2] - s[1] for s in sc]); P("場面：%d個 ／ 長さ 平均 %.1f秒 中央 %.1f 最長 %.1f ／ 1場面の行数 平均 %.1f" % (len(sc), sd.mean(), np.median(sd), sd.max(), np.mean([s[3] for s in sc])))
P("場所の札：", collections.Counter(x["place"] for x in L).most_common(12))
nm = collections.Counter(p for x in L for q in (x["left"], x["right"]) for p in q.split("/") if p); P("名札：", nm.most_common(14))
s_ = [x["side"] for x in txt if x["side"] in ("L", "R")]; alt = sum(1 for a, b in zip(s_, s_[1:]) if a != b); P("字幕の左右：L %d R %d C %d ／ 交代 %d回・同じ側が続く %d回" % (s_.count("L"), s_.count("R"), sum(1 for x in txt if x["side"] == "C"), alt, len(s_) - 1 - alt))
P("黒い画面の字：", [(round(x["a"], 1), round(x["b"] - x["a"], 1), x["text"]) for x in L if x["style"] == "title"])
P("大きな筆文字：", [(round(x["a"], 1), x["text"]) for x in L if x["style"] == "shout"])
P("効果音の字：", [(round(x["a"], 1), x["text"]) for x in L if x["style"] == "sfx"])
P("--- 冒頭35秒")
for x in L:
    if x["a"] < 35: P("%5.1f〜%5.1f (%.1f) [%s|%s|%s] %s%s ｜%s" % (x["a"], x["b"], x["b"] - x["a"], x["place"], x["left"], x["right"], x["text"], "" if x["style"] == "normal" else " <" + str(x["style"]) + ">", x["insert"]))
# ⑤ 音
sh("ffmpeg", "-nostdin", "-v", "fatal", "-y", "-i", V, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", os.path.join(W, "a.f32"))
x = np.fromfile(os.path.join(W, "a.f32"), np.float32); sr = 16000; wn = int(0.05 * sr)
e = np.array([20 * np.log10(np.sqrt((x[i:i + wn] ** 2).mean()) + 1e-9) for i in range(0, len(x) - wn, wn)])
runs = []; s0 = None
for i, v in enumerate(e < -45):
    if v and s0 is None: s0 = i
    if (not v) and s0 is not None:
        if (i - s0) * 0.05 >= 0.3: runs.append((round(s0 * 0.05, 1), round((i - s0) * 0.05, 2)))
        s0 = None
P("--- 音：無音（0.3秒以上）", len(runs), runs[:30])
on = []
for i in np.nonzero((e[1:] - e[:-1]) > 8)[0]:
    if not on or i - on[-1] > 4: on.append(i)
P("音の立ち上がり %d回 ＝ %.1f秒に1回" % (len(on), len(x) / sr / max(1, len(on))))
open(os.path.join(W, "stats.txt"), "w").write("\n".join(out))
# ⑥ Gemini に音と感情の流れを聞く
S2 = os.path.join(W, "v_s.mp4"); sh("ffmpeg", "-nostdin", "-v", "fatal", "-y", "-i", V, "-vf", "scale=640:360,fps=10", "-c:v", "libx264", "-preset", "fast", "-crf", "28", "-c:a", "aac", "-b:a", "96k", S2)
sz = os.path.getsize(S2)
r = urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/upload/v1beta/files", data=json.dumps({"file": {"display_name": "ref"}}).encode(), headers={**H, "X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start", "X-Goog-Upload-Header-Content-Length": str(sz), "X-Goog-Upload-Header-Content-Type": "video/mp4", "Content-Type": "application/json"}), timeout=60)
r = urllib.request.urlopen(urllib.request.Request(r.headers["X-Goog-Upload-URL"], data=open(S2, "rb").read(), headers={"Content-Length": str(sz), "X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"}), timeout=900)
fi = json.load(r)["file"]
for _ in range(80):
    if fi.get("state") == "ACTIVE": break
    time.sleep(5); fi = json.load(urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/" + fi["name"], headers=H), timeout=60))
P2 = """これは猫ミームの解説動画です。おもに「音」と「感情の流れ」を分析してください。日本語で、項目ごとに箇条書きで。時刻は mm:ss。分からない所は「分からない」と書く。
1. 声：ナレーションや合成音声はあるか。猫などのミーム音声の頻度と種類。
2. BGM：曲数、切りかわる時刻と雰囲気と場面、BGMが止まる時刻と場面。
3. 効果音：多い種類、1コマにいくつ、連打する所。
4. 音の間：音のない間の時刻・長さ・意図。
5. 音量のバランス。
6. 感情の流れ：30〜60秒ごとに「視聴者の感情」と「それを作っている物」。
7. 冒頭15秒と最後30秒の作り。
8. 話の組み立て：つかみ→本編の章立て→オチ。笑いの型（くり返し・ツッコミ・落差など）。"""
t = gem([{"file_data": {"mime_type": "video/mp4", "file_uri": fi["uri"]}}, {"text": P2}], timeout=900)
open(os.path.join(W, "gem_audio.txt"), "w").write(t); print("音の分析", len(t), "字")
