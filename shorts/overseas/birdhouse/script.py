"""Paws & Plans • BH-004. Each caption has a FACTS reference and a drawing cue."""

import re
from pathlib import Path


def words(text):
    return re.findall(r"[a-z]+(?:'[a-z]+)*", text.lower().replace("’", "'"))


LINES = []


def line(scene, text, ja, facts, meaning, heading="", label=""):
    LINES.append(
        dict(
            scene=scene,
            text=text,
            ja=ja,
            facts=facts,
            meaning=meaning,
            heading=heading,
            label=label,
            ring="",
            arrow="",
        )
    )


line(
    "box",
    "Even a plain wooden box, once you drill an entrance,",
    "小さな棒付きの箱をドリルで開ける。",
    "1,13,19",
    "ただの木箱でも、入口を開ければ",
)
line(
    "hang",
    "is already a birdhouse.",
    "幹に掛けて光る。",
    "10,13",
    "もう立派な巣箱です。",
)
line(
    "pair",
    "But our two black-capped chickadees barely get settled",
    "先に入った相棒のあとを追う。",
    "15,17",
    "ところが、アメリカコガラのふたりが落ち着くひまもなく、",
    "SPRING",
)
line(
    "land",
    "before a house sparrow drops by.",
    "オスが棒に降り、のぞきこむ。",
    "3,14",
    "イエスズメがやってきます。",
)
line("in", "In he goes.", "大きな穴を通る。", "2,3", "中へずいっ。")
line(
    "out",
    "Out goes their furniture!",
    "こけを放る。",
    "3,17",
    "ふたりの家具は外へぽいっ。",
)
line(
    "shrink",
    "So shrink that opening to one and one-eighth inches across.",
    "入口の板を替えて寸法を示す。",
    "1",
    "そこで入口の直径を1と8分の1インチに。",
    label="1 1/8 in / about 2.9 cm",
)
line(
    "pass",
    "She tucks her wings and slips in.",
    "横断面で羽をしまって通過。",
    "2",
    "彼女は羽をたためばすんなり通れます。",
)
line(
    "stuck",
    "His head fits. His shoulders? Nope.",
    "同じ角度で肩が止まり、引っ込む。",
    "2",
    "彼は頭だけ。肩は？ 無理でした。",
)
line(
    "right",
    "That's the right door.",
    "ふちから顔をのぞかせる。",
    "1,2",
    "これがちょうどいい入口。",
    label="THE RIGHT DOOR",
)

line(
    "rain",
    "But a gust sends rain through the entrance.",
    "雨が横から入口へ。",
    "4,5",
    "ところが風が雨を入口に吹き込みます。",
    "DOWNPOUR",
)
line(
    "pool",
    "Look at that puddle. Where can it go?",
    "断面で水位が上がる。",
    "4",
    "あの水たまり、どこに流れるの？",
)
line(
    "drill",
    "So give the floor a few little openings.",
    "床の下からドリルを当てる。",
    "4",
    "床に小さな穴をいくつか開けます。",
)
line(
    "empty",
    "Same storm. Now the puddle disappears.",
    "同じ雨、床下に水滴。",
    "4",
    "同じ嵐でも水たまりは消えました。",
)
line(
    "drains",
    "Those are drain holes.",
    "床下へ寄る。",
    "4",
    "これが水抜き穴。",
    label="DRAIN HOLES",
)
line(
    "extend",
    "Still getting splashed? Tilt the roof and slide it forward.",
    "雨粒が入り、屋根が傾いて前へ伸びる。",
    "5",
    "まだ吹き込む？ 屋根を傾けて前に出します。",
)
line(
    "eave",
    "See the drops miss the opening?",
    "雨粒が手前に落ちる。",
    "5",
    "しずくが入口をそれていますね。",
)
line(
    "roof",
    "That's the roof overhang.",
    "横からひさしを見せる。",
    "5",
    "これがひさしです。",
    label="ROOF OVERHANG",
)
line(
    "nest",
    "Now for moss and soft fur.",
    "真上から巣を組む。",
    "17",
    "さて、こけと柔らかい毛を用意して。",
)
line(
    "eggs",
    "Usually six to eight eggs. She keeps them warm.",
    "卵を七つ見せ、メスが伏せる。",
    "16",
    "卵はふつう6〜8個。彼女が温めます。",
)

