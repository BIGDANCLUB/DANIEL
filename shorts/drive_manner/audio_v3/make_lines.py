"""DM-001 v3.1 の全セリフを Gemini TTS で作る（水無瀬=Leda、金森=Algenib、店員=Achird）。
出力：lines/NN_<who>.wav（24kHz mono）と lines.json（番号・話す人・セリフ・長さ）。
"""
import json, os, sys, wave
sys.path.insert(0, "/home/user/DANIEL/shorts")
import tts_gemini as TG

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lines"); os.makedirs(OUT, exist_ok=True)
CAST = {
    "minase": ("Leda", "19歳の日本人女子大生。アニメのヒロインを演じる声優のような、高めで澄んだ、かわいい声。まっすぐで正義感がある。"),
    "kanamori": ("Algenib", "39歳の日本人男性。ガラが悪く、小金持ちぶった嫌味な男。だみ声ぎみで、がさつ。人を見下した話し方。アニメの悪役のように大げさに。"),
    "staff": ("Achird", "20代後半の日本人男性の喫茶店員。やさしく、ていねいで、はっきりした接客の声。"),
}
SCENE = "縦型ショートの寸劇（ドライブマナー）。喫茶店前のコインパーキング。ナレーションはなし。"
NOTES = "アニメのように感情を大げさに、テンポよく。前後に間をあけず、すぐ話し始めてすぐ終わる。"
LINES = [
    (1, "kanamori", "隣に停められて傷ついたら、たまんねぇし…", "ぶつぶつ独り言。小声で不満げに"),
    (2, "kanamori", "2台分、使っとこ", "にやりと悪だくみ。得意げに"),
    (3, "minase", "あの、そこ2台分ですよ！", "相手の非をはっきり注意する。少しむっとして、まっすぐ"),
    (4, "kanamori", "は？知ってるけど？", "見下して、速く。鼻で笑う感じ"),
    (5, "kanamori", "残クレで買ったんだよ。返す時、金かかったらどうすんだ！", "いらだって、逆ギレ気味に早口で"),
    (6, "minase", "ここ、5分で板が上がりますよ？", "冷静に、少しあきれて"),
    (7, "kanamori", "5分もかかんねぇって", "軽く手をひらひら。なめた感じで"),
    (8, "kanamori", "限定プリン、あと1個！ラッキー", "子どものようにうれしそうに"),
    (9, "staff", "あの黒いお車、お客様のですか？", "ていねいに、確かめるように"),
    (10, "kanamori", "俺のだけど？", "見下して、にやにや"),
    (11, "staff", "恐れ入りますが、1枠に停め直してください", "ていねいだが、きっぱり"),
    (12, "kanamori", "チッ、しょうがねぇ、戻るか", "舌打ちして、いらだちながら"),
    (14, "kanamori", "まずい、あと1分！", "あせって早口で"),
    (15, "kanamori", "…5分、たっちゃった", "ぼうぜんとして、力なく"),
    (17, "kanamori", "うそだろぉ！？", "絶叫。大げさに"),
    (19, "kanamori", "両方で…800円かよ", "泣きそうな声で、がっくりと"),
    (20, "kanamori", "プ、プリンは！？", "あせって、息を切らして"),
    (21, "staff", "申し訳ございません、ちょうど売り切れました", "ていねいに、申し訳なさそうに"),
    (22, "minase", "いただきまーす♪", "とてもうれしそうに、明るく"),
    (23, "kanamori", "俺のプリン…", "泣き声で、情けなく"),
]

def dur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()

meta = []
for n, who, text, tone in LINES:
    voice, prof = CAST[who]
    p = os.path.join(OUT, f"{n:02d}_{who}.wav")
    limit = max(1.6, len(text) * 0.24 + 1.0)
    for k in range(4):
        if os.path.exists(p) and dur(p) <= limit: break
        tc = {**TG.DEFAULTS, "voice": voice,
              "style": f"# AUDIO PROFILE\n{prof}\n## THE SCENE\n{SCENE}\n### DIRECTOR'S NOTES\n{NOTES}"}
        TG.synthesize(tc, text, p, tone=tone)
        print(n, who, round(dur(p), 2), "limit", round(limit, 2), flush=True)
    meta.append(dict(n=n, who=who, voice=voice, text=text, tone=tone, file=f"lines/{n:02d}_{who}.wav", sec=round(dur(p), 3)))
json.dump(meta, open(os.path.join(HERE, "lines.json"), "w"), ensure_ascii=False, indent=1)
print("total speech", round(sum(m["sec"] for m in meta), 2))
