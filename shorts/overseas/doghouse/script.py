"""DH-001 v3. Each chapter moves from trouble through action to proof and a name."""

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
    "box",
    "Our corgi trots through a door cut smack in the middle of a huge wooden box.",
    "大きな箱のまん中からコーギーが入る。",
)
line("big", "There. A doghouse!", "上から見ると広々。")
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
    "ground",
    "But rain soaks the ground. Moisture creeps up through the boards. Cold paws!",
    "床にしみ、足が冷たい。",
    "DOWNPOUR",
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
    "pool", "But rain pools on top. A seam leaks. Bullseye.", "平屋根の水が頭にぽたり。"
)
line("slope", "Tilt it back. Extend the front.", "傾けてひさしを伸ばす。")
line("runoff", "Water runs off behind him. Dry doorstep!", "背面へ流れ、入口も乾く。")
line("roof", "That's a sloped roof.", "片流れの屋根。", label="SLOPED ROOF")

line("hard", "Try sleeping on those hard boards.", "床が硬く、頭を上げる。")
line(
    "soft",
    "Let's give him our softest blanket. Better!",
    "柔らかい毛布が広がり、うとうと。",
)
line(
    "blanket",
    "Until he comes in covered in snow. It melts and soaks right through.",
    "雪まみれで入り、毛布がぬれる。",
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
    "But every trip outside leaves a golden trail.",
    "わらの道ができ、床板が見える。",
)
line("lip", "Add a low lip.", "低い敷居。")
line("step", "He steps over. Straw stays in.", "わらは残る。")
line("chin", "Instant chin rest!", "あごのせ。")
line("sill", "That's the door sill.", "敷居。", label="DOOR SILL")
line(
    "proud",
    "By the way, Welsh farmers bred corgis to herd cattle. Tough little legs. Still need dry beds!",
    "牛を追った犬。胸を張る。",
)

line(
    "metal",
    "By morning his water is frozen. His tongue nearly sticks to the metal!",
    "器の水が凍り、舌がつきかける。",
    "ICY MORNING",
)
line(
    "water",
    "Switch to plastic with an electric heater. A tube protects the cord.",
    "加熱式の樹脂の器。コードを管で守る。",
)
line(
    "drink",
    "Snow everywhere. He can drink! Check the water often.",
    "雪でも飲める。こまめに見る。",
)
line("bowl", "That's his heated bowl.", "加熱式の器。", label="HEATED BOWL")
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
    "Now the boards fit so tightly that his breath collects in beads. Drip! Even mold.",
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
    "Replace damp or dirty straw. That tiny doorway leaves the back out of reach.",
    "小さな入口から奥の汚れたわらに届かない。",
)
line("hinge", "So the lid swings up. A rod holds it.", "屋根を開き棒で支える。")
line(
    "fresh", "Old straw out, fresh straw in. In he dives!", "上から交換。犬が飛びこむ。"
)
line("lid", "That's a hinged roof.", "蝶番付きの屋根。", label="HINGED ROOF")

line("ready", "There. Absolutely perfect.", "完成をひと呼吸。")
line(
    "winter",
    "Then comes the winter wind. Remember that door in the middle?",
    "同じ正面から中央の入口を初めて赤丸で示す。",
    "GUSTS",
)
line("line", "Snow flies straight into bed!", "寝床まで一直線。")
line("away", "Turn the house away from the wind.", "風に背を向ける。")
line("calm", "Listen. Quiet.", "静かに眠る。")
line(
    "shift",
    "Until the wind shifts overnight. Right up his nose!",
    "夜に風向きが変わりまた鼻先へ。",
    "WIND SHIFT",
)
line("flap", "Hang a soft split curtain.", "割れた幕を下げる。")
line("push", "He nudges through. A little better.", "鼻で押して入り、幕が戻る。")
line("door", "That's the door flap.", "入口の幕。", label="DOOR FLAP")
line(
    "leak",
    "But every time it lifts, cold air finds his bed right behind it.",
    "幕のすき間から寝床へ風。",
)
line(
    "plan",
    "Look at these plans from an animal welfare group. Two rooms!",
    "動物保護団体の図面。二部屋。",
)
line(
    "offset",
    "Move the door to the edge. A dividing wall makes a short hall.",
    "端の入口、壁と廊下。",
)
line(
    "path",
    "Follow those paws down the hall, around the corner and into bed.",
    "入って曲がり、壁の裏で眠る。",
)
line(
    "wind",
    "Same gust, straight down the hall. Most of the wind hits wood. Those ears don't even twitch.",
    "同じ風が奥に当たり、大半が犬をそれる。",
)
line("wall", "That's the windbreak.", "風よけ。", label="THE WINDBREAK")

line(
    "summer",
    "Summer sun scorches the roof. He's panting.",
    "屋根が焼け、犬が出てくる。",
    "SUMMER",
)
line("shade", "Find a tree. Off comes the flap.", "木の下へ。幕を外す。")
line("breeze", "A breeze. A nap.", "風に吹かれて昼寝。")
line("tree", "Summer shade.", "夏の木陰。", label="SUMMER SHADE")
line("today", "Got a door in the middle? Today,", "まん中が入口なら。")
line(
    "rotate", "face it away from winter winds,", "向きを変える。", label="TURN IT AWAY"
)
line("hang", "hang a flap,", "幕を下げる。", label="HANG A FLAP")
line(
    "swap",
    "and trade that blanket for dry straw.",
    "毛布をわらに。",
    label="USE DRY STRAW",
)
line(
    "inside",
    "But when it drops below freezing, bring your dog indoors.",
    "氷点下は家の中へ。",
    "BELOW FREEZING",
    "BRING HIM IN",
)
line("home", "His best doghouse is yours.", "明かりのついた玄関へ。")
line("loop", "And to think it all started when...", "始まりは…")
DESCRIPTION = "This is a simplified animation. Sizes depend on your dog and your climate. In freezing weather, bring your dog indoors."
if __name__ == "__main__":
    count = 0
    for i, row in enumerate(LINES):
        print(i, round(count * 0.29, 1), row["scene"], row["ja"], row["label"])
        count += len(words(row["text"]))
    print(count)
