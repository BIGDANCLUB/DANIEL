"""Paws & Plans • CS-005. Each caption has a FACTS reference and a drawing cue."""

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


line(
    "plain",
    "Even a plain plastic storage bin,",
    "庭のまん中。ふた付きの箱へ寄る。",
    "3,14",
    "ただのプラスチックの収納箱でも、",
)
line(
    "cut",
    "once you cut a door in it,",
    "手袋とカッター。地面すれすれまで大きく切る。",
    "1,9",
    "入口を切り抜けば、",
)
line(
    "built",
    "is already a cat shelter.",
    "大きな穴と地面に直に置いた箱。",
    "1,8",
    "もう猫の家です。",
)
line(
    "storm",
    "But that night, the wind blows snow right through that door.",
    "夜の庭から断面へ。雪が低い入口から吹き込む。",
    "1,10",
    "でもその夜、風が入口から雪を吹き込みます。",
    "SNOWY NIGHT",
)
line(
    "return",
    "And when our community cat comes back,",
    "雪の中を歩く茶トラに寄る。",
    "1,14",
    "外で暮らすこの地域猫が戻ってみると、",
)
line(
    "guest",
    "somebody's already in bed.",
    "穴いっぱいの寝顔。",
    "1",
    "誰かが先に寝ています。",
)
line(
    "eyes",
    "A raccoon. Oh. Hi.",
    "目が開き、茶トラと見つめ合う。",
    "1",
    "アライグマです。あ、どうも。",
)
line(
    "size",
    "So make the opening about six inches wide.",
    "入口の面を替え、幅を示す。",
    "1",
    "入口の幅を約6インチにします。",
    label="6 in / about 15 cm",
)
line(
    "pass",
    "She ducks. Right through.",
    "断面で身を低くして通る。",
    "1",
    "彼女はかがんでするり。",
)
line(
    "stuck",
    "Same raccoon. Same shoulders. Much harder to get in.",
    "同じ断面で肩のところで止まり、後ずさり。",
    "1",
    "さっきのアライグマ。あの肩幅では、ぐっと入りにくくなりました。",
)
line(
    "door",
    "That's the cat door.",
    "ふちから猫の顔。",
    "1",
    "これが猫用の入口です。",
    label="THE CAT DOOR",
)

line(
    "cold",
    "But look at her shiver.",
    "断面。ちいさくふるえて耳を伏せる。",
    "2",
    "でも、ほら、ふるえています。",
    "THAT NIGHT",
)
line(
    "heat",
    "Her body gives off heat.",
    "猫のまわりにだけ淡い光。",
    "2",
    "体から熱は出ていても、",
)
line(
    "space",
    "That's a lot of room for one little cat to warm.",
    "引くと遠い壁はまだ青い。",
    "2",
    "小さな猫ひとりで暖めるには広すぎます。",
)
line(
    "inner",
    "So slip a smaller box inside.",
    "小箱を上から下ろし、入口をそろえる。",
    "3",
    "そこで、中に小さな箱を入れて、",
)
line(
    "fill",
    "Pack the gaps with straw.",
    "壁とふたの間にわらが詰まる。",
    "3",
    "すき間にわらを詰めます。",
)
line(
    "warm",
    "Same cold night. Now her warmth fills that little room.",
    "同じ夜、光が内箱に広がる。",
    "2,3",
    "同じ寒い夜。今度は小さな部屋にぬくもりが広がります。",
)
line(
    "double",
    "A box in a box.",
    "断面を斜めから。",
    "3",
    "箱の中に、もうひと箱。",
    label="BOX IN A BOX",
)

