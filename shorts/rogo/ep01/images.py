"""第1話の絵のリスト。prompts.md（Imagegen 用）と images.json（吹き出しの位置）を書き出す。
pos: 人物の顔の位置（画面の横・縦の割合 0〜1）。吹き出しはこの横に出す。
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

STYLE = ("Japanese seinen manga style digital illustration, clean confident black ink outlines, "
         "warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, "
         "natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) "
         "because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.")

CHARS = {
    "MAKOTO": ("宮田誠（66）主人公", "MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, "
               "serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. "
               "Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer."),
    "NORIKO": ("宮田典子（63）妻", "NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, "
               "soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; "
               "a white apron when cooking."),
    "GENZO": ("大塚源蔵（84）となりの農家", "GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, "
              "thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. "
              "In winter a brown padded jacket."),
    "TOME": ("大塚トメ（81）源蔵の妻", "TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, "
             "lavender knit cardigan, gray monpe trousers, walks with a wooden cane."),
    "KOBAYASHI": ("小林（28）役場の移住係", "KOBAYASHI: young Japanese woman aged 28, short black bob, navy blazer with a town-hall name badge, holding a clipboard."),
}
SET_HOUSE = ("THE HOUSE: an old two-story Japanese farmhouse with a dark gray tiled roof, wooden walls, a long wooden engawa veranda "
             "facing a small vegetable field, forested mountains behind, a neighbor's farmhouse and field next door.")
SET_KITCHEN = ("THE KITCHEN: old farmhouse kitchen with thick dark wooden beams, an earthen doma floor area, a small wooden dining table "
               "with two chairs, a modern white refrigerator, a window over the sink looking out at the mountains, a hanging pendant lamp.")
SET_LIVING = ("THE LIVING ROOM: tatami room with a kotatsu table, two kerosene heaters, shoji sliding doors, old wooden pillars.")

# (ID, 日本語の説明, 英語の場面, 使う設定, 人物の顔の位置)
IMAGES = [
 ("A01_village_winter", "早春の山あいの集落（遠景）", "Wide establishing shot of a small mountain village in early March, patches of melting snow on terraced rice paddies, a few old farmhouses, misty forested mountains, quiet morning. No people.", [], {}),
 ("A02_kakeibo_freeze", "夜の台所で家計簿を両手に固まる誠", "Night. MAKOTO stands in THE KITCHEN holding an open household account notebook with both hands, frozen, eyes wide in shock. NORIKO is not in the picture. Medium shot, MAKOTO center-left.", ["MAKOTO", "KITCHEN"], {"誠": [0.40, 0.30]}),
 ("A03_kakeibo_closeup", "誠の顔のアップ（家計簿を持って呆然）", "Close-up of MAKOTO's shocked face, glasses slightly askew, holding the notebook in the lower part of the frame, THE KITCHEN behind, night. Face center-left.", ["MAKOTO", "KITCHEN"], {"誠": [0.40, 0.35]}),
 ("A04_flyer", "不動産の物件チラシのアップ（大きく「850万円」、ほかの文字は読めなくてよい）", "Top-down close-up of a Japanese real-estate flyer on a wooden table: a large photo of an old farmhouse with a vegetable field, a big bold red price \"850万円\" in a yellow starburst (exactly these characters: 8, 5, 0, 万, 円 — no other digits), and tiny small print at the bottom as unreadable gray lines. A pencil and calculator beside it. The only readable text in the whole image is 850万円.", [], {}),
 ("A05_wife_smiles", "家計簿を見る誠と、となりで笑う典子（手に古い紙）", "Night in THE KITCHEN. MAKOTO (left) stares at the notebook in shock; NORIKO (right) stands beside him smiling softly, holding a folded old sheet of paper with pencil writing. Medium shot of both.", ["MAKOTO", "NORIKO", "KITCHEN"], {"誠": [0.33, 0.30], "典子": [0.62, 0.30]}),
 ("A06_wife_closeup", "典子のアップ（やさしい笑顔、手に暦）", "Close-up of NORIKO smiling gently at her husband (off-screen left), holding the folded pencil-written sheet near her chest, warm lamp light, THE KITCHEN at night.", ["NORIKO", "KITCHEN"], {"典子": [0.45, 0.33]}),
 ("B01_factory", "工場の検査室でノギスを使う誠（作業着）", "Flashback: MAKOTO (younger-looking, around 60, same glasses) in a light-blue factory uniform and cap, measuring a small metal auto part with a vernier caliper at an inspection bench, bright fluorescent light, other workers blurred in the back.", ["MAKOTO"], {"誠": [0.40, 0.30]}),
 ("B01b_farewell", "退職の日、花束とノギスを渡される誠と後輩たち", "MAKOTO's last day at the factory: he holds a bouquet of flowers and a new caliper in a box, three young coworkers in light-blue uniforms clapping around him in front of the factory gate at dusk.", ["MAKOTO"], {"誠": [0.45, 0.30], "後輩": [0.25, 0.32]}),
 ("B02_balcony_tomato", "団地のベランダでミニトマト1株を見つめる誠", "MAKOTO in casual clothes on the narrow balcony of an old 4th-floor apartment block, crouching to look at a single cherry tomato plant in a small planter, laundry poles, other apartment blocks behind, evening.", ["MAKOTO"], {"誠": [0.40, 0.35]}),
 ("B03_kyushoku", "給食センターで大鍋をかき回す典子", "Flashback: NORIKO (around 58) in a white school-lunch-center uniform, cap and mask pulled down, stirring a huge steel pot of miso soup with a big paddle, steam rising, industrial kitchen.", ["NORIKO"], {"典子": [0.40, 0.30]}),
 ("B04_danchi_tablet", "団地の居間で物件写真を見せる誠と、みかんを持つ典子", "Small apartment living room with a low table: MAKOTO (left) eagerly shows a tablet with a photo of an old farmhouse; NORIKO (right) sits holding a mandarin orange, unconvinced but amused.", ["MAKOTO", "NORIKO"], {"誠": [0.32, 0.32], "典子": [0.62, 0.34]}),
 ("B05_viewing_spring", "5月、桜と菜の花の中の古民家を見学する2人と小林さん", "Bright May day: THE HOUSE with cherry blossoms and yellow rapeseed flowers in the field. KOBAYASHI (left) guides MAKOTO and NORIKO (center) toward the house. Wide shot.", ["MAKOTO", "NORIKO", "KOBAYASHI", "HOUSE"], {"小林": [0.25, 0.40], "誠": [0.45, 0.40], "典子": [0.58, 0.42]}),
 ("B05b_doma_measure", "土間でメジャーを伸ばす誠、あきれる典子", "Inside the old farmhouse's earthen doma entrance with thick beams: MAKOTO (left) kneels pulling out a tape measure along the floor; NORIKO (right) stands with hands on hips, amused and exasperated. Sunlight from the door.", ["MAKOTO", "NORIKO"], {"誠": [0.32, 0.45], "典子": [0.62, 0.30]}),
 ("B06_engawa_papers", "縁側で資料を広げる小林さん、聞く2人", "On the sunny wooden engawa of THE HOUSE: KOBAYASHI (left) points at papers spread on the veranda; MAKOTO (center) nods confidently; NORIKO (right) looks at the field. Spring.", ["MAKOTO", "NORIKO", "KOBAYASHI", "HOUSE"], {"小林": [0.25, 0.35], "誠": [0.48, 0.33], "典子": [0.68, 0.35]}),
 ("B07_moving_day", "6月、引っ越しトラックと荷物を運ぶ2人", "June moving day in front of THE HOUSE: a small moving truck, cardboard boxes, MAKOTO (left) carrying a box precisely labeled, NORIKO (right) carrying a potted cherry tomato plant, green summer mountains.", ["MAKOTO", "NORIKO", "HOUSE"], {"誠": [0.33, 0.35], "典子": [0.60, 0.36]}),
 ("B08_first_night", "最初の夜、布団で目を開けている2人（窓の外に田んぼと月）", "Night in a tatami bedroom of the old farmhouse: MAKOTO (left) and NORIKO (right) lying awake on futons side by side, eyes open, moonlit rice paddies through the window.", ["MAKOTO", "NORIKO"], {"誠": [0.30, 0.50], "典子": [0.62, 0.50]}),
 ("B09_greeting", "となりの家の玄関で、無口な源蔵にあいさつする2人", "Morning at the entrance of the neighbor's old farmhouse: GENZO (right) stands in the doorway expressionless; MAKOTO (left) bows holding a wrapped towel gift, NORIKO beside him smiling politely.", ["MAKOTO", "NORIKO", "GENZO"], {"誠": [0.25, 0.38], "典子": [0.42, 0.34], "源蔵": [0.68, 0.32]}),
 ("C01_measuring_rows", "糸を張りメジャーで測って苗をまっすぐ植える誠", "MAKOTO in farm work clothes kneels in his small field, a taut string line and a tape measure laid along perfectly straight rows of tomato seedlings, exactly spaced. Early summer morning.", ["MAKOTO", "HOUSE"], {"誠": [0.40, 0.40]}),
 ("C02_genzo_watching", "となりの畑からじっと見る腰の曲がった源蔵", "From the neighboring field, GENZO (right) leans on a hoe and silently watches MAKOTO (small, left background) working on his straight rows.", ["GENZO", "MAKOTO"], {"源蔵": [0.62, 0.35]}),
 ("C03_genzo_talk", "畑の境で向き合う源蔵と誠", "At the border between the two fields: GENZO (left) with straw hat, MAKOTO (right) holding a tape measure proudly. Medium shot.", ["GENZO", "MAKOTO"], {"源蔵": [0.33, 0.38], "誠": [0.62, 0.33]}),
 ("C03b_cucumbers", "玄関前に新聞紙にくるまれたきゅうり5本", "Morning: on the stone step at the entrance of THE HOUSE, five crooked cucumbers wrapped in newspaper. MAKOTO (left) and NORIKO (right) look down at them from the doorway.", ["MAKOTO", "NORIKO"], {"誠": [0.33, 0.30], "典子": [0.60, 0.30]}),
 ("C04_jichikai", "集落の道ぶしん（村人たちが草刈り・みぞ掃除）", "July Sunday: villagers (mostly elderly) in work clothes cutting grass along a narrow village road and clearing a ditch with shovels. MAKOTO is NOT there. Wide shot.", [], {}),
 ("C05_defusokukin", "玄関で小林さんから説明を受ける誠", "At the entrance of THE HOUSE: KOBAYASHI (left) apologetically explains holding a clipboard and an envelope; MAKOTO (right) listens stiffly.", ["KOBAYASHI", "MAKOTO"], {"小林": [0.33, 0.33], "誠": [0.62, 0.32]}),
 ("D01_weeds", "雨のあと草ぼうぼうの畑の前で立ち尽くす誠", "After rain: MAKOTO stands with a sickle in front of his field completely overgrown with tall weeds, his straight rows invisible. Bright summer sun, humid.", ["MAKOTO"], {"誠": [0.40, 0.35]}),
 ("D02_back_pain", "縁側で腰を押さえて横になる誠、湿布を持つ典子", "On the engawa: MAKOTO lies face down holding his lower back in pain; NORIKO (right) kneels holding a medicated patch, half worried half amused.", ["MAKOTO", "NORIKO"], {"誠": [0.30, 0.55], "典子": [0.62, 0.35]}),
 ("D03_mowers", "業者2人が刈払機で草を刈り、請求書を見る誠", "Two workers with brush cutters mowing the weedy field; MAKOTO (right foreground) looks at an invoice in his hand with a pained face.", ["MAKOTO"], {"誠": [0.65, 0.35]}),
 ("D03b_monkey", "畑でトマトを抱えたサル3匹と、怒る誠", "Comedic: three Japanese macaques sitting in the tomato rows each hugging a red tomato; MAKOTO (left) shouts and points, holding a basket. Morning.", ["MAKOTO"], {"誠": [0.25, 0.35]}),
 ("D03c_mukade", "夜の風呂場の前、ムカデにおびえる典子と、メジャーを持つ誠", "Night, old farmhouse hallway near the bathroom: NORIKO (right) in pajamas recoils from a big centipede on the floor; MAKOTO (left) crouches holding a tape measure next to it, serious.", ["MAKOTO", "NORIKO"], {"誠": [0.30, 0.45], "典子": [0.62, 0.30]}),
 ("D04_busstop", "山道のさびたバス停（時刻表がほぼ空白）で待つ典子", "A rusty rural bus stop sign on a mountain road with an almost empty timetable board, a small wooden bench; NORIKO sits waiting with a shopping bag, looking at her watch. Summer.", ["NORIKO"], {"典子": [0.40, 0.38]}),
 ("D05_kei_truck", "中古の白い軽トラの前の2人", "In front of THE HOUSE: a used white Japanese kei truck next to a small blue kei car. MAKOTO (left) pats the truck proudly; NORIKO (right) has arms crossed, smiling wryly.", ["MAKOTO", "NORIKO", "HOUSE"], {"誠": [0.30, 0.35], "典子": [0.62, 0.36]}),
 ("D06_small_cabbage", "ソフトボール大の虫食いキャベツを持って肩を落とす誠", "October: MAKOTO crouches in his field holding a tiny cabbage the size of a softball with insect-eaten outer leaves, shoulders slumped.", ["MAKOTO"], {"誠": [0.40, 0.35]}),
 ("D07_genzo_field", "源蔵の畑に並ぶ立派な白菜（遠くに源蔵）", "GENZO's field next door: rows of huge healthy napa cabbages, slightly irregular natural rows, GENZO small in the distance with a basket. Autumn afternoon light.", ["GENZO"], {"源蔵": [0.55, 0.45]}),
 ("E01_tome_engawa", "源蔵の家の縁側でお茶を飲むトメと典子", "On the engawa of GENZO's farmhouse: TOME (left) with a blanket over her knees and NORIKO (right) drinking tea with a plate of pickles, laughing together. Autumn.", ["TOME", "NORIKO"], {"トメ": [0.33, 0.35], "典子": [0.62, 0.35]}),
 ("E02_tome_talk", "内緒話をするように身をのりだすトメ（典子は驚き）", "Closer shot: TOME (left) leans toward NORIKO (right) speaking secretively with a mischievous smile; NORIKO looks surprised.", ["TOME", "NORIKO"], {"トメ": [0.35, 0.35], "典子": [0.63, 0.33]}),
 ("E03_tsukemono", "集落の女性たちの漬物の会（白菜を漬ける典子）", "November: a community hall with elderly village women around big wooden barrels salting napa cabbage; NORIKO (center) in an apron demonstrating, everyone impressed.", ["NORIKO"], {"典子": [0.48, 0.32]}),
 ("E03b_matsuri", "秋祭り、神社の前で車を誘導する誠", "Autumn village festival at a small shrine with paper lanterns: MAKOTO in a reflective vest directs cars into a perfectly aligned row in a gravel parking area, holding a flag; nobody watches him.", ["MAKOTO"], {"誠": [0.40, 0.35]}),
 ("E04_makoto_alone", "夕暮れの畑で1人しゃがむ誠の後ろ姿", "Dusk: MAKOTO alone, seen from behind, crouching in his small field, long shadow, the neighbor's lit window in the distance. Lonely mood.", ["MAKOTO"], {"誠": [0.45, 0.45]}),
 ("E05_kakeibo_monthly", "夜、ちゃぶ台で家計簿をつける誠（電卓と領収書）", "Night: MAKOTO sits at a low table under a lamp writing in the household account notebook, a calculator and a neat stack of receipts beside him.", ["MAKOTO"], {"誠": [0.40, 0.35]}),
 ("E06_danchi_return", "家計簿をつける誠に話しかける典子（少しさびしそう）", "Same night room: MAKOTO (left) keeps looking down at the notebook; NORIKO (right) sits across, quietly asking, a little lonely expression.", ["MAKOTO", "NORIKO"], {"誠": [0.32, 0.40], "典子": [0.63, 0.33]}),
 ("F01_snow_house", "雪に埋もれた古民家（12月）", "December: THE HOUSE covered in deep snow, smoke-like steam from the chimney pipe, snowy mountains, gray sky.", ["HOUSE"], {}),
 ("F02_kotatsu_cold", "こたつで震える2人（ストーブ2台、白い息）", "THE LIVING ROOM in winter: MAKOTO (left) and NORIKO (right) huddled under the kotatsu in thick padded jackets and knit hats, two kerosene heaters glowing, their breath visible.", ["MAKOTO", "NORIKO", "LIVING"], {"誠": [0.32, 0.35], "典子": [0.62, 0.35]}),
 ("F02b_window_wrap", "窓にプチプチを貼る誠、外が見えなくなって苦笑する典子", "MAKOTO (left) on a step stool precisely taping bubble wrap over an old window with a ruler and cutter; NORIKO (right) stands holding a teacup, looking at the now-blurry window with a wry smile.", ["MAKOTO", "NORIKO"], {"誠": [0.32, 0.28], "典子": [0.63, 0.35]}),
 ("F03_frozen_pipe", "凍って割れた水道管から水が噴き出す台所", "January morning: water spraying from a cracked frozen pipe under the sink in THE KITCHEN; MAKOTO tries to hold it with a towel, NORIKO with a bucket.", ["MAKOTO", "NORIKO", "KITCHEN"], {"誠": [0.35, 0.35], "典子": [0.60, 0.35]}),
 ("F04_carpenter", "屋根の雨もりを見上げる誠と大工さん", "Inside the old house: a middle-aged carpenter with a towel headband (right) holds a written estimate and points up at a water-stained ceiling; MAKOTO (left) looks up in dismay.", ["MAKOTO"], {"誠": [0.33, 0.33], "大工": [0.63, 0.33]}),
 ("F05_septic", "浄化槽の点検に来たバキュームカーと業者", "Outside THE HOUSE in winter: a small vacuum truck with a hose connected to a septic tank lid in the yard, a worker in uniform, MAKOTO watching with a receipt.", ["MAKOTO", "HOUSE"], {}),
 ("G01_genzo_door", "雪の夜、玄関に立つ源蔵（困った顔）", "Snowy night: GENZO in a brown padded jacket stands at the open entrance of THE HOUSE, snow on his shoulders, worried face lit by the house light; MAKOTO (left, partly visible) opens the door.", ["GENZO", "MAKOTO"], {"源蔵": [0.55, 0.35]}),
 ("G02_tome_ankle", "源蔵の家で足首を押さえるトメ、そばの典子と誠", "GENZO's tatami room: TOME sits holding her swollen ankle with a pained smile; NORIKO kneels beside her with a cold compress; MAKOTO and GENZO stand behind.", ["TOME", "NORIKO", "MAKOTO", "GENZO"], {}),
 ("G03_snow_drive", "雪道を走る青い軽自動車（運転は誠、助手席に源蔵）", "Early morning: inside a small blue kei car driving on a snowy mountain road; MAKOTO (left, driving carefully with both hands) and GENZO (right, passenger seat) seen from the front through the windshield, TOME in the back seat.", ["MAKOTO", "GENZO", "TOME"], {"誠": [0.33, 0.40], "源蔵": [0.62, 0.40]}),
 ("G04_waiting_room", "病院の待合室で並んで座る誠と源蔵（無言）", "A rural hospital waiting room: MAKOTO (right) and GENZO (left) sit side by side on a bench, not looking at each other, a TV on the wall, other elderly patients.", ["MAKOTO", "GENZO"], {"源蔵": [0.33, 0.40], "誠": [0.62, 0.38]}),
 ("G05_genzo_hands", "両手を広げて幅を示す源蔵（アップ）", "Close-up: GENZO on the hospital bench spreads his weathered hands wide apart to show a distance, serious face; MAKOTO watches from the right edge.", ["GENZO", "MAKOTO"], {"源蔵": [0.38, 0.30], "誠": [0.78, 0.30]}),
 ("G06_car_home", "帰りの車内、後部座席で笑うトメ（足首に包帯）", "Inside the kei car on the way home: TOME in the back seat (center) with a bandaged ankle, laughing; GENZO in the front passenger seat (right) looking away; MAKOTO driving (left).", ["TOME", "GENZO", "MAKOTO"], {"誠": [0.25, 0.35], "トメ": [0.50, 0.35], "源蔵": [0.75, 0.35]}),
 ("G06b_tome_story", "窓の外の雪の田んぼを見つめる源蔵（車内）", "Inside the car: GENZO (right) gazes out the window at snowy rice paddies, a faint sad smile; TOME (left, back seat) talking warmly.", ["GENZO", "TOME"], {"トメ": [0.33, 0.35], "源蔵": [0.62, 0.35], "誠": [0.15, 0.35]}),
 ("G07_tuesday", "病院の前でトメを車に乗せる誠", "In front of a small town hospital: MAKOTO helps TOME with her cane into the blue kei car, gentle and careful. Winter, clear sky.", ["MAKOTO", "TOME"], {}),
 ("G08_snow_shovel", "源蔵の家の前を定規で引いたように雪かきする誠", "Snowy morning: MAKOTO with a snow shovel has cleared a perfectly straight path exactly wide enough for a wheelchair to GENZO's door; TOME (right) at the door laughing, GENZO beside her.", ["MAKOTO", "TOME", "GENZO"], {"トメ": [0.62, 0.33], "源蔵": [0.78, 0.33]}),
 ("G09_lamp_writing", "夜、ランプの下で紙に書く源蔵、見守るトメ", "Night in GENZO's house: GENZO hunched at a low table writing with a pencil on a large sheet of paper under a lamp; TOME (left) watches him from behind, smiling.", ["GENZO", "TOME"], {"トメ": [0.30, 0.33], "源蔵": [0.60, 0.40]}),
 ("H01_koyomi_paper", "えんぴつ書きの畑の暦（アップ）", "Top-down close-up of a large sheet of paper with a hand-drawn pencil farming calendar: a grid of twelve months, small sketches of vegetables, arrows and spacing marks (writing should be unreadable shapes), on a wooden table.", [], {}),
 ("H02_tome_secret", "縁側でしんみり話すトメと典子", "GENZO's engawa in late winter: TOME (left) speaks quietly with a sad smile looking at the field; NORIKO (right) listens seriously.", ["TOME", "NORIKO"], {"トメ": [0.33, 0.35], "典子": [0.63, 0.35]}),
 ("H03_night_talk", "夜の寝室、布団の上で腕を組む誠と話す典子", "Night bedroom: NORIKO (right) sitting on her futon talking; MAKOTO (left) sitting up on his futon with arms crossed, thinking hard.", ["MAKOTO", "NORIKO"], {"誠": [0.33, 0.38], "典子": [0.63, 0.38]}),
 ("H04_bow", "源蔵とトメの前で深く頭を下げる誠", "Morning in front of GENZO's house: MAKOTO (left) bows deeply; GENZO (center-right) stands with arms crossed; TOME (right) smiles; NORIKO behind MAKOTO.", ["MAKOTO", "GENZO", "TOME", "NORIKO"], {"誠": [0.28, 0.42], "源蔵": [0.55, 0.32], "トメ": [0.75, 0.38]}),
 ("I01_spring_lesson", "3月、畑で鍬の使い方を見せる源蔵と、真剣に見る誠", "March, snow melting: GENZO (left) demonstrates scraping the soil with a hoe; MAKOTO (right) watches intently holding his own hoe.", ["GENZO", "MAKOTO"], {"源蔵": [0.33, 0.35], "誠": [0.63, 0.33]}),
 ("I01a_spacing", "苗の間をメジャーで測る誠、横で見る源蔵", "MAKOTO (right) kneels measuring 40 cm between seedlings with a tape measure; GENZO (left) stands looking down, slightly amused.", ["GENZO", "MAKOTO"], {"源蔵": [0.33, 0.30], "誠": [0.63, 0.42]}),
 ("I01b_notebook", "細かい字でびっしり書いたノートと、のぞきこむ源蔵", "MAKOTO (right) shows a notebook densely filled with tiny neat writing; GENZO (left) squints at it holding it far away.", ["GENZO", "MAKOTO"], {"源蔵": [0.33, 0.33], "誠": [0.63, 0.33]}),
 ("I02_wives_watch", "縁側で2人の夫の背中を見て笑う典子とトメ", "From the engawa: NORIKO (left) and TOME (right) sit with tea, laughing, looking at the backs of MAKOTO and GENZO bent over in the field in the distance.", ["NORIKO", "TOME"], {"典子": [0.30, 0.35], "トメ": [0.55, 0.37]}),
 ("I02b_tsukemono_genzo", "昼ごはん、白菜漬けをおかわりする源蔵", "Lunch on the engawa: GENZO (left) silently holds out his rice bowl for more, a plate of napa pickles; NORIKO (right) serves with a smile; MAKOTO and TOME in the back.", ["GENZO", "NORIKO"], {"源蔵": [0.33, 0.35], "典子": [0.63, 0.35]}),
 ("I03_four_working", "2つの畑で働く4人（誠が耕し、トメはいすから声をかける）", "Spring wide shot of the two fields: MAKOTO tilling, GENZO watching beside him, TOME sitting on a folding chair calling out, NORIKO carrying a kettle. Green mountains.", ["MAKOTO", "GENZO", "TOME", "NORIKO"], {}),
 ("J01_makoto_standing", "家の前に立つ誠の全身（まっすぐ前を向く）", "Full-body shot of MAKOTO standing straight in front of THE HOUSE, facing the viewer, calm slightly embarrassed face, spring.", ["MAKOTO", "HOUSE"], {}),
 ("K01_engawa_end", "縁側に座って畑を見る誠と典子（夕方）", "Evening on the engawa: MAKOTO (left) and NORIKO (right) sit side by side looking at the field, NORIKO holding the pencil farming calendar.", ["MAKOTO", "NORIKO"], {"誠": [0.33, 0.35], "典子": [0.60, 0.36]}),
 ("K02_seedlings", "4月、垣根の向こうで苗を持って立つ源蔵とトメ", "April: across a low hedge, GENZO (left) holds a tray of seedlings and TOME (right) with her cane, both smiling at the viewer (MAKOTO's side).", ["GENZO", "TOME"], {"源蔵": [0.35, 0.35], "トメ": [0.60, 0.38]}),
 ("K02b_son_visit", "お盆、草ひとつない畑の前に立つスーツの息子", "August Obon: GENZO's son (about 55, gray suit, resembles GENZO) stands with a suitcase at the edge of a perfectly weeded green field, stunned; MAKOTO working in the background.", ["GENZO"], {}),
 ("K02c_son_bow", "頭を下げる息子と、照れる誠、横を向く源蔵", "The son (left) bows to MAKOTO (center); GENZO (right) looks away pretending not to care. Summer field.", ["MAKOTO", "GENZO"], {"息子": [0.25, 0.38], "誠": [0.50, 0.33], "源蔵": [0.75, 0.35]}),
 ("K02d_four_watermelon", "夜の縁側でスイカを食べる5人（誠が切ったスイカは同じ大きさ）", "Summer night on the engawa with a mosquito coil: MAKOTO (left), NORIKO, TOME (center), GENZO and his son eating watermelon slices that are all exactly the same size, laughing.", ["MAKOTO", "NORIKO", "TOME", "GENZO"], {"誠": [0.22, 0.38], "典子": [0.38, 0.38], "トメ": [0.55, 0.38]}),
 ("K03_summer_dinner", "7月の夕方、台所の食卓で向かい合う2人（トマト・きゅうり）", "July evening: THE KITCHEN, MAKOTO (left) and NORIKO (right) sit facing each other at the dining table with sliced red tomatoes, cucumbers, miso soup and rice; warm sunset through the window.", ["MAKOTO", "NORIKO", "KITCHEN"], {"誠": [0.30, 0.35], "典子": [0.65, 0.35]}),
 ("K04_tomato_closeup", "いちばん赤いトマトを典子の皿にのせる誠（寄り）", "Closer shot: MAKOTO (left) gently places the reddest tomato on NORIKO's plate with chopsticks; NORIKO (right) smiling.", ["MAKOTO", "NORIKO", "KITCHEN"], {"誠": [0.33, 0.30], "典子": [0.66, 0.32]}),
 ("K05_fridge", "冷蔵庫に貼られた源蔵の畑の暦（アップ）", "Close-up of the white refrigerator door in THE KITCHEN with the pencil farming calendar held by magnets, warm evening light; the table edge visible.", ["KITCHEN"], {"典子": [0.30, 0.30], "誠": [0.30, 0.30]}),
 ("K06_laugh", "頭をかいて笑う誠と、笑う典子（食卓）", "At the dinner table: MAKOTO (left) scratches his head with an embarrassed grin; NORIKO (right) laughs out loud.", ["MAKOTO", "NORIKO", "KITCHEN"], {"誠": [0.30, 0.30], "典子": [0.66, 0.32]}),
 ("K07_final_wide", "引きの食卓（2人が向かい合って食べる、窓の外に畑）", "Wide calm shot of THE KITCHEN at dusk: MAKOTO and NORIKO eating facing each other at the small table, the field and mountains through the window, warm lamp light.", ["MAKOTO", "NORIKO", "KITCHEN"], {}),
]

SETS = {"HOUSE": SET_HOUSE, "KITCHEN": SET_KITCHEN, "LIVING": SET_LIVING}


def main():
    pos = {i[0]: {**i[4], **POS.get(i[0], {})} for i in IMAGES}
    json.dump(pos, open(os.path.join(HERE, "images.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    L = ["# 第1話 絵のプロンプト（Imagegen 用）", "",
         "## 作り方", "",
         "1. まず下の「人物の基準の絵」を5人ぶん作ってください（1人1枚、全身・正面＋横向き）。",
         "2. 各場面は、その基準の絵を参照画像として添えて、プロンプトを入れてください（同じ顔・服にそろえるため）。",
         "3. 大きさは横長 16:9（1920×1080 か、それより大きく）。文字や吹き出しは入れない（こちらで入れます）。",
         "4. できた絵は、ファイル名を **場面ID.png**（例：`A02_kakeibo_freeze.png`）にして `shorts/rogo/ep01/images/` に入れるか、このチャットに添付してください。",
         "5. 右上は字幕の枠が入るので、空や壁など、ごちゃごちゃしない背景にしてもらえると助かります（プロンプトに入れてあります）。", "",
         "## 共通の画風（すべてのプロンプトの最後に入っています）", "", "```", STYLE, "```", "",
         "## 人物の基準の絵（最初に作る）", ""]
    for k, (ja, en) in CHARS.items():
        L += [f"### CHAR_{k}：{ja}", "", "```",
              f"Character reference sheet, full body front view and side view on a plain white background. {en} {STYLE}", "```", ""]
    L += ["## 場面の絵（76枚）", ""]
    for n, (iid, ja, en, uses, _) in enumerate(IMAGES, 1):
        ctx = " ".join(CHARS[u][1] for u in uses if u in CHARS)
        st = " ".join(SETS[u] for u in uses if u in SETS)
        refs = "、".join(CHARS[u][0].split("（")[0] for u in uses if u in CHARS)
        L += [f"### {n}. {iid}：{ja}", ""]
        if refs:
            L += [f"参照する人物：{refs}", ""]
        style = STYLE.replace("No text, no letters, ", "No other text, ") if iid == "A04_flyer" else STYLE
        L += ["```", f"{en} {ctx} {st} {style}".replace("  ", " "), "```", ""]
    open(os.path.join(HERE, "prompts.md"), "w", encoding="utf-8").write("\n".join(L))
    print(len(IMAGES), "枚")


# 実際の絵を見て合わせた顔の位置（[横, 縦] の割合）。IMAGES の値より優先する
POS = {
 "A02_kakeibo_freeze": {"誠": [0.35, 0.12]},
 "A03_kakeibo_closeup": {"誠": [0.25, 0.30, 1.4]},
 "A05_wife_smiles": {"誠": [0.33, 0.45], "典子": [0.55, 0.20]},
 "A06_wife_closeup": {"典子": [0.52, 0.20, 1.3]},
 "B01b_farewell": {"誠": [0.25, 0.12], "後輩": [0.56, 0.35]},
 "B04_danchi_tablet": {"誠": [0.27, 0.30], "典子": [0.69, 0.25]},
 "B05b_doma_measure": {"誠": [0.31, 0.45], "典子": [0.55, 0.10]},
 "B06_engawa_papers": {"小林": [0.23, 0.27], "誠": [0.41, 0.27], "典子": [0.59, 0.33]},
 "B07_moving_day": {"誠": [0.25, 0.20], "典子": [0.50, 0.30]},
 "B08_first_night": {"誠": [0.33, 0.50], "典子": [0.69, 0.55]},
 "B09_greeting": {"誠": [0.31, 0.20], "典子": [0.38, 0.20], "源蔵": [0.63, 0.25]},
 "C03_genzo_talk": {"源蔵": [0.33, 0.26], "誠": [0.69, 0.14]},
 "C03b_cucumbers": {"誠": [0.36, 0.10], "典子": [0.48, 0.12]},
 "C05_defusokukin": {"小林": [0.25, 0.19], "誠": [0.63, 0.10]},
 "D02_back_pain": {"誠": [0.58, 0.67], "典子": [0.70, 0.12]},
 "D03b_monkey": {"誠": [0.27, 0.12]},
 "D03c_mukade": {"誠": [0.39, 0.25], "典子": [0.69, 0.10]},
 "D05_kei_truck": {"誠": [0.25, 0.20], "典子": [0.64, 0.25]},
 "D06_small_cabbage": {"誠": [0.42, 0.13, 1.2]},
 "E01_tome_engawa": {"トメ": [0.30, 0.25], "典子": [0.64, 0.18]},
 "E02_tome_talk": {"トメ": [0.37, 0.20, 1.2], "典子": [0.56, 0.20, 1.2]},
 "E06_danchi_return": {"誠": [0.29, 0.30], "典子": [0.55, 0.25]},
 "F02_kotatsu_cold": {"誠": [0.34, 0.35], "典子": [0.56, 0.35]},
 "F02b_window_wrap": {"誠": [0.45, 0.10], "典子": [0.76, 0.30]},
 "F04_carpenter": {"誠": [0.16, 0.27], "大工": [0.61, 0.32]},
 "G01_genzo_door": {"源蔵": [0.52, 0.33]},
 "G03_snow_drive": {"誠": [0.29, 0.38], "源蔵": [0.58, 0.40]},
 "G04_waiting_room": {"源蔵": [0.34, 0.27], "誠": [0.58, 0.25]},
 "G05_genzo_hands": {"源蔵": [0.38, 0.28, 1.3], "誠": [0.92, 0.30]},
 "G06_car_home": {"誠": [0.16, 0.25], "トメ": [0.42, 0.27], "源蔵": [0.75, 0.35]},
 "G06b_tome_story": {"トメ": [0.16, 0.22], "源蔵": [0.47, 0.33], "誠": [0.80, 0.55]},
 "G08_snow_shovel": {"源蔵": [0.20, 0.20], "トメ": [0.30, 0.30], "誠": [0.56, 0.22]},
 "G09_lamp_writing": {"トメ": [0.19, 0.15], "源蔵": [0.53, 0.35]},
 "H02_tome_secret": {"トメ": [0.30, 0.30], "典子": [0.58, 0.25]},
 "H03_night_talk": {"誠": [0.23, 0.35], "典子": [0.55, 0.35]},
 "H04_bow": {"誠": [0.36, 0.38], "源蔵": [0.56, 0.12], "トメ": [0.73, 0.22], "典子": [0.31, 0.15]},
 "I01_spring_lesson": {"源蔵": [0.34, 0.30], "誠": [0.56, 0.12]},
 "I01a_spacing": {"源蔵": [0.34, 0.15], "誠": [0.53, 0.35]},
 "I01b_notebook": {"源蔵": [0.34, 0.33], "誠": [0.73, 0.30]},
 "I02_wives_watch": {"典子": [0.19, 0.25], "トメ": [0.39, 0.33]},
 "I02b_tsukemono_genzo": {"源蔵": [0.28, 0.45], "典子": [0.66, 0.25]},
 "K01_engawa_end": {"誠": [0.23, 0.25], "典子": [0.37, 0.30]},
 "K02_seedlings": {"源蔵": [0.34, 0.25], "トメ": [0.50, 0.25]},
 "K02c_son_bow": {"息子": [0.34, 0.28], "誠": [0.50, 0.12], "源蔵": [0.85, 0.37]},
 "K02d_four_watermelon": {"誠": [0.14, 0.20], "典子": [0.31, 0.25], "トメ": [0.48, 0.30], "源蔵": [0.66, 0.25], "息子": [0.83, 0.25]},
 "K03_summer_dinner": {"誠": [0.25, 0.30], "典子": [0.77, 0.35]},
 "K04_tomato_closeup": {"誠": [0.29, 0.30], "典子": [0.60, 0.30]},
 "K05_fridge": {"典子": [0.06, 0.35], "誠": [0.06, 0.35]},
 "K06_laugh": {"誠": [0.27, 0.30], "典子": [0.73, 0.30]},
}


if __name__ == "__main__":
    main()
