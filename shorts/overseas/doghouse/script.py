"""DH-001 v2. Each chapter moves from trouble through action to proof and a name."""

import re


def words(text):
    return re.findall(r"[a-z]+(?:'[a-z]+)*", text.lower().replace("’", "'"))


LINES = []


def line(scene, text, ja, heading="", label=""):
    LINES.append(
        dict(
            scene=scene,
            text=text,
            ja=ja,
            heading=heading,
            label=label,
            ring="",
            arrow="",
        )
    )


line(
    "deck",
    "His favorite place to nap is right under this deck.",
    "デッキの下で気持ちよく眠る。",
)
line(
    "mud",
    "Then rain washes in. His toes disappear into the mud.",
    "雨水が流れ込み、泥で足が見えない。",
    "DOWNPOUR",
)
line(
    "shell", "So we give him walls all around and a roof.", "四方を囲み、屋根をのせる。"
)
line(
    "dry",
    "Still raining. Dry dog. Look at that tail!",
    "雨の中でぬれずにしっぽを振る。",
)
line("house", "His very own doghouse.", "自分の犬小屋。", label="DOGHOUSE")

line(
    "ground",
    "But moisture creeps up from the ground. Cold paws! The edges start to rot.",
    "床にしみ、足が冷たい。板の端が傷み始める。",
)
line(
    "lift",
    "Up it goes on blocks, at least two inches, about five centimeters.",
    "ブロックにのせる。",
    label="2 in+ / 5 cm+",
)
line(
    "drain",
    "Water passes underneath. Air dries the boards. Down he goes.",
    "水と風が通り、乾いて伏せる。",
)
line("floor", "That's a raised floor.", "上げ床。", label="RAISED FLOOR")

line(
    "pool",
    "But a puddle forms on the flat roof. A seam leaks. Bullseye.",
    "平屋根に水たまり。頭にぽたり。",
)
line(
    "slope", "So we tilt it back and extend the front.", "屋根を傾けてひさしを伸ばす。"
)
line(
    "runoff",
    "Rain pours off behind him. Even his doorstep stays dry.",
    "背面へ流れ、入口も乾く。",
)
line("roof", "That's a sloped roof.", "片流れの屋根。", label="SLOPED ROOF")

line(
    "big", "We made it extra roomy so he could sprawl.", "ゆったりした部屋に小さな犬。"
)
line(
    "frost",
    "Then the first frost hits. He's shivering. All that space is hard to warm with just his body heat.",
    "初霜にふるえる。熱が届かない。",
    "FROSTY NIGHT",
)
line("fit", "So the walls move closer.", "部屋を縮める。")
line(
    "turn",
    "He can still stand, turn and lie down.",
    "立つ、回る、伏せる。",
    label="STAND · TURN · LIE",
)
line(
    "warm",
    "Same chilly night. Now he's warm enough to stretch.",
    "同じ寒い夜に足を伸ばす。",
)
line("size", "That's the right size.", "ちょうどの広さ。", label="THE RIGHT SIZE")

line(
    "blanket",
    "But snow melts off his coat and soaks his blanket.",
    "雪が解け毛布にしみる。",
)
line(
    "ice",
    "Overnight it freezes solid. Hear that? He's huddled in the corner.",
    "凍った毛布をたたき、すみへ。",
    "OVERNIGHT",
)
line(
    "straw",
    "Out comes the blanket. In goes a deep layer of dry straw.",
    "毛布を出し、乾いたわらを厚く入れる。",
)
line(
    "nest", "He digs, spins, burrows in and falls asleep.", "掘って回ってもぐり、眠る。"
)
line("bed", "That's his straw bed.", "わらの寝床。", label="STRAW BED")

line(
    "trail",
    "But every trip outside leaves a golden trail. Pretty soon, bare boards.",
    "出るたびにわらの道。床板が見える。",
)
line("lip", "So we add a low lip.", "低い敷居を付ける。")
line("step", "He steps over. The straw stays put.", "犬だけまたいで、わらは中。")
line("chin", "And look, a chin rest!", "あごをのせる。")
line("sill", "That's the door sill.", "敷居。", label="DOOR SILL")

