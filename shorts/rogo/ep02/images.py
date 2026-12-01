"""第2話の絵のリスト。prompts.md（Imagegen 用）と images.json（吹き出しの位置）を書き出す。
pos: 人物の顔の位置（画面の横・縦の割合 0〜1）。吹き出しはこの横に出す。絵が届いたら POS で直す。
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

STYLE = ("Japanese seinen manga style digital illustration, clean confident black ink outlines, "
         "warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, "
         "natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) "
         "because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.")

CHARS = {
    "SHUU": ("高田修（65）主人公", "SHUU: Japanese man aged 65, medium build, short gray crew-cut hair, thick black eyebrows, square jaw, "
             "no glasses, stubborn but kind face, slightly tanned from years of outdoor delivery work. Casual: navy zip-up fleece over a "
             "light gray polo shirt, khaki trousers. At the shop: white cook's jacket (samue style), navy bandana tied on his head, navy apron."),
    "KEIKO": ("高田恵子（62）妻", "KEIKO: Japanese woman aged 62, short wavy chestnut-brown bob with some gray, round cheerful face, "
              "smiling eyes, thin red-framed reading glasses that she sometimes wears on her nose. Soft coral-pink cardigan over a white "
              "blouse, gray slacks. At the shop: navy apron."),
    "MORISHITA": ("森下（82）向かいの豆腐屋", "MORISHITA: very old Japanese man aged 82, small and thin, slightly bent, bald head with white "
                  "hair on the sides, white stubble, deep wrinkles, stern mouth but gentle eyes. White tofu-maker's outfit: white cotton "
                  "jacket, white rubber apron, white rubber boots, a white towel around the neck."),
    "MURAI": ("村井（45）不動産屋", "MURAI: Japanese man aged 45, slicked-back black hair, thin mustache, big salesman smile, "
              "light-gray suit with a loose tie, holding a clipboard and keys."),
    "NOGUCHI": ("野口（71）公民館の館長", "NOGUCHI: Japanese woman aged 71, short white permed hair, bright cheerful face, "
                "lavender sweater with a lanyard name card around her neck, comfortable sneakers."),
}
SET_SHOP = ("THE SHOP: a small old Japanese soba restaurant on a shopping street: six-seat wooden counter, two small tables, "
            "an open kitchen behind the counter with a stainless steel noodle boiler and an old refrigerator, a dark indigo noren "
            "curtain at the sliding glass door.")
SET_STREET = ("THE STREET: an old covered shopping arcade (shotengai) near a small train station in a Japanese country town; "
              "many shops have closed rolled-down metal shutters; a small tofu shop is directly across from the soba shop.")
SET_HOME = ("THE HOME: a small modest Japanese house kitchen with a wooden dining table, two chairs, a hanging lamp.")
SET_KOMINKAN = ("THE COMMUNITY CENTER: a plain Japanese public community hall (kominkan) with a multipurpose room and a "
                "cooking room with several stainless steel worktables and stoves.")
SETS = {"SHOP": SET_SHOP, "STREET": SET_STREET, "HOME": SET_HOME, "KOMINKAN": SET_KOMINKAN}

# (ID, 日本語の説明, 英語の場面, 使う設定, 人物の顔の位置)
IMAGES = [
 ("A01_shotengai_dusk", "夕方の古い商店街（シャッターが多い）", "Wide establishing shot of THE STREET at dusk in September, most shutters closed, a few warm lights, one small soba shop with an indigo noren still lit, nobody walking. Lonely mood.", ["STREET"], {}),
 ("A02_ledger_freeze", "閉店後の店で帳簿を両手に固まる修", "Night, inside THE SHOP after closing: SHUU in his cook's jacket sits at the counter holding an open ledger book with both hands, frozen in shock. Medium shot, SHUU center-left.", ["SHUU", "SHOP"], {"修": [0.38, 0.30]}),
 ("A03_ledger_closeup", "修の顔のアップ（帳簿を見て呆然）", "Close-up of SHUU's shocked face, eyes wide, mouth slightly open, the ledger at the bottom of the frame, THE SHOP behind, night.", ["SHUU", "SHOP"], {"修": [0.40, 0.33, 1.3]}),
 ("A04_plan_note", "ノートの裏の手書きの計算（読めなくてよい）", "Top-down close-up of an open notebook on a wooden counter with handwritten calculations in pencil (unreadable scribbles and small sketches of soba bowls), a pencil and a calculator beside it.", [], {}),
 ("A05_wife_smiles", "帳簿を見る修と、となりで笑う恵子（手に注文票）", "Night in THE SHOP: SHUU (left) stares at the ledger in shock; KEIKO (right) stands beside him smiling softly, holding a single order slip of paper.", ["SHUU", "KEIKO", "SHOP"], {"修": [0.33, 0.35], "恵子": [0.62, 0.27]}),
 ("A06_wife_closeup", "恵子のアップ（やさしい笑顔）", "Close-up of KEIKO smiling gently at her husband (off-screen left), holding the order slip near her chest, warm lamp light in THE SHOP at night.", ["KEIKO", "SHOP"], {"恵子": [0.48, 0.30, 1.3]}),
 ("B01_postman", "郵便配達のバイクに乗る修（若いころ）", "Flashback: SHUU (around 60) in a Japanese post office uniform and helmet on a red postal motorbike, delivering mail to a house where a small dog barks at him from behind a gate. Sunny residential street.", ["SHUU"], {"修": [0.42, 0.30]}),
 ("B02_soba_class", "公民館のそば打ち教室で、そばを切る修", "Flashback: in a community center room, SHUU in an apron cuts rolled soba dough with a large soba knife and a wooden guide board, perfectly even noodles; an old instructor nods behind him; other students watch.", ["SHUU", "KOMINKAN"], {"修": [0.40, 0.30]}),
 ("B03_wife_insurance", "保険の営業でお客さんの家計簿を見る恵子（若いころ）", "Flashback: KEIKO (around 55) in a business suit sits at a client's low table, looking through a household account book with a friendly smile, insurance pamphlets on the table.", ["KEIKO"], {"恵子": [0.45, 0.30]}),
 ("B04_retirement_flowers", "花束を抱えて帰ってきた修と、迎える恵子", "Evening at the entrance of THE HOME: SHUU (left) in his post office uniform holds a bouquet and announces something seriously; KEIKO (right) laughs with a hand over her mouth.", ["SHUU", "KEIKO"], {"修": [0.33, 0.30], "恵子": [0.65, 0.30]}),
 ("B05_kitchen_table_calc", "夜の台所でノートに計算を書く修、のぞきこむ恵子", "Night at the dining table in THE HOME: SHUU writes calculations in a notebook with great concentration; KEIKO stands behind him peeking over his shoulder with a knowing look.", ["SHUU", "KEIKO", "HOME"], {"修": [0.40, 0.40], "恵子": [0.62, 0.22]}),
 ("B06_trial", "家でそばをふるまう修と、ほめる恵子の友だち4人", "Sunday at THE HOME: SHUU proudly serves zaru soba to four cheerful women in their 60s seated around the table; KEIKO stands at the side smiling.", ["SHUU", "KEIKO", "HOME"], {"友だち": [0.35, 0.40], "修": [0.75, 0.25]}),
 ("C01_fudosan_office", "駅前の小さな不動産屋に入る修と恵子", "A small real-estate office near a station with property listings taped on the window; SHUU and KEIKO open the glass door; MURAI greets them from the counter.", ["SHUU", "KEIKO", "MURAI"], {}),
 ("C01b_ekimae_shop", "人通りの多い駅前の店舗の前で説明する村井と、驚く修", "A busy, bright street in front of a train station with many people walking; MURAI (left) points at an empty storefront with a FOR RENT sign shape (no text); SHUU (right) looks shocked.", ["MURAI", "SHUU"], {"村井": [0.30, 0.30], "修": [0.66, 0.30]}),
 ("C02_murai_smile", "にこにこ笑って身をのりだす村井と、目を丸くする修", "Inside the real-estate office: MURAI (left) leans forward with a big salesman smile showing a listing sheet; SHUU (right) leans in with wide eyes; KEIKO behind him looks doubtful.", ["MURAI", "SHUU", "KEIKO"], {"村井": [0.30, 0.30], "修": [0.65, 0.30]}),
 ("C03_inui_shop", "居抜きの店内を見回して目を輝かせる修", "Inside THE SHOP, dusty and empty but with everything left behind: counter, noodle boiler, refrigerator, the old noren hanging. SHUU stands in the kitchen with sparkling eyes touching the equipment; MURAI at the door.", ["SHUU", "MURAI", "SHOP"], {"修": [0.45, 0.30]}),
 ("C04_murai_papers", "カウンターに書類を広げる村井、道具ばかり見る修", "At the counter of THE SHOP: MURAI (left) spreads contract papers and taps them with a pen, talking fast; SHUU (center) is looking away at the noodle boiler; KEIKO (right) reads the small print with her red glasses.", ["MURAI", "SHUU", "KEIKO", "SHOP"], {"村井": [0.22, 0.30], "修": [0.50, 0.30], "恵子": [0.76, 0.33]}),
 ("C05_keiko_window", "ガラス戸の外の人のいない商店街を見る恵子", "KEIKO stands at the sliding glass door of THE SHOP looking out at THE STREET at 2 pm on a weekday: almost empty, only three elderly people walking. Her back partly turned, thoughtful.", ["KEIKO", "STREET"], {"恵子": [0.40, 0.30], "村井": [0.75, 0.30]}),
 ("C06_contract", "契約書に判を押す修、心配そうな恵子", "In the real-estate office: SHUU firmly presses his hanko stamp on a contract; MURAI smiles widely across the desk; KEIKO beside SHUU looks worried.", ["SHUU", "KEIKO", "MURAI"], {"修": [0.40, 0.30], "恵子": [0.65, 0.30]}),
 ("C07_night_street", "夜、ひとりで暗い商店街を見に来た恵子", "Night, 7 pm: KEIKO alone in a coat stands in THE STREET; almost all shutters are closed and dark; far away through the station underpass, the other side of the station is bright and lively.", ["KEIKO", "STREET"], {"恵子": [0.40, 0.40]}),
 ("D01_cleaning", "油だらけの換気扇を掃除する修と恵子", "SHUU and KEIKO in work clothes, rubber gloves and masks pulled down, scrubbing a greasy old exhaust fan and kitchen walls in THE SHOP; buckets and rags.", ["SHUU", "KEIKO", "SHOP"], {}),
 ("D02_fridge_dead", "冷えない冷蔵庫に手を当てて呆然とする修", "SHUU stands in front of the open old refrigerator in THE SHOP kitchen, his hand on it, dumbfounded; KEIKO (right) leans on the counter with an exasperated half smile.", ["SHUU", "KEIKO", "SHOP"], {"修": [0.35, 0.30], "恵子": [0.68, 0.33]}),
 ("D03_boiler", "うるさい換気扇とゆで麺機の前で耳をふさぐ2人", "Comedic: in THE SHOP kitchen the old exhaust fan roars loudly (motion lines), steam rises slowly from the noodle boiler; SHUU and KEIKO cover their ears.", ["SHUU", "KEIKO", "SHOP"], {}),
 ("D04_repairman", "見積書を見せる設備業者と、肩を落とす修", "A middle-aged repairman in a work uniform and cap (left) shows a written estimate with a sympathetic wry smile; SHUU (right) slumps his shoulders; the broken refrigerator behind them.", ["SHUU", "SHOP"], {"業者": [0.30, 0.30], "修": [0.66, 0.33]}),
 ("D05_hokenjo", "保健所の窓口で図面を指さす職員と、納得いかない修", "At a public health center counter: a young female official in a cardigan with a name tag (left) points at a floor plan politely but firmly; SHUU (right) frowns, unconvinced; KEIKO behind him.", ["SHUU", "KEIKO"], {"保健所": [0.28, 0.30], "修": [0.65, 0.30]}),
 ("D05b_koshukai", "若者ばかりの講習会場で、最前列でノートを取る修", "A lecture hall for a food hygiene course: rows of young people in their 20s and 30s looking at phones; SHUU sits alone in the front row taking notes very seriously. Inset on the right: KEIKO at home asking him with curiosity.", ["SHUU", "KEIKO"], {"修": [0.40, 0.40], "恵子": [0.78, 0.30]}),
 ("D06_night_calc", "夜の台所でノートを前にうつむく修と、向かいの恵子", "Night at THE HOME dining table: SHUU looks down at his notebook, defeated; KEIKO sits across with a cup of tea, calm, a small wry smile.", ["SHUU", "KEIKO", "HOME"], {"修": [0.32, 0.40], "恵子": [0.66, 0.33]}),
 ("E01_opening_noren", "開店の日、新しいのれんの前で並ぶ修と恵子と商店街の人たち", "Opening day in December: a new indigo noren at THE SHOP's door, congratulatory flower stands, SHUU and KEIKO in shop clothes bowing, shopkeepers of the arcade clapping, MORISHITA among them.", ["SHUU", "KEIKO", "MORISHITA", "SHOP", "STREET"], {}),
 ("E02_opening_full", "満席の店内、汗をかいてそばをゆでる修", "Opening day: THE SHOP is full of customers; SHUU sweats while boiling soba; KEIKO carries trays; steam and bustle.", ["SHUU", "KEIKO", "SHOP"], {"修": [0.30, 0.30], "恵子": [0.65, 0.30]}),
 ("E03_empty_shop", "客のいない店で、カウンターに立つ修", "A rainy weekday: THE SHOP is empty; SHUU stands behind the counter looking at the door; KEIKO sits at a table folding napkins; rain outside.", ["SHUU", "KEIKO", "SHOP"], {"修": [0.40, 0.30]}),
 ("E03b_omisoka", "大みそか、店の外まで並ぶ年越しそばの行列", "New Year's Eve night: a long line of people in winter coats waiting outside THE SHOP under the arcade; SHUU peeks out from the noren with a proud grin; KEIKO behind with a wry smile.", ["SHUU", "KEIKO", "SHOP", "STREET"], {"修": [0.35, 0.30], "恵子": [0.55, 0.30]}),
 ("E04_wasted_soba", "夜の台所で、残ったそばを2人で食べる", "Night at THE HOME: SHUU and KEIKO eat leftover soba from a big tray at the dining table; KEIKO laughing, SHUU stubborn face.", ["SHUU", "KEIKO", "HOME"], {"修": [0.32, 0.33], "恵子": [0.66, 0.33]}),
 ("E05_flyers", "住宅街でポストにチラシを入れる修", "SHUU in a fleece jacket with a bag of flyers, briskly putting flyers into house mailboxes in a residential street, the same route as his postman days; winter sun.", ["SHUU"], {"修": [0.40, 0.30], "恵子": [0.70, 0.30]}),
 ("F01_tofu_shop", "向かいの豆腐屋で豆腐を切る森下", "MORISHITA in his white tofu outfit cuts tofu in a water tank at his tiny old tofu shop in THE STREET; steam; the soba shop's noren visible across the arcade.", ["MORISHITA", "STREET"], {"森下": [0.45, 0.30]}),
 ("F02_morishita_talk", "豆腐屋の店先で話す森下と、聞く修", "At the tofu shop front: MORISHITA (left) speaks bluntly while cutting tofu; SHUU (right) in his cook's jacket listens, surprised.", ["MORISHITA", "SHUU", "STREET"], {"森下": [0.33, 0.33], "修": [0.66, 0.30]}),
 ("F03_morishita_explain", "通りを指さして説明する森下", "MORISHITA points down the empty arcade with a wet hand; SHUU looks where he points; closed shutters stretch into the distance.", ["MORISHITA", "SHUU", "STREET"], {"森下": [0.35, 0.33], "修": [0.65, 0.30]}),
 ("F04_shutters", "夜、閉まったシャッターの並ぶ商店街を一人歩く修", "Night: SHUU walks alone through THE STREET lined with closed rusty shutters, counting them; his long shadow under a flickering light.", ["SHUU", "STREET"], {"修": [0.45, 0.40]}),
 ("F05_morishita_counter", "店のカウンターでそばを食べる森下", "Morning in THE SHOP: MORISHITA sits at the counter eating a plate of zaru soba; SHUU watches nervously from behind the counter.", ["MORISHITA", "SHUU", "SHOP"], {"森下": [0.35, 0.40], "修": [0.66, 0.28]}),
 ("F06_prev_owner", "隣駅のラーメン屋の裏口で、前の店主と話す恵子", "Behind a ramen shop near another station: a tired man in his 50s in a ramen shop uniform and headband (left) scratches his head apologetically; KEIKO (right) talks to him kindly.", ["KEIKO"], {"前の店主": [0.33, 0.30], "恵子": [0.66, 0.30]}),
 ("G01_keiko_ledger", "帳簿と電卓で計算する恵子、おそるおそる見る修", "At THE SHOP table after closing: KEIKO with her red reading glasses calculates on a calculator with the ledger open; SHUU sits across, nervous.", ["KEIKO", "SHUU", "SHOP"], {"恵子": [0.35, 0.30], "修": [0.68, 0.33]}),
 ("G02_keiko_customers", "帳簿の余白のメモを指さす恵子", "Closer shot: KEIKO points at handwritten notes in the margin of the ledger (unreadable), explaining with a gentle smile; SHUU leans in.", ["KEIKO", "SHUU", "SHOP"], {"恵子": [0.35, 0.30], "修": [0.70, 0.30]}),
 ("G03_old_customers", "体操帰りの高齢の客たち、半分残したそば", "Late morning: several elderly customers in their 70s and 80s in sportswear sit in THE SHOP; one old woman pushes away a half-eaten plate of soba with an apologetic smile.", ["SHOP"], {}),
 ("G04_shuu_idea", "腕を組んで考える修と、うなずく恵子", "SHUU (left) crosses his arms and thinks hard; KEIKO (right) smiles and nods; a half-finished plate of soba on the counter.", ["SHUU", "KEIKO", "SHOP"], {"修": [0.35, 0.30], "恵子": [0.66, 0.30]}),
 ("G05_night_shutter", "半分下ろしたシャッターの下から顔をのぞかせる森下", "Night: the shutter of THE SHOP half lowered; SHUU sits alone inside at the counter in dim light; MORISHITA bends down to peek in under the shutter holding a plate of tofu.", ["SHUU", "MORISHITA", "SHOP"], {"修": [0.35, 0.33], "森下": [0.70, 0.45]}),
 ("H01_kominkan", "昼の公民館の外観", "Exterior of THE COMMUNITY CENTER on a sunny February day, elderly people in sportswear coming out after exercise class.", ["KOMINKAN"], {}),
 ("H02_noguchi", "公民館の事務室で話す野口館長と修", "Office of THE COMMUNITY CENTER: NOGUCHI (left) talks cheerfully and apologetically; SHUU (right) in his fleece listens.", ["NOGUCHI", "SHUU", "KOMINKAN"], {"野口": [0.33, 0.30], "修": [0.66, 0.30]}),
 ("H03_shuu_bow", "野口館長に深く頭を下げる修", "SHUU bows deeply to NOGUCHI in the community center office; NOGUCHI laughs with a hand over her mouth.", ["SHUU", "NOGUCHI", "KOMINKAN"], {"修": [0.38, 0.40], "野口": [0.68, 0.30]}),
 ("I01_delivery_bike", "中古の出前バイクにまたがる修", "SHUU in his cook's jacket and helmet sits on a used delivery scooter with a soba delivery box on the back, proud smile, in front of THE SHOP.", ["SHUU", "SHOP"], {"修": [0.45, 0.30]}),
 ("I01b_rain_soba", "雨の公民館で、のびたそばを前に頭を下げる修", "Rainy day in THE COMMUNITY CENTER: SHUU, wet from rain, bows apologetically in front of soggy soba bowls; NOGUCHI laughs kindly.", ["SHUU", "NOGUCHI", "KOMINKAN"], {"修": [0.35, 0.40], "野口": [0.68, 0.30]}),
 ("I02_kominkan_lunch", "公民館の調理室で、小盛りのそばを食べる高齢者たち", "THE COMMUNITY CENTER cooking room turned into a lunch room: many elderly people eat small bowls of soba happily; SHUU boils noodles at the stove; NOGUCHI (right) holds out an order slip.", ["SHUU", "NOGUCHI", "KOMINKAN"], {"野口": [0.75, 0.30], "修": [0.30, 0.30]}),
 ("I03_order_slip", "注文票を両手で受け取る恵子（アップ）", "Close-up: KEIKO receives an order slip with both hands, delighted, eyes shining.", ["KEIKO"], {"恵子": [0.45, 0.30]}),
 ("I04_morishita_tofu", "豆腐を差し出す森下と、受け取る修", "At the tofu shop: MORISHITA (left) holds out a tray of tofu, looking away embarrassed; SHUU (right) smiles.", ["MORISHITA", "SHUU", "STREET"], {"森下": [0.33, 0.33], "修": [0.66, 0.30]}),
 ("I05_happyokai", "発表会の日、調理室で50人前を作る修・恵子・森下", "April: in THE COMMUNITY CENTER cooking room, SHUU boils soba, KEIKO lines up many bowls, MORISHITA cuts tofu; through the door, elderly people in matching T-shirts eat; NOGUCHI peeks in smiling.", ["SHUU", "KEIKO", "MORISHITA", "NOGUCHI", "KOMINKAN"], {"野口": [0.80, 0.30], "修": [0.30, 0.30]}),
 ("J01_shuu_standing", "店の前に立つ修の全身", "Full-body shot of SHUU in his cook's jacket and bandana standing straight in front of THE SHOP's noren, facing the viewer, calm slightly embarrassed face.", ["SHUU", "SHOP"], {}),
 ("K01_noren_look", "のれんを見上げる修", "SHUU looks up at the indigo noren of THE SHOP, quiet reflective expression, autumn light in the arcade.", ["SHUU", "SHOP", "STREET"], {"修": [0.40, 0.33]}),
 ("K02_new_sign", "「週3日」の手書きの貼り紙（読めなくてよい）を貼る恵子", "KEIKO tapes a handwritten notice (unreadable) on THE SHOP's glass door; SHUU holds the tape; autumn.", ["KEIKO", "SHUU", "SHOP"], {}),
 ("K03_class", "土曜のそば打ち教室で教える修と、定年したての生徒たち", "Saturday soba-making class in THE SHOP: SHUU teaches three newly retired men in aprons kneading dough; one student (left) asks an eager question.", ["SHUU", "SHOP"], {"生徒": [0.25, 0.30], "修": [0.66, 0.28]}),
 ("K04_morishita_smile", "豆腐を切りながら笑う森下と、修", "At the tofu shop: MORISHITA cuts tofu with a rare small smile; SHUU (right) stands proudly.", ["MORISHITA", "SHUU", "STREET"], {"森下": [0.33, 0.33], "修": [0.66, 0.30]}),
 ("K05_dinner", "夜の台所、小盛りのそばを2つはさんで向かい合う2人", "Night at THE HOME: SHUU and KEIKO sit facing each other with two small bowls of soba; SHUU looks away shyly; KEIKO smiles.", ["SHUU", "KEIKO", "HOME"], {"修": [0.30, 0.33], "恵子": [0.68, 0.33]}),
 ("K06_laugh", "笑う恵子と、あわてて目をそらす修", "At the dinner table: KEIKO laughs mischievously holding out her palm; SHUU looks away flustered.", ["SHUU", "KEIKO", "HOME"], {"修": [0.30, 0.33], "恵子": [0.68, 0.30]}),
 ("K07_final_wide", "引きの台所（2人がそばを食べる）", "Wide calm shot of THE HOME kitchen at night: SHUU and KEIKO eating soba facing each other at the small table, warm lamp light.", ["SHUU", "KEIKO", "HOME"], {}),
 ("THUMB_main", "サムネ用：青ざめた修と、困った顔の恵子（店の前）", "Japanese manga style YouTube thumbnail illustration, bold outlines, vivid saturated colors. Foreground, chest up and large: SHUU in his cook's jacket and bandana on the left-center, in total shock, eyes wide, mouth open, the upper half of his face covered with a strong manga-style blue shadow with dark blue vertical lines across the forehead (classic turning-pale effect), cold sweat drops, holding an open ledger. KEIKO on the right with a troubled worried face, eyebrows drawn together, uneasy forced smile, one hand on her cheek, a small sweat drop. Background: the small soba shop with an indigo noren in an old shopping arcade with closed shutters. Leave the top 18% and bottom 25% less busy, and empty space beside SHUU's head for a speech bubble.", ["SHUU", "KEIKO", "SHOP", "STREET"], {}),
]

POS = {}


def main():
    pos = {i[0]: {**i[4], **POS.get(i[0], {})} for i in IMAGES}
    json.dump(pos, open(os.path.join(HERE, "images.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    L = ["# 第2話 絵のプロンプト（Imagegen 用）", "",
         "## 作り方", "",
         "1. まず下の「人物の基準の絵」を5人ぶん作ってください（1人1枚、全身・正面＋横向き）。",
         "2. 各場面は、その基準の絵を参照画像として添えて、プロンプトを入れてください（同じ顔・服にそろえるため）。",
         "3. 大きさは横長 16:9。文字や吹き出しは入れない（こちらで入れます）。",
         "4. できた絵は、ファイル名を **場面ID.png** にして、Google ドライブの第2話用のフォルダに入れてください。",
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
        style = "No text, no letters, no speech bubbles, no watermark." if iid.startswith("THUMB") else STYLE
        L += ["```", f"{en} {ctx} {st} {style}".replace("  ", " "), "```", ""]
    open(os.path.join(HERE, "prompts.md"), "w", encoding="utf-8").write("\n".join(L))
    print(len(IMAGES), "枚")


if __name__ == "__main__":
    main()
