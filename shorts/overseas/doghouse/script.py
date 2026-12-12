"""DH-001. Each row is a spoken beat. Repeated graphics stay up across beats."""

import re


def line(scene, text, ja, heading="", label="", ring="", arrow=""):
    return dict(
        scene=scene,
        text=text,
        ja=ja,
        heading=heading,
        label=label,
        ring=ring,
        arrow=arrow,
    )


def words(text):
    return re.findall(r"[a-z]+(?:'[a-z]+)*", text.lower().replace("’", "'"))


LINES = [
    line(
        "deck",
        "Your deck has a leak. He found it with his nose.",
        "デッキの雨漏りを鼻で発見。",
    ),
    line(
        "drop",
        "He ducks under the boards to get out of the rain, and a drop lands right between his eyes.",
        "雨宿りのつもりが眉間にぽたり。",
        "RAIN",
    ),
    line(
        "mud",
        "Now look at his paws. His favorite patch of dirt is now mud.",
        "お気に入りの土も泥に。",
        "RAIN",
        ring="puddle",
    ),
    line(
        "shell",
        "Let's build him a little house with walls on every side, a doorway, and a roof.",
        "周りを壁で囲み、入口と屋根を作る。",
    ),
    line(
        "ground",
        "But put a wooden floor directly on wet ground and the wood can start to rot.",
        "地面に直置きすると床が腐り始めることも。",
        ring="base",
    ),
    line(
        "lift",
        "So set the house on blocks. Leave at least two inches, about five centimeters, between the ground and the underside of the floor.",
        "ブロックで地面から床下まで最低約5センチ空ける。",
        label="2 in+ / 5 cm+",
    ),
    line(
        "slope",
        "Give the roof a slope so rain runs off the back. See that dry spot by his paws?",
        "屋根を傾け雨を後ろへ流す。",
        arrow="runoff",
    ),
    line(
        "eave",
        "That's the overhang. It reaches out past the door to help keep the rain out.",
        "入口から張り出すひさしで雨を防ぐ。",
        label="OVERHANG",
        ring="eave",
    ),
    line(
        "fit",
        "How big? Ask the guy moving in.",
        "広さは住む本人に試してもらおう。",
        "ROOM TO MOVE",
    ),
    line(
        "turn",
        "Can he stand up straight, turn all the way around and lie down with his legs stretched out?",
        "立って一周して脚を伸ばせるかな。",
        label="STAND · TURN · LIE",
    ),
    line(
        "warm",
        "Perfect. Make it much bigger and he'll have a hard time warming that extra space with his body heat.",
        "広すぎると体温で暖まりにくい。",
    ),
    line(
        "blanket",
        "Now for his bed. A blanket feels cozy until it gets wet. It can hold moisture and even freeze.",
        "毛布は湿気をためて凍ることも。",
        "BEDDING",
    ),
    line(
        "straw",
        "So give him a deep bed of dry straw. Change it whenever it gets damp or dirty.",
        "乾いたわらを厚く敷き、湿ったり汚れたりしたら交換。",
        label="DRY STRAW",
    ),
    line(
        "lip",
        "But watch what comes out with those feet. Add a low lip across the doorway to keep the straw in.",
        "わらが出ないよう入口に低い敷居。",
        ring="lip",
    ),
    line(
        "chin",
        "Keep it low enough to step over. Apparently it also makes a very nice chin rest.",
        "またげる高さ。あごをのせるにもちょうどいい。",
    ),
    line(
        "winter",
        "Here's what wakes him up. A gust of wind goes straight through that opening and ruffles his ears.",
        "風が吹き込んで耳がひらり。",
        "WINTER",
        arrow="gust",
    ),
    line(
        "away",
        "So face the entrance away from the usual winter wind. Nice and quiet again, until the wind changes direction.",
        "冬の風を背にしても風向きは変わる。",
        "WINTER",
        arrow="change",
    ),
    line(
        "line",
        "There's a straight line from the yard to his bed. Let's break that line.",
        "庭から寝床へ一直線の通り道を変えよう。",
        arrow="straight",
    ),
    line(
        "offset",
        "Slide the doorway over to the side. Now follow his nose.",
        "入口を端へ。鼻の先を追って。",
        ring="offset",
    ),
    line(
        "path",
        "In he goes, around the corner, and finally, here comes the rest of him.",
        "鼻から曲がって、最後にお尻も。",
        arrow="prints",
    ),
    line(
        "wall",
        "Put a short wall between that path and his bed. That's the windbreak.",
        "通路と寝床を隔てる壁が風よけ。",
        label="THE WINDBREAK",
        ring="partition",
    ),
    line(
        "wind",
        "Watch the next gust. It shoots down the passage. Most of that wind misses the spot where he's sleeping.",
        "まっすぐ入る風の大半が寝床をそれる。",
        label="THE WINDBREAK",
        arrow="passage",
    ),
    line(
        "flap",
        "Slow the draft with a flexible flap. A little push with his nose and he's through.",
        "柔らかな幕でも風を弱める。鼻で押して通過。",
        label="DOOR FLAP",
    ),
    line(
        "foam",
        "For insulation, fit sheets of foam inside the walls and under the floor.",
        "床と壁の内側に発泡板を入れて断熱。",
        label="FOAM BOARD",
    ),
    line(
        "cover",
        "Then cover the foam with a solid wood lining so those curious teeth can't get at it.",
        "かじれないよう木の内ばりで覆う。",
        label="WOOD LINING",
    ),
    line(
        "vent",
        "With the flap closed, damp air needs a way out. A small covered vent lets moisture escape and helps keep rain out.",
        "幕を閉めても雨よけつき通気口から湿気を逃がす。",
        label="AIR VENT",
        ring="vent",
        arrow="vapor",
    ),
    line(
        "hinge",
        "And how do you reach the back at cleaning time? Hinge the roof and lift it.",
        "掃除はちょうつがいで屋根を開けて。",
        "CLEANUP",
    ),
    line(
        "stay",
        "A support rod holds it open while you clear out the old bedding and put in fresh straw.",
        "棒で支え、古いわらを出して新しくする。",
        label="SUPPORT ROD",
        ring="stay",
    ),
    line(
        "water",
        "Now check his water. A wet tongue can stick to freezing metal. Choose a heated bowl made of plastic.",
        "凍った金属に舌がくっつくことも。加熱式の樹脂の器を。",
        "WATER",
    ),
    line(
        "cord",
        "Run the cord through a protective tube to guard against chewing and water. Check often to see that the water hasn't frozen.",
        "コードを管で守り、水が凍っていないかこまめに確認。",
        label="PROTECTIVE TUBE",
        ring="tube",
    ),
    line(
        "summer",
        "When summer comes, move the house into the shade. Take the flap off, let the breeze through and keep fresh water handy.",
        "夏は木陰へ。幕を外して風を通し、新鮮な水を。",
        "SUMMER",
        arrow="breeze",
    ),
    line(
        "inside",
        "And on cold nights? When the temperature drops below freezing, bring your dog indoors. Even an insulated doghouse has its limits.",
        "氷点下の夜は必ず人の家の中へ。",
        "BELOW FREEZING",
        "BRING HIM IN",
    ),
    line(
        "recap",
        "My favorite part? That little wall. He gets to curl up, and the wind has to turn a corner.",
        "小さな壁で犬は丸まり、風には角を曲がらせる。",
        ring="recap",
        arrow="corner",
    ),
    line(
        "loop",
        "And if you're wondering why he's sniffing around under there again, remember...",
        "また下を嗅いでいるのは、ほら…",
    ),
]
DESCRIPTION = "This is a simplified animation. Sizes depend on your dog and your climate. In freezing weather, bring your dog indoors."
if __name__ == "__main__":
    print(sum(len(words(l["text"])) for l in LINES))
