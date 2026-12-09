"""第5話（沖縄の島）の絵のリスト。prompts.md（Imagegen 用）と images.json（吹き出しの位置）を書き出す。
pos: 人物の顔の位置（画面の横・縦の割合 0〜1）。絵が届いたら POS で直す。
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

STYLE = ("Japanese seinen manga style digital illustration, clean confident black ink outlines, "
         "warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, "
         "natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) "
         "because vertical captions will be placed there. No text, no letters, no logos, no speech bubbles, no captions, no watermark.")

CHARS = {
    "SHIGERU": ("小野寺茂（65）主人公", "SHIGERU: Japanese man aged 65, thin, short neatly combed gray hair, narrow face, silver rimless reading glasses, "
                "serious careful look of a retired city-hall tax clerk, slightly sunburned on the island. Island outfit: pale blue short-sleeve "
                "aloha-style shirt with a small leaf pattern, beige shorts, sandals, a small notebook and a calculator in his shirt pocket. "
                "In Chiba: white shirt and gray cardigan."),
    "FUMIKO": ("小野寺文子（62）妻", "FUMIKO: Japanese woman aged 62, plump and cheerful, chin-length wavy dark brown hair with gray streaks tied back with a scarf, "
               "round friendly face, big warm smile. Island outfit: coral-colored loose linen blouse, white cropped trousers, straw hat, "
               "a small waist pouch with hairdressing scissors and combs."),
    "TSURU": ("比嘉ツル（84）島のおばあ", "TSURU: tiny Okinawan woman aged 84, deeply tanned and very wrinkled smiling face, white hair in a small bun, "
              "loose bashofu-style light kimono top with an indigo pattern, a white towel on her head when farming, barefoot or in island sandals."),
    "KINJO": ("金城（40）島の船長", "KINJO: Okinawan man aged 40, sturdy, very tanned, short black hair, white teeth in a big grin, "
              "navy polo shirt, cargo shorts, a cap, a ferry captain's whistle on a cord."),
}
SET_ISLAND = ("THE ISLAND: a tiny fictional island in the Yaeyama area of Okinawa: turquoise sea, white sand beaches, red-tiled one-story houses "
              "with shisa lion statues on the roofs, stone walls of coral, fukugi trees, sugarcane fields, a small port.")
SET_HOUSE = ("THE TRIAL HOUSE: an old red-tiled one-story Okinawan house with a shisa on the roof, a wide engawa veranda, "
             "inside: tatami room, a low table, an old wall air conditioner, an electric fan.")
SETS = {"ISLAND": SET_ISLAND, "HOUSE": SET_HOUSE}

IMAGES = [
 ("A01_island_sea", "青い海と白い砂浜の小さな島（遠景）", "Wide establishing shot: a tiny Okinawan island seen from the sea, brilliant turquoise water, white sand beach, a small port, red-tiled roofs among green trees, big blue sky with white clouds. Bright and dazzling.", ["ISLAND"], {}),
 ("A02_notebook_freeze", "石垣島の港の待合所で、ノートを手に固まる茂", "Inside a small ferry terminal waiting room on Ishigaki in October: SHIGERU sits on a bench holding an open notebook, frozen in shock; sea and ferries visible through the big window. Medium shot, SHIGERU center-left.", ["SHIGERU"], {"茂": [0.38, 0.30]}),
 ("A03_notebook_closeup", "茂の顔のアップ（ノートを見て呆然）", "Close-up of SHIGERU's shocked sunburned face behind rimless glasses, eyes wide, the notebook and a calculator at the bottom of the frame.", ["SHIGERU"], {"茂": [0.42, 0.38, 2.0]}),
 ("A04_plan_page", "ノートの最初のページの手書きの計算（字は読めなくてよい）", "Top-down close-up: an open notebook with handwritten calculations (unreadable scribbles) and a little drawing of an island, a calculator, a pen and a ferry ticket on a wooden bench.", [], {}),
 ("A05_wife_smiles", "ノートを見る茂と、となりで笑う文子（手に星の砂の小びん）", "Ferry terminal waiting room: SHIGERU (left) stares at the notebook in shock; FUMIKO (right) sits beside him smiling softly, holding a tiny glass bottle of white star-shaped sand.", ["SHIGERU", "FUMIKO"], {"茂": [0.33, 0.30], "文子": [0.64, 0.30]}),
 ("A06_wife_closeup", "文子のアップ（星の砂のびんを見せて、やさしい笑顔）", "Close-up of FUMIKO smiling gently at her husband (off-screen left), showing the tiny bottle of star sand near her face, sea light behind.", ["FUMIKO"], {"文子": [0.50, 0.33, 1.8]}),
 ("B01_cityhall", "市役所の税務課で電卓をたたく茂（若いころ）", "Flashback: SHIGERU (around 55) in a white shirt and arm covers at a city hall tax office desk late at night, typing on a calculator among stacks of documents, serious.", ["SHIGERU"], {"茂": [0.40, 0.30]}),
 ("B02_hairdresser", "駅前の小さな美容室で、お客さんの髪を切る文子（若いころ）", "Flashback: FUMIKO (around 50) in a black apron cuts an elderly customer's hair in a small cozy hair salon by a station, both laughing.", ["FUMIKO"], {"文子": [0.45, 0.30]}),
 ("B03_tv_island", "居間でテレビの南の島の番組を見る茂と、あきれ顔の文子", "Night in their Chiba living room: SHIGERU (left) leans toward a TV showing a turquoise island beach (no text); FUMIKO (right) on the sofa looks at him amused.", ["SHIGERU", "FUMIKO"], {"茂": [0.33, 0.33], "文子": [0.68, 0.33]}),
 ("B04_trial_house", "パソコンで「お試し住宅」の写真を見る2人", "At the dining table in Chiba: SHIGERU and FUMIKO look at a laptop screen showing a photo of an old red-tiled Okinawan house (no readable text); SHIGERU holds the phone to call.", ["SHIGERU", "FUMIKO"], {"茂": [0.33, 0.30], "文子": [0.65, 0.32]}),
 ("B05_plan_night", "台所のテーブルで電卓をたたく茂と、のぞきこむ文子", "Night in the Chiba kitchen: SHIGERU (left) types on a calculator over a notebook with satisfaction; FUMIKO (right) peeks over with a teasing smile.", ["SHIGERU", "FUMIKO"], {"茂": [0.35, 0.33], "文子": [0.66, 0.28]}),
 ("B06_daughter_phone", "電話の娘（丸い枠の中）と、受話器の茂、となりで笑う文子", "Night in the Chiba living room: SHIGERU (right) on the phone looking confident; FUMIKO laughs next to him; in a round inset at the upper left, their daughter (about 35, short hair, Tokyo apartment) talks with an exasperated face.", ["SHIGERU", "FUMIKO"], {"娘": [0.18, 0.30], "茂": [0.62, 0.35], "文子": [0.82, 0.38]}),
 ("C01_ferry_arrive", "高速船から島の港に降りる2人、まぶしい海", "A small island port on a bright September morning: a white high-speed ferry docked; FUMIKO (right) stops in awe at the turquoise sea; SHIGERU (left) with a suitcase folds his arms, satisfied.", ["SHIGERU", "FUMIKO", "ISLAND"], {"茂": [0.33, 0.30], "文子": [0.66, 0.30]}),
 ("C02_trial_house", "赤い瓦の古い平屋と、屋根のシーサー", "THE TRIAL HOUSE in bright sun: red-tiled roof with a shisa looking down, coral stone wall, hibiscus flowers; the couple arriving with suitcases, small figures.", ["HOUSE", "ISLAND"], {}),
 ("C03_island_shop", "島の商店で値札を見て目を丸くする茂と、レジのおばさん", "Inside a tiny island general store with half-empty shelves: SHIGERU (left) stares at a price tag on a milk carton (no readable text) wide-eyed; a cheerful Okinawan shop lady in her 60s (right, apron) at the register laughs.", ["SHIGERU"], {"茂": [0.30, 0.30], "商店のおばさん": [0.72, 0.33]}),
 ("C04_no_vegetables", "野菜の棚がからっぽの商店、棚を見回す2人", "In the island store: an almost empty vegetable shelf with only a few onions; SHIGERU and FUMIKO look around puzzled; the shop lady points outside toward the fields.", ["SHIGERU", "FUMIKO"], {"茂": [0.30, 0.30], "文子": [0.50, 0.32], "商店のおばさん": [0.78, 0.33]}),
 ("C05_fish", "港で魚の箱を船に積む漁師たち、それを見る2人", "At the small port: fishermen load boxes of fresh fish onto a boat bound for Ishigaki; SHIGERU and FUMIKO watch from the side holding a bag of frozen fish.", ["SHIGERU", "FUMIKO", "ISLAND"], {"茂": [0.60, 0.33], "文子": [0.78, 0.33]}),
 ("C06_kakeibo_night", "夜、ちゃぶ台で電卓を見て青ざめる茂と、からかう文子", "Night in THE TRIAL HOUSE: SHIGERU (left) at the low table stares at his calculator, pale; FUMIKO (right) fans herself with a paper fan and teases him.", ["SHIGERU", "FUMIKO", "HOUSE"], {"茂": [0.35, 0.35], "文子": [0.66, 0.32]}),
 ("C07_scooter", "港の近くで原付を2台借りる2人", "Near the port: two small rental scooters; FUMIKO (right) in her straw hat happily sits on one; SHIGERU (left) frowns at the rental paper.", ["SHIGERU", "FUMIKO", "ISLAND"], {"茂": [0.33, 0.30], "文子": [0.68, 0.33]}),
 ("C08_kinjo", "原付を貸す船長の金城さんと、ノートを見て青ざめる茂", "At the port rental hut: KINJO (left) laughs and counts on his fingers; SHIGERU (right) flips through his notebook turning pale; a ferry behind.", ["KINJO", "SHIGERU", "ISLAND"], {"金城": [0.30, 0.30], "茂": [0.68, 0.33]}),
 ("D01_heat", "朝から暑い部屋で、扇風機の前のぐったりした2人", "Morning in THE TRIAL HOUSE: blazing sun outside; SHIGERU and FUMIKO lie exhausted on the tatami in front of an electric fan, the air conditioner running.", ["SHIGERU", "FUMIKO", "HOUSE"], {"茂": [0.35, 0.45], "文子": [0.65, 0.45]}),
 ("D02_propane", "家の裏のプロパンガスのボンベ", "Behind the old Okinawan house: two tall propane gas cylinders chained to the wall in harsh sunlight, a meter, hibiscus flowers.", ["HOUSE"], {}),
 ("D03_mold", "カビの生えたくつを持ち上げる文子と、頭をかかえる茂", "In THE TRIAL HOUSE: FUMIKO (right) holds up a shoe with white mold; SHIGERU (left) holds his head; a damp futon in the open closet.", ["SHIGERU", "FUMIKO", "HOUSE"], {"茂": [0.33, 0.33], "文子": [0.66, 0.30]}),
 ("D04_bugs", "いすの上に乗ってあわてる茂と、うちわで虫を追う落ち着いた文子", "Night kitchen of THE TRIAL HOUSE: a big gecko on the wall and a large flying bug; SHIGERU (left) stands on a chair in panic; FUMIKO (right) calmly waves a paper fan.", ["SHIGERU", "FUMIKO", "HOUSE"], {"茂": [0.33, 0.25], "文子": [0.68, 0.35]}),
 ("D05_aircon_broke", "止まったエアコンの前で汗だくの茂", "In THE TRIAL HOUSE: SHIGERU stands sweating in front of a silent old wall air conditioner, holding the remote control, a thermometer showing heat (no readable numbers).", ["SHIGERU", "HOUSE"], {"茂": [0.40, 0.33]}),
 ("D06_bite", "石垣島の病院の待合室で、足をさする文子と電卓を見る茂", "A crowded hospital waiting room on Ishigaki: FUMIKO (right) rubs her swollen red ankle; SHIGERU (left) looks at his calculator.", ["SHIGERU", "FUMIKO"], {"茂": [0.33, 0.33], "文子": [0.66, 0.33]}),
 ("D07_beach_night", "満天の星の下、夜の浜に座る2人", "Night on a white sand beach under a breathtaking sky full of stars and the Milky Way; SHIGERU and FUMIKO sit side by side, seen from slightly behind and to the side, faces lit softly.", ["SHIGERU", "FUMIKO", "ISLAND"], {"茂": [0.40, 0.55], "文子": [0.58, 0.55]}),
 ("E01_obaa_field", "畑から手招きする腰の曲がったおばあ", "A sunny island vegetable field with goya vines and a coral stone wall: TSURU waves her hand to call someone, smiling; the couple walking on the road.", ["TSURU", "ISLAND"], {"比嘉": [0.35, 0.40]}),
 ("E02_tsuru", "日かげのベンチで話すツルさんと、2人", "Under a big fukugi tree shade: TSURU (left) sits on a bench and talks cheerfully; SHIGERU and FUMIKO (right) sit beside her, sweating, relieved.", ["TSURU", "SHIGERU", "FUMIKO", "ISLAND"], {"比嘉": [0.25, 0.40], "茂": [0.58, 0.33], "文子": [0.78, 0.35]}),
 ("E03_obaa_veg", "ゴーヤーと島らっきょうを袋に入れて渡すツルさん", "TSURU (left) hands a plastic bag full of goya and island shallots to SHIGERU (right), who is reaching for his wallet; TSURU waves her hand to refuse money.", ["TSURU", "SHIGERU", "ISLAND"], {"比嘉": [0.30, 0.38], "茂": [0.66, 0.30]}),
 ("E04_weeding", "畑で草取りをして汗だくの茂と、笑うツルさん", "Morning in the field: SHIGERU (right) in a towel headband pulls weeds, drenched in sweat; TSURU (left) laughs, carrying a basket.", ["TSURU", "SHIGERU", "ISLAND"], {"比嘉": [0.30, 0.38], "茂": [0.68, 0.35]}),
 ("E05_obaa_hair", "縁側でツルさんの髪を切る文子", "On the engawa of an old Okinawan house: FUMIKO (right) cuts TSURU's white hair with scissors and a comb; TSURU (left) sits on a stool holding a hand mirror, delighted.", ["FUMIKO", "TSURU"], {"比嘉": [0.35, 0.40], "文子": [0.65, 0.30]}),
 ("F01_line", "縁側に並ぶ島のおばあたち5人", "In front of the engawa: five cheerful Okinawan grandmothers sit in a row on a bench waiting, chatting and laughing, holding vegetables and snacks.", [], {"おばあ": [0.35, 0.40]}),
 ("F02_yumiko_cut", "話を聞きながらおばあの髪を切る文子", "FUMIKO (right) cuts the hair of a smiling Okinawan grandmother (left, around 75) on the engawa, showing her a hand mirror, both laughing.", ["FUMIKO"], {"おばあ": [0.32, 0.38], "文子": [0.66, 0.30]}),
 ("F03_payment", "台所いっぱいの野菜やてんぷら、黒糖", "The kitchen counter of THE TRIAL HOUSE piled with goya, papaya, island tempura, brown sugar blocks and bananas, gifts from the grandmothers.", ["HOUSE"], {}),
 ("F03b_reservation", "縁側の行列と、ノートに受付をする茂、ふり返って笑う文子", "On the engawa: a line of grandmothers; SHIGERU (left) sits at a small table writing names in a notebook like a receptionist; FUMIKO (right) turns with scissors in hand, bursting into laughter.", ["SHIGERU", "FUMIKO"], {"茂": [0.30, 0.33], "おばあ": [0.50, 0.38], "文子": [0.75, 0.30]}),
 ("F04_shigeru_watch", "縁側のはしで、笑うおばあたちと文子を見つめる茂", "SHIGERU sits quietly at the end of the engawa watching FUMIKO and the laughing grandmothers, a gentle surprised look on his face, afternoon light.", ["SHIGERU", "FUMIKO"], {"茂": [0.30, 0.35]}),
 ("G01_typhoon_news", "テレビの台風の進路図を見る2人", "Night in THE TRIAL HOUSE: a TV shows a weather map with a big typhoon spiral approaching Okinawa (no readable text); SHIGERU and FUMIKO watch anxiously.", ["SHIGERU", "FUMIKO", "HOUSE"], {"茂": [0.35, 0.35], "文子": [0.62, 0.35]}),
 ("G02_ferry_cancel", "荒れた海と、港に止まったままの船", "The small port under dark gray sky, huge waves crashing over the breakwater, ferries tied up, nobody around.", ["ISLAND"], {}),
 ("G03_storm", "台風の夜、停電の部屋で懐中電灯を持つ茂", "Typhoon night in THE TRIAL HOUSE during a blackout: rain lashing the windows, SHIGERU holds a flashlight with a gloomy face; FUMIKO sits behind him.", ["SHIGERU", "FUMIKO", "HOUSE"], {"茂": [0.38, 0.35], "文子": [0.65, 0.40]}),
 ("G04_obaa_door", "ずぶぬれの金城さんが戸口で呼ぶ", "At the door in the storm: KINJO in a dripping raincoat shouts with a grin, holding a flashlight; SHIGERU opens the door, surprised.", ["KINJO", "SHIGERU"], {"金城": [0.35, 0.30], "茂": [0.70, 0.33]}),
 ("G05_kominkan", "ろうそくの明かりの公民館に集まる島の人たち", "Inside a small island community hall during the typhoon blackout: elderly islanders sit on straw mats sharing rice balls and tempura by candlelight, warm atmosphere.", [], {}),
 ("G06_kominkan_talk", "ろうそくの明かりで話すツルさんと、聞く2人", "By candlelight in the community hall: TSURU (left) talks gently; SHIGERU and FUMIKO (right) listen, holding rice balls.", ["TSURU", "SHIGERU", "FUMIKO"], {"比嘉": [0.28, 0.40], "茂": [0.58, 0.35], "文子": [0.78, 0.36]}),
 ("G07_shigeru_help", "ろうそくの明かりで年金の書類を説明する茂と、並ぶお年寄り", "In the candlelit community hall: SHIGERU (right) wearing reading glasses explains a document to an elderly man (left, around 85); behind them several old people wait holding envelopes.", ["SHIGERU"], {"おじい": [0.30, 0.38], "茂": [0.66, 0.33]}),
 ("H01_after_typhoon", "台風のあとの島、まだ高い波と倒れた木", "After the typhoon: blue sky returns but huge waves still hit the shore, fallen branches on the road, islanders cleaning up.", ["ISLAND"], {}),
 ("H02_ishigaki_hotel", "石垣島のホテルの部屋で電卓を見る茂と、いたずらっぽく笑う文子", "A plain hotel room on Ishigaki: SHIGERU (left) sits on the bed staring at his calculator; FUMIKO (right) smiles mischievously holding her phone.", ["SHIGERU", "FUMIKO"], {"茂": [0.33, 0.35], "文子": [0.66, 0.33]}),
 ("H03_decision", "スマホのカレンダーを見せる文子と、困った顔の茂", "In the hotel room: FUMIKO (right) shows her phone calendar happily; SHIGERU (left) scratches his head with a troubled face.", ["SHIGERU", "FUMIKO"], {"茂": [0.33, 0.33], "文子": [0.66, 0.33]}),
 ("I01_back_island", "港で手を振るツルさんと金城さん、船から降りる2人", "The island port on a clear day: TSURU and KINJO wave happily on the pier; SHIGERU and FUMIKO step off the ferry smiling.", ["TSURU", "KINJO", "SHIGERU", "FUMIKO", "ISLAND"], {"比嘉": [0.25, 0.42], "金城": [0.40, 0.30]}),
 ("I02_festival", "夜の島の豊年祭、太鼓と三線と広場の人々", "Night harvest festival in the island village square: drummers, sanshin players, lanterns, islanders in traditional costumes and everyday clothes dancing.", ["ISLAND"], {}),
 ("I03_dance", "踊りの輪に入る文子と、広場のはしに座る茂", "At the festival: FUMIKO dances happily in a circle with grandmothers; SHIGERU sits alone at the edge of the square; KINJO pats his shoulder.", ["FUMIKO", "SHIGERU", "KINJO"], {"文子": [0.30, 0.33], "茂": [0.68, 0.40], "金城": [0.82, 0.30]}),
 ("I04_shigeru_dance", "ツルさんに手を取られ、ぎこちなく両手をあげる茂と、笑う文子", "At the festival: TSURU pulls SHIGERU's hands up; SHIGERU awkwardly raises both hands in the kachashi dance; FUMIKO laughs out loud.", ["TSURU", "SHIGERU", "FUMIKO"], {"比嘉": [0.25, 0.42], "茂": [0.50, 0.30], "文子": [0.78, 0.33]}),
 ("I05_moai", "ツルさんの家の模合、ノートに名前を書くツルさんと驚く文子", "In TSURU's living room: grandmothers sit around a low table with tea and snacks; TSURU (left) writes a name in an old notebook; FUMIKO (right) looks surprised and moved.", ["TSURU", "FUMIKO"], {"比嘉": [0.30, 0.40], "文子": [0.68, 0.33]}),
 ("I06_kinjo_offer", "紙を差し出す金城さんと、見つめる茂", "On the engawa: KINJO (left) hands a sheet of paper (no readable text) to SHIGERU (right), who looks at it quietly, moved.", ["KINJO", "SHIGERU"], {"金城": [0.30, 0.30], "茂": [0.66, 0.33]}),
 ("J01_last_morning", "港でツルさんが文子の手に小びんをのせる", "Morning at the port: TSURU (left) places a tiny bottle into FUMIKO's hands; SHIGERU stands behind with suitcases; a ferry waiting.", ["TSURU", "FUMIKO", "SHIGERU", "ISLAND"], {"比嘉": [0.30, 0.42], "文子": [0.62, 0.33]}),
 ("J02_star_sand", "星の形の白い砂が入った小さなびん（アップ）", "Extreme close-up: a tiny glass bottle with a cork full of white star-shaped sand grains, resting in an old wrinkled palm, turquoise sea blurred behind.", [], {}),
 ("J03_ferry_leave", "港をはなれる船と、手を振るおばあたち", "From the departing ferry: the small port with grandmothers, KINJO and TSURU waving, getting smaller, turquoise water.", ["ISLAND"], {}),
 ("K01_notebook_total", "石垣島の港の待合所で、ノートに合計を書く茂", "Ferry terminal waiting room: SHIGERU writes the total in his notebook with a calculator, serious face, sea behind the window.", ["SHIGERU"], {"茂": [0.40, 0.30]}),
 ("L01_home", "千葉の家で、星の砂のびんを見る茂", "Late autumn in the Chiba living room: SHIGERU sits by the window holding the tiny bottle of star sand to the light, calm smile.", ["SHIGERU"], {"茂": [0.40, 0.33]}),
 ("L02_letter", "大きな段ボールと、黒糖と手紙", "At the Chiba entrance: an open cardboard box with brown sugar, island shallots and a handwritten letter (unreadable); FUMIKO happily reads the letter; SHIGERU looks over.", ["FUMIKO", "SHIGERU"], {"文子": [0.40, 0.33], "茂": [0.68, 0.30]}),
 ("L03_plan", "カレンダーに丸をつける茂と、驚いて喜ぶ文子", "In the Chiba living room: SHIGERU (left) circles dates on a wall calendar with a pen, proudly showing his calculator; FUMIKO (right) looks surprised and happy.", ["SHIGERU", "FUMIKO"], {"茂": [0.33, 0.30], "文子": [0.66, 0.33]}),
 ("L04_banter", "はさみを手に笑う文子と、あわててメモをとる茂", "At the dining table: FUMIKO (right) holds a new pair of hairdressing scissors and laughs mischievously; SHIGERU (left) hurriedly writes in his notebook.", ["SHIGERU", "FUMIKO"], {"茂": [0.33, 0.33], "文子": [0.66, 0.33]}),
 ("L05_final_wide", "夕焼けの島の浜を歩く2人（遠景）", "Wide shot at sunset: the island beach glowing orange, small silhouettes of SHIGERU and FUMIKO walking side by side along the water's edge, a shisa roof in the foreground.", ["ISLAND"], {}),
 ("THUMB_main", "サムネ用：あわてる茂と困り顔の文子（青い海と島の港）", "Japanese manga style YouTube thumbnail illustration, bold outlines, vivid saturated colors, bright summer daylight, clear blue sky. Background, large and clearly visible: a tiny Okinawan island port with dazzling turquoise sea, white sand, red-tiled roofs with a shisa, and a ferry. Foreground, chest up and large: SHIGERU (left-center) in an aloha shirt holding an open notebook and a calculator, in total shock, eyes wide behind his glasses, mouth open, a subtle pale light-blue tint with a few thin vertical lines only on his upper forehead, highly transparent so his natural skin tone shows through (do not cover the eyes or cheeks), cold sweat drops. FUMIKO (right) in her straw hat with a troubled worried face, uneasy forced smile, one hand on her cheek. Leave the top 18% and bottom 25% less busy, and empty space beside SHIGERU's head for a speech bubble.", ["SHIGERU", "FUMIKO"], {}),
]

POS = {}

def main():
    pos = {i[0]: {**i[4], **POS.get(i[0], {})} for i in IMAGES}
    json.dump(pos, open(os.path.join(HERE, "images.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    L = ["# 第5話（沖縄の島） 絵のプロンプト（Imagegen 用）", "",
         "## 作り方", "",
         "1. まず下の「人物の基準の絵」を4人ぶん作ってください（1人1枚、全身・正面＋横向き）。",
         "2. 各場面は、その基準の絵を参照画像として添えて、プロンプトを入れてください（同じ顔・服にそろえるため）。",
         "3. 大きさは横長 16:9。文字や吹き出しは入れない（こちらで入れます）。",
         "4. できた絵は、ファイル名を **場面ID.png** にして、Google ドライブの第5話（沖縄の島）用のフォルダに入れてください。",
         "5. 右上は字幕の枠が入るので、空や壁など、ごちゃごちゃしない背景にしてもらえると助かります（プロンプトに入れてあります）。", "",
         "## 共通の画風（すべてのプロンプトの最後に入っています）", "", "```", STYLE, "```", "",
         "## 人物の基準の絵（最初に作る）", ""]
    for k, (ja, en) in CHARS.items():
        L += [f"### CHAR_{k}：{ja}", "", "```",
              f"Character reference sheet, full body front view and side view on a plain white background. {en} {STYLE}", "```", ""]
    L += [f"## 場面の絵（{len(IMAGES)}枚。最後の1枚はサムネ用）", ""]
    for n, (iid, ja, en, uses, _) in enumerate(IMAGES, 1):
        ctx = " ".join(CHARS[u][1] for u in uses if u in CHARS)
        st = " ".join(SETS[u] for u in uses if u in SETS)
        refs = "、".join(CHARS[u][0].split("（")[0] for u in uses if u in CHARS)
        L += [f"### {n}. {iid}：{ja}", ""]
        if refs:
            L += [f"参照する人物：{refs}", ""]
        style = "No text, no letters, no logos, no speech bubbles, no watermark." if iid.startswith("THUMB") else STYLE
        L += ["```", f"{en} {ctx} {st} {style}".replace("  ", " "), "```", ""]
    open(os.path.join(HERE, "prompts.md"), "w", encoding="utf-8").write("\n".join(L))
    print(len(IMAGES), "枚")


if __name__ == "__main__":
    main()
