"""Paws & Plans • RB-006. Each caption has a FACTS reference and a drawing cue."""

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
    "Even a plain wooden hutch,",
    "夏の日なた。小屋の低い屋根から金網へ寄る。",
    "1,2,10",
    "ただの木の小屋でも、",
)
line(
    "set",
    "once you set a rabbit inside,",
    "手袋でおしりと胸を支え、左側に下ろす。",
    "1,2",
    "うさぎを入れたら、",
)
line(
    "home",
    "is already a rabbit home.",
    "引いて空いた右側も見せる。",
    "2,11",
    "もう、うさぎの家です。",
)
line(
    "feet",
    "But watch her back feet.",
    "後ろ足に寄る。",
    "1",
    "でも、後ろ足を見て。",
    "WIRE FLOOR",
)
line(
    "dance",
    "Left foot up. Right foot up.",
    "左右交互に上げる。",
    "1",
    "左足、ひょい。右足、ひょい。",
)
line(
    "wire",
    "Standing on wire over time can hurt her feet.",
    "足元から困り顔へ。",
    "1",
    "長く金網に立つと、足をいためることがあります。",
)
line(
    "board",
    "So slide in a solid board.",
    "小屋を空にして板を入れる。",
    "1",
    "そこで、平らな板を入れて、",
)
line(
    "mat",
    "Roll out a soft mat.",
    "青緑のマットを広げる。",
    "1",
    "やわらかい敷物を広げます。",
)
line(
    "rest",
    "Same feet. Now look how far they stretch.",
    "同じ足から引く。後ろへ伸ばす。",
    "1,2",
    "同じ足が、ほら、こんなに伸びた。",
)
line(
    "solid",
    "A solid floor.",
    "寝顔と空いた場所。",
    "1",
    "これが、板の床。",
    label="SOLID FLOOR",
)
BREAKS.append(len(LINES))
line(
    "bonk",
    "But when she tries to stand up... bonk.",
    "立とうとして天井で止まる。",
    "2",
    "でも立ち上がろうとすると、こつん。",
    "THE HUTCH",
)
line(
    "wall",
    "One hop, and there's the wall.",
    "短く跳ねて横の壁。",
    "2",
    "ひと跳びで、もう壁です。",
)
line(
    "small",
    "A hutch by itself is too small.",
    "天井と壁が迫る小屋全体へ。",
    "2",
    "小屋だけでは狭すぎます。",
)
line(
    "open",
    "So open that door into a big exercise pen.",
    "右の戸を開き、囲いへつなぐ。",
    "2,3",
    "戸を開けて、広い運動場につなげます。",
)
line(
    "stand",
    "Try standing up again. All the way!",
    "今度は後ろ足でまっすぐ立つ。",
    "2",
    "もう一度、立ってみて。ぐんと上まで！",
)
line(
    "run",
    "Now she can hop, stretch out and run.",
    "追いかけながら足の伸びを映す。",
    "2",
    "跳ねて、体を伸ばして、走れます。",
)
line(
    "twist",
    "Did she just twist in midair?",
    "とびはねて体をひねり着地。",
    "2",
    "今、空中でひねった？",
)
line(
    "room",
    "That's room to run.",
    "左に着地、右の芝まで引く。",
    "2,3",
    "これなら走れるね。",
    label="ROOM TO RUN",
)
BREAKS.append(len(LINES))
line(
    "chew",
    "Wait. Is she eating the fence?",
    "囲いの木枠に鼻を寄せ、かじる。",
    "4",
    "待って。柵を食べてるの？",
    "THOSE TEETH",
)
line(
    "teeth",
    "Her teeth keep growing her whole life.",
    "横から口元に寄る。",
    "4",
    "歯は一生伸び続けます。",
)
line(
    "pile",
    "So give her a pile of grass hay",
    "手袋から干し草が積み重なる。",
    "5",
    "そこで、牧草の干し草をひと山。",
)
line(
    "size",
    "about as big as she is, every day.",
    "真横に並べて大きさを比べる。",
    "5",
    "毎日、体と同じくらいの大きさです。",
)
line(
    "more",
    "Keep it topped up so she never runs out.",
    "減った分を継ぎ足す。",
    "5",
    "いつでも食べられるように補充します。",
)
line(
    "jaw",
    "Watch that little jaw move from side to side.",
    "口元を正面から。横に動くあご。",
    "4",
    "小さなあごが横に動くところを見て。",
)
line(
    "grind",
    "Chewing hay helps wear those teeth down.",
    "斜め横からもぐもぐ。",
    "4",
    "干し草をかむと歯がすり減ります。",
)
line(
    "hay",
    "Hay, all day.",
    "引いて干し草の横の空間を見せる。",
    "5",
    "干し草は、一日中。",
    label="HAY, ALL DAY",
)
BREAKS.append(len(LINES))
line(
    "dots",
    "Hang on. What are those little dots?",
    "芝の小さな粒をたどる。",
    "6",
    "ちょっと待って。この小さな点々は？",
)
line(
    "trail",
    "Oh. She's been here. And here. And here.",
    "真上から、粒が落ちている場所を順に追う。",
    "6",
    "あら。ここにも、ここにも、ここにも来たね。",
)
line(
    "learn",
    "Rabbits can learn to use a litter box.",
    "すみに箱を置く。",
    "6",
    "うさぎはトイレを覚えられます。",
)
line(
    "paper",
    "Put paper litter in the bottom.",
    "紙の砂を敷く。",
    "6",
    "底に紙の砂を入れて、",
)
line(
    "top",
    "Add fresh hay on top.",
    "上の片側に干し草を置く。",
    "6",
    "その上に新しい干し草を。",
)
line(
    "snack",
    "Now she can snack while she goes.",
    "箱の中で干し草をかむ。",
    "6",
    "これなら用を足しながら食べられます。",
)
line(
    "corner",
    "Same little dots. Same corner.",
    "おしりのそばの粒と空いた芝。",
    "6",
    "同じ点々が、同じすみに。",
)
line(
    "box",
    "The litter box.",
    "引いて空いた場所を映す。",
    "6",
    "これがトイレ箱。",
    label="THE LITTER BOX",
)
BREAKS.append(len(LINES))
line(
    "shadow",
    "But a shadow sweeps across the grass.",
    "タカの影だけが芝を横切る。遠くの犬。",
    "8",
    "でも、芝の上を影が横切ります。",
)
line(
    "freeze",
    "She freezes. Where can she hide?",
    "動きが止まる。耳だけ少し傾く。",
    "8",
    "ぴたり。どこに隠れられる？",
)
line(
    "prey",
    "Rabbits are prey animals. They need somewhere to hide.",
    "囲いの開けた場所を見せる。",
    "8",
    "うさぎはねらわれる側。隠れ場所が必要です。",
)
line(
    "build",
    "So give her a hideout with at least two exits.",
    "花印のかくれ家を下ろし、両方の口を見せる。",
    "9",
    "そこで、出口がふたつ以上ある隠れ家を。",
)
line(
    "again",
    "Here comes that shadow again.",
    "同じ向きに影が通る。",
    "8,9",
    "また、あの影が来た。",
)
line("in", "In she goes.", "左口へすっと入る。", "9", "入りました。")
line(
    "nose",
    "And out pops a nose at the other end.",
    "右口から鼻、次に顔がのぞく。",
    "9",
    "反対側から、お鼻がぴょこん。",
)
line(
    "doors",
    "Two doors.",
    "両方の口とひとつの顔。",
    "9",
    "ふたつの出入口。",
    label="TWO DOORS",
)
BREAKS.append(len(LINES))
line(
    "summer",
    "But on a hot summer afternoon,",
    "木漏れ日から日なたの囲いへ。",
    "10",
    "でも、夏の暑い午後。",
    "SUMMER",
)
line(
    "flat",
    "she stretches out flat in the sun.",
    "耳が赤くなってぺたんと伸びる。",
    "10",
    "日なたでぺたんと伸びています。",
)
line(
    "risk",
    "Rabbits can get heatstroke.",
    "赤くなった耳と開いた目。",
    "10",
    "うさぎは熱中症になることがあります。",
)
line(
    "move",
    "In this heat, she's safest in a cool room.",
    "囲いごと居間の敷物へ。",
    "10",
    "この暑さなら、涼しい部屋がいちばん安全。",
)
line(
    "window",
    "Let's move the whole pen away from that sunny window.",
    "窓から離れた側へ移す。",
    "10",
    "日が差す窓から、囲いごと離しましょう。",
)
line(
    "wash",
    "Same afternoon. Now she's washing her face.",
    "窓の外は同じ午後。顔を洗う。",
    "10",
    "同じ午後。今度は顔を洗っています。",
)
line(
    "inside",
    "Indoors.",
    "居間を引き、右隣の余白を見せる。",
    "10",
    "家の中です。",
    label="INDOORS",
)
BREAKS.append(len(LINES))
line(
    "perfect",
    "There. Perfect.",
    "完成した部屋に小さな光。",
    "1,2,5,6,9,10",
    "よし、完璧。",
)
line(
    "still",
    "So why is she sitting so still in the corner?",
    "すみで動かずに下を向いている。",
    "11",
    "じゃあ、どうしてすみでじっとしているの？",
)
line("water", "Look in her water bowl.", "器へ寄る。", "11", "水の器をのぞいてみて。")
line(
    "reflection",
    "That little face looking back? It's hers.",
    "水面の顔も同じように傾く。",
    "11",
    "見返してる小さな顔。自分の顔です。",
)
line(
    "rewind",
    "Rewind. Back through the garden.",
    "居間から庭へ逆送り。",
    "11",
    "巻き戻そう。庭を通って、",
    "REWIND",
)
line(
    "start",
    "All the way back to that wooden hutch.",
    "冒頭と同じ、ひとりの小屋へ。",
    "11",
    "最初の木の小屋まで。",
)
line(
    "count",
    "How many rabbits have you seen?",
    "小屋で初めて右側を囲む。",
    "11",
    "うさぎは何匹いた？",
)
line(
    "one",
    "One. Every single time.",
    "囲い、トイレ、居間の空きにも丸。",
    "11",
    "一匹。ずっと、そうでした。",
)
BREAKS.append(len(LINES))
line(
    "social",
    "Rabbits are social. She could use a rabbit friend.",
    "空いていた場所に友だちが登場。別々の囲い。",
    "11",
    "うさぎは仲間と暮らします。うさぎの友だちがいるといいね。",
)
line(
    "slow",
    "But don't just put them together.",
    "仕切りへ寄って別々の場所を示す。",
    "12",
    "でも、いきなり一緒にはしません。",
)
line(
    "fixed",
    "She's spayed. He's neutered.",
    "手術済みのふたりを左右に。",
    "11,12",
    "彼女は不妊手術、彼は去勢手術をすませました。",
)
line(
    "pens",
    "Introduce them slowly. Here they are in separate pens.",
    "となり合わせの囲いで鼻をひくひく。",
    "12",
    "少しずつ会わせます。今はそれぞれの囲いにいます。",
)
line(
    "bond",
    "Once they've bonded, they can share a home.",
    "時間がたって、同じ部屋にふたり。",
    "11,12",
    "仲よくなったら、一緒に暮らせます。",
    "LATER",
)
line(
    "look",
    "Same corner. This time, when she looks up,",
    "同じすみで、器から顔を上げる。",
    "11",
    "同じすみで、今度は顔を上げると、",
)
line(
    "groom",
    "he washes her forehead.",
    "彼が額をなめる。",
    "11",
    "彼がおでこをきれいにしてくれます。",
)
line(
    "return",
    "She gets his ear.",
    "彼女は彼のたれ耳をなめる。",
    "11",
    "お返しに、彼のお耳を。",
)
line(
    "flop",
    "Down she goes. Down he goes.",
    "順番にごろんと横になる。",
    "11",
    "彼女がごろん。彼もごろん。",
)
line(
    "friend", "A friend.", "並んで眠るふたり。", "11", "友だちです。", label="A FRIEND"
)
line(
    "half",
    "Even the perfect room was only half the picture.",
    "引き、余白がふたりで埋まった絵。",
    "11",
    "完璧な部屋でも、絵はまだ半分でした。",
)
BREAKS.append(len(LINES))
line(
    "today",
    "Have a rabbit? Check these things today.",
    "そでの見える手が敷物を確かめる。",
    "1,2,5,9",
    "もう飼っているなら、今日確かめてみて。",
    "TODAY",
)
line(
    "checkfloor",
    "A flat, solid floor with something soft on top?",
    "敷物と足の寄り。",
    "1",
    "床は平らな板で、上にやわらかいものがある？",
)
line(
    "checkrun",
    "Room to stand up and run?",
    "立ち上がり、走る。",
    "2",
    "立って走れる広さは？",
)
line(
    "checkhay", "Unlimited grass hay?", "干し草の山と口元。", "5", "干し草は食べ放題？"
)
line(
    "checkdoors",
    "A hideout with two exits?",
    "花印とふたつの口。",
    "9",
    "出口がふたつある隠れ家は？",
)
line(
    "checkpair",
    "Adding a friend? Get both rabbits fixed first.",
    "別々の囲いをもう一度。",
    "11,12",
    "仲間を迎える？ まずは両方の手術を。",
)
line(
    "checkslow",
    "Take introductions slowly.",
    "手前と奥でそれぞれ落ち着く。",
    "12",
    "会わせるのは少しずつ。",
)
line(
    "loop",
    "And to think, it all started with...",
    "夏の庭。冒頭と同じ小屋へ戻る。",
    "2",
    "そういえば、すべての始まりは…",
)
BREAKS.append(len(LINES))
if __name__ == "__main__":
    print(BREAKS, len(words(" ".join(x["text"] for x in LINES))))
