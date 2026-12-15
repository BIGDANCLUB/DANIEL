"""DM-002 台本 v2 の全セリフを Gemini TTS で作る（水無瀬=Leda、金森=Algenib、警察官=Schedar）。"""
import json, os, sys, wave
sys.path.insert(0, "/home/user/DANIEL/shorts")
import tts_gemini as TG

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lines"); os.makedirs(OUT, exist_ok=True)
CAST = {
    "minase": ("Leda", "19歳の日本人女子大生。アニメのヒロインを演じる声優のような、高めで澄んだ、かわいい声。まっすぐで正義感がある。"),
    "kanamori": ("Algenib", "39歳の日本人男性。ガラが悪く、小金持ちぶった嫌味な男。だみ声ぎみで、がさつ。人を見下した話し方。アニメの悪役のように大げさに。"),
    "police": ("Schedar", "40代後半の日本人男性の警察官（高速道路交通警察隊）。低めの落ち着いた声で、ていねいだが、きっぱり。"),
}
SCENE = "縦型ショートの寸劇（ドライブマナー）。渋滞した高速道路と、その路肩。ナレーションはなし。"
NOTES = "アニメのように感情をはっきり、テンポよく。前後に間をあけず、すぐ話し始めてすぐ終わる。「路肩」は『ろかた』と平らに（頭を高くしない）読む。"
LINES = [  # 台本 v3 の番号
    ("01", "kanamori", "チッ、全然進まねぇ…", "いらいら、独り言"),
    ("02", "kanamori", "ゴルフ、遅れちまう！", "あせって"),
    ("03", "kanamori", "路肩、空いてんじゃん", "にやりと悪だくみ"),
    ("05", "minase", "えっ、そこ路肩ですよ！？", "おどろいて、思わず独り言"),
    ("06", "kanamori", "じゃ、お先〜", "前を向いたまま、得意げな独り言"),
    ("07", "kanamori", "待ってられるかよ", "得意げに"),
    ("08", "kanamori", "げっ、なんか落ちてる！", "あわてて"),
    ("09", "kanamori", "ちょっと入れてくれよ…", "弱気に、独り言"),
    ("11", "kanamori", "おい、入れろって！", "いらいらして、独り言"),
    ("13", "kanamori", "しょうがねぇ、よけて行くか", "ふてくされて"),
    ("16", "kanamori", "パンク…うそだろ…", "ぼうぜんとして"),
    ("18", "police", "おけがは？", "相手を気づかい、語尾を上げてやさしく問いかける（質問だと分かるように）"),
    ("19", "police", "路肩を走っていましたね", "ていねいだが、きっぱり"),
    ("20", "kanamori", "破片をよけただけっす！", "あわてて言いわけ"),
    ("21", "police", "その前から、見てましたよ", "冷静に、言いのがれを許さない"),
    ("22", "police", "こちら、反則金の手続きです", "事務的に、ていねいに"),
    ("23", "kanamori", "…はい", "しょんぼりと、小さく"),
    ("24", "minase", "あ、さっきの路肩の車…", "気づいて、少しあきれて"),
    ("25", "kanamori", "ゴルフも間に合わねぇし、反則金まで…", "泣き声で、情けなく"),
]

def dur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()

MODEL = os.environ.get("TTS_MODEL", TG.DEFAULTS["model"])
# どのモデルで作ったかを記録（3.8 の上限で仮に別モデルを使った行は、あとで作り直す）
MF = os.path.join(HERE, "models.json")
models = json.load(open(MF)) if os.path.exists(MF) else {}
meta = []
for n, who, text, tone in LINES:
    voice, prof = CAST[who]
    p = os.path.join(OUT, f"{n}_{who}.wav")
    limit = max(1.6, len(text) * 0.24 + 1.0)
    if os.environ.get("REDO_TEMP") and models.get(n, TG.DEFAULTS["model"]) != TG.DEFAULTS["model"] and os.path.exists(p):
        os.remove(p)
    for k in range(4):
        if os.path.exists(p) and dur(p) <= limit: break
        models[n] = MODEL
        tc = {**TG.DEFAULTS, "model": MODEL, "voice": voice,
              "style": f"# AUDIO PROFILE\n{prof}\n## THE SCENE\n{SCENE}\n### DIRECTOR'S NOTES\n{NOTES}"}
        TG.synthesize(tc, text, p, tone=tone)
        print(n, who, round(dur(p), 2), "limit", round(limit, 2), flush=True)
    meta.append(dict(n=n, who=who, voice=voice, model=models.get(n, TG.DEFAULTS["model"]), text=text, tone=tone, file=f"lines/{n}_{who}.wav", sec=round(dur(p), 3)))
json.dump(models, open(MF, "w"), indent=1)
json.dump(meta, open(os.path.join(HERE, "lines.json"), "w"), ensure_ascii=False, indent=1)
print("total speech", round(sum(m["sec"] for m in meta), 2))
