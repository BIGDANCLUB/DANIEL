"""偉人シリーズ第1話（徳川慶喜）の絵のリスト。prompts.md（Imagegen 用）と images.json（吹き出しの位置）を書き出す。
pos: 人物の顔の位置（画面の横・縦の割合 0〜1）。吹き出しはこの横に出す。絵が届いたら POS で直す。
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

STYLE = ("Japanese seinen manga style digital illustration of late Edo / early Meiji period Japan (historically plausible costumes and buildings), clean confident black ink outlines, "
         "warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, "
         "natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) "
         "because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.")

CHARS = {
    "YOSHINOBU": ("徳川慶喜（25〜30歳）将軍のころ", "YOSHINOBU (young): Japanese nobleman aged about 28, slim, handsome intelligent face with sharp calm eyes, "
                  "high nose, shaved pate with a formal samurai topknot (chonmage), dark formal kamishimo over a black kimono with the hollyhock "
                  "(aoi) family crest. Calm, dignified posture."),
    "YOSHINOBU_OLD": ("徳川慶喜（60歳前後）静岡・東京のころ", "YOSHINOBU (old): Japanese man aged about 60, the same face aged, short cropped gray hair "
                      "(no topknot), neat gray mustache and short beard, gentle eyes. Late-Meiji clothes: dark haori over a gray kimono, or a "
                      "Western three-piece suit with a pocket watch chain; often carrying a large wooden box camera on a tripod."),
    "KAISHU": ("勝海舟", "KAISHU: Japanese samurai official in his mid-40s (1868), small and wiry, sharp cheerful eyes, thin face, topknot, "
               "simple dark hakama, a sword at his side, Edo-style confident grin. In 1898 (aged 75): white hair, white beard, plain kimono."),
    "NARIAKI": ("徳川斉昭（父）", "NARIAKI: stern Japanese feudal lord in his 50s, strong jaw, thick eyebrows, formal dark kimono and kamishimo "
                "with the hollyhock crest."),
    "MIKAKO": ("美賀子（正室）", "MIKAKO: elegant Japanese noblewoman in her 50s from a court-noble family, refined gentle face, hair in a simple "
               "Meiji-era bun, muted purple kimono."),
    "SHIBUSAWA": ("渋沢栄一（晩年）", "SHIBUSAWA: Japanese businessman in his late 60s to 70s, round friendly face, bald on top with short white hair, "
                  "round glasses, white mustache, dark Western suit."),
}
SET_SHIZUOKA = ("SHIZUOKA: a Meiji-era provincial town in Shizuoka with wooden houses, tea fields, rivers and a clear view of Mount Fuji.")
SET_TOKYO = ("MEIJI TOKYO: late-Meiji Tokyo mansion with a Japanese garden and a Western-style parlor.")
SETS = {"SHIZUOKA": SET_SHIZUOKA, "TOKYO": SET_TOKYO}

IMAGES = [
 ("A01_palace_1898", "明治の皇居（遠景・春）", "Wide establishing shot of the Imperial Palace in Tokyo in March 1898: stone walls, moat, pine trees, a horse-drawn carriage approaching the gate, early spring light. No people in focus.", [], {}),
 ("A02_audience", "皇居の広間で深く頭を下げる60歳の慶喜（天皇は描かない）", "Inside a grand Meiji palace hall: YOSHINOBU (old) in formal court attire bows deeply on the floor. The Emperor is NOT shown; only the edge of a raised dais with a golden folding screen is visible. Solemn mood.", ["YOSHINOBU_OLD"], {"慶喜": [0.40, 0.45]}),
 ("A03_yoshinobu_old_face", "60歳の慶喜の横顔（アップ）", "Close-up profile of YOSHINOBU (old) with a quiet complex expression, eyes slightly lowered, soft light.", ["YOSHINOBU_OLD"], {"慶喜": [0.45, 0.33, 1.3]}),
 ("A04_camera", "大きな木製の写真機と三脚（古い写真が散らばる）", "A large Meiji-era wooden box camera on a tripod in a tatami room, old sepia photographs scattered on a low table beside it.", [], {}),
 ("B01_mito_child", "水戸の屋敷で書を読む少年の慶喜", "Flashback: a boy around 8 years old with a child's topknot, in a small formal kimono, reading a book seriously in a large Edo-period mansion room of the Mito domain.", [], {}),
 ("B02_nariaki", "厳しく教える父・斉昭と、正座して聞く少年", "NARIAKI (left) sits formally and speaks sternly; the boy YOSHINOBU (right, about 8) kneels and listens seriously. Edo mansion, paper screens.", ["NARIAKI"], {"斉昭": [0.32, 0.30]}),
 ("B03_young_genius", "弓を引く少年時代の慶喜", "Teenage YOSHINOBU (about 14) draws a bow perfectly at an archery range; retainers watch impressed.", [], {}),
 ("B04_hitotsubashi", "江戸城の廊下を歩く若い慶喜", "YOSHINOBU (about 24) in formal kamishimo walks down a long corridor of Edo Castle followed by retainers.", ["YOSHINOBU"], {}),
 ("B05_kinmon", "禁門の変、馬上で指揮する慶喜", "Battle near the Kyoto Imperial Palace gates in 1864: YOSHINOBU (26) on horseback in armor-like battle attire directs soldiers; smoke and fires in the background.", ["YOSHINOBU"], {}),
 ("C01_shogun_1866", "将軍の座についた慶喜（大広間）", "A grand hall: YOSHINOBU (29) sits on the shogun's raised seat; rows of retainers bow; heavy, uncertain atmosphere.", ["YOSHINOBU"], {"家臣": [0.25, 0.45], "慶喜": [0.60, 0.30]}),
 ("C01b_french_uniform", "フランス式の軍服を着た慶喜（写真のようなポーズ）", "YOSHINOBU (30) poses in a French-style military uniform with gold braids and a sword, standing like for a portrait photograph, a photographer with a box camera in front of him.", ["YOSHINOBU"], {}),
 ("C02_taisei_hokan", "二条城の大広間で家臣たちに大政奉還を告げる慶喜", "The great hall of Nijo Castle in 1867: YOSHINOBU addresses many retainers seated in rows; tense faces.", ["YOSHINOBU"], {}),
 ("C03_council", "うろたえる家臣と、静かに答える慶喜", "A retainer (left, 40s, samurai) leans forward in distress; YOSHINOBU (right) answers calmly, looking straight ahead.", ["YOSHINOBU"], {"家臣": [0.30, 0.33], "慶喜": [0.68, 0.30]}),
 ("D01_toba_fushimi", "鳥羽・伏見の戦い（戦場の遠景）", "Battle of Toba-Fushimi in January 1868: soldiers in mixed Western and samurai gear fighting on a cold road near Kyoto, cannon smoke, winter.", [], {}),
 ("D02_nishiki", "新政府軍の陣にひるがえる錦の御旗", "A red-and-gold imperial brocade banner (nishiki no mihata) raised above the new government army's camp; soldiers below look up; dramatic sky. No readable text.", [], {}),
 ("D03_osaka_castle", "大坂城の広間で詰め寄る家臣と、目を閉じる慶喜", "Inside Osaka Castle at night: retainers kneel and plead passionately; YOSHINOBU sits with his eyes closed, candles.", ["YOSHINOBU"], {"家臣": [0.30, 0.33], "慶喜": [0.68, 0.30]}),
 ("D04_night_escape", "夜、小舟で城を離れる慶喜たち", "Night: a few figures in dark cloaks board a small boat at a quiet riverside below Osaka Castle; the castle silhouette behind.", ["YOSHINOBU"], {}),
 ("D05_ship_deck", "冬の海、軍艦の甲板に立つ慶喜", "A Western-style steam warship (Kaiyo Maru) on a dark winter sea; YOSHINOBU stands alone on the deck looking at the horizon, wind in his clothes.", ["YOSHINOBU"], {"慶喜": [0.45, 0.33]}),
 ("E01_kanei_ji", "寛永寺の小さな部屋で正座する慶喜", "A small plain room in Kan'ei-ji temple in Ueno: YOSHINOBU in plain clothes sits formally alone, head lowered.", ["YOSHINOBU"], {}),
 ("E02_kaishu", "勝海舟と、頭を下げる慶喜", "KAISHU (left) speaks confidently with an Edo grin; YOSHINOBU (right) bows his head deeply to him.", ["KAISHU", "YOSHINOBU"], {"勝": [0.30, 0.30], "慶喜": [0.68, 0.38]}),
 ("E03_kaijo", "江戸城の門が開かれる（無血開城）", "April 1868: the gates of Edo Castle open quietly; new government soldiers march in in orderly lines; townspeople watch from a distance; no fighting.", [], {}),
 ("E04_criticism", "悔しがる旧幕臣たち", "A group of former shogunate soldiers in torn uniforms in a rough barracks, one (left) shouts in anger, another clenches his fists.", [], {"旧幕臣": [0.30, 0.33]}),
 ("E05_boshin", "雪の東北の戦場（戊辰戦争）", "A snowy battlefield in Tohoku during the Boshin War: a broken castle wall, smoke, soldiers in the distance; somber.", [], {}),
 ("F01_sunpu", "駿府（静岡）の町と富士山（明治元年）", "Establishing shot of Sunpu (Shizuoka) town in summer 1868 with Mount Fuji in the background, wooden houses, a quiet road.", ["SHIZUOKA"], {}),
 ("F02_houdaiin", "宝台院の一室でひとり座る30歳の慶喜", "A small dim temple room in Hodai-in: YOSHINOBU (30) in plain kimono sits alone looking at a closed paper screen, light through it.", ["YOSHINOBU"], {}),
 ("F03_retainers_farm", "荒れ地を茶畑に開墾する元武士たち", "Former samurai in work clothes with hoes clearing rough land on a plateau to plant tea, a few still wearing swords; Mount Fuji far away.", ["SHIZUOKA"], {}),
 ("G01_hunting", "鷹を腕にのせて野に立つ慶喜", "YOSHINOBU (about 40, short hair, hunting clothes) stands in a field with a hawk on his gloved arm, attendants behind, autumn.", ["SHIZUOKA"], {}),
 ("G01b_fishing", "川で投網を投げる慶喜と、笑う漁師", "A river in Shizuoka: YOSHINOBU (about 45, short hair, rolled-up kimono) throws a casting net; a local fisherman (left, 50s, headband) laughs and praises.", ["SHIZUOKA"], {"漁師": [0.28, 0.33], "慶喜": [0.65, 0.33]}),
 ("G02_photo", "写真機をかついで富士山を撮る慶喜", "YOSHINOBU (about 50, short gray hair, mustache) sets up a large wooden box camera on a tripod in a tea field facing Mount Fuji.", ["YOSHINOBU_OLD", "SHIZUOKA"], {"慶喜": [0.40, 0.33]}),
 ("G02b_photo_fail", "真っ白な写真を見てがっかりする慶喜と、使用人", "A dim darkroom with a red lamp: YOSHINOBU (old) holds up an overexposed white photo plate in disappointment; a young maid (right) watches timidly.", ["YOSHINOBU_OLD"], {"慶喜": [0.35, 0.33], "使用人": [0.70, 0.35]}),
 ("G03_photo_boy", "写真機をのぞく町の少年と慶喜", "A Shizuoka street: a small boy (right, 8) looks curiously at the big camera; YOSHINOBU (old, left) smiles gently.", ["YOSHINOBU_OLD", "SHIZUOKA"], {"慶喜": [0.32, 0.30], "少年": [0.70, 0.45]}),
 ("G04_bicycle", "自転車に乗る慶喜と、驚く町の人たち", "A Meiji-era street in Shizuoka: YOSHINOBU (old) rides an early safety bicycle wearing a suit and hat; townspeople stare in surprise.", ["YOSHINOBU_OLD", "SHIZUOKA"], {}),
 ("G05_painting", "油絵を描く慶喜", "A sunny Western-style room: YOSHINOBU (old) paints a landscape in oils at an easel; a go board on the side table.", ["YOSHINOBU_OLD"], {}),
 ("H01_mikako", "縁側で話す美賀子と慶喜", "A Shizuoka mansion veranda: MIKAKO (right) smiles teasingly; YOSHINOBU (old, left) laughs softly.", ["YOSHINOBU_OLD", "MIKAKO"], {"慶喜": [0.32, 0.30], "美賀子": [0.68, 0.30]}),
 ("H02_children", "庭で子どもたちを写真に撮る慶喜", "A garden: many children in Meiji clothing line up for a group photograph; YOSHINOBU (old) behind the camera under the cloth; MIKAKO watching.", ["YOSHINOBU_OLD", "MIKAKO"], {"慶喜": [0.40, 0.33], "美賀子": [0.75, 0.30]}),
 ("H03_mikako_death", "美賀子の写真を手に持つ慶喜（夜）", "Night: YOSHINOBU (old) sits alone holding a small framed sepia photo of MIKAKO, lamp light, quiet grief.", ["YOSHINOBU_OLD"], {}),
 ("I01_move_tokyo", "静岡の駅で汽車に乗る慶喜（明治30年）", "A Meiji-era train station in Shizuoka: YOSHINOBU (60) in a suit and hat boards a steam train; a few townspeople bow farewell.", ["YOSHINOBU_OLD", "SHIZUOKA"], {}),
 ("I01b_tokyo_house", "東京の屋敷の庭で写真を撮る慶喜", "A late-Meiji Tokyo mansion garden: YOSHINOBU (old) adjusts his camera on a tripod among pine trees.", ["YOSHINOBU_OLD", "TOKYO"], {}),
 ("I02_audience_again", "皇居へ向かう馬車の中の慶喜", "Inside a horse-drawn carriage heading to the palace: YOSHINOBU (60) in formal attire looks out the window, calm but moved.", ["YOSHINOBU_OLD"], {}),
 ("I03_kaishu_old", "年老いた勝海舟と慶喜", "A Tokyo parlor: KAISHU (aged 75, white hair and beard, left) smiles with narrowed eyes; YOSHINOBU (old, right) smiles shyly.", ["KAISHU", "YOSHINOBU_OLD", "TOKYO"], {"勝": [0.30, 0.30], "慶喜": [0.68, 0.30]}),
 ("J01_shibusawa", "屋敷をたずねる渋沢栄一", "SHIBUSAWA in a suit bows at the entrance of YOSHINOBU's Tokyo mansion, holding a hat; respectful.", ["SHIBUSAWA", "TOKYO"], {}),
 ("J02_sekimukai", "洋間で話す慶喜と、書きとる人たち（昔夢会）", "A Western-style parlor: YOSHINOBU (about 70) speaks slowly in an armchair; SHIBUSAWA (left) listens; scholars take notes with brushes.", ["YOSHINOBU_OLD", "SHIBUSAWA", "TOKYO"], {"渋沢": [0.28, 0.30], "慶喜": [0.66, 0.30]}),
 ("J03_koden", "積み上げられた伝記の原稿と渋沢", "SHIBUSAWA (older) sits at a desk with a tall stack of manuscripts and eight bound volumes, a portrait photo of YOSHINOBU on the wall.", ["SHIBUSAWA"], {"渋沢": [0.40, 0.30]}),
 ("K01_yoshinobu_standing", "写真機の横に立つ晩年の慶喜の全身", "Full-body shot of YOSHINOBU (old) standing straight beside his wooden camera on a tripod, facing the viewer, calm dignified face.", ["YOSHINOBU_OLD"], {}),
 ("L01_old_camera", "使いこまれた写真機と、窓の外の冬の庭", "A well-used wooden camera on a desk by a window, winter garden outside, quiet. No people.", [], {}),
 ("L02_photo_album", "古いアルバム（静岡の町・子ども・富士山の写真）", "Top-down: an open old photo album with sepia photographs of a Meiji town, children, and Mount Fuji. No readable text.", [], {}),
 ("L03_final_wide", "夕暮れの富士山と茶畑（引き）", "Wide calm shot of Mount Fuji at sunset over tea fields in Shizuoka; a small figure with a camera on a tripod in the distance.", ["SHIZUOKA"], {}),
 ("THUMB_main", "サムネ用：大坂城の前の若い慶喜と、錦の御旗", "Japanese manga style YouTube thumbnail illustration, bold outlines, vivid saturated colors. Foreground, chest up and large: YOSHINOBU (young, 30) on the left-center in formal shogun attire, tense conflicted face with cold sweat, the upper half of his face shaded in manga-style blue vertical lines. On the right, behind, the red-and-gold imperial brocade banner fluttering, and Osaka Castle at night with flames. Leave the top 18% and bottom 25% less busy, and empty space beside his head for a speech bubble.", ["YOSHINOBU"], {}),
]

POS = {}


def main():
    pos = {i[0]: {**i[4], **POS.get(i[0], {})} for i in IMAGES}
    json.dump(pos, open(os.path.join(HERE, "images.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    L = ["# 偉人シリーズ第1話（徳川慶喜） 絵のプロンプト（Imagegen 用）", "",
         "## 作り方", "",
         "1. まず下の「人物の基準の絵」を6人ぶん作ってください（1人1枚、全身・正面＋横向き）。",
         "2. 各場面は、その基準の絵を参照画像として添えて、プロンプトを入れてください（同じ顔・服にそろえるため）。",
         "3. 大きさは横長 16:9。文字や吹き出しは入れない（こちらで入れます）。",
         "4. できた絵は、ファイル名を **場面ID.png** にして、Google ドライブの偉人第1話（慶喜）用のフォルダに入れてください。",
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
