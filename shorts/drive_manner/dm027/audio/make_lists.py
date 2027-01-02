"""script.txt（番号|声|録る文|気持ち|アクセント|字幕）→ lines.json・accent_kana.json・rec.json（脇役は dm023 の話し方、金森は dm010 の録り方を一字も変えずに使う）"""
import json
V23 = json.load(open("../../dm023/audio/nat_kana.json")); K10 = json.load(open("../../dm010/audio/takes_kanamori.json")); v = V23["voices"]
say = {"sailor": "フェリーの船員。明るく、にこにこしている。", "hoso": "フェリーの船内放送の係。やわらかく、ていねい。", "shima": "小さな島の港の窓口の人。のんびりして、にこにこしている。", "kakari": "フェリー乗り場の係員。まじめで、やさしい。"}
def role(base, text): s = v[base]["style"]; h, t = s.split("\n# 話し方"); first = h.split("\n")[1].split("。")[0]; return {"gemini": v[base]["gemini"], "style": "# AUDIO PROFILE\n" + first + "。東京生まれ。" + text + "\n# 話し方" + t}
voices = {"kakari": role("staff", say["kakari"]), "sailor": role("taiko", say["sailor"]), "hoso": role("clerk", say["hoso"]), "shima": role("farmer", say["shima"]), "otoko": v["otoko"], "ojisan": {"gemini": "Charon", "style": "# AUDIO PROFILE\n50代後半の日本人男性。東京生まれ。フェリー乗り場の現場の責任者。とても声が大きく、せっかちで、こわい。太くて低い声。\n# 話し方" + v["priest"]["style"].split("\n# 話し方")[1]}, "kanamori": K10["voices"]["kanamori"]}
R = [l.rstrip("\n").split("|") for l in open("script.txt") if l.strip()]; L, K, T = [], {}, {}
for n, who, rec, tone, acc, *cap in R:
    L.append(dict(n=n, who=who, text=(cap or [rec])[0] or rec, file=f"lines/{n}_{who}.wav")); K[n] = acc; T[n] = rec
json.dump(L, open("lines.json", "w"), ensure_ascii=False, indent=1); json.dump(K, open("accent_kana.json", "w"), ensure_ascii=False, indent=0); json.dump(T, open("accent_text.json", "w"), ensure_ascii=False, indent=0)
for name, common, pick in (("rec_k", K10["common"], lambda w: w == "kanamori"), ("rec_o", V23["common"], lambda w: w != "kanamori")):
    json.dump(dict(common=common, voices=voices, lines=[dict(who=w, say=s, tone=t, out=f"takes/{n}_{w}.wav") for n, w, s, t, *_ in R if pick(w)]), open(name + ".json", "w"), ensure_ascii=False, indent=0)
print(len(L), "セリフ", sum(r[1] == "kanamori" for r in R), "が金森")
