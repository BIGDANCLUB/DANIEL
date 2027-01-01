"""第11話「1回500円の、御朱印」の絵と、吹き出し用の顔の位置。"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STYLE = "One full-bleed cinematic illustration in Japan, landscape widescreen 16:9 1920x1080. Bright full-color Japanese seinen manga for older readers, richly detailed environments, expressive natural faces, delicate crisp ink contour and fine hatching, cel shadows, warm luminous painted colors, gentle texture. Match reference art technique. Use character sheets for identity only, follow scene clothing. No sheet layout, panels or borders. Anatomically natural hands and fingers, women never put hands to cheeks. Absolutely no lettering, kanji, numbers, logos, watermarks, speech bubbles, speed lines or captions anywhere. Papers, signs, screens and buttons entirely unmarked. "
SCENE = "Keep upper right fifth simple, calm and low contrast for future vertical captions. Leave spacious quiet areas around heads for future dialogue. Separate speakers widely left and right. Leave headroom."
THUMB = "Bright impactful daytime thumbnail. Keep top 18% and bottom 25% visually quiet, all heads in middle band and broad uncluttered space on one side for a future balloon."
SHEETS = {
    "MAKOTO": "Use case: illustration-story. New character design reference, wide 16:9 on plain white. Three depictions of the SAME single person: large expressive head and shoulder portrait on left, full body front and side views standing naturally on right, include shoes. Reference is for drawing technique ONLY; invent a different person as specified. Match its bright full color Japanese seinen manga, fine lively ink contours, warm luminous colors, crisp shadows and delicate hatching. Absolutely no writing, no logos or borders. MAKOTO, Japanese 67-year-old retired sales manager. Sturdy medium height, broad shoulders, distinctive square jaw and face, thick straight dark eyebrows, very short cropped bristly white hair, rectangular silver metal glasses, clean shaven. Blue plaid shirt, beige utility vest with pockets, navy trousers, walking shoes, diagonal strap and brown shoulder bag, wristwatch. No hat.",
    "SETSUKO": "Use case: illustration-story. New character design reference, wide 16:9 on plain white. Three depictions of the SAME single person: large expressive head and shoulder portrait on left, full body front and side views standing naturally on right, include shoes. Reference is for drawing technique ONLY; invent a different person as specified. Match its bright full color Japanese seinen manga, fine lively ink contours, warm luminous colors, crisp shadows and delicate hatching. Absolutely no writing, no logos or borders. SETSUKO, petite Japanese 65-year-old retired kindergarten teacher. Soft round face, warm downturned smiling eyes and laugh lines, NO glasses, shoulder length dark hair streaked with silver tied in one low ponytail, wispy bangs. Light spring leaf-green cardigan over white blouse, brown midi skirt, beige soft cloth brimmed sunhat, brown flats. For the portrait only remove hat so we clearly see ponytail. No bob.",
}

CHARS = {
    "MAKOTO": (
        "誠（旅）",
        "MAKOTO, Japanese 67-year-old retired sales manager. Sturdy medium height, broad shoulders, distinctive square jaw and face, thick straight dark eyebrows, very short cropped bristly white hair, rectangular silver metal glasses, clean shaven. Blue plaid shirt, beige utility vest with pockets, navy trousers, walking shoes, diagonal strap and brown shoulder bag, wristwatch. No hat.",
    ),
    "SETSUKO": (
        "節子（旅）",
        "SETSUKO, petite Japanese 65-year-old retired kindergarten teacher. Soft round face, warm downturned smiling eyes and laugh lines, NO glasses, shoulder length dark hair streaked with silver tied in one low ponytail, wispy bangs. Light spring leaf-green cardigan over white blouse, brown midi skirt, beige soft cloth brimmed sunhat, brown flats. Always wears her hat outdoors.",
    ),
    "M_HOME": (
        "誠（家）",
        "Makoto, sturdy square-jawed 67, short cropped white hair, silver rectangular glasses, GRAY polo shirt, navy trousers. No vest, bag or plaid.",
    ),
    "M_WINTER": (
        "誠（冬の家）",
        "Makoto, sturdy square-jawed 67, cropped white hair, thick brows, silver rectangular glasses. Brown crewneck sweater over gray polo, navy trousers. No vest or bag.",
    ),
    "S_HOME": (
        "節子（家）",
        "Setsuko, petite 65, soft round face, downturned eyes, salt and pepper hair in low ponytail, no glasses. Pink apron over ivory long sleeved blouse, brown skirt, no hat.",
    ),
    "SUB": (
        "元部下",
        "Japanese former subordinate, friendly 43-year-old man with neat black side part, navy business suit, white shirt and teal tie.",
    ),
    "M_RETIRE": (
        "誠（退職）",
        "Makoto at 65, same square face and silver glasses, cropped silver hair with a little black left, dark navy suit, white shirt, wine red tie.",
    ),
    "M_OFFICE": (
        "誠（課長）",
        "Makoto aged 52, thick brows square jaw and silver rectangular glasses, cropped black hair flecked gray, navy suit and wine tie.",
    ),
    "S_KINDER": (
        "節子（先生）",
        "Setsuko at 42 with a dark ponytail, downturned eyes, ivory blouse and coral pink kindergarten apron.",
    ),
    "MIKO": (
        "巫女",
        "Japanese shrine maiden in her twenties, straight black hair tied back, white kimono and scarlet hakama.",
    ),
    "PORT": (
        "係の人",
        "Apologetic Japanese male ferry staff, 55, thin graying hair, plain navy uniform, no badges or logos.",
    ),
    "M_COLD": (
        "誠（冬の旅）",
        "MAKOTO, Japanese 67-year-old retired sales manager. Sturdy medium height, broad shoulders, distinctive square jaw and face, thick straight dark eyebrows, very short cropped bristly white hair, rectangular silver metal glasses, clean shaven. Blue plaid shirt, beige utility vest with pockets, navy trousers, walking shoes, diagonal strap and brown shoulder bag, wristwatch. No hat. Add a warm dark navy winter coat on top, brown satchel over coat.",
    ),
    "S_IN": (
        "節子（旅先の室内）",
        "SETSUKO, petite Japanese 65-year-old retired kindergarten teacher. Soft round face, warm downturned smiling eyes and laugh lines, NO glasses, shoulder length dark hair streaked with silver tied in one low ponytail, wispy bangs. Light spring leaf-green cardigan over white blouse, brown midi skirt, brown flats. Bareheaded indoors, ponytail clearly visible.",
    ),
    "M_IN": (
        "誠（宿）",
        "MAKOTO, Japanese 67-year-old retired sales manager. Sturdy medium height, broad shoulders, distinctive square jaw and face, thick straight dark eyebrows, very short cropped bristly white hair, rectangular silver metal glasses, clean shaven. Blue plaid shirt, navy trousers, no vest or bag indoors.",
    ),
}

SETS = {
    "HOME": "Same modest sunny Omiya living room, honey wood table, cream wall, green curtains, amber pendant, oak shelves, celadon tea cups.",
    "NIGHT": "Winter night, dark indigo beyond window, luminous amber interior.",
    "CHART": "A big handmade white graph poster on wall. Faint square grid with red bars rising gradually from left to right, highest only 42 percent of way up toward red horizontal goal line near top. No numbers or writing.",
    "BOOKS": "Exactly THREE small rectangular Japanese goshuin accordion books, thick ivory page blocks, unlabelled brocade covers indigo with gold waves, red with plum blossoms, jade with woven diamonds.",
    "INK": "Goshuin page shows abstract vermilion geometric seal shapes and a few flowing nonlinguistic black ink curves ONLY, absolutely no kanji or writing.",
    "ROAD": "Long straight gravel shrine approach in Omiya, distant red torii framed by two lines of towering zelkova trees.",
    "HOTEL": "Tiny Japanese business hotel room with white duvet, compact writing desk, warm bedside lamp, indigo city night.",
    "LAKE": "Lake Suwa in July, calm blue lake with layers of lush mountains across the water, lakeside tatami inn with broad picture window, shoji and low lacquer table.",
}

# ID、絵の内容、場面の指示、人物・場所、顔の中心と大きさ
IMAGES = [
    (
        "A01_books",
        "夜の居間の机に、御朱印帳が3冊と、レシートの山と、電卓",
        "Dramatic opening still life looking diagonally down across the table. Three closed books in foreground spread out side by side beside a chaotic mountain of curling white receipt slips with faint lines and a gray calculator with blank screen and unmarked keys. Rich amber pool of light, quiet dark upper right. No humans, ignore reference subject.",
        ["BOOKS", "HOME", "NIGHT"],
        {},
    ),
    (
        "A02_wall_chart",
        "居間の壁に大きな手づくりの棒グラフ。目標の線のずっと下で棒が止まっている。見上げる夫と、机の妻",
        "Wide establishing shot. Husband standing in left third, looks up despondently in profile at chart on center wall. Wife seated on right at table with celadon tea and receipt slips looks down. Chart is focal point.",
        ["M_WINTER", "S_HOME", "HOME", "NIGHT", "CHART"],
        {"誠": [0.27, 0.242], "節子": [0.82, 0.533]},
    ),
    (
        "A03_makoto_slump",
        "足首に湿布と包帯をして、いすに座りうなだれる夫の顔のアップ",
        "Emotional tight portrait, head and hunched shoulders of seated husband alone, face filling left middle, head hanging in ashamed disappointment. Slightly high angle, one leg elevated on a stool visible lower right, white bandage and compress around ankle, indoors no shoe.",
        ["M_WINTER", "HOME", "NIGHT"],
        {"誠": [0.331, 0.297, 1.55]},
    ),
    (
        "A04_setsuko_opens",
        "御朱印帳を1冊開いて、やさしく夫にたずねる妻",
        "Over the table, focus on wife's kind questioning smile at right as she looks across to husband at left who looks totally stumped. She opens one small indigo brocade book on table showing a red seal and ink swirl, warm tea.",
        ["M_WINTER", "S_HOME", "HOME", "NIGHT", "INK"],
        {"誠": [0.287, 0.419, 1.15], "節子": [0.772, 0.467, 1.1]},
    ),
    (
        "B01_makoto_office",
        "昔の保険会社の営業部。壁の棒グラフの前で、部下に声をかける50代の誠",
        "Flashback to Japanese insurance sales office, younger manager standing confidently left in front of huge wall chart of rising red bars on white paper, encouraging his seated team visible from behind at bottom edge. Cool fluorescent daylight, desks.",
        ["M_OFFICE"],
        {"誠": [0.192, 0.233]},
    ),
    (
        "B01b_farewell",
        "送別会。寄せ書きの色紙を受けとる65歳の誠と、笑顔の部下たち",
        "Retirement party in warmly lit Japanese restaurant. Former subordinate on right smiling gratefully presents an ivory square shikishi card with tiny scattered abstract pastel dabs and gold trim to a delighted bashful Makoto on left who accepts it. Colleagues applaud behind.",
        ["M_RETIRE", "SUB"],
        {"誠": [0.244, 0.392, 1.4], "元部下": [0.814, 0.372, 1.4]},
    ),
    (
        "B02_setsuko_kinder",
        "幼稚園の園庭。しゃがんで子どもと同じ目の高さで、だんごむしを見ている40代の節子",
        "FLASHBACK 23 years younger than reference! Teacher aged 42 has smooth young face, all dark brown ponytail with NO gray hairs, no wrinkles, lively eyes. Bright Japanese kindergarten garden, teacher crouching on left at eye level with curious child at right in a yellow hat and blue smock. Both fascinated by a tiny grey pillbug on a green leaf on ground between them. Close low angle, nostalgic.",
        ["S_KINDER"],
        {"節子": [0.341, 0.3, 1.19]},
    ),
    (
        "B03_hikawa_sando",
        "新緑の氷川神社の長い並木の参道を、ならんで歩く夫婦。朝の光",
        "Fresh bright spring foliage, shafts of early morning sun. Dynamic medium wide front view. Husband at left looks intently at his wristwatch, wife right looks delighted at tiny new leaves. Walking abreast.",
        ["MAKOTO", "SETSUKO", "ROAD"],
        {"誠": [0.32, 0.194], "節子": [0.616, 0.244]},
    ),
    (
        "B04_first_goshuin",
        "神社の授与所。巫女が両手で御朱印帳を返し、夫婦が受けとる",
        "Spring shrine office open wooden counter. At left shrine maiden in profile politely holds out a closed indigo woven pattern goshuin book flat on BOTH hands. At right Setsuko is about to accept, Makoto a step behind her near center is impressed. Mid shot. Space between hands.",
        ["MAKOTO", "SETSUKO", "MIKO"],
        {"誠": [0.622, 0.181], "節子": [0.789, 0.333, 1.1], "巫女": [0.192, 0.286, 1.25]},
    ),
    (
        "B05_page_closeup",
        "開いた御朱印帳のアップ。朱い印と墨の線（読める文字にはしない）、まだ白いとなりのページ",
        "Extreme close up of ONE open, small thick Japanese accordion fold goshuin book with indigo brocade edge lying flat on sunlit wood at shrine. Left page ink and vermilion pattern like a stylized sweeping river and square seal, facing right page absolutely pristine empty white. No people or hands. No writing.",
        ["INK"],
        {},
    ),
    (
        "C01_library",
        "夜の書斎。本と日本地図を広げ、目をかがやかせる誠",
        "Night in his small private study. Makoto alone center left, eyes shining with discovery, leans over a large unfolded unlabelled green map of Japanese archipelago on desk beside an open reference book. Pool of yellow desk lamp light. Packed shelves.",
        ["M_HOME"],
        {"誠": [0.378, 0.267, 1.3]},
    ),
    (
        "C01b_wall_first",
        "居間の壁に、できたばかりの大きなグラフをはる誠。棒はまだ1つ分だけ",
        "Bright spring morning. Proud Makoto on left pinning up a brand new white poster with almost entirely EMPTY grid. Show only ONE TINY short red bar at very bottom left, red goal line across top, absolutely no other bars. Setsuko on right amused, watching him.",
        ["M_HOME", "S_HOME", "HOME"],
        {"誠": [0.25, 0.244], "節子": [0.848, 0.494]},
    ),
    (
        "C02_plan",
        "大きな紙に定規で棒グラフの目盛りを書く誠。横でお茶を出す節子",
        "Sunny spring afternoon, blank cream wall. Angle looking down slightly on husband at left smiling confidently as he uses pencil and wooden ruler to draw graph ticks on big white grid paper on table. Wife at right serving hot tea, puzzled.",
        ["M_HOME", "S_HOME", "HOME"],
        {"誠": [0.272, 0.439], "節子": [0.811, 0.392]},
    ),
    (
        "C03_goods",
        "机にならんだ新品の道具：御朱印帳3冊、専用の袋、はっ水カバー、肩かけかばん。満足そうな誠",
        "Low across table in bright daylight. In foreground brand new gear laid out: the three closed books side by side, a small drawstring pouch, translucent plastic sleeve, new brown shoulder satchel. Above, satisfied grinning husband on left admiring his purchases and amused wife at right.",
        ["M_HOME", "S_HOME", "HOME", "BOOKS"],
        {"誠": [0.259, 0.253, 1.1], "節子": [0.714, 0.3, 1.1]},
    ),
    (
        "D01_rental_car",
        "朝の京都の駅前。レンタカーの運転席で時計を見る誠、助手席の節子",
        "Kyoto station glass facade on a sunny May morning. Camera outside looking through windshield into a stationary Japanese right hand drive rental car. Husband on viewer LEFT in driver seat behind steering wheel checking his wristwatch. Wife passenger at right. Seatbelts on, bags out of view.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.292, 0.431, 1.2], "節子": [0.756, 0.525, 1.2]},
    ),
    (
        "D02_hurry",
        "森の参道を早足で進む誠。うしろで足を止めて大きな木を見上げる節子",
        "Lush forest shrine path in May. Makoto strides impatiently toward camera in large foreground left, looking back over shoulder calling to his wife. Farther behind right, Setsuko has stopped and tilts head back in wonder at an enormous old tree with twisting roots.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.242, 0.167, 1.2], "節子": [0.736, 0.422, 0.8]},
    ),
    (
        "D04_lunch_car",
        "渋滞の車の中で、おにぎりを食べる2人。窓の外は車の列",
        "Closer view through front windshield of stationary rental car caught in traffic. Husband driver left and wife passenger right each eating one triangular white rice ball wrapped in black nori. Her wistful smile. Long queue of cars through windows, bright midday. Bags out of view.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.289, 0.442, 1.3], "節子": [0.759, 0.497, 1.25]},
    ),
    (
        "D05_closed",
        "夕方の大きな神社。しまった授与所の窓口の前で立ちつくす誠。空は夕焼け",
        "Wide lonely shot of Makoto frozen in disappointment left of center in front of CLOSED horizontal wooden shutters of large Shinto shrine office in Osaka, beautiful vermilion colonnade and orange sunset sky, long shadows. Three quarter profile, shoulders sag.",
        ["MAKOTO"],
        {"誠": [0.314, 0.344]},
    ),
    (
        "D06_one_more_night",
        "小さなビジネスホテルの部屋。ベッドに座って疲れた2人",
        "Exhausted husband left and wife right sitting apart on edge of bed, shoulders slumped. She makes a dry observation, he looks embarrassed. Two overnight bags at their feet.",
        ["M_IN", "S_IN", "HOTEL"],
        {"誠": [0.228, 0.283], "節子": [0.692, 0.289]},
    ),
    (
        "D03_queue",
        "授与所の前の長い行列。腕時計を気にする誠",
        "Close medium view of impatient Makoto in left foreground checking his silver wristwatch, frowning indecisively. Long orderly queue of Japanese visitors seen mostly from back extending from him towards open shrine reception counter in distance. May sunshine.",
        ["MAKOTO"],
        {"誠": [0.286, 0.275, 1.65]},
    ),
    (
        "E01_chart_summer",
        "夏の居間。壁のグラフに赤いペンで棒をのばす誠。目標の線には遠い",
        "Bright midsummer. Profile of anxious husband alone left drawing with a red felt pen at the BOTTOM of a giant white graph paper wall chart. A few tiny very short red columns only one tenth of distance to red horizontal target line near top. Summer greenery outside.",
        ["M_HOME", "HOME"],
        {"誠": [0.297, 0.292], "節子": [0.823, 0.564]},
    ),
    (
        "E02_airport_run",
        "空港の通路を小走りで進む誠。うしろで荷物を持って追う節子",
        "Sunny July, airy Japanese airport corridor, a parked aircraft outside. Makoto briskly jogging left foreground focused on catching flight. Farther behind at right tired wife trying to keep up pulling a small wheeled carry-on. Dynamic perspective, polished floor.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.198, 0.142], "節子": [0.762, 0.381]},
    ),
    (
        "E02b_hakata_night",
        "夜の博多の屋台のあかりの前。通りすぎようとする誠と、足を止めた節子",
        "Summer evening in Hakata riverside street. Warm glowing unmarked red paper lanterns of a lively outdoor Japanese yatai noodle stall behind. Husband walking past on left, brisk impatient distracted. Wife stopped at right, wistful, hoping to sit down. Blue and coral light, cooking steam.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.175, 0.167], "節子": [0.709, 0.258]},
    ),
    (
        "E02c_bento_hotel",
        "ビジネスホテルの部屋。小さな机でコンビニの弁当を食べる節子。誠はベッドで地図に印をつけている",
        "Quiet July night. In foreground right lonely subdued Setsuko opens a small supermarket rice bento on desk to eat alone. Farther back at left Makoto sits on bed oblivious, marking a road map with a pencil. Emphasize emotional distance.",
        ["M_IN", "S_IN", "HOTEL"],
        {"誠": [0.158, 0.289], "節子": [0.686, 0.403, 1.5]},
    ),
    (
        "E03_setsuko_stays",
        "玄関。旅行かばんの誠と、エプロンで見送る節子",
        "Bright summer morning Japanese genkan entryway. Makoto on left carrying a travel duffel about to head out the open front door, looks cheerfully oblivious back at his wife. Setsuko standing on raised wooden floor at right seeing him off with quiet resolve.",
        ["MAKOTO", "S_HOME"],
        {"誠": [0.217, 0.158], "節子": [0.841, 0.164]},
    ),
    (
        "E03b_shikoku_heat",
        "真夏の四国の田んぼ道。汗をふきながら1人で歩く誠。強い日ざし",
        "Blazing August midday in Shikoku. Alone, medium view of Makoto trudging along narrow lane between vivid green rice paddies. He wipes perspiration off forehead with a small white towel. Parched, mouth open, sweat drops. White clouds and glaring blue sky.",
        ["MAKOTO"],
        {"誠": [0.334, 0.133]},
    ),
    (
        "E03c_solo_dinner",
        "夜のビジネスホテル。1人でカップめんを食べながらグラフの写しに色をぬる誠",
        "Lonely night, at small desk Makoto alone with steaming unbranded cup noodles and resting chopsticks. Weary determined half smile, shading the short bars on a small copy of his grid graph with a red pencil. Deep cool shadow in surrounding empty room.",
        ["M_IN", "HOTEL"],
        {"誠": [0.373, 0.322, 1.34]},
    ),
    (
        "E04_no_one",
        "山すそのだれもいない小さな神社（架空）。しまった社務所の前でスマホを持つ誠。秋の落ち葉",
        "Remote tiny FICTIONAL mountain shrine in October. Husband alone on left with a phone held loosely, screen away, shoulders sagged before a deserted rustic weathered wooden shrine office, shutters tightly closed. Fallen red maple leaves on mossy stones, autumn sunlight, no other people.",
        ["MAKOTO"],
        {"誠": [0.211, 0.172]},
    ),
    (
        "F01_december",
        "12月の居間。壁のグラフは40あたり。窓の外は枯れ木。カレンダーを見る誠",
        "Pale December daylight, bare branches outside. Determined Makoto left peering at a paper calendar with empty grid of squares in his hands. Wife right looks anxiously at him. Mid-height chart clearly visible behind.",
        ["M_WINTER", "S_HOME", "HOME", "CHART"],
        {"誠": [0.244, 0.3], "節子": [0.83, 0.519]},
    ),
    (
        "F02_watatsu",
        "雪のちらつく静かな森の神社。1人で手を合わせる誠",
        "Light snow falling in quiet cedar forest on Sado Island. Husband alone left in profile, eyes closed palms together in prayer before simple wooden Shinto sanctuary, dusting of white on roof. Serene daylight.",
        ["M_COLD"],
        {"誠": [0.212, 0.239]},
    ),
    (
        "F03_rough_sea",
        "港の待合所の大きな窓。外は荒れた冬の海。立ちつくす誠",
        "Inside Sado ferry waiting room. Outside huge window stormy winter sea whipping up dramatic whitecaps over a breakwater. Husband at left frozen in disbelief, ferry attendant at right apologetically explaining. Medium wide, strong back light.",
        ["M_COLD", "PORT"],
        {"誠": [0.217, 0.225], "係の人": [0.769, 0.319]},
    ),
    (
        "F04_inn_alone",
        "島の宿の部屋で、ひとり窓の外の雪を見る誠。1人分のお膳",
        "Sado island ryokan tatami room. Lonely man left gazing out a large picture window at night snowfall in the blue darkness. Low table with a beautifully prepared dinner tray for ONE including steaming miso and grilled fish, warm lamplight. No one else.",
        ["M_IN"],
        {"誠": [0.208, 0.275]},
    ),
    (
        "F04b_phone",
        "宿の部屋で電話をかける誠。窓の外は吹雪。画面の半分に、家の電話に出る節子",
        "Single widescreen phone conversation, vertical split down middle. Left half close portrait of subdued husband holding smartphone to ear in inn, blizzard outside dark window. Right half wife smiles with relief, holds ivory cordless telephone receiver to EAR in warm home kitchen. Hands on phones only.",
        ["M_IN", "S_HOME"],
        {"誠": [0.242, 0.389, 1.75], "節子": [0.755, 0.464, 1.8]},
    ),
    (
        "F04c_home_late",
        "年末の夜の玄関。雪のついたコートで帰ってきた誠と、あたたかい湯気の台所から顔を出す節子",
        "Year-end night genkan. Husband on left just returned through front door, snow still on shoulders of dark coat and brown bag, apologetic rushed face. At right wife peeks around wooden door frame from warmly glowing kitchen with hotpot steaming behind her.",
        ["M_COLD", "S_HOME"],
        {"誠": [0.314, 0.172], "節子": [0.759, 0.25]},
    ),
    (
        "F05_stairs_fall",
        "長い石段を下りる途中でしりもちをつき、足首をおさえる誠。かたわらに御朱印帳が落ちている",
        "Fictional rural shrine in winter. Camera from downhill looking up long stone stairs. Makoto has slipped coming down, now seated heavily on stone step, grimacing, clasping his hurt ankle with one hand and bracing himself with other. Closed indigo wave brocade book fallen beside him, no wounds. Natural seated anatomy.",
        ["M_COLD"],
        {"誠": [0.334, 0.264, 1.04]},
    ),
    (
        "G01_home_bandage",
        "大みそかの夜の居間。足首に包帯の誠と、3冊の御朱印帳を開く節子",
        "New Year's Eve, wide room. Dejected Makoto on left seated on chair, bandaged ankle resting on stool. Wife at right opening one indigo goshuin book at table, two more closed beside it in red and jade brocade. Celadon tea, warm light.",
        ["M_WINTER", "S_HOME", "HOME", "NIGHT", "CHART", "INK"],
        {"誠": [0.223, 0.494], "節子": [0.83, 0.528]},
    ),
    (
        "G02_back_memory",
        "節子の思い出：森の参道を、どんどん先へ行く誠のうしろ姿（セピア色）",
        "Setsuko's wistful memory. Entire image monochrome warm sepia. A SINGLE person, Makoto seen STRICTLY FROM BEHIND walking briskly away from us into distance along leafy shrine avenue. Brown bag swaying, long shadow stretching toward viewer. Low eye level. No other walkers.",
        ["MAKOTO"],
        {"誠": [0.467, 0.175]},
    ),
    (
        "G03_silence",
        "グラフを見上げて、言葉をなくす誠の横顔",
        "Intimate tight profile closeup of Makoto alone on left, his eyes looking up at wall graph at center right. Lips parted in stunned silence, remorse, an instant of realization. Warm pendant reflections on glasses.",
        ["M_WINTER", "HOME", "NIGHT", "CHART"],
        {"誠": [0.272, 0.419, 1.75]},
    ),
    (
        "G04_birthday",
        "大みそかの居間。7月のページを開いたまま、静かに話す節子と、はっとする誠",
        "Intimate eye level two shot across table. Wife on right speaks softly without blame, one goshuin book open at a page with a small summer sunflower motif. Husband on left suddenly draws breath, eyes wide, shocked remembering her birthday. Tea nearby.",
        ["M_WINTER", "S_HOME", "HOME", "NIGHT", "INK"],
        {"誠": [0.286, 0.408, 1.17], "節子": [0.778, 0.428, 1.14]},
    ),
    (
        "G05_ledger",
        "節子の家計簿と電卓。ならべられたレシート。うなだれる誠",
        "Low view across table, wife's household ledger with ruled columns and a blank-key calculator in focus, long white receipts laid neatly side by side. Above them husband on left hangs head in dismay, wife right calm and serious.",
        ["M_WINTER", "S_HOME", "HOME", "NIGHT"],
        {"誠": [0.263, 0.403], "節子": [0.816, 0.364]},
    ),
    (
        "G06_kinder_notes",
        "押し入れの前。段ボール箱いっぱいの古い日記帳。1冊を手にとる誠と、なつかしそうな節子",
        "January 2nd Japanese tatami room with open sliding closet. Morning light shines on a cardboard box full of aging clothbound diaries. Seated husband left opens one with delighted surprise, wife on right smiles nostalgically. Small traditional New Year stacked white rice cake decoration topped with mandarin in background.",
        ["M_WINTER", "S_HOME"],
        {"誠": [0.228, 0.292, 1.3], "節子": [0.82, 0.331, 1.15]},
    ),
    (
        "H01_take_down",
        "正月の昼の居間。壁のグラフをはがす誠。見守る節子",
        "New Year daylight. Makoto standing left smiles shyly at his wife while peeling the big chart poster off wall. Paper curls down diagonally from one loose top corner revealing bare plaster wall. Setsuko watching playfully from right. Small traditional New Year pine arrangement.",
        ["M_WINTER", "S_HOME", "HOME", "CHART"],
        {"誠": [0.237, 0.267], "節子": [0.83, 0.517]},
    ),
    (
        "H02_hikawa_again",
        "早春の氷川神社の並木の参道。梅のつぼみ。ゆっくり歩く2人",
        "Early spring, bare branches, a distinct spray of dark pink plum buds in left foreground. Couple walking slowly side by side both noticing buds with delight, looking up. Waist up, husband left, wife right. Crisp pale blue morning.",
        ["MAKOTO", "SETSUKO", "ROAD"],
        {"誠": [0.311, 0.372, 1.25], "節子": [0.747, 0.494, 1.15]},
    ),
    (
        "H03_local_train",
        "小さなローカル電車の窓ぎわ。菜の花の畑を見ながら、駅弁を広げる2人",
        "April in a small retro local train in Japan. Through big central window stunning wide fields of blooming yellow rapeseed flowers. Husband left and wife right by window smiling with delight, open two colorful ekiben box lunches on narrow table. No bags on bodies.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.208, 0.322, 1.1], "節子": [0.806, 0.4, 1.1]},
    ),
    (
        "H04_nukisaki_down",
        "貫前神社風。門を入ると長い石段を下った先に、あざやかな色の社殿がある。手すりにつかまって下りる2人",
        "Dramatic high angle looking DOWN a long straight flight of stone steps through gate to brilliantly colored vermilion and gold shrine hall far BELOW among spring trees. Husband left wife right seen from BEHIND each carefully gripping a handrail going DOWN one step at a time, clear perspective.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.237, 0.219], "節子": [0.756, 0.342]},
    ),
    (
        "H05_notebook_line",
        "ベンチで、御朱印帳のとなりに小さな手帳を開いて、1行書く誠。のぞきこむ節子",
        "Sunny April. Couple seated on wooden bench under trees. Husband left chuckling writes a single short abstract dashed line with pen in tiny ruled notebook beside a closed indigo gold wave goshuin book. Wife from right leans over to peek, laughing. Close enough to clearly see books.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.287, 0.289, 1.35], "節子": [0.552, 0.461, 1.13]},
    ),
    (
        "H05b_sawara_boat",
        "5月。古い町並みの川を行く小さな舟に乗り、柳の下を通る2人。船頭のうしろ姿",
        "May in Sawara, historic wooden merchant houses along a canal. Small wooden boat on rippling water beneath trailing willow twigs in bright green. Makoto on left and Setsuko at 65 percent across the frame on right, sitting in boat enjoying breeze, eyes narrowed, peaceful. Boatman seen from back in straw hat in distance. Beautiful reflections on canal. Leave right fifth of scene empty water and sky.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.188, 0.378], "節子": [0.62, 0.422]},
    ),
    (
        "H05c_subordinate",
        "春の居間。菓子折りを持って訪ねてきた40代の元部下と、お茶を囲む誠と節子",
        "Late spring. Retired husband on left asks a friendly question over tea. Visiting subordinate on right holding a small wrapped gift box of sweets, surprised and touched. Wife behind between them, listening, three tea cups. Bright natural daylight. Plain wall without chart. Match subordinate to reference.",
        ["M_HOME", "S_HOME", "SUB", "HOME"],
        {"誠": [0.18, 0.344, 1.2], "節子": [0.478, 0.375], "元部下": [0.842, 0.35, 1.2]},
    ),
    (
        "H06_chichibu",
        "秩父神社風の社殿。あざやかな3匹のさるの彫り物を見上げて笑う2人",
        "June in Chichibu. Under eaves of a richly carved polychrome Japanese shrine, a small colorful painted wooden relief of exactly THREE alert playful monkeys with eyes ears and mouths uncovered. Husband at lower left and wife lower right looking up at relief and laughing. Low angle.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.152, 0.486, 1.45], "節子": [0.831, 0.642, 1.15]},
    ),
    (
        "H07_soba",
        "秩父のそば屋の縁側で、もりそばを食べる2人。緑の山",
        "Bright June. Relaxed couple sitting on veranda of Japanese soba shop overlooking lush green mountains. Two trays of cold zaru soba on bamboo mats and dipping cups. Husband left sheepishly smiling, wife right teasing him. Lifting a few strands with chopsticks. Bags off.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.227, 0.367, 1.03], "節子": [0.747, 0.458]},
    ),
    (
        "J01_azusa",
        "特急の窓から見える夏の緑の山。ならんで座る2人",
        "July sunshine, two adjacent blue upholstered seats on Japanese limited express train. Husband and wife seated side by side in a quiet moment, looking out at deep green summer mountains, white clouds through broad window. Three quarter side view from aisle, no bags worn.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.203, 0.244, 1.3], "節子": [0.5, 0.328, 1.1]},
    ),
    (
        "J02_two_days",
        "湖のほとりの温泉宿の部屋。地図を広げて話す2人。窓の外に諏訪湖",
        "Afternoon at inn. Husband left and wife right relaxed and chatting across an unfolded simple local map with a blue oval lake and no lettering. Two cups of tea, sparkling lake through window.",
        ["M_IN", "S_IN", "LAKE"],
        {"誠": [0.217, 0.3], "節子": [0.781, 0.358]},
    ),
    (
        "J03_onbashira",
        "諏訪大社風の境内。四すみに立つ、皮をはいだ白木の大きな柱を見上げる2人",
        "Wide low-angle view of Suwa style shrine in cedar forest. Four very tall thick straight peeled pale natural timber log pillars stand upright free-standing at corners around worship hall, two prominent in front, two glimpsed behind. Couple below gaze up in awe, left and right. Summer sky.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.147, 0.339], "節子": [0.881, 0.486]},
    ),
    (
        "J03b_birthday_dinner",
        "温泉宿の夕食。2人分のお膳と、ろうそくが1本立った小さなケーキ。おどろいて笑う節子と、照れる誠。窓の外に夕暮れの湖",
        "Intimate birthday dinner at inn, glowing pink dusk reflected in lake beyond. Two kaiseki dinner trays and between them ONE small strawberry shortcake with exactly ONE lit candle. Husband left shy tender smile, wife right tears of joy and surprise, delighted, hands clasped at chest. Emphasize faces and candle.",
        ["M_IN", "S_IN", "LAKE"],
        {"誠": [0.241, 0.314, 1.25], "節子": [0.797, 0.356, 1.24]},
    ),
    (
        "J04_morning_shrine",
        "朝もやの静かな境内。手を合わせる2人。木もれ日",
        "Still empty Shinto shrine courtyard in early morning mist, luminous diagonal shafts of light through cedars. Three quarter side view husband and wife quietly praying with palms pressed together, eyes closed, facing sacred wooden hall. Peaceful, no other people.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.194, 0.272], "節子": [0.444, 0.453]},
    ),
    (
        "J05_receive",
        "授与所で、両手で御朱印帳を受けとり、深く頭を下げる誠。となりで笑う節子",
        "Daylight shrine wooden reception counter. Makoto at center-left in profile bows deeply holding a small indigo brocade goshuin book flat in both hands just received, maiden behind counter on far left has withdrawn hands and bows. Setsuko smiling at right watching husband. Side angle, respectful.",
        ["MAKOTO", "SETSUKO", "MIKO"],
        {"誠": [0.427, 0.392], "節子": [0.88, 0.361], "巫女": [0.181, 0.356]},
    ),
    (
        "J06_parking_again",
        "秋。神社の広い駐車場に立つ2人。誠が少し照れている",
        "October. A very wide spacious Japanese shrine parking lot with rows of painted white parking lines, few distant unmarked cars, red torii in distance, autumn trees. Waist up couple in foreground, husband on left looks sheepish and serious, wife right bursts out laughing.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.208, 0.292, 1.17], "節子": [0.811, 0.389, 1.1]},
    ),
    (
        "J07_big_tree",
        "社殿のうしろの大きなくすの木。幹に手をあてて見上げる誠と、となりの節子。木もれ日",
        "Medium shot, behind a shrine in late October. Gigantic ancient evergreen camphor tree right behind BOTH of the couple, a single trunk wider than a house, gnarled bark illuminated by dappled sunlight. At left Makoto presses one palm to the bark and looks way up in wonder. Setsuko stands right BESIDE HIM near center-right within arm's reach, tender smile. They stand together, waist-up view. Autumn foliage and glimpse of a shrine roof. Quiet sunlight in upper right.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.383, 0.314], "節子": [0.622, 0.464]},
    ),
    (
        "K01_new_wall",
        "居間の壁。グラフの代わりに、日本地図と旅の写真が何枚もはってある。それを見る2人",
        "A warm golden afternoon. On wall instead of chart, large unlabelled illustrated map of Japanese archipelago with several pinned travel snapshots around it showing lake, shrine pillars, trees, canal boat. Husband on left wife on right looking at photos, smiling playfully in profile. No graph.",
        ["M_HOME", "S_HOME", "HOME"],
        {"誠": [0.273, 0.239], "節子": [0.85, 0.5]},
    ),
    (
        "K02_twenty_years",
        "御朱印帳の白いページを開いて、寄りそう2人の手もとと笑顔",
        "Intimate close two shot from just across the table, softly sunlit. Happy husband left and wife right lean in together smiling tenderly over ONE open indigo brocade goshuin book with two perfectly pristine WHITE EMPTY pages. Show their hands resting by it, lower center. Golden light.",
        ["M_HOME", "S_HOME", "HOME"],
        {"誠": [0.353, 0.275, 1.56], "節子": [0.644, 0.325, 1.46]},
    ),
    (
        "K03_sando_morning",
        "朝の光の並木の参道を、ならんで歩く2人のうしろ姿。今度は誠が節子と同じ歩はば",
        "Poignant closing long shot. Strictly FROM BEHIND, husband at left and shorter wife at right walk away together side by side exactly in step at the same pace. Warm low morning sun shafts through golden autumn avenue, their long parallel shadows toward viewer. Just the two of them.",
        ["MAKOTO", "SETSUKO", "ROAD"],
        {"誠": [0.388, 0.292], "節子": [0.555, 0.367]},
    ),
]

THUMBNAILS = [
    (
        "THUMB_A",
        "サムネイル A",
        "Bright midday shrine entrance. Strong close medium shot. Makoto at center holding a stack of all three books against chest with one arm and long bundle of blank curling white till receipts in other hand. Devastated embarrassed face, outer eyebrows droop, cold sweat bead, slightly open mouth, NO TEARS, faint translucent light cyan on TOP EDGE of forehead ONLY, rest of skin warm. Wife behind at right laughing with exasperation. Leave left third plain. Clear blue sky above heads.",
        ["MAKOTO", "SETSUKO", "BOOKS"],
        {"誠": [0.577, 0.35], "節子": [0.856, 0.428]},
    ),
    (
        "THUMB_B",
        "サムネイル B",
        "Widescreen manga thumbnail with a very low horizon. Top 20% of frame clear sky, all faces near middle height. Shinto shrine's closed wooden service shutters and tiled roof behind, fully visible roof line against sky, glowing late afternoon. Chest-up medium shot of Makoto in left third looking down at his wristwatch raised near neck, worried expression like he just missed opening hours, inner brows up, a sweat bead, startled, mouth open. Leave right third quiet blank sky.",
        ["MAKOTO"],
        {"誠": [0.206, 0.461, 1.8]},
    ),
    (
        "THUMB_C",
        "サムネイル C",
        "A very low angle view up a long flight of stone shrine stairs. Wide horizontal composition with vast uninterrupted blue sky above, upper THIRD EMPTY BLUE. Distant torii halfway up canvas. Husband in middle, exhausted, gasping for breath, perspiring, resting both hands on knees halfway up the staircase. Farther up at right wife turning back concerned. Keep BOTH heads around 45 percent down the image. Left third sky, bottom quarter plain steps.",
        ["MAKOTO", "SETSUKO"],
        {"誠": [0.523, 0.286], "節子": [0.742, 0.311]},
    ),
]

EXTRA = {
    "A03_makoto_slump": ["A02_wall_chart"],
    "A04_setsuko_opens": ["A02_wall_chart"],
    "C01b_wall_first": ["A02_wall_chart"],
    "C02_plan": ["A02_wall_chart"],
    "C03_goods": ["A01_books"],
    "D04_lunch_car": ["D01_rental_car"],
    "E01_chart_summer": ["A02_wall_chart"],
    "F01_december": ["A02_wall_chart"],
    "G01_home_bandage": ["A02_wall_chart"],
    "G03_silence": ["A02_wall_chart"],
    "G04_birthday": ["A02_wall_chart"],
    "G05_ledger": ["A02_wall_chart"],
    "H01_take_down": ["A02_wall_chart"],
    "H02_hikawa_again": ["B03_hikawa_sando"],
    "H05c_subordinate": ["B01b_farewell"],
    "K01_new_wall": ["A02_wall_chart"],
    "K03_sando_morning": ["B03_hikawa_sando"],
    "THUMB_A": ["A01_books"],
}

FINISH = {
    "THUMB_A": "Edit this thumbnail keeping exactly the characters, faces, distressed expression with NO tears, faint pale cyan at top of forehead, sweat bead, books and bundle of receipts, wardrobe, background and bright manga style. Reframe with BOTH figures a little smaller and lower, to fit between banners: top 21 percent of the canvas must be clear blue sky above ALL heads, hair and shrine gate. Lift books and receipts to chest height. Leave bottom quarter visually quiet. Keep left third empty. Wide 16:9 no text or borders."
}


def references(iid, uses):
    refs = []
    if any(u == "MAKOTO" or u.startswith("M_") for u in uses):
        refs.append("CHAR_MAKOTO")
    if any(u == "SETSUKO" or u.startswith("S_") for u in uses):
        refs.append("CHAR_SETSUKO")
    # 人を描かない静物でも画風の参考にする。
    return (refs or ["CHAR_MAKOTO"]) + EXTRA.get(iid, [])


def main():
    ids = [
        line[1:].strip()
        for line in (HERE / "script.txt").read_text(encoding="utf8").splitlines()
        if line.startswith("@") and not line.startswith("@MAP")
    ]
    if len(set(ids)) != 61 or ids != [row[0] for row in IMAGES]:
        raise ValueError("台本と本編61場面の順番を確認してください")
    pos = {}
    lines = [
        "# 第11話「1回500円の、御朱印」の画像生成プロンプト",
        "",
        "第10話の A02_living_room.png を画風の参考に、最初に人物の基準画を作ります。",
        "居間は A02、御朱印帳は A01 を先に作ります。画像はすべて 1920×1080 の PNG で images/ に保存します。",
        "本編の右上と顔の周りは字幕と吹き出しのために空けます。文字は描きません。",
        "",
        "## 人物の基準画",
        "",
    ]
    for key, prompt in SHEETS.items():
        lines += [f"### CHAR_{key}　{CHARS[key][0]}", "", "```", prompt, "```", ""]
    for section, rows, style in [("本編61枚", IMAGES, SCENE), ("サムネイル3枚", THUMBNAILS, THUMB)]:
        lines += [f"## {section}", ""]
        for iid, ja, en, uses, faces in rows:
            context = [CHARS[k][1] if k in CHARS else SETS[k] for k in uses]
            refs = "、".join(r + ".png" for r in references(iid, uses))
            lines += [
                f"### {iid}　{ja}",
                "",
                f"参照画像　{refs}",
                "",
                "```",
                " ".join([en, *context, STYLE + style]),
                "```",
                "",
            ]
            if iid in FINISH:
                lines += ["上の絵をもとに余白を調整します。", "", "```", FINISH[iid], "```", ""]
            pos[iid] = faces
    (HERE / "images.json").write_text(json.dumps(pos, ensure_ascii=False, indent=1) + "\n", encoding="utf8")
    (HERE / "prompts.md").write_text("\n".join(lines), encoding="utf8")
    print(f"本編 {len(IMAGES)} 枚、サムネイル {len(THUMBNAILS)} 枚")


if __name__ == "__main__":
    main()
