"""Paws & Plans • GF-008. Each caption has a FACTS reference and a drawing cue."""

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
    "Even a plain glass bowl,",
    "日差しの入る窓辺。空の鉢と桃色の貝がら。",
    "6",
    "ただのガラスの鉢でも、",
)
line(
    "pour",
    "once you fill it with water,",
    "蛇口から水が入り水面が上がる。",
    "1",
    "水を入れれば、",
)
line(
    "home",
    "is already a goldfish home.",
    "小さな金魚と貝がらを一緒に見せる。",
    "6,13",
    "もう金魚の家です。",
)
line(
    "fins",
    "But watch his fins.",
    "開いた尾が小さくなる。",
    "1",
    "でも、ひれを見て。",
    "TAP WATER",
)
line(
    "low",
    "Folded tight. He's sitting at the bottom.",
    "砂利のすぐ上で立ち止まる。",
    "1",
    "たたんで、底でじっとしています。",
)
line(
    "tap",
    "Straight from the tap?",
    "蛇口の先のひとしずくに戻る。",
    "1",
    "蛇口からそのまま？",
)
line(
    "chlorine",
    "Chlorine and chloramine can hurt him.",
    "しずくの下でひれをたたむ。",
    "1",
    "塩素やクロラミンはこの子に有害です。",
)
line(
    "condition",
    "So add water conditioner before the water goes in.",
    "そで口としずく印のびん。カップの水を処理。",
    "1",
    "入れる前にカルキぬきを使います。",
)
line(
    "spread",
    "Same tap. That tail opens wide!",
    "処理した水を注ぎ、さっきと同じ向きで尾が開く。",
    "1",
    "同じ蛇口。ほら、尾びれが開いた！",
)
line(
    "treat",
    "Treat the tap water.",
    "青い水の中を泳ぎ出す。",
    "1",
    "水道水は先に処理します。",
    label="TREAT THE TAP WATER",
)
BREAKS.append(len(LINES))
line(
    "rain",
    "But now it's raining breakfast.",
    "窓辺と貝がら。えさがどっさり。",
    "2",
    "でも今度は朝ごはんの雨。",
    "BREAKFAST",
)
line(
    "sink",
    "One bite. The gravel gets the rest.",
    "ひと口つつく。粒は下へ。",
    "2",
    "ひと口食べて、残りは砂利のごはん。",
)
line(
    "cloud",
    "The water turns cloudy.",
    "食べ残しと白いにごり。",
    "2",
    "水が白くにごってきた。",
)
line(
    "net",
    "Scoop out the leftovers.",
    "網を引き上げ、残りを回収。",
    "2",
    "残りをすくいます。",
)
line(
    "pinch",
    "Next time, just a tiny pinch.",
    "同じ場所で指先からごく少量。",
    "2",
    "次はほんのひとつまみ。",
)
line(
    "bite",
    "Only what he can finish in a minute or two.",
    "一粒ずつ口へ。",
    "2",
    "一、二分で食べきれる分だけ。",
)
line("none", "Anything for the gravel?", "砂利を見下ろす。", "2", "砂利の分は？")
line(
    "tiny",
    "Nothing. A tiny pinch.",
    "きれいな底。正面の満足顔。",
    "2",
    "なし。ひとつまみです。",
    label="A TINY PINCH",
)
BREAKS.append(len(LINES))
line(
    "empty",
    "But what about that cloudy water?",
    "さっきのにごりへ戻る。",
    "3",
    "でも、あのにごった水は？",
    "CLEANUP",
)
line(
    "drain",
    "Dump it all out? Scrub everything shiny?",
    "魚のいない鉢を空にしてふく。",
    "3",
    "全部流して、ぴかぴかに磨く？",
)
line(
    "back",
    "Back he goes. Fins folded again.",
    "同じ底でまたひれをたたむ。",
    "3",
    "もどすと、またひれが閉じました。",
)
line(
    "bacteria",
    "That can wash away helpful bacteria.",
    "消えていく小さな点の図。",
    "3",
    "それでは役立つ菌を失うこともあります。",
)
line(
    "quarter",
    "So make regular partial changes.",
    "ホースで少しずつ抜く。",
    "3",
    "だから定期的に水の一部だけをかえます。",
)
line("part", "About a quarter.", "水位の差を示す。", "3", "目安は四分の一ほど。")
line(
    "temp",
    "Treat the fresh water and match the temperature.",
    "カップに処理剤、温度計の高さがそろう。",
    "1,3",
    "新しい水は処理して温度を合わせます。",
)
line(
    "refill",
    "Same cleanup. He keeps swimming.",
    "水を足す間も泳ぐ。",
    "3",
    "同じ掃除でも、今度は泳いだまま。",
)
line(
    "partial",
    "A partial change.",
    "鉢と貝がらへ引く。",
    "3",
    "一部だけ水かえ。",
    label="PARTIAL CHANGE",
)
BREAKS.append(len(LINES))
line(
    "sun",
    "But here comes the sun.",
    "窓と鉢と貝がらに光が差す。",
    "4",
    "でも午後の日差しが来ました。",
    "AFTERNOON",
)
line(
    "hot",
    "Direct sunlight warms the water.",
    "少し緑の水と温度計。",
    "4",
    "直射日光で水が温まります。",
)
line("gulp", "Watch his mouth.", "口がぱくぱく動く。", "4,8", "口を見て。")
line(
    "stand",
    "So find a sturdy stand,",
    "太い脚の台へ移動。",
    "4",
    "そこで、しっかりした台を探します。",
)
line(
    "away",
    "away from direct sunlight and heaters.",
    "窓が画面の外へ。",
    "4",
    "直射日光と暖房から離れた場所です。",
)
line(
    "afternoon",
    "Same afternoon. A nice slow lap.",
    "同じ午後、横からゆっくり泳ぐ。",
    "4",
    "同じ午後。のんびりひと回り。",
)
line(
    "shade",
    "Out of the sun.",
    "日陰の台の上でひれを広げる。",
    "4",
    "日なたを避けます。",
    label="OUT OF THE SUN",
)
BREAKS.append(len(LINES))
line(
    "round",
    "But where to?",
    "鉢と大きくなった体と貝がら。",
    "5,13",
    "でもどこへ行こう？",
    "THE SAME LAP",
)
line(
    "orbit",
    "Around and around and around.",
    "真上から同じところをぐるぐる。",
    "5",
    "ぐるぐる、ぐるぐる。",
)
line(
    "garden",
    "So add some plants and smooth stones.",
    "葉が広がり、丸い石が並ぶ。",
    "5",
    "水草となめらかな石を加えます。",
)
line(
    "under",
    "Same lap? Under a leaf,",
    "伸びた葉の下を通る。",
    "5",
    "同じ道かな？ 葉の下をくぐって、",
)
line("peck", "a peck at a pebble,", "丸い石をつつく。", "5", "小石をつついて、")
line("rest", "then a shady parking spot.", "葉陰で一息。", "5", "葉陰でひと休み。")
line(
    "explore",
    "Somewhere to explore.",
    "草と石の間から振り向く。",
    "5",
    "探検できる場所です。",
    label="SOMEWHERE TO EXPLORE",
)
line(
    "perfect",
    "There. Perfect.",
    "貝がらも入れた全景がきらり。",
    "1,2,3,4,5",
    "よし、これで完璧。",
)
BREAKS.append(len(LINES))
line(
    "morning",
    "So why is he gasping at the surface",
    "水面に口を寄せる。",
    "8",
    "じゃあ、なぜ水面でぱくぱくしているの？",
    "NEXT MORNING",
)
line("dawn", "the next morning?", "朝の鉢の全景。", "8", "翌朝に？")
line(
    "sign",
    "That can be a sign of low oxygen,",
    "口元と泡。",
    "8",
    "酸素が足りないしるしかも。",
)
line(
    "ill",
    "poor water quality, or even illness.",
    "試験紙を水に浸す。",
    "8",
    "水の汚れや病気のこともあります。",
)
line(
    "test",
    "Test the water first.",
    "引き上げた試験紙の色が変わる。",
    "8",
    "まず水を調べます。",
)
line("red", "See that color?", "赤くなったところに寄る。", "8", "この色、見える？")
line(
    "rewind",
    "Rewind. What never changed?",
    "同じ構図の鉢を逆送り。",
    "6,13",
    "巻き戻そう。ずっと変わらなかったものは？",
    "REWIND",
)
line("ring", "The bowl.", "ここで初めて鉢を丸で囲む。", "6", "鉢です。")
line(
    "compare",
    "Look how much he grew!",
    "最初の鉢と今の鉢を並べる。",
    "13",
    "こんなに大きくなったよ！",
)
line(
    "small",
    "A fishbowl is too small.",
    "今の窮屈な鉢を映す。",
    "6,13",
    "金魚鉢では小さすぎます。",
)
BREAKS.append(len(LINES))
line("big", "A bigger bowl?", "大きい鉢を試す図。", "6,7", "大きい鉢なら？")
line(
    "neck",
    "That narrow surface still limits oxygen exchange.",
    "狭い水面と短い矢印。",
    "7",
    "酸素が入る水面はまだ狭い。",
)
line(
    "waste",
    "Goldfish make a lot of waste.",
    "水に点が増えていく模式図。",
    "7",
    "金魚が出す汚れはたくさん。",
)
line(
    "ammonia",
    "Ammonia builds up. Same color.",
    "同じ赤になる試験紙。",
    "7,8",
    "アンモニアがたまって、また同じ色。",
)
line(
    "wide",
    "Try a long rectangular tank.",
    "横長の空の水槽を置く。",
    "6,9",
    "そこで、横に長い四角い水槽を用意。",
    "MORE ROOM",
)
line(
    "surface",
    "Much more surface area.",
    "広い水面に長い矢印。",
    "7,9",
    "水面がこんなに広い。",
)
line(
    "volume",
    "For one goldfish, at least twenty gallons.",
    "容量の目安を一度だけ。",
    "9",
    "一匹なら少なくとも二十ガロンから。",
    "FOR A YOUNG GOLDFISH",
)
line("bigger", "Bigger is better.", "水槽の端まで見せる。", "9", "大きいほどいいです。")
line(
    "install",
    "But who handles the waste? Add a filter.",
    "左にろ過器が収まる。",
    "7,10",
    "でも汚れは誰が片づける？ ろ過器をつけます。",
)
line(
    "crew",
    "Inside the sponge? A tiny cleaning crew.",
    "スポンジを拡大、小さな笑顔の図。",
    "10",
    "スポンジの中には小さな掃除係。",
)
line(
    "breakdown",
    "Helpful bacteria break down ammonia and nitrite.",
    "菌のそばで汚れの点が小さくなる。",
    "10",
    "役立つ菌がアンモニアと亜硝酸を分解します。",
)
BREAKS.append(len(LINES))
line(
    "cycle",
    "That takes time.",
    "魚のいない水槽と泡。",
    "12",
    "それには時間がかかります。",
    "FISHLESS CYCLING",
)
line(
    "weeks",
    "Cycle the tank without fish, running the filter for weeks.",
    "ろ過器を動かし、暦の紙がめくれる。",
    "12",
    "魚を入れずに数週間ろ過器を回し、水槽を立ち上げます。",
)
line(
    "often",
    "Test often for ammonia and nitrite.",
    "水槽で検査を繰り返す。",
    "12",
    "アンモニアと亜硝酸をこまめに調べて。",
)
line(
    "wait",
    "Meanwhile, keep him here,",
    "元の鉢と貝がら。",
    "12",
    "その間、この子は今の場所で、",
)
line(
    "changes",
    "with frequent partial water changes.",
    "少しずつ水をかえる。",
    "3,12",
    "こまめに一部ずつ水かえします。",
)
line(
    "ready",
    "Move him only when tests show it's safe.",
    "水槽の試験紙が良好な色に。",
    "12",
    "いつ安全に引っ越せるか、検査で決めます。",
)
line("move", "In he goes.", "網から水槽に泳ぎ出す。", "12", "お引っ越しです。")
line(
    "glide",
    "Same morning light. He glides",
    "朝の光の中、ゆっくり進む。",
    "8,10",
    "同じ朝の光。すいすい、",
)
line(
    "middle",
    "right through the middle.",
    "水の中ほどで小回り。",
    "8,10",
    "真ん中を通っていきます。",
)
line(
    "filter",
    "That's the filter.",
    "左の泡と水槽に引く。",
    "10",
    "これがろ過器です。",
    label="THE FILTER",
)
BREAKS.append(len(LINES))
line(
    "dirty",
    "But when the sponge gets dirty,",
    "汚れたスポンジを持ち上げる。",
    "11",
    "でもスポンジが汚れたら、",
    "THAT SPONGE",
)
line(
    "scrub",
    "Scrub it under the tap?",
    "蛇口の前で手が止まる。",
    "11",
    "蛇口でごしごし？",
)
line(
    "stop",
    "Wait! The crew!",
    "菌の図をもう一度。",
    "10,11",
    "待って、掃除係のことを思い出して。",
)
line(
    "swish",
    "Gently swish it in tank water",
    "バケツの中で静かにすすぐ。",
    "11",
    "水槽の水でそっとゆすぎます。",
)
line(
    "used",
    "from your water change.",
    "水かえ用のバケツときれいになったスポンジ。",
    "11",
    "水かえで取り出した水です。",
)
line(
    "save",
    "Don't scrub the sponge.",
    "笑顔の菌が残っている。",
    "11",
    "スポンジはこすりません。",
    label="DON'T SCRUB THE SPONGE",
)
BREAKS.append(len(LINES))
line(
    "today",
    "Starting today?",
    "水槽を横切る金魚。",
    "1,2,3,4,8",
    "今日できることは？",
    "TODAY",
)
line(
    "checktap",
    "Always treat tap water.",
    "しずく印のびんとカップ。",
    "1",
    "水道水は必ず処理。",
)
line("checkfeed", "Feed a tiny pinch.", "指からひとつまみ。", "2", "えさはひとつまみ。")
line(
    "checkpart",
    "Make partial changes.",
    "水位を少し下げる。",
    "3",
    "水かえは一部だけ。",
)
line(
    "checksun",
    "Avoid direct sunlight.",
    "日陰のしっかりした台。",
    "4",
    "直射日光は避けます。",
)
line("checktest", "Test the water.", "試験紙の色を見る。", "8,12", "水を調べて。")
line(
    "checkbowl",
    "Still using a bowl?",
    "あの貝がらと鉢。",
    "6",
    "まだ鉢で飼っているなら、",
)
line(
    "plan",
    "Start preparing a roomy tank with a filter.",
    "広い水槽とろ過器に切り替え。",
    "6,9,10,12",
    "広い水槽とろ過器の準備を始めましょう。",
)
line(
    "simple",
    "This is a simplified animation.",
    "丸い顔がこちらを向く。",
    "6,9",
    "これは簡略化したアニメです。",
)
line(
    "depends",
    "Tank size depends on the type and number of goldfish,",
    "水槽いっぱいの広さを見せる。",
    "9,13",
    "水槽の大きさは金魚の種類と数で変わります。",
)
line("better", "and bigger is better.", "水草を背に泳ぐ。", "9", "大きいほどいいです。")
line(
    "vet",
    "Test your water, and ask an aquatic vet",
    "試験紙から横顔へ。",
    "8,12",
    "水を調べ、水生動物の獣医さんに相談を。",
)
line(
    "unwell",
    "if your fish seems unwell.",
    "目の光と小さな泡。",
    "8",
    "金魚の具合が悪そうなときは。",
)
line(
    "loop",
    "And it all started with...",
    "日なたの空の鉢に戻る。",
    "6",
    "そういえば、すべての始まりは…",
)
BREAKS.append(len(LINES))
if __name__ == "__main__":
    print(BREAKS, len(words(" ".join(r["text"] for r in LINES))))