line("hard", "That floor looks hard.", "前足と床。", "4", "床がかたそうですね。")
line(
    "soft", "How about a blanket?", "手袋で毛布を入れる。", "6", "毛布はどうでしょう。"
)
line(
    "damp",
    "It soaks up moisture and pulls heat away from her.",
    "滴がしみこみ、毛布が青くなる。",
    "6",
    "水分を吸って、体の熱を奪ってしまいます。",
)
line(
    "hay",
    "Okay, then. Hay?",
    "毛布を除き干し草を入れる。",
    "5",
    "じゃあ、干し草は？",
    "HAY",
)
line(
    "twins",
    "Put hay next to straw. Can you tell them apart?",
    "左右に似た束。名前を順に表示。",
    "4,5",
    "干し草とわらを並べます。見分けがつきますか？",
)
line(
    "drops",
    "Let's give each a little splash.",
    "左右に同じ水滴を落とす。",
    "4,5",
    "両方に少し水をかけましょう。",
)
line(
    "soggy",
    "The hay holds on to the water.",
    "左の束の色が変わる。",
    "5",
    "干し草には水が残ります。",
    "HAY",
)
line(
    "squish",
    "Look at that soggy mess.",
    "手袋で押すとつぶれて戻らない。",
    "5",
    "ほら、べちゃべちゃ。",
)
line(
    "beads",
    "But the water beads up and rolls off the straw.",
    "右に同じ滴。玉になって転がる。",
    "4",
    "でもわらでは、水が玉になって転がり落ちます。",
    "STRAW",
)
line(
    "loose",
    "Give her loose, dry straw.",
    "断面、乾いたわらをふんわり。",
    "4",
    "乾いたわらをふんわり入れましょう。",
)
line(
    "burrow",
    "In go the paws. There goes the nose.",
    "前足で掘り、鼻先をうずめる。",
    "4",
    "前足がもぐって、お鼻もすっぽり。",
)
line(
    "straw",
    "Straw, not hay.",
    "上から丸い寝姿。",
    "4,5",
    "干し草ではなく、わらです。",
    label="STRAW, NOT HAY",
)

line(
    "thaw",
    "Then the snow starts to melt.",
    "昼の庭。光る雪どけ水。",
    "8,9",
    "やがて雪がとけ始めます。",
    "MIDDAY THAW",
)
line(
    "flood",
    "See the water coming in under her nose?",
    "断面。低い入口から流れ込む。",
    "8,9",
    "鼻先の下に水が入ってきましたね。",
)
line(
    "lift",
    "So lift the bin onto a wooden pallet.",
    "パレットにのせる。",
    "8",
    "箱を木のパレットにのせましょう。",
)
line(
    "sill",
    "Cut the opening a few inches above the floor.",
    "下のふちが床より高い面に替える。",
    "9",
    "入口は床から数インチ上に切ります。",
)
line(
    "under",
    "Same stream. This time it runs underneath.",
    "同じ水流がパレットの下をくぐる。",
    "8,9",
    "同じ流れが、今度は下を通ります。",
)
line(
    "raised",
    "Off the ground.",
    "床下のすき間へ寄る。",
    "8",
    "地面から離します。",
    label="OFF THE GROUND",
)

line(
    "wind",
    "But here comes a gust.",
    "再び雪の庭を引きで。",
    "11",
    "ところが突風です。",
    "GUSTS",
)
line(
    "tip",
    "The whole bin slides. It tips. In comes the snow.",
    "箱がずれて傾き、雪が入る。",
    "10,11",
    "箱ごとずれて傾き、雪が入ります。",
)
line(
    "tie",
    "Tie it down to sturdy stakes.",
    "庭の杭にひもを結ぶ。",
    "11",
    "頑丈な杭にしばって、",
)
line(
    "flap",
    "Hang a flap over the door.",
    "入口に垂れ幕が下りる。",
    "10",
    "入口に垂れ幕を付けます。",
)
line(
    "gust",
    "Same gust. The flap flutters. The bin stays put.",
    "再び風。幕だけが揺れる。",
    "10,11",
    "同じ風でも、幕が揺れるだけで箱はそのまま。",
)
line(
    "tied",
    "Tied down.",
    "杭とひもを見せる。",
    "11",
    "固定できました。",
    label="TIED DOWN",
)
line(
    "bowl",
    "Room for a little water bowl?",
    "手袋が中に器を置く。",
    "12",
    "小さな水の器も入るかな？",
)
line(
    "spill",
    "One paw. Oops. Now the bedding's wet and cold.",
    "入った前足が当たり器が傾く。わらに水が広がる。",
    "12",
    "前足がちょん。あっ。寝床がぬれて冷たくなりました。",
)
line(
    "out",
    "So use a deep, thick plastic bowl outside.",
    "外に厚手で深い器。",
    "12,13",
    "厚手で深いプラスチックの器を外に置きます。",
)
line(
    "dry",
    "Fresh straw inside. Same paws. Dry bed.",
    "同じ足が新しい乾いたわらへ。",
    "4,7,12",
    "中には新しいわら。同じ足でも寝床は乾いたまま。",
)
line(
    "water",
    "Water stays out.",
    "器と家を一緒に。",
    "12",
    "水は外です。",
    label="WATER STAYS OUT",
)

