"""第1話の H3（MiniMax）計画 episode.json を作る。
timeline.json（声ができたあとの本当の時間割）があればそれで秒数を決め、なければ台本の字数からの見込みで決める。
usage: python3 h3/make_episode.py   （ep01 フォルダで実行）
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
sys.path.insert(0, os.path.dirname(EP))

FPS = 24
MAXF = 277          # 12秒まで
SMALL = " Movement starts immediately in the first frame."
NOSOUND = ", without intelligible words or music."

# (絵ID, 説明, video_prompt, soundscape)
SECTIONS = [
 # ---- 最初の約1分（つかみ）：8本
 ("A01_kura_dawn_snow", "つかみ：夜明け前の雪の酒蔵（雪・湯気）",
  "Static wide shot. Snow falls gently over the brewery, white steam rises and drifts from the roof vent into the dark blue sky, the warm window lights flicker softly." + SMALL,
  "Quiet snowy night before dawn, soft wind, faint hiss of steam"),
 ("A02_koshiki_steam", "つかみ：甑から湯気が立ちのぼる",
  "Static camera with a very slow push-in. Thick white steam billows up from the huge wooden rice steamer and swirls toward the dark beams, the bare bulb sways slightly." + SMALL,
  "Inside a brewery, roaring steam, bubbling water, creaking wood"),
 ("A04_shigeru_in_steam", "つかみ：湯気の中を米を運ぶ茂",
  "Static camera. The old man takes a few slow steps forward through the clouds of steam carrying the cloth bundle of steamed rice on his shoulder, steam swirling around him." + SMALL,
  "Footsteps of rubber boots on a wet floor, hissing steam"),
 ("A06_first_drop", "つかみ：細い口から新酒が流れ落ちる（後半の初しぼりでも使う）",
  "Static extreme close-up. Crystal-clear sake keeps flowing in a thin stream from the small spout, droplets sparkle and ripples spread in the vessel below." + SMALL,
  "Gentle trickling liquid in a quiet room"),
 ("A07_mai_offers_cup", "つかみ：舞が杯を差し出す（後半でも使う）",
  "Static camera. The young woman slowly holds the small white cup out a little further toward the old man and smiles shyly; the old man looks at it." + SMALL,
  "Quiet brewery room tone, faint dripping"),
 ("A08_shigeru_sip", "つかみ：茂が杯を口に運ぶ（後半でも使う）",
  "Static close-up. The old man, cup already at his lips, takes a slow sip, then lowers the cup a little and lets out a quiet contented breath, smiling with his eyes closed." + SMALL,
  "Near silence, a soft breath"),
 ("A11_kasujiru_steam", "つかみ：粕汁の湯気",
  "Static close-up. Warm steam rises and curls from the bowl of white soup, the surface shimmers slightly." + SMALL,
  "Quiet kitchen, faint simmering pot"),
 ("A13_kura_night_snow", "つかみ：雪の夜の酒蔵の入口（杉玉）",
  "Static shot. Snow falls steadily in front of the brewery entrance, the cedar ball sways very slightly, the lantern light flickers." + SMALL,
  "Silent snowy night, soft wind"),
 # ---- 本編のところどころ（部分の動き）：9本
 ("B10_stove_fire", "団地：石油ストーブの炎",
  "Static close-up. The orange flame inside the kerosene stove flickers and dances, faint steam rises from the kettle spout." + SMALL,
  "Soft roar of a kerosene stove, a ticking clock"),
 ("D02_train_window_snow", "電車の窓の外を雪景色が流れる",
  "Static camera inside the train. Snowy fields and mountains glide past the window from right to left, snowflakes streak by." + SMALL,
  "Rhythmic train wheels, muffled carriage hum"),
 ("D03_snow_station", "雪の駅に降りる茂",
  "Static wide shot. Snow falls gently, the old man steps down from the train into the deep snow, his breath puffs white." + SMALL,
  "Quiet rural station, falling snow, a train door"),
 ("D14_kasujiru_close", "はじめての夕飯：粕汁の湯気",
  "Static close-up. Steam rises from the bowl of sake-lees soup, a piece of daikon shifts slightly in the broth." + SMALL,
  "Warm kitchen, quiet chatter-free room tone, simmering"),
 ("G02_rice_washing", "冷たい水で米を洗う",
  "Static camera. Icy water churns as the old man's hands wash the rice in the tub, bubbles and ripples spread, his breath is white." + SMALL,
  "Splashing cold water, quiet brewery"),
 ("G08_kura_steam_full", "湯気でまっ白な蔵",
  "Static wide shot. Thick steam rolls slowly through the brewery, figures in white move as faint silhouettes through it, light beams shift." + SMALL,
  "Hissing steam, muffled footsteps"),
 ("G22_bath_window_snow", "風呂の窓の外で雪が降る",
  "Static shot. Snow falls silently outside the small frosted window, steam drifts slowly across the glass." + SMALL,
  "Quiet bathroom, a drop of water, soft wind outside"),
 ("I03_footbath", "駅前の足湯（湯気）",
  "Static shot. Steam rises from the hot water of the footbath, ripples move on the surface, light snow drifts down." + SMALL,
  "Trickling hot water, quiet town"),
 ("J12_cooling_pipe", "夜：タンクを冷やす（水が流れる）",
  "Static camera. Icy water rushes through the clear hoses, frost glitters on the tank, the woman and the old man tighten the cooling jacket." + SMALL,
  "Rushing water in hoses, hum of a chiller"),
 # ---- 最後：3本
 ("L11_wave_snow", "最後の日：雪の中で手をふる健太と舞",
  "Static shot. The young man and the woman wave goodbye in the falling snow, their breath white, snow drifting." + SMALL,
  "Soft falling snow, distant footsteps"),
 ("N12_shigeru_window_spring", "春の窓辺の茂",
  "Static shot. A gentle spring breeze moves the curtain, distant cherry blossom petals drift by, the old man smiles softly." + SMALL,
  "Spring breeze, birds chirping"),
 ("O01_endcard", "終わり画面：手をふる案内役",
  "Static camera. The cheerful old man waves his right hand side to side and smiles warmly, nodding slightly. The right half of the frame stays still." + SMALL,
  "Quiet bright room"),
]


def frames_for(sec):
    f = math.ceil(sec * FPS)
    k = max(1, math.ceil((f - 5) / 17))
    return min(17 * k + 5, MAXF)


def cut_times():
    tl = os.path.join(EP, "timeline.json")
    if os.path.exists(tl):
        t = json.load(open(tl, encoding="utf-8"))
        out = {}
        for c in t["cuts"]:
            if c.get("img"):
                out.setdefault(c["img"], []).append((c["start"], c["end"] - c["start"]))
        return out, "時間割（timeline.json）"
    import story
    out, t = {}, 0.0
    for c in story.parse(EP):
        st = t
        for it in c["items"]:
            t += it["pause"] if "pause" in it else len(it["say"]) / 4.7 + 0.35
        t += 0.55
        out.setdefault(c["img"], []).append((st, t - st))
    return out, "見込み（声ができたら作り直す）"


def main():
    times, src = cut_times()
    secs = []
    for iid, label, vp, ss in SECTIONS:
        occ = times[iid]
        longest = max(d for _, d in occ)
        f = frames_for(min(longest + 0.6, MAXF / FPS))
        secs.append({"id": iid, "label": label, "duration": round(f / FPS, 2), "frames": f,
                     "video_prompt": vp, "soundscape": ss + NOSOUND,
                     "start_in_video": ", ".join(f"{int(s // 60)}:{int(s % 60):02d}" for s, _ in occ),
                     "cut_seconds": round(longest, 1)})
    ep = {"id": "newch_ep01",
          "title": f"住みこみ還暦ものがたり 第1話（冬の酒蔵）H3 計画（秒数：{src}）",
          "format": {"h3": {"width": 1344, "height": 768}},
          "rules": "1本12秒まで・フレーム数は17k+5・24fps。LoRA lightx2v 4 step、chest/expressive/add_style は False、音楽なし。真っ黒なら seed を変えて2回まで。",
          "sections": secs}
    json.dump(ep, open(os.path.join(HERE, "episode.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    tot = sum(s["duration"] for s in secs)
    print(f"{len(secs)}本・合計 {tot:.0f} 秒（{src}）")


if __name__ == "__main__":
    main()