line(
    "winter",
    "But the entrance catches the winter wind. There go his ears!",
    "冬の風にわらと耳が舞う。",
    "GUSTS",
)
line("away", "So we turn the whole place away from it.", "風に背を向ける。")
line(
    "calm",
    "The gusts slide past. Dry, warm, no draft. Sweet dreams.",
    "風が横を通り、ひと安心。",
)
line(
    "shift",
    "Until the wind shifts in the middle of the night.",
    "一夜、風向きが変わる。",
    "WIND SHIFT",
)
line(
    "line",
    "Now it's a straight shot from the doorway to his nose.",
    "入口から鼻まで一直線。",
)
line(
    "offset",
    "So we slide the opening sideways and put a short wall just inside.",
    "入口を端に寄せ、すぐ内側に壁。",
)
line(
    "path",
    "He slips in, turns the corner, and curls up behind it.",
    "犬が入って曲がり、丸くなる。",
)
line(
    "wind",
    "The gust hits the back wall. Most of the wind misses him.",
    "風は奥に当たり、大半が犬をそれる。",
)
line("wall", "That's the windbreak.", "風よけ。", label="THE WINDBREAK")

line(
    "powder",
    "Powder still drifts down the passage. Right onto his nose.",
    "通路と鼻に雪。",
)
line("flap", "So we hang a soft curtain with a split.", "割れた幕を下げる。")
line(
    "push",
    "A nudge, a wiggle, and it swings shut behind him.",
    "鼻で押し、お尻が抜け、閉まる。",
)
line("clear", "Snow outside. Dry passage.", "雪は外で止まる。")
line("door", "That's the door flap.", "入口の幕。", label="DOOR FLAP")

line(
    "loss",
    "But warmth slips through thin boards. He curls tighter.",
    "薄い板から熱が逃げる。",
)
line(
    "foam",
    "Foam goes along the walls and floor, covered with wood so he can't chew the foam.",
    "壁と床に発泡板。木で覆う。",
)
line("retain", "Heat stays in. He unwinds.", "熱が戻り、体をゆるめる。")
line("lining", "That's insulation.", "断熱。", label="INSULATION")

line(
    "damp",
    "Now he's sealed in with his own damp breath. A drip on his nose. Even mold.",
    "息がこもり、水滴とかび。",
)
line(
    "vent",
    "So we open a little hole up high under a rain hood.",
    "高い所に雨よけ付きの穴。",
)
line("steam", "Moisture escapes. The walls dry.", "湿気が抜けて壁が乾く。")
line("air", "That's the air vent.", "通気口。", label="AIR VENT")

line(
    "reach",
    "Replace damp or dirty straw. But that little wall blocks your reach.",
    "湿ったり汚れたりしたら交換。壁で届かない。",
)
line("hinge", "So the lid swings up. A rod holds it.", "屋根を開き棒で支える。")
line(
    "fresh", "Old straw out, fresh straw in. In he dives!", "上から交換。犬が飛びこむ。"
)
line("lid", "That's a hinged roof.", "蝶番付きの屋根。", label="HINGED ROOF")

line(
    "metal",
    "Overnight his water turns to ice. His tongue nearly sticks to the metal!",
    "器の水が凍り、舌がつきかける。",
    "HARD FREEZE",
)
line(
    "water",
    "Switch to heated plastic. A tube protects the cord.",
    "加熱式の樹脂の器。コードを管で守る。",
)
line("drink", "Snow all around. Liquid water. Listen to him drink.", "雪でも飲める。")
line("bowl", "That's his heated bowl.", "加熱式の器。", label="HEATED BOWL")

line(
    "summer",
    "Summer sun scorches the roof. He's panting.",
    "屋根が焼け、犬が出てくる。",
    "SUMMER",
)
line("shade", "Under the tree it goes. Off comes the flap.", "木の下へ。幕を外す。")
line("breeze", "In comes the breeze. Down goes that chin.", "風に吹かれて昼寝。")
line("tree", "That's summer shade.", "夏の木陰。", label="SUMMER SHADE")

line(
    "ready",
    "All set? Even with insulation, a doghouse has its limits.",
    "完成。でも氷点下は小屋だけでは足りない。",
)
line(
    "inside",
    "When it drops below freezing, bring your dog indoors with you.",
    "家の中へ。",
    "BELOW FREEZING",
    "BRING HIM IN",
)
line(
    "recap",
    "Remember that little wall. Make the wind turn a corner.",
    "あの壁で風に角を曲がらせる。",
)
line("loop", "And after all that, would you believe...", "それだけやっても、なんと…")
DESCRIPTION = "This is a simplified animation. Sizes depend on your dog and your climate. In freezing weather, bring your dog indoors."
if __name__ == "__main__":
    count = 0
    for i, row in enumerate(LINES):
        print(i, round(count * 0.29, 1), row["scene"], row["ja"], row["label"])
        count += len(words(row["text"]))
    print(count)