line(
    "perfect",
    "There. Perfect.",
    "完成した箱。きらり。",
    "1,3,8,10,11,12",
    "よし、完璧。",
)
line(
    "morning",
    "Next morning, look at the snow.",
    "朝の光。ふたから入口の雪へ。",
    "14",
    "翌朝、雪を見てください。",
    "NEXT MORNING",
)
line(
    "tracks",
    "Not a single paw print.",
    "まっさらな雪を真上から。",
    "14",
    "足あとがひとつもありません。",
)
line(
    "porch",
    "She's asleep on the cold boards under the porch.",
    "ポーチの下の板で丸い猫。",
    "14",
    "ポーチの下の冷たい板の上で眠っています。",
)
line(
    "why",
    "Why pick those boards over all that straw?",
    "眠る顔から空の寝床へ切り返す。",
    "4,14",
    "あんなにわらがあるのに、どうして板のほうがいいの？",
)
line(
    "pull",
    "Back up. A little farther.",
    "箱からゆっくり引いて庭全部を映す。",
    "14",
    "少し引いて。もう少し。",
)
line(
    "reveal",
    "We put her bedroom right in the middle of the yard.",
    "庭の中央を初めて赤丸で囲む。",
    "14",
    "私たち、庭のど真ん中に寝室を置いていました。",
)
line(
    "replay",
    "It's been there since the very first cut.",
    "冒頭と同じ庭。箱を赤丸で囲む。",
    "14",
    "最初に切ったときから、ずっとここ。",
    "REPLAY",
)
line(
    "open",
    "Out in the open, she can't quite relax.",
    "開けた雪の上を見渡す猫。",
    "14",
    "まわりが開けていると、なかなか落ち着けません。",
)
line(
    "move",
    "So follow her. Move the shelter over by her porch.",
    "ポーチ脇に移し、再び固定。",
    "11,14",
    "彼女についていきましょう。箱をいつものポーチのそばへ。",
)
line(
    "sun",
    "A sunny spot, out of the wind.",
    "壁が風をさえぎり、日が差す。",
    "14",
    "風が当たらず、日当たりのいい場所です。",
)
line(
    "wall",
    "Face the door toward the wall.",
    "上から入口と壁を見せる。",
    "15",
    "入口を壁へ向けます。",
)
line(
    "gap",
    "Leave just enough room for her to slip through.",
    "すき間を茶トラが通る。",
    "15",
    "彼女がすり抜けられるだけのすき間を空けます。",
)
line("sniff", "One sniff. Another.", "鼻先を二度近づける。", "14,15", "くん、くん。")
line(
    "enter",
    "In she goes. And there goes that nose again.",
    "幕を押し通り、中で鼻をうずめる。",
    "4,10,14",
    "入りました。またお鼻が隠れます。",
)
line(
    "spot",
    "That's the right spot.",
    "わらの中で眠り光が広がる。",
    "14,15",
    "ここがぴったりの場所です。",
    label="THE RIGHT SPOT",
)
line(
    "lesson",
    "Even the coziest bed can sit empty in the wrong place.",
    "庭の空の箱の回想から今の寝顔へ。",
    "14",
    "どんなに心地いい寝床でも、置き場所を間違えると空っぽのままです。",
)
line(
    "today",
    "Already have a shelter? Check it today.",
    "日だまりの箱を確認。",
    "1,4,8,14",
    "もう箱がありますか？ 今日、確かめてみましょう。",
    "TODAY",
)
line(
    "checkbed",
    "Dry straw? Replace any damp or dirty straw.",
    "しめった束を乾いたわらに交換。",
    "4,7",
    "わらは乾いていますか。しめったり汚れたりしたら交換します。",
)
line(
    "checkdoor",
    "Door about six inches wide?",
    "幅をもう一度表示。",
    "1",
    "入口の幅は約6インチ？",
    label="6 in / about 15 cm",
)
line(
    "checkbase",
    "Up off the ground? Near a wall?",
    "パレットの下から壁へ。",
    "8,14",
    "地面から離れていますか。壁のそばですか。",
)
line(
    "pets",
    "In cold weather, keep pet cats indoors.",
    "明かりのついた窓の内側。家猫のシルエット。",
    "14",
    "寒い日は、飼い猫は家の中へ。",
    "PET CATS",
)
line(
    "loop",
    "And it all starts with...",
    "冒頭のまだ穴のない箱へ。",
    "3,14",
    "すべての始まりは…",
)
