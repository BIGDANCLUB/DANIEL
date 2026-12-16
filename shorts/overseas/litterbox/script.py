"""Paws & Plans • LB-007. Each caption has a FACTS reference and a drawing cue."""

import re


def words(text):
    return re.findall(r"[a-z]+(?:'[a-z]+)*", text.lower().replace("’", "'"))


LINES = []


def line(scene, text, ja, facts, meaning, heading="", label=""):
    LINES.append(
        {
            "scene": scene,
            "text": text,
            "ja": ja,
            "facts": facts,
            "meaning": meaning,
            "heading": heading,
            "label": label,
            "ring": "",
            "arrow": "",
        }
    )


BREAKS = [0]
line(
    "plain",
    "Even a plain plastic tub,",
    "洗濯室。空の小箱に寄る。",
    "1,6,7",
    "ただのプラスチックの箱でも、",
)
line(
    "pour",
    "once you pour in some litter,",
    "袖のある手が袋から砂を注ぐ。",
    "2,3",
    "砂を入れたら、",
)
line(
    "home",
    "is already a litter box.",
    "引いて箱、止まった洗濯機、かごと器。",
    "1,6,7",
    "もう猫のトイレです。",
)
line(
    "front",
    "But only half the cat fits.",
    "前足は箱の中。後ろは外。",
    "1",
    "でも、猫が半分しか入らない。",
    "TOO SMALL",
)
line(
    "back",
    "The other half is still waiting.",
    "おしりに寄り、しっぽが揺れる。",
    "1",
    "残りの半分はまだ順番待ち。",
)
line(
    "stuck",
    "She tries to turn around. No luck.",
    "上から。曲がりかけて戻る。",
    "1",
    "向きを変えようとしても、無理。",
)
line(
    "swap",
    "So give her a bigger tub.",
    "大箱を下ろす。",
    "1",
    "そこで、大きい箱を用意します。",
)
line(
    "length",
    "Aim for at least one and a half times her length.",
    "猫と箱を並べ、長さを示す。",
    "1",
    "目安は体の長さの少なくとも1.5倍。",
    "1.5x",
)
line(
    "turn",
    "Same cat. One full turn.",
    "箱の中を真上近くから一回転。",
    "1",
    "同じ猫が、ぐるりとひと回り。",
)
line(
    "size",
    "Big enough.",
    "横から全身。",
    "1",
    "これなら十分な広さ。",
    label="BIG ENOUGH",
)
BREAKS.append(len(LINES))
line(
    "flowers",
    "But why does it smell like roses?",
    "花印の袋。砂から花が浮く。引き。",
    "2",
    "でも、どうしてバラの香りがするの？",
    "THE LITTER",
)
line("sniff", "One sniff...", "鼻を近づける。", "2", "ひと嗅ぎして…")
line(
    "sneeze",
    "and there goes the whole cat.",
    "くしゃみ。顔をそむけて後ずさり。",
    "2",
    "今度は丸ごと逃げちゃった。",
)
line(
    "fine",
    "Most cats prefer fine, unscented litter that clumps.",
    "青い袋と細かい粒。",
    "2",
    "多くの猫は香りのない、細かく固まる砂が好き。",
)
line(
    "mix",
    "Mix the new litter in a little at a time.",
    "前の砂に少しずつ足す。",
    "12",
    "新しい砂は少しずつ混ぜてね。",
)
line(
    "again",
    "Same nose. Another sniff.",
    "同じ向きで鼻を近づける。",
    "2",
    "同じ鼻でもうひと嗅ぎ。",
)
line("enter", "In she goes.", "ふちを越えて中へ。", "2", "入りました。")
line("scent", "Unscented.", "落ち着いた顔。", "2", "無香料です。", label="UNSCENTED")
BREAKS.append(len(LINES))
line(
    "sound",
    "But listen to that little paw.",
    "白い前足を追う。",
    "3",
    "でも、あの小さな足の音を聞いて。",
    "THAT SOUND",
)
line(
    "scrape",
    "She's scratching the plastic.",
    "薄い層の下の青緑色がのぞく。",
    "3",
    "プラスチックをひっかいてる。",
)
line(
    "thin",
    "There's barely enough litter to move.",
    "上から薄い層を見る。",
    "3",
    "動かせる砂がほとんどありません。",
)
line(
    "more",
    "So pour in some more.",
    "砂の面が上がる。",
    "3",
    "そこで、もう少し足します。",
)
line(
    "dig",
    "Same paw. Now she can dig a hole",
    "前足の下から砂が飛ぶ。",
    "3",
    "同じ前足で、今度は穴が掘れて、",
)
line(
    "cover",
    "and cover it right back up.",
    "反対側から砂をかける。",
    "3",
    "すぐにまた埋められます。",
)
line(
    "depth",
    "Deep enough to dig.",
    "砂が落ち着く。",
    "3",
    "掘れる深さです。",
    label="DEEP ENOUGH TO DIG",
)
BREAKS.append(len(LINES))
line(
    "days",
    "But skip a few days...",
    "朝の光。固まりが順々に増える。",
    "4",
    "でも、何日か放っておくと…",
    "DAYS LATER",
)
line(
    "clumps",
    "and the clumps take over.",
    "引き。かごと器も入れる。",
    "4,6,7",
    "固まりだらけ。",
)
line(
    "paws",
    "Count the paws on that rim.",
    "ふちに並ぶ白い足を追う。",
    "4",
    "ふちの足を数えてみて。",
)
line("four", "All four.", "上から四つの足と困り顔。", "4", "全部、4本。")
line(
    "scoop",
    "So scoop out the clumps every day.",
    "スコップで灰色の丸だけ拾う。",
    "4",
    "だから固まりは毎日すくいます。",
)
line(
    "soap",
    "Regularly empty the box and wash it",
    "砂を空にし、泡でこする。",
    "4",
    "定期的に中身を空にして、箱を洗います。",
)
line(
    "mild",
    "with mild, unscented soap.",
    "無地の石けんと泡。",
    "4",
    "香りのない、おだやかな石けんで。",
)
line(
    "clean",
    "Add fresh litter. Where are those paws now?",
    "きれいな砂に前足が着く。",
    "4",
    "新しい砂を入れたら、あの足はどこ？",
)
line("inside", "All four inside.", "同じく上から、今度は中に。", "4", "4本とも中です。")
line(
    "daily",
    "Scoop every day.",
    "清潔な箱を引いて見せる。",
    "4",
    "毎日すくおう。",
    label="SCOOP EVERY DAY",
)
BREAKS.append(len(LINES))
line(
    "only",
    "But that's her only box.",
    "洗濯室の箱がぽつん。",
    "5",
    "でも、箱はこれだけ。",
    "JUST ONE?",
)
line(
    "far",
    "What if she's way across the house",
    "ろうかの先に猫。",
    "5",
    "家の反対側にいて、",
)
line(
    "hurry",
    "and she needs to go right now?",
    "急いで走り出す。",
    "5",
    "今すぐ行きたくなったら？",
)
line(
    "count",
    "Plan for one box per cat, plus one.",
    "最初の箱を示してから、別の箱へ。",
    "5",
    "猫1匹にひとつ、それにもうひとつ用意します。",
    "cats + 1",
)
line(
    "hall",
    "For her, that's two boxes in separate spots.",
    "ろうかの先の壁ぎわに紫の箱。",
    "5",
    "この子には別々の所にふたつ。",
)
line(
    "near",
    "Same long hall. Now it's a short walk.",
    "同じ猫が少し歩けば箱に着く。",
    "5",
    "同じ長いろうかでも、少し歩けば着きます。",
)
line(
    "extra",
    "One extra box.",
    "紫の箱に前足を入れる。",
    "5",
    "もうひとつの箱です。",
    label="ONE EXTRA BOX",
)
BREAKS.append(len(LINES))
line(
    "perfect",
    "There. Perfect.",
    "最初の箱にきらり。",
    "1,2,3,4,5",
    "よし、これで完璧。",
)
line(
    "pause",
    "So why does she stop at the door...",
    "戸口で片足を上げたまま。",
    "6,7",
    "じゃあ、どうして戸口で止まって…",
)
line("away", "and walk away?", "背を向ける。", "6,7", "行ってしまうの？")
line(
    "morning",
    "By morning, this box is spotless.",
    "朝、平らなままの砂。",
    "6,7",
    "朝になっても、こっちはぴかぴか。",
    "MORNING",
)
line(
    "used",
    "Only the second one has been used.",
    "紫の箱だけに小さな固まり。",
    "5,6",
    "使ったのはもうひとつだけ。",
)
line(
    "rewind",
    "Rewind. Look past the cat.",
    "大きい箱から小さい箱へ逆送り。",
    "6,7",
    "巻き戻そう。猫の向こうを見て。",
    "REWIND",
)
line(
    "where",
    "Where has that first box been all along?",
    "冒頭と同じ引き。まだ丸なし。",
    "6,7",
    "最初の箱は、ずっとどこにあった？",
)
line(
    "drum",
    "Right beside the washing machine.",
    "初めて丸で扉を囲む。",
    "7",
    "洗濯機のすぐ横。",
)
line(
    "meals",
    "And right next to her food and water.",
    "器を丸で囲む。",
    "6",
    "しかもごはんと水のすぐ隣。",
)
BREAKS.append(len(LINES))
line(
    "spin",
    "Here comes the spin cycle.",
    "横からドラムが回り出す。",
    "7",
    "脱水が始まるよ。",
)
line(
    "bolt",
    "There goes the cat.",
    "びくっとしてとび出す。",
    "7",
    "猫はとんでいっちゃった。",
)
line(
    "step",
    "So slide the box a step away.",
    "同じ部屋のまま箱をずらす。",
    "7",
    "箱を一歩分ずらしてみよう。",
)
line(
    "rattle",
    "Another rattle. Another jump.",
    "また洗濯機が揺れてびっくり。",
    "7",
    "またガタガタ。やっぱりびくっ。",
)
line(
    "separate",
    "Let's move her bowls to another room.",
    "器だけ持ち上げ、別の部屋へ。",
    "6",
    "器は別の部屋に移そう。",
)
line("dinner", "She can eat here.", "離れた部屋でごはん。", "6", "ここでごはん。")
line(
    "corner",
    "Now give the box a quiet corner,",
    "緑の壁の角に最初の箱を置く。",
    "6,8",
    "今度は箱を静かな角に置きます。",
)
line(
    "view",
    "away from busy feet, with a view of the room.",
    "角から見わたす。人の通り道を外す。",
    "6,8",
    "人があまり通らず、部屋を見わたせる所。",
)
line(
    "distant",
    "Same spin cycle. Can you even hear it?",
    "遠い脱水音。耳を少し動かす。",
    "7",
    "同じ脱水音。聞こえるかな？",
)
line("slow", "She takes her time.", "ゆっくり入る。", "6,7", "ゆっくり入ります。")
line("dig2", "A little digging.", "前足で掘る。", "3,6", "少し掘って、")
line("cover2", "A little covering.", "向きを変えて砂をかける。", "3,6", "少しかけて、")
line(
    "tail",
    "And up goes that tail.",
    "しっぽを立て、外へ歩く。",
    "6,7",
    "しっぽがぴん。",
)
line(
    "quiet",
    "A quiet corner.",
    "居間の角を引いて見る。",
    "6,7,8",
    "静かな角です。",
    label="A QUIET CORNER",
)
BREAKS.append(len(LINES))
line(
    "today",
    "Check your setup today.",
    "カメラに顔を向ける。",
    "1,2,4,5,6,7",
    "今日、確かめてみて。",
    "TODAY",
)
line(
    "checksize",
    "At least one and a half times her length?",
    "猫と箱の長さ。",
    "1",
    "体の長さの1.5倍以上？",
    "1.5x",
)
line("checkfine", "Unscented litter?", "青い袋。", "2", "砂は無香料？")
line("checkclean", "Scooped every day?", "スコップを上げる。", "4", "毎日すくってる？")
line(
    "checkcount",
    "One box per cat, plus one?",
    "ろうかの箱。",
    "5",
    "猫の数にもうひとつ？",
    "cats + 1",
)
line(
    "checkroom",
    "Far from noisy machines and meals?",
    "居間の角。",
    "6,7",
    "うるさい機械やごはんから離れてる？",
)
line(
    "simple",
    "This is a simplified animation.",
    "猫の全身。",
    "9",
    "これは簡略化したアニメです。",
)
line(
    "different",
    "Every cat is different.",
    "耳と首を傾ける。",
    "9",
    "猫によって違います。",
)
line(
    "stop",
    "If your cat suddenly stops using the litter box,",
    "落ち着いた顔に寄る。",
    "11",
    "急にトイレを使わなくなったら、",
)
line(
    "vet",
    "call your vet first.",
    "まっすぐこちらを見る。",
    "11",
    "まず獣医さんに電話してね。",
    "CALL YOUR VET",
)
line(
    "loop",
    "And to think, it all started with...",
    "最初の空箱に戻る。",
    "1,6,7",
    "そういえば、すべての始まりは…",
)
BREAKS.append(len(LINES))
if __name__ == "__main__":
    print(BREAKS, len(words(" ".join(x["text"] for x in LINES))))