line(
    "sun",
    "But in the afternoon sun, the box gets hotter than the air outside.",
    "夏の日差しと断面の熱。",
    "7",
    "でも午後の日差しで箱の中は外気より暑くなります。",
    "SUMMER",
)
line(
    "hot",
    "Above roughly one hundred seven degrees Fahrenheit, chicks can die.",
    "ひなに触れず、空の箱と赤い熱の波。",
    "7",
    "およそ華氏107度を超えると、ひなの命にかかわります。",
    "AFTERNOON",
)
line(
    "vents",
    "So open gaps near the tops of the side walls.",
    "側壁の上に通気口。",
    "6",
    "そこで側面の上のほうにすき間を作ります。",
)
line(
    "turn",
    "Face the entrance away from that afternoon glare.",
    "木陰に入口を向ける。",
    "8",
    "入口を午後の日差しからそらします。",
)
line(
    "venting",
    "Same sun. More shade. Warm air can escape up here.",
    "同じ日の光、影と断面の上向きの風。",
    "6,8",
    "同じ太陽でも日陰が増え、熱い空気がここから抜けます。",
)
line(
    "air",
    "Those are air vents.",
    "通気口のアップ。",
    "6",
    "これが通気口。",
    label="AIR VENTS",
)
line(
    "fledge",
    "The youngsters fly away. The old nest stays.",
    "巣立つ若鳥から古巣へ。",
    "9",
    "子どもたちは飛び立ち、古い巣が残ります。",
)
line(
    "hand",
    "Try squeezing your hand through there.",
    "空き箱の穴に手袋が入らない。",
    "9,18",
    "あの穴に手を入れられますか。",
    "WINTER",
)
line(
    "hinge",
    "So hinge one side.",
    "留め具が付き横板が開く。",
    "9",
    "横板にちょうつがいを付けます。",
)
line(
    "clean",
    "Now your whole hand fits. Goodbye, old nest.",
    "同じ手袋で古巣を出す。",
    "9",
    "今度は手がすっぽり。古巣にさよなら。",
)
line(
    "door",
    "That's the clean-out door.",
    "閉めて留める。",
    "9",
    "これが掃除用の扉です。",
    label="CLEAN-OUT DOOR",
)

line("perfect", "There. Perfect.", "完成と見せて間を取る。", "9,12", "さあ、完璧。")
line(
    "spring",
    "Fresh eggs next spring.",
    "朝の巣と卵。",
    "16",
    "次の春、また卵が。",
    "NEXT SPRING",
)
line(
    "night",
    "But after dark, look who's climbing that tree.",
    "幹を登るしましっぽ。",
    "12",
    "でも夜になると、木を登ってくるのは誰でしょう。",
    "NIGHT",
)
line(
    "roofguest",
    "A raccoon, right on top of our birdhouse.",
    "屋根から下をのぞく。",
    "12",
    "巣箱の真上にアライグマ。",
)
line("reach", "One paw reaches inside.", "断面に手先だけが入る。", "12", "前足が中へ。")
line(
    "escape",
    "She darts out.",
    "手が離れ、親鳥が飛び出す。",
    "12",
    "彼女は飛び出します。",
)
line(
    "dawn",
    "At dawn, there's nothing left in the nest.",
    "朝、空の巣に寄る。",
    "12",
    "夜明けには巣の中は空っぽ。",
    "DAWN",
)
line(
    "move",
    "So take the box down.",
    "空の巣箱を幹から下ろす。",
    "10,18",
    "そこで箱を下ろします。",
    "WINTER",
)
line(
    "metal",
    "Mount it on a metal pole, well clear of branches.",
    "木から離しポールへ置く。",
    "10",
    "枝から十分離した金属のポールに取り付けます。",
)
line(
    "cone",
    "Add a cone about three feet across.",
    "下に円すいを広げる。",
    "11",
    "直径約3フィートの円すいを付けます。",
    label="3 ft wide / about 90 cm",
)
line(
    "climb",
    "Up he comes. Try getting a grip under that!",
    "登った手が空を切る。",
    "11,12",
    "また登ってきました。あの下じゃつかみにくい！",
    "NIGHT",
)
line(
    "slide",
    "Much harder now.",
    "後ずさりして降りる。",
    "11",
    "登るのがずっと難しくなりました。",
)
line(
    "baffle",
    "That's the baffle.",
    "円すいを引きで見せる。",
    "11",
    "これが敵よけです。",
    label="THE BAFFLE",
)

