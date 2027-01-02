"""script.txt（番号|声|録る文|気持ち|アクセント|字幕）→ lines.json・accent_kana.json・rec.json。男の声は voice_test の見本1（Fenrir。ユーザー決定）と同じ言い方"""
import json
V = json.load(open("../../dm023/audio/nat_kana.json")); v = V["voices"]; A = json.load(open("../voice_test/v.json"))["voices"]["a"]
talk = v["clerk"]["style"].split("\n# 話し方")[1]; voices = {"otoko": A, "minase": v["minase"], "police": v["police"], "ten": {"gemini": "Despina", "style": "# AUDIO PROFILE\n20代後半の日本人女性。東京生まれ。レンタカー店の店員。明るく、ていねい。言うべきことは、はっきり言う。\n# 話し方" + talk}}
R = [l.rstrip("\n").split("|") for l in open("script.txt") if l.strip()]; L, K, T = [], {}, {}
for n, who, rec, tone, acc, *cap in R:
    L.append(dict(n=n, who=who, text=(cap or [rec])[0] or rec, file=f"lines/{n}_{who}.wav")); K[n] = acc; T[n] = rec
json.dump(L, open("lines.json", "w"), ensure_ascii=False, indent=1); json.dump(K, open("accent_kana.json", "w"), ensure_ascii=False, indent=0); json.dump(T, open("accent_text.json", "w"), ensure_ascii=False, indent=0)
for name, pick in (("rec_m", lambda w: w == "otoko"), ("rec_o", lambda w: w != "otoko")):
    json.dump(dict(common=V["common"], voices=voices, lines=[dict(who=w, say=s, tone=t, out=f"takes/{n}_{w}.wav") for n, w, s, t, *_ in R if pick(w) and n not in ("02", "06")]), open(name + ".json", "w"), ensure_ascii=False, indent=0)
print(len(L), "セリフ")