line(
    "again",
    "Another clutch. She settles in.",
    "春の断面、再び抱卵。",
    "16",
    "次の卵を彼女が温めます。",
    "SPRING",
)
line(
    "hatch",
    "After about twelve days, breakfast gets noisy.",
    "卵からひなの口へ切り替え。",
    "16",
    "約12日後、にぎやかな朝ごはんが始まります。",
)
line(
    "return",
    "But guess who's back for breakfast.",
    "朝のスズメが飛来。",
    "14",
    "でも、朝ごはんの時間にまた来たのは？",
    "MORNING",
)
line(
    "why",
    "Our sparrow. Still too big. Still a problem.",
    "肩で止まるところを再現。",
    "2,14",
    "あのスズメ。まだ大きすぎるのに、まだ困りものです。",
)
line(
    "block",
    "He can block the exit and peck at her from outside.",
    "ふちで母鳥が引っ込む。接触させない。",
    "14",
    "外から出口をふさいで彼女をつつけます。",
)
line(
    "reveal",
    "What's holding him up? That tiny perch!",
    "初めて足元の棒に赤丸。",
    "13,14",
    "彼の足を支えているのは？ あの小さな止まり木！",
)
line(
    "replay",
    "Rewind. Watch her feet this time.",
    "最初の箱と来訪を巻き戻す。",
    "13,15",
    "巻き戻して、今度は彼女の足を見て。",
    "REPLAY",
)
line(
    "grip",
    "Straight to the rim. She skipped the perch every time.",
    "ふちを直接つかむ足。",
    "15",
    "ふちにまっすぐ。毎回、棒には目もくれません。",
)
line(
    "wild",
    "Just like she grips a natural tree cavity.",
    "木のうろに直接とまる。",
    "15",
    "自然の木の穴につかまるのと同じです。",
)
line(
    "saw",
    "So once the box is vacant, off it comes.",
    "冬、空の箱で棒を切る。",
    "13,18",
    "そこで箱が空になったら、切り落とします。",
    "WINTER",
)
line(
    "gone",
    "He tries again. No foothold here. Off he flies.",
    "春に戻りスズメが羽ばたいて去る。",
    "13,14",
    "また挑戦。ここには足場がない。飛び去りました。",
    "SPRING",
)
line(
    "none",
    "That's the trick. No perch.",
    "コガラがふちへ。",
    "13,15",
    "コツは止まり木なし。",
    label="NO PERCH",
)
line(
    "favor",
    "We'd built the bully a front row seat.",
    "棒を使ったのはスズメだけ。",
    "14",
    "わざわざいじめっ子に特等席を作っていたんです。",
    "REPLAY",
)
line(
    "today",
    "Check yours today. Spot a perch?",
    "空の巣箱の棒に寄る。",
    "13,18",
    "今日、自分の巣箱も見てみて。棒がありますか？",
    "TODAY",
)
line(
    "plug",
    "Before nesting season, remove it and plug the little hole.",
    "冬に棒を抜き小穴に栓をする。",
    "13,18",
    "巣作りの季節の前に外し、小さな穴をふさぎます。",
    "WINTER",
)
line(
    "safe",
    "Never disturb an active nest.",
    "手を出さずに親子を映す。",
    "18",
    "使っている巣は決して邪魔しないで。",
    "NESTING",
)
line("loop", "Funny how...", "入口のない最初の箱へ。", "19", "不思議ですよね、だって…")


def compare():
    path = Path(__file__).resolve().parents[3] / "_work/overseas/ref5/v.en.vtt"
    ref = " ".join(
        re.sub("<[^>]*>", "", x) for x in path.read_text().splitlines() if "<c>" in x
    )
    ref = (
        ref.replace("1 and 1/8 in.", "one and one eighth inches")
        .replace("107", "one hundred and seven")
        .replace("3 ft", "three feet")
        .replace("12", "twelve")
    )

    def grams(a):
        return set(zip(*(a[i:] for i in range(5))))

    return grams(words(ref)) & grams(words(" ".join(l["text"] for l in LINES)))


if __name__ == "__main__":
    n = 0
    for i, row in enumerate(LINES):
        print(i, row["scene"], n)
        n += len(words(row["text"]))
    print(n, compare())
