"""なろうシリーズ 第1話（老いぼれ竜の世話係）の絵のリスト。prompts.md（画像生成用）と images.json（吹き出しの位置）を書き出す。
pos: 話す人物の顔の位置（画面の横・縦の割合 0〜1）。吹き出しはこの横に出す。絵が届いたら POS で直す。
H3（MiniMax）で動かす絵（はじめに A01〜A08 など）は、動き出す直前のコマとして描く。
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))

STYLE = ("High-quality Japanese light-novel / isekai anime-style digital illustration, medieval European fantasy kingdom, "
         "clean bold outlines, vivid cel shading, rich detailed background, dramatic cinematic lighting, 16:9 wide composition. "
         "Keep the upper-right area of the image simple (sky, wall, shadow or plain background) because a vertical caption box will be placed there. "
         "No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.")

CHARS = {
    "BORG": ("ボルグ（45歳・主人公・竜舎番）",
             "BORG: a 45-year-old man, tall and broad-shouldered but humble posture, short messy dark-brown hair with a few gray strands, light stubble, "
             "calm gentle brown eyes, weathered kind face. Wears a faded brown linen work shirt with rolled sleeves, a worn leather apron, "
             "dark trousers and old leather boots; a gray wool cloak when outdoors."),
    "BORG_YOUNG": ("若いボルグ（25歳・回想）",
                   "YOUNG BORG: the same man at 25, thin, dark-brown hair without gray, no stubble, shy anxious eyes, patched brown peasant clothes."),
    "GRAU": ("グラウ（竜の姿・年寄りの竜）",
             "GRAU (dragon form): a huge ancient dragon with dull silver-gray scales edged in faint blue, long curved horns chipped with age, "
             "a long gray mane along the neck, wise half-closed golden eyes, folded tattered wings. On her chest there is one pale-gold scale "
             "engraved with an old royal crest (a crowned dragon in a circle)."),
    "GRAU_H": ("グラウ（人の姿）",
               "GRAU (human form): a tall, regal woman who looks about 30, very long flowing silver hair, sharp golden dragon eyes with slit pupils, "
               "small silver horns, pale skin, a white and silver flowing robe with a high collar; one pale-gold crest-shaped jewel glows at her chest. "
               "Dignified, a little haughty, but warm toward Borg."),
    "KECHAR": ("ケチャール（新しい竜舎長・宰相の甥）",
               "KECHAR: a young nobleman about 28, thin, pointed chin, slicked-back blond hair, a thin curled mustache, sly narrow eyes, "
               "showy purple velvet coat with too much gold embroidery, white ruffled cravat, rings on his fingers, white gloves; carries a ledger."),
    "PIPI": ("ピピ（12歳・見習い）",
             "PIPI: a 12-year-old boy, small, messy orange hair, freckles, big round eyes, oversized brown tunic tied with a rope belt, "
             "a little leather apron, too-big boots."),
    "KING": ("国王",
             "KING: a dignified king in his late 50s, gray beard neatly trimmed, kind but stern blue eyes, gold crown, deep blue and white royal robes "
             "with ermine trim, the crowned-dragon crest embroidered on his chest."),
    "MERCHANT": ("見世物小屋の商人",
                 "MERCHANT: a plump showman merchant in his 50s, oily smile, small round sunglasses, a striped red-and-yellow coat and top hat, "
                 "rubbing his hands together."),
    "MINISTER": ("宰相（ケチャールのおじ）",
                 "MINISTER: a gaunt chancellor in his 60s, long gray face, bald head, thin gray mustache, black and dark-green robes with a gold chain of office."),
    "CAPTAIN": ("竜騎士団長",
                "CAPTAIN: the dragon-knight captain, a strong man in his 40s, short black hair, scar on cheek, polished silver plate armor with a blue cape."),
}
SETS = {
    "STABLE": "DRAGON STABLE: a huge old stone dragon stable behind the royal castle, high wooden beams, wide stalls with iron gates, straw on the floor, "
              "hanging lanterns; the last stall at the far end is Grau's, with a small stone fireplace in the corner.",
    "CASTLE": "CASTLE: a white-stone royal castle with blue roofs and tall towers on a hill above a snowy medieval capital city; "
              "blue banners with the crowned-dragon crest.",
    "THRONE": "THRONE ROOM: a grand throne room with white marble pillars, a long red carpet, tall stained-glass windows, blue crest banners, "
              "courtiers and knights lined up on both sides.",
    "ROAD": "SNOW ROAD: a snowy country road outside the capital, bare trees, the frozen white capital visible in the distance.",
}

# (ID, 日本語の説明, 英語のプロンプト, 使う人物・場所, 吹き出しの位置)
IMAGES = [
 # ---- はじめに（つかみ。H3 で動かす候補。動き出す直前のコマとして描く）
 ("A01_kechar_laugh", "ケチャールが指さして大笑い（題名の場面）", "KECHAR points his finger at the viewer and laughs mockingly with his head thrown back, young knights snickering behind him, inside the dragon stable.", ["KECHAR", "STABLE"], {"ケチャール": [0.45, 0.30]}),
 ("A02_borg_bow", "ボルグが静かに頭を下げる", "BORG bows his head quietly with a calm, sad expression, holding a small cloth bag, warm lantern light from the side.", ["BORG", "STABLE"], {"ボルグ": [0.50, 0.32]}),
 ("A03_grau_eye_dark", "暗い竜舎で金色の目がひらく（アップ）", "Extreme close-up in darkness: the huge closed eye of an ancient silver-gray dragon, about to open, a thin line of golden light between the scaly eyelids.", ["GRAU"], {}),
 ("A04_grau_human_throne", "謁見の間、銀髪の女が玉座の前に立つ", "Low-angle shot: GRAU in human form stands before the throne with her silver hair flowing, golden eyes blazing, one hand raised, the crest jewel glowing at her chest.", ["GRAU_H", "THRONE"], {"グラウ": [0.50, 0.25]}),
 ("A05_king_shock", "国王が玉座から立ちあがって驚く", "The KING rises halfway from his throne in shock, eyes wide, gripping the armrest.", ["KING", "THRONE"], {"国王": [0.50, 0.28]}),
 ("A06_kechar_pale", "ケチャールが青ざめる", "KECHAR kneeling on the red carpet, face pale blue with shock, sweat drops, mouth hanging open.", ["KECHAR", "THRONE"], {"ケチャール": [0.50, 0.35]}),
 ("A07_borg_snow_road", "雪の道をひとり歩くボルグの後ろ姿", "BORG walks alone along a snowy road away from the city at dusk, seen from behind, cloak and small bag, footprints in the snow.", ["BORG", "ROAD"], {}),
 ("A08_grau_night_flight", "夜空を飛ぶ年寄りの竜", "Night bird's-eye view: a fierce blizzard rages over the snowy mountains and villages, but stops at a faint, almost invisible silver dome of light over the capital; at the castle's dragon stable window, the silhouette of GRAU stands facing north with frost on her scales.", ["GRAU", "CASTLE"], {}),
 # ---- 王宮の竜舎
 ("B01_castle_winter", "冬の終わりのお城（外観）", "The royal castle at the end of winter, morning, snow on the roofs, the capital below.", ["CASTLE"], {}),
 ("B27_north_snow_villages", "雪に埋もれた北の村々と吹雪", "Winter landscape of the northern kingdom: villages and towns buried in snow up to the roofs, a fierce blizzard pouring down from towering northern mountains.", [], {}),
 ("B28_capital_mild", "吹雪が王都の手前で弱まる（王都は雪が少ない）", "Wide view: heavy blizzard clouds over the surrounding snowy fields weaken and thin out right at the edge of the walled capital, where the streets have only a light dusting of snow and people walk comfortably; a subtle mysterious contrast, no visible magic.", ["CASTLE"], {}),
 ("B02_stable_exterior", "お城の裏の竜舎（外観）", "Exterior of the huge stone dragon stable behind the castle, big arched wooden doors, a young dragon peeking out, snow on the ground.", ["STABLE"], {}),
 ("B03_borg_intro", "竜舎で立つボルグ（自己紹介）", "BORG stands in the stable aisle holding a pitchfork, facing the viewer with a modest calm smile.", ["BORG", "STABLE"], {}),
 ("B04_grau_sleeping", "いちばん奥の部屋で眠るグラウ", "The last stall at the far end: GRAU sleeps curled up on deep straw, a small fire burning in the stone fireplace, dust in the light.", ["GRAU", "STABLE"], {}),
 ("B05_grau_face_close", "グラウの顔のアップ（年寄りの竜）", "Close-up of GRAU's old face resting on her front claws, chipped horns, gray mane, eyes closed, peaceful.", ["GRAU"], {}),
 ("B06_young_dragons", "若い竜たちと騎士", "Other stalls: several young sleek dragons with bright red, green and blue scales, young knights in armor saddling them, energetic.", ["STABLE"], {}),
 ("B07_grau_yawn", "大あくびをするグラウ", "GRAU gives a huge lazy yawn showing old worn teeth, then sinks back into the straw.", ["GRAU", "STABLE"], {}),
 ("B24_borg_straw_bed", "部屋のすみ、わらの上で眠るボルグ", "Night: BORG sleeps on a simple straw bed with a thin blanket in the corner of Grau's stall, the dragon's big tail curled nearby, fireplace glow.", ["BORG", "GRAU", "STABLE"], {}),
 ("B08_borg_4am", "夜明け前、ランプを持って起きるボルグ", "Before dawn, dark blue: BORG gets up from his straw bed and lights a small hand lantern, breath white in the cold.", ["BORG", "STABLE"], {}),
 ("B09_borg_fireplace", "暖炉に火を入れるボルグ", "BORG kneels at the small stone fireplace in Grau's stall and blows on new flames, firewood stacked beside him.", ["BORG", "STABLE"], {}),
 ("B10_borg_polish_scales", "うろこを布でみがくボルグ", "BORG on a wooden ladder polishes GRAU's large silver scales one by one with a soft cloth, focused and gentle.", ["BORG", "GRAU", "STABLE"], {}),
 ("B11_herb_pot", "薬草を煮る鍋（アップ）", "Close-up: a small iron pot of dark-green herbal medicine simmering over the fireplace, bundles of dried herbs hanging above.", [], {}),
 ("B12_pipi_intro", "元気にかけてくるピピ", "PIPI runs into the stable waving with a big smile, carrying a wooden bucket.", ["PIPI", "STABLE"], {"ピピ": [0.50, 0.30]}),
 ("B13_pipi_bucket", "ピピとボルグが並んで作業", "PIPI and BORG work side by side: PIPI carries a heavy water bucket with both hands, BORG smiles at him; GRAU sleeping behind.", ["PIPI", "BORG", "GRAU", "STABLE"], {"ピピ": [0.32, 0.38], "ボルグ": [0.66, 0.28]}),
 ("B14_grau_one_eye", "グラウが片目だけ開けて鼻を鳴らす", "GRAU opens just one golden eye and snorts a small puff of steam from her nostrils, grumpy.", ["GRAU", "STABLE"], {}),
 ("B15_grau_nose_borg", "グラウが鼻先をボルグの頭に押しつける", "GRAU pushes her huge snout against BORG's head, nearly knocking him over; BORG laughs wryly with his hand on her nose.", ["BORG", "GRAU", "STABLE"], {"ボルグ": [0.38, 0.32]}),
 ("B16_borg_sing", "ボルグが子守唄を歌う", "BORG sits on the straw leaning against GRAU's neck, eyes closed, singing softly; warm fireplace light.", ["BORG", "GRAU", "STABLE"], {}),
 ("B17_grau_hum", "気持ちよさそうに目を細めるグラウ", "GRAU's eyes are narrowed in contentment, her throat vibrating, small musical notes of light drifting (no text).", ["GRAU", "STABLE"], {}),
 ("B18_pipi_smile", "ほほえむピピ", "PIPI sits on an upturned bucket with his chin in his hands, smiling as he watches BORG and GRAU.", ["PIPI", "STABLE"], {"ピピ": [0.45, 0.32]}),
 ("B19_grau_chest_scale", "グラウの胸の、色のちがううろこ", "GRAU's broad silver chest; among the gray scales, one pale-gold scale catches the firelight.", ["GRAU"], {}),
 ("B20_scale_crest_close", "うろこに刻まれた古い紋（アップ）", "Extreme close-up of the pale-gold scale engraved with an old faint crest of a crowned dragon in a circle.", [], {}),
 ("B25_young_dragons_bow", "若い竜たちがグラウの部屋の前で頭を下げる", "In the stable aisle, a line of young colorful dragons lower their heads respectfully as they pass Grau's stall; PIPI watches curiously.", ["PIPI", "STABLE"], {"ピピ": [0.25, 0.40]}),
 ("B26_frost_scales", "朝、グラウのうろこに霜", "Morning: white frost crystals cling to GRAU's silver scales and wing edges as she sleeps; BORG touches the frost, puzzled.", ["BORG", "GRAU", "STABLE"], {}),
 ("B21_festival_flight", "建国祭の日、お城の上を飛ぶグラウ", "Festival day: GRAU flies slowly around the castle towers under a blue sky, flags and petals in the air, crowds below.", ["GRAU", "CASTLE"], {}),
 ("B22_king_balcony", "バルコニーで頭を下げる国王", "The KING on the castle balcony bows deeply toward the dragon flying above, courtiers surprised behind him.", ["KING", "CASTLE"], {}),
 ("B23_borg_wonder", "見上げて感心するボルグ", "BORG in the crowd looks up at the sky with a simple, admiring smile.", ["BORG"], {}),
 # ---- 新しい竜舎長
 ("C01_kechar_arrive", "竜舎にやってくるケチャール", "KECHAR strides into the stable with his nose in the air, two attendants and young knights following, covering his nose with a handkerchief.", ["KECHAR", "STABLE"], {}),
 ("C02_kechar_full", "偉そうに名乗るケチャール", "KECHAR stands with a hand on his hip and twirls his mustache, looking down on the stable workers.", ["KECHAR", "STABLE"], {"ケチャール": [0.50, 0.28]}),
 ("C03_knights_whisper", "ひそひそ話す騎士たち", "Two young knights whisper to each other behind their hands, glancing at KECHAR.", ["KECHAR", "STABLE"], {}),
 ("C26_old_note", "前の竜舎長の書き置き（机の上）", "Close-up: an old handwritten note on parchment left on a wooden desk in the stable master's office, held down by an inkwell (writing is unreadable squiggles), a dusty lamp.", [], {}),
 ("C27_kechar_toss_note", "書き置きを丸めて捨てるケチャール", "KECHAR crumples the parchment note in his gloved hand and tosses it into a wastebasket, sneering.", ["KECHAR"], {"ケチャール": [0.45, 0.30]}),
 ("C04_kechar_ledger", "帳簿を開くケチャール", "KECHAR opens a thick leather ledger with a sly smile.", ["KECHAR", "STABLE"], {"ケチャール": [0.45, 0.30]}),
 ("C05_ledger_close", "帳簿を指でたどる（アップ）", "Close-up: a gloved finger with gold rings runs down columns in an old ledger (the writing is unreadable squiggles).", [], {"ケチャール": [0.80, 0.25]}),
 ("C06_kechar_grau_stall", "グラウの部屋の前のケチャールとボルグ", "KECHAR peers into Grau's stall with disgust; BORG stands beside the gate; GRAU sleeps inside.", ["KECHAR", "BORG", "GRAU", "STABLE"], {"ケチャール": [0.30, 0.30], "ボルグ": [0.70, 0.30]}),
 ("C07_kechar_laugh_stall", "腹をかかえて笑うケチャール", "KECHAR bends over laughing and slapping his knee in front of the sleeping old dragon.", ["KECHAR", "STABLE"], {"ケチャール": [0.45, 0.32]}),
 ("C08_knights_laugh", "くすくす笑う若い騎士たち", "A group of young knights smirk and giggle behind KECHAR.", ["STABLE"], {}),
 ("C09_kechar_point", "グラウを指さすケチャール", "KECHAR points at GRAU with a sneer, the old dragon asleep and unaware.", ["KECHAR", "GRAU", "STABLE"], {"ケチャール": [0.35, 0.30]}),
 ("C10_borg_calm", "落ちついて説明するボルグ", "BORG explains calmly with one hand on GRAU's foreleg, gentle but firm.", ["BORG", "GRAU", "STABLE"], {"ボルグ": [0.45, 0.30]}),
 ("C11_kechar_smirk", "鼻で笑うケチャール", "Close-up: KECHAR smirks with half-closed eyes, flicking his mustache.", ["KECHAR"], {"ケチャール": [0.50, 0.35]}),
 ("C23_kechar_fire_out", "暖炉を指さすケチャール", "KECHAR points at the small fireplace in Grau's stall with an annoyed face.", ["KECHAR", "STABLE"], {"ケチャール": [0.40, 0.30]}),
 ("C24_borg_fire_plea", "頼むボルグ、さえぎるケチャール", "BORG steps forward pleading; KECHAR raises his palm to silence him.", ["BORG", "KECHAR", "STABLE"], {"ボルグ": [0.30, 0.30], "ケチャール": [0.70, 0.30]}),
 ("C25_herb_pot_kicked", "けとばされた薬草の鍋", "KECHAR's boot kicks over the iron pot; dark-green medicine spills across the straw; BORG reaches out in dismay.", ["KECHAR", "BORG", "STABLE"], {}),
 ("C12_merchant_letter", "手紙をひらひらさせるケチャール", "KECHAR waves a letter with a red wax seal, grinning greedily.", ["KECHAR", "STABLE"], {"ケチャール": [0.45, 0.30]}),
 ("C13_borg_shock", "見世物小屋を想像して青ざめるボルグ", "BORG's shocked face; behind him a dark imagined vision of a dragon chained in a cramped circus cage with jeering crowds.", ["BORG"], {}),
 ("C14_borg_plead", "必死にたのむボルグ", "BORG pleads with his hand on his chest, earnest eyes.", ["BORG", "STABLE"], {"ボルグ": [0.50, 0.30]}),
 ("C15_kechar_wave", "手をひらひらふるケチャール", "KECHAR waves his hand dismissively, looking away bored.", ["KECHAR", "STABLE"], {"ケチャール": [0.50, 0.30]}),
 ("C16_kechar_mock", "ボルグを見下して笑うケチャール", "KECHAR leans in toward BORG and laughs in his face; BORG stays still and silent.", ["KECHAR", "BORG", "STABLE"], {"ケチャール": [0.35, 0.30]}),
 ("C17_pipi_gasp", "息をのむピピ", "PIPI behind a post gasps with both hands over his mouth.", ["PIPI", "STABLE"], {"ピピ": [0.50, 0.35]}),
 ("C18_kechar_papers", "書類とペンを突きつけるケチャール", "KECHAR slaps a document and a quill pen onto a wooden barrel in front of BORG.", ["KECHAR", "BORG", "STABLE"], {"ケチャール": [0.65, 0.28]}),
 ("C19_document_close", "解雇の書類（アップ）", "Close-up of an official parchment document with a wax seal and a signature line (writing is unreadable squiggles), a quill beside it.", [], {}),
 ("C20_borg_ask", "静かにたずねるボルグ", "BORG looks up from the paper at KECHAR with quiet serious eyes.", ["BORG", "STABLE"], {"ボルグ": [0.50, 0.30]}),
 ("C21_kechar_chest", "胸を張るケチャール", "KECHAR puffs out his chest and thumps it with his fist, arrogant grin.", ["KECHAR", "STABLE"], {"ケチャール": [0.50, 0.28]}),
 ("C22_borg_sign", "書類にサインするボルグの手", "BORG's rough hand signs the parchment with the quill, a drop of water (a tear or snow) on the paper.", ["BORG"], {}),
 # ---- 二十年前
 ("D01_young_borg_gate", "25歳のボルグが城の門の前に立つ", "Flashback, sepia-tinted warm colors: YOUNG BORG stands nervously before the huge castle gate holding a small bundle.", ["BORG_YOUNG", "CASTLE"], {}),
 ("D02_village_mother", "北の村、病気の母", "Flashback: a poor wooden farmhouse in a northern village; a frail mother lies in bed while YOUNG BORG holds her hand.", ["BORG_YOUNG"], {}),
 ("D03_young_borg_broom", "ほうきを持って奥の部屋の前に立つ若いボルグ", "Flashback: YOUNG BORG holds a broom at the gate of the last stall, scared.", ["BORG_YOUNG", "STABLE"], {}),
 ("D04_grau_angry", "牙をむいて怒るグラウ", "Flashback: GRAU rears up and roars with fangs bared, eyes blazing, chains rattling.", ["GRAU", "STABLE"], {}),
 ("D05_keepers_flee", "しっぽではね飛ばされる世話係たち", "Flashback, comedic: stable keepers flee in panic as GRAU's tail sweeps one of them into a haystack.", ["GRAU", "STABLE"], {}),
 ("D06_young_borg_alone_night", "夜、離れて座る若いボルグ", "Flashback night: YOUNG BORG sits alone hugging his knees far from Grau's stall, a small lantern beside him.", ["BORG_YOUNG", "STABLE"], {}),
 ("D07_young_borg_singing", "子守唄を口ずさむ若いボルグ", "Flashback night: YOUNG BORG hums with his eyes closed and a tear on his cheek, moonlight from a high window.", ["BORG_YOUNG", "STABLE"], {}),
 ("D08_grau_listening", "じっと見ているグラウ", "Flashback: GRAU's golden eye in the dark, watching quietly from behind the stall gate.", ["GRAU", "STABLE"], {}),
 ("D09_grau_head_down", "大きな頭をそっと置くグラウ", "Flashback: GRAU gently lays her huge head on the straw right beside YOUNG BORG's knees; he freezes in surprise.", ["GRAU", "BORG_YOUNG", "STABLE"], {}),
 ("D10_young_borg_touch", "うろこにそっと触れる若いボルグ", "Flashback: YOUNG BORG carefully touches GRAU's scales with a trembling hand, a first small smile.", ["BORG_YOUNG", "GRAU", "STABLE"], {}),
 ("D14_grau_window_north", "吹雪の夜、北の窓の前に立つグラウ", "Flashback, blizzard night: GRAU stands motionless before the stall's high north window, snow lashing outside; YOUNG BORG has just woken on his straw bed and watches her.", ["GRAU", "BORG_YOUNG", "STABLE"], {}),
 ("D15_grau_shimmer", "グラウの体から銀色の光がのぼる", "Flashback: a faint silver shimmering light rises from GRAU's body through the window and melts into the night sky over the capital; white frost spreading across her scales.", ["GRAU", "STABLE"], {}),
 ("D11_letter_mother", "母の死を知らせる手紙", "Flashback: YOUNG BORG (28) reads a letter in the stable, his hand shaking.", ["BORG_YOUNG", "STABLE"], {}),
 ("D12_grau_wing_cover", "泣くボルグをつばさで包むグラウ", "Flashback night: GRAU wraps her great wing around YOUNG BORG, who cries curled up against her side, warm fire light.", ["GRAU", "BORG_YOUNG", "STABLE"], {}),
 ("D13_borg_years", "年月がたつ（若いボルグから今のボルグへ）", "A composition showing passing years: seasons changing outside the stable window while BORG gradually ages from young to 45, always beside GRAU.", ["BORG", "GRAU", "STABLE"], {}),
 # ---- 竜舎を出る日
 ("E01_borg_pack", "小さな袋に荷物をつめるボルグ", "BORG packs a few belongings into a small cloth sack: a spare shirt, a wooden comb, an old small portrait of his mother.", ["BORG", "STABLE"], {}),
 ("E02_pipi_crying", "泣きそうなピピとやさしいボルグ", "PIPI with tears in his eyes clutches BORG's sleeve; BORG kneels to his eye level with a gentle smile.", ["PIPI", "BORG", "STABLE"], {"ピピ": [0.35, 0.35], "ボルグ": [0.65, 0.32]}),
 ("E03_pipi_nod", "鼻をすすってうなずくピピ", "PIPI sniffles and nods firmly, wiping his nose with his sleeve.", ["PIPI", "STABLE"], {}),
 ("E04_borg_notes", "指を折って教えるボルグ", "BORG counts on his fingers explaining to PIPI, pointing to the herb bundles and the fireplace.", ["BORG", "PIPI", "STABLE"], {"ボルグ": [0.40, 0.30]}),
 ("E05_borg_pipi_song", "ピピの頭に手を置くボルグ", "BORG places his big hand on PIPI's head with a sad warm smile.", ["BORG", "PIPI", "STABLE"], {"ボルグ": [0.55, 0.30]}),
 ("E06_grau_stall_goodbye", "グラウの部屋に入るボルグ", "BORG steps into Grau's stall with his sack over his shoulder; GRAU lies curled with her back to him.", ["BORG", "GRAU", "STABLE"], {}),
 ("E07_grau_eyes_closed", "目を閉じたままのグラウ", "Close-up: GRAU's face with eyes closed; BORG stands beside her, speaking softly with a choked expression.", ["GRAU", "BORG", "STABLE"], {"ボルグ": [0.70, 0.30]}),
 ("E08_borg_forehead", "グラウのひたいに手を当てるボルグ", "BORG presses his palm against GRAU's forehead, eyes closed, saying goodbye.", ["BORG", "GRAU", "STABLE"], {}),
 ("E09_borg_leaving_gate", "雪の中、門を出るボルグ", "BORG walks out of the stable gate into falling snow, PIPI waving from the doorway behind him.", ["BORG", "PIPI", "STABLE"], {}),
 ("E10_grau_eye_opens", "金色の目をゆっくり開けるグラウ", "In the dim stall GRAU slowly opens her golden eyes, a faint glow in them, looking toward the gate.", ["GRAU", "STABLE"], {}),
 # ---- その夜
 ("F01_kechar_dinner", "豪華な食卓のケチャール", "Night: KECHAR at a lavish dinner table in a warm noble's room, roast meat and candles.", ["KECHAR"], {}),
 ("F02_kechar_wine", "ワインで乾杯するケチャール", "KECHAR raises a wine glass with a greedy grin, a small bag of gold coins on the table.", ["KECHAR"], {"ケチャール": [0.45, 0.30]}),
 ("F03_pipi_fireplace", "こっそり暖炉に火を入れるピピ", "Night: PIPI secretly lights the fireplace in Grau's stall, glancing over his shoulder.", ["PIPI", "STABLE"], {}),
 ("F04_pipi_singing", "たどたどしく歌うピピ", "PIPI sits by GRAU's head singing nervously, holding a lantern.", ["PIPI", "GRAU", "STABLE"], {}),
 ("F05_grau_nuzzle_pipi", "ピピの頭をなでるグラウ", "GRAU gently strokes PIPI's head with the tip of her snout; her golden eyes are open and wise.", ["GRAU", "PIPI", "STABLE"], {"グラウ": [0.62, 0.25]}),
 ("F06_pipi_shock", "腰をぬかすピピ", "PIPI falls on his bottom in shock, eyes huge, pointing at the dragon.", ["PIPI", "STABLE"], {"ピピ": [0.45, 0.40]}),
 ("F07_grau_out_door", "大扉を押しあけて夜空へ飛ぶグラウ", "GRAU bursts through the big stable doors and launches into the snowy night sky, snow swirling.", ["GRAU", "STABLE"], {"グラウ": [0.50, 0.30]}),
 ("F08_city_freezing", "凍りつく夜の王都", "Night: a fierce blizzard sweeps over the capital, rooftops white, windows frosted, streets empty.", ["CASTLE"], {}),
 ("F09_fountain_frozen", "まっ白に凍った噴水", "The town square fountain frozen solid into white ice sculptures, icicles everywhere.", [], {}),
 ("F10_young_dragons_shiver", "体を寄せあってふるえる若い竜たち", "Young colorful dragons huddle together in one stall, shivering, frost on their scales.", ["STABLE"], {}),
 ("F11_knights_confused", "手綱を引いても動かない竜と騎士", "Knights pull on reins with all their strength but the young dragons refuse to move, lying flat.", ["STABLE"], {}),
 ("F12_kechar_sleeping", "毛皮の毛布でぐっすり眠るケチャール", "KECHAR sleeps snoring in a big canopy bed wrapped in thick fur blankets, a nightcap on his head.", ["KECHAR"], {}),
 # ---- 翌朝
 ("G01_merchant_cage", "鉄のおりを引いてくる商人", "Morning: the MERCHANT arrives at the stable with a big iron cage on a horse-drawn wagon, chains hanging.", ["MERCHANT", "STABLE"], {}),
 ("G02_merchant_kechar", "もみ手の商人とケチャール", "The MERCHANT bows and rubs his hands before KECHAR in the stable aisle.", ["MERCHANT", "KECHAR", "STABLE"], {"商人": [0.35, 0.30]}),
 ("G03_kechar_go_stall", "奥の部屋をのぞくケチャール", "KECHAR leads the way to the last stall, then stops mid-step with a puzzled face.", ["KECHAR", "STABLE"], {"ケチャール": [0.45, 0.30]}),
 ("G04_empty_stall", "からっぽのグラウの部屋", "Grau's stall is empty: the doors broken open outward, scattered straw, the fireplace still glowing, snow blowing in.", ["STABLE"], {}),
 ("G05_kechar_panic", "あわてるケチャール", "KECHAR clutches his head in panic, mustache crooked.", ["KECHAR", "STABLE"], {"ケチャール": [0.50, 0.32]}),
 ("G07_kechar_shout", "わめくケチャールと困る騎士", "KECHAR shouts orders while a young knight helplessly points at the dragons lying still.", ["KECHAR", "STABLE"], {"ケチャール": [0.35, 0.30], "騎士": [0.70, 0.32]}),
 ("G06_messenger", "城から走ってくる騎士", "A knight runs breathless into the stable through the snow, holding his helmet.", ["STABLE"], {"騎士": [0.50, 0.30]}),
 # ---- 雪の街道
 ("H01_borg_inn", "小さな宿の部屋で目をさますボルグ", "Morning: BORG sits up on a narrow bed in a small, plain inn room, cold light.", ["BORG"], {}),
 ("H02_borg_window_cold", "窓から凍った王都を見るボルグ", "BORG looks out a frosted window at the distant capital wrapped in white ice and haze.", ["BORG"], {}),
 ("H11_borg_coins", "手のひらの銀貨7枚", "Close-up: BORG's rough palm holding seven small silver coins.", ["BORG"], {}),
 ("H12_borg_herb_shop", "薬屋で薬草を買うボルグ", "BORG at a little village herb shop counter receives a bag of herbs, a wry sad smile.", ["BORG"], {}),
 ("H03_shadow_over_road", "雪の街道に大きな影", "BORG on the snowy road looks up as a huge winged shadow passes over him.", ["BORG", "ROAD"], {}),
 ("H04_grau_landing_road", "雪けむりを上げて降りてくるグラウ", "GRAU lands on the snowy road in a burst of snow spray, wings spread wide, in front of BORG.", ["GRAU", "BORG", "ROAD"], {}),
 ("H05_borg_surprised", "驚くボルグ", "BORG staggers back in surprise, eyes wide, the herb bag in his hand.", ["BORG", "ROAD"], {"ボルグ": [0.50, 0.30]}),
 ("H06_grau_transform", "白い光につつまれるグラウ", "GRAU's whole body glows with brilliant white light, shrinking into a human silhouette, snow sparkling.", ["GRAU", "ROAD"], {}),
 ("H07_grau_human", "光の中から現れた銀髪の女", "GRAU in human form steps out of the fading light on the snowy road, silver hair flowing, golden eyes.", ["GRAU_H", "ROAD"], {}),
 ("H08_grau_human_speak", "腕を組んで話すグラウ（人の姿）", "GRAU (human form) folds her arms and looks at BORG with a slightly sulky, haughty face.", ["GRAU_H", "BORG", "ROAD"], {"グラウ": [0.62, 0.25]}),
 ("H09_borg_stunned", "ぽかんとするボルグ", "BORG stares dumbfounded with his mouth open; GRAU (human form) raises an eyebrow.", ["BORG", "GRAU_H", "ROAD"], {"ボルグ": [0.35, 0.30], "グラウ": [0.70, 0.25]}),
 ("H10_grau_hand", "ボルグの手をつかむグラウ", "GRAU (human form) grabs BORG's hand firmly and pulls him toward the capital.", ["GRAU_H", "BORG", "ROAD"], {"グラウ": [0.40, 0.25]}),
 # ---- 謁見の間
 ("I01_throne_room", "謁見の間（全景）", "Wide shot of the grand throne room filled with courtiers, cold light, frost on the windows.", ["THRONE"], {}),
 ("I02_king_worried", "頭をかかえる国王", "The KING on his throne holds his forehead while a minister reads reports of the frozen city.", ["KING", "THRONE"], {}),
 ("I03_kechar_kneel", "ひざまずいて言いわけするケチャール", "KECHAR kneels on the red carpet making excuses with a fake smile, hands spread.", ["KECHAR", "THRONE"], {"ケチャール": [0.50, 0.35]}),
 ("I04_doors_open", "ひとりでに開く大扉", "The huge double doors of the throne room swing open by themselves, cold wind and light pouring in, courtiers turning.", ["THRONE"], {}),
 ("I05_grau_enter", "ボルグの手を引いて進むグラウ", "GRAU (human form) walks down the red carpet pulling BORG by the hand; courtiers part in awe.", ["GRAU_H", "BORG", "THRONE"], {}),
 ("I06_king_stand", "立ちあがる国王", "The KING stands up from his throne, staring in disbelief, voice trembling.", ["KING", "THRONE"], {"国王": [0.50, 0.28]}),
 ("I07_kechar_confused", "ぽかんとするケチャール", "KECHAR looks back and forth between the KING and the silver-haired woman, confused.", ["KECHAR", "THRONE"], {"ケチャール": [0.45, 0.32]}),
 ("I08_grau_crest_glow", "胸もとの紋が光る", "Close-up: the gold crest jewel on GRAU's chest blazes with light.", ["GRAU_H"], {}),
 ("I09_crest_banner", "旗の紋とうろこの紋が同じ", "Split composition: the glowing crest on GRAU's chest and the identical crowned-dragon crest on the blue castle banner.", ["THRONE"], {}),
 ("I10_king_explain", "重々しく語る国王", "The KING speaks gravely with an old scroll in his hand, looking at GRAU with reverence.", ["KING", "THRONE"], {"国王": [0.50, 0.28]}),
 ("I19_kaigo_dome", "見えない加護（王都をおおう薄い光と、寒さを引き受けるグラウ）", "Illustrative scene: a nearly invisible thin silver dome over the capital at night; the blizzard's cold flows down the dome like water into the dragon stable, where GRAU sleeps covered in frost beside a small fireplace.", ["GRAU", "CASTLE"], {"国王": [0.85, 0.20]}),
 ("I11_borg_realize", "はっと気づくボルグ", "BORG's face as realization dawns, memories of the frost on her scales and the night flight overlaid faintly.", ["BORG"], {}),
 ("I12_grau_pact", "盟約を告げるグラウ", "GRAU (human form) speaks calmly with her eyes closed and one hand over the crest at her chest.", ["GRAU_H", "THRONE"], {"グラウ": [0.50, 0.25]}),
 ("I20_kechar_excuse", "必死に言いわけするケチャール", "KECHAR on his knees waves his hands desperately, shouting excuses, sweat flying.", ["KECHAR", "THRONE"], {"ケチャール": [0.50, 0.35]}),
 ("I21_king_secret", "盟約が秘密だった理由を語る国王", "The KING speaks solemnly, holding a sealed ancient scroll with the crowned-dragon crest seal.", ["KING", "THRONE"], {"国王": [0.50, 0.28]}),
 ("I22_pipi_note", "くしゃくしゃの書き置きをかかげるピピ", "PIPI runs forward and holds up a crumpled parchment note high with both hands, determined.", ["PIPI", "THRONE"], {"ピピ": [0.45, 0.35]}),
 ("I23_courtiers_gasp", "ざわめく貴族たち", "Courtiers and knights gasp and murmur, turning to stare at KECHAR.", ["KECHAR", "THRONE"], {}),
 ("I13_grau_glare_kechar", "ケチャールをにらむグラウ", "GRAU turns her blazing golden eyes on KECHAR, a cold aura around her, silver hair lifting.", ["GRAU_H", "KECHAR", "THRONE"], {"グラウ": [0.35, 0.25]}),
 ("I14_kechar_terrified", "おびえるケチャール", "KECHAR falls back on the carpet, terrified, waving his hands.", ["KECHAR", "THRONE"], {"ケチャール": [0.50, 0.35]}),
 ("I15_grau_decree", "宣言するグラウ（決めの場面）", "GRAU stands tall beside BORG, one arm sweeping out, declaring; the stained glass glows behind her.", ["GRAU_H", "BORG", "THRONE"], {"グラウ": [0.40, 0.25]}),
 ("I16_dragons_window", "窓の外に集まる竜たち", "Outside the tall windows, dozens of young dragons perch on the castle walls, all looking in at GRAU.", ["THRONE"], {}),
 ("I18_captain_kneel", "ひざをつく竜騎士団長", "The CAPTAIN kneels before GRAU with his head bowed, desperate.", ["CAPTAIN", "THRONE"], {"騎士": [0.50, 0.30]}),
 ("I17_king_pale", "青ざめる国王", "The KING's face goes pale, gripping the throne's armrest.", ["KING", "THRONE"], {}),
 # ---- 責任は、全部、俺が取る
 ("J01_king_paper", "書類を手にする国王", "The KING holds up the dismissal document, his eyes narrowing coldly at KECHAR.", ["KING", "THRONE"], {"国王": [0.50, 0.28]}),
 ("J03_kechar_sweat", "汗だくのケチャール", "KECHAR sweating heavily, glancing toward his uncle among the courtiers.", ["KECHAR", "THRONE"], {"ケチャール": [0.40, 0.32]}),
 ("J04_minister_back", "あとずさりする宰相", "The MINISTER steps back and waves both hands, denying everything.", ["MINISTER", "THRONE"], {"宰相": [0.50, 0.28]}),
 ("J05_kechar_betrayed", "見すてられたケチャール", "KECHAR reaches toward the MINISTER with a betrayed, crumpling face.", ["KECHAR", "MINISTER", "THRONE"], {"ケチャール": [0.35, 0.32]}),
 ("J06_pipi_witness", "勇気を出して証言するピピ", "PIPI steps out from among the stable workers, fists clenched, shouting bravely.", ["PIPI", "THRONE"], {"ピピ": [0.50, 0.38]}),
 ("J07_king_decree", "きっぱり言う国王", "The KING stands firm and points his scepter at KECHAR.", ["KING", "THRONE"], {"国王": [0.50, 0.28]}),
 ("J08_king_sentence", "罰を言い渡す国王", "The KING pronounces judgment from the throne; KECHAR on his knees below.", ["KING", "KECHAR", "THRONE"], {"国王": [0.55, 0.25]}),
 ("J09_merchant_smile", "にっこり冷たく笑う商人", "The MERCHANT smiles widely but coldly, holding out an open palm toward KECHAR.", ["MERCHANT", "THRONE"], {"商人": [0.50, 0.30]}),
 ("J10_king_sentence2", "薪割り係を命じる国王", "The KING continues the sentence calmly, a slight satisfied smile.", ["KING", "THRONE"], {"国王": [0.50, 0.28]}),
 ("J11_kechar_collapse", "がっくりと崩れるケチャール", "KECHAR collapses onto all fours, ghost-white, his wig-like hair messed up.", ["KECHAR", "THRONE"], {"ケチャール": [0.50, 0.40]}),
 ("J12_courtiers_laugh", "笑いをこらえる貴族たち", "Courtiers hide their laughter behind fans and hands.", ["THRONE"], {}),
 # ---- 竜の主
 ("K01_king_borg", "ボルグに語りかける国王", "The KING steps down from the throne and puts his hand on BORG's shoulder warmly.", ["KING", "BORG", "THRONE"], {"国王": [0.40, 0.25]}),
 ("K02_king_offer", "竜舎長をすすめる国王", "The KING offers BORG an ornate key and a badge on a velvet cushion held by a servant.", ["KING", "BORG", "THRONE"], {"国王": [0.40, 0.25]}),
 ("K03_borg_decline", "頭をかいてことわるボルグ", "BORG scratches the back of his head with an awkward humble smile, declining.", ["BORG", "THRONE"], {"ボルグ": [0.50, 0.30]}),
 ("K04_grau_smile", "ふっと笑うグラウ", "GRAU (human form) smiles softly, a rare gentle expression.", ["GRAU_H", "THRONE"], {"グラウ": [0.50, 0.25]}),
 ("K05_king_laugh", "笑う国王", "The KING laughs heartily, holding a scroll of honor.", ["KING", "THRONE"], {"国王": [0.50, 0.28]}),
 ("K06_borg_bow", "深く頭を下げるボルグ", "BORG bows deeply, holding back tears.", ["BORG", "THRONE"], {"ボルグ": [0.50, 0.35]}),
 ("K07_pipi_jump", "とび上がってよろこぶピピ", "PIPI jumps into the air with both fists raised in joy.", ["PIPI", "THRONE"], {"ピピ": [0.50, 0.30]}),
 ("K08_grau_back_stall", "竜の姿にもどって丸くなるグラウ", "Night: GRAU in dragon form curls up in her usual stall, eyes peacefully closed.", ["GRAU", "STABLE"], {}),
 ("K09_borg_fireplace_again", "暖炉の火と歌うボルグ", "BORG lights the fireplace again and sings beside GRAU, warm orange glow filling the stall.", ["BORG", "GRAU", "STABLE"], {}),
 ("K11_herb_bag", "薬草をぬるボルグ", "BORG rubs herbal medicine from the small bag onto GRAU's old foreleg, smiling.", ["BORG", "GRAU", "STABLE"], {}),
 ("K10_city_thaw", "朝日に氷がとける噴水", "Morning sunlight; the fountain's ice melts and water sparkles again, townspeople smiling.", [], {}),
 # ---- その後
 ("L01_kechar_chopping", "薪を割るケチャール", "KECHAR in shabby work clothes chops firewood behind the stable, sweating, crooked mustache.", ["KECHAR", "STABLE"], {}),
 ("L02_dragon_sneeze", "竜のくしゃみで真っ黒になるケチャール", "Comedic: a young dragon sneezes a puff of soot right at KECHAR, covering him black from head to toe.", ["KECHAR", "STABLE"], {"ケチャール": [0.40, 0.35]}),
 ("L03_grau_watch_kechar", "片目で見て楽しそうなグラウ", "GRAU peeks with one eye from her stall, the corner of her mouth curled in amusement.", ["GRAU", "STABLE"], {}),
 ("L04_pipi_scales", "うろこをみがくピピ", "PIPI polishes GRAU's scales skillfully on a small ladder, proud.", ["PIPI", "GRAU", "STABLE"], {"ピピ": [0.45, 0.30]}),
 ("L05_borg_pipi_laugh", "笑うボルグとふくれるピピ", "BORG laughs while PIPI puffs his cheeks in protest.", ["BORG", "PIPI", "STABLE"], {"ボルグ": [0.65, 0.30]}),
 ("L06_knights_greet", "あいさつする若い騎士たち", "Young knights bow politely to GRAU and BORG at the stall gate in the morning.", ["BORG", "GRAU", "STABLE"], {"騎士": [0.35, 0.30]}),
 ("L07_merchant_collect", "金貨の袋を取り立てる商人", "The MERCHANT happily walks away with a heavy bag of gold coins while KECHAR weeps behind him.", ["MERCHANT", "KECHAR"], {}),
 # ---- 建国祭
 ("M01_festival_city", "春の建国祭の王都", "Spring festival in the capital: flower garlands, blue crest banners, cherry-like blossoms, a clear sky.", ["CASTLE"], {}),
 ("M02_crowd", "人であふれる広場", "The town square crowded with cheerful people, children on shoulders, all looking up.", [], {}),
 ("M03_grau_takeoff", "ボルグを乗せて飛び立つグラウ", "GRAU spreads her wings and takes off from the castle courtyard with BORG on her back.", ["GRAU", "BORG", "CASTLE"], {}),
 ("M04_borg_on_back", "背中の上のボルグ（アップ）", "BORG on GRAU's back, wind in his hair, a broad joyful smile, sky behind.", ["BORG", "GRAU"], {}),
 ("M05_flight_over_castle", "お城の上を飛ぶ二人と、頭を下げる国王", "GRAU with BORG flies around the castle towers while the KING bows on the balcony below.", ["GRAU", "BORG", "KING", "CASTLE"], {}),
 ("M06_crowd_cheer", "手をふって歓声を上げる人々", "The crowd waves and cheers; PIPI waves the hardest at the front.", ["PIPI"], {}),
 ("M07_grau_borg_talk", "空の上で話す二人", "GRAU turns her head back to BORG mid-flight, a playful glint in her golden eye; BORG laughs.", ["GRAU", "BORG"], {"グラウ": [0.30, 0.30], "ボルグ": [0.70, 0.35]}),
 ("M08_sunset_flight", "夕日の中を帰る竜", "Silhouette of GRAU with BORG on her back flying toward the stable against a huge orange sunset.", ["GRAU", "BORG", "CASTLE"], {}),
 # ---- 終わり
 ("N01_borg_grau_stall", "竜舎でほほえむボルグとグラウ（あいさつ）", "BORG sits beside GRAU in the stall facing the viewer with a warm smile; GRAU rests her head next to him; PIPI peeks from behind.", ["BORG", "GRAU", "PIPI", "STABLE"], {"ボルグ": [0.45, 0.30]}),
 ("N02_endcard", "終わり画面の背景（ぼかして使う）", "Peaceful wide shot of the dragon stable at dusk with warm light from the doors, GRAU's tail visible, plenty of empty space in the center.", ["STABLE"], {}),
 # ---- サムネ用（3つに分ける型：左＝逆転後、右＝見下し。真ん中の黄色い帯はこちらで入れる）
 ("THUMB_L", "サムネ左：大きく立つグラウ（人の姿）と、青ざめてひざをつくケチャール・国王", "Thumbnail left panel, vertical 3:4: GRAU in human form fills more than half of the panel, towering and looking DOWN with blazing golden slit-pupil eyes, silver hair and white robe whipping in a blizzard, the gold crest glowing at her chest, a huge majestic silver dragon silhouette behind her; far below at the bottom, KECHAR kneels ghost-pale with sweat and an open mouth; the KING in the background also pale. Bright white, silver, gold and icy blue; throne room with frost on the windows. Leave empty space at the top-left for a large speech bubble.", ["GRAU_H", "KECHAR", "KING", "THRONE"], {}),
 ("THUMB_R", "サムネ右：指さして大笑いするケチャールと、落ちついたボルグ、神々しく眠るグラウ", "Thumbnail right panel, vertical 3:4: KECHAR in the foreground right, mouth wide open laughing and pointing at BORG with a sneer; BORG on the left stands calm and dignified with a small sack over his shoulder, looking straight back; behind them the huge ancient silver dragon GRAU lies in the stable, majestic and dignified (not cute), one golden eye slightly open. Warm lantern light with a bright window. Leave empty space at the top for speech bubbles.", ["KECHAR", "BORG", "GRAU", "STABLE"], {}),
]

POS = {}
# 絵が届いたあと、Gemini で読んだ顔の位置（tools/face_pos.py → face_pos.json）で上書きする
_fp = os.path.join(HERE, "face_pos.json")
if os.path.exists(_fp):
    for _iid, _d in json.load(open(_fp, encoding="utf-8")).items():
        for _who, _v in (_d or {}).items():
            if _v:
                POS.setdefault(_iid, {})[_who] = [round(_v[0], 3), round(_v[1], 3), round(max(1.0, _v[2] * 540 / 120), 2)]


def used_ids():
    ids = []
    for line in open(os.path.join(HERE, "script.txt"), encoding="utf-8"):
        if line.startswith("@"):
            ids.append(line[1:].strip())
    return ids


def main():
    known = [i[0] for i in IMAGES]
    assert len(known) == len(set(known)), "IDがだぶっている"
    script_ids = used_ids()
    missing = sorted(set(script_ids) - set(known))
    unused = sorted(set(known) - set(script_ids) - {i for i in known if i.startswith("THUMB")})
    if missing or unused:
        raise SystemExit(f"台本と絵のリストが合わない: 台本にあって絵がない={missing} / 絵があって台本にない={unused}")
    pos = {i[0]: {**i[4], **POS.get(i[0], {})} for i in IMAGES}
    json.dump(pos, open(os.path.join(HERE, "images.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    L = ["# なろうシリーズ 第1話（老いぼれ竜の世話係） 絵のプロンプト", "",
         "## 作り方", "",
         "1. まず下の「人物の基準の絵」を作ってください（1人1枚、全身・正面＋横向き）。",
         "2. 各場面は、その基準の絵を参照画像として添えて、プロンプトを入れてください（同じ顔・服にそろえるため）。",
         "3. 大きさは横長 16:9（サムネ用の2枚だけ縦長 3:4）。文字や吹き出しは入れない（こちらで入れます）。",
         "4. できた絵は、ファイル名を **場面ID.png** にして、Google ドライブの第1話用のフォルダに入れてください。",
         "5. 右上は語りの縦書きの箱が入るので、ごちゃごちゃしない背景にしてもらえると助かります（プロンプトに入れてあります）。",
         "6. 「はじめに」（A01〜A08）の絵は MiniMax H3 で動かす予定です。人物は、動き出す前の自然な姿勢で描いてください。", "",
         "## 共通の画風（すべてのプロンプトの最後に入っています）", "", "```", STYLE, "```", "",
         "## 人物の基準の絵（最初に作る）", ""]
    for k, (ja, en) in CHARS.items():
        L += [f"### CHAR_{k}：{ja}", "", "```",
              f"Character reference sheet, full body front view and side view on a plain white background. {en} {STYLE}", "```", ""]
    L += [f"## 場面の絵（{len(IMAGES)}枚。最後の2枚はサムネ用）", ""]
    for n, (iid, ja, en, uses, _) in enumerate(IMAGES, 1):
        ctx = " ".join(CHARS[u][1] for u in uses if u in CHARS)
        st = " ".join(SETS[u] for u in uses if u in SETS)
        refs = "、".join(CHARS[u][0].split("（")[0] for u in uses if u in CHARS)
        L += [f"### {n}. {iid}：{ja}", ""]
        if refs:
            L += [f"参照する人物：{refs}", ""]
        style = ("Japanese isekai anime style, bold outlines, vivid colors, dramatic lighting. No text, no letters, no speech bubbles, no watermark."
                 if iid.startswith("THUMB") else STYLE)
        L += ["```", re.sub(r"\s+", " ", f"{en} {ctx} {st} {style}"), "```", ""]
    open(os.path.join(HERE, "prompts.md"), "w", encoding="utf-8").write("\n".join(L))
    print(len(IMAGES), "枚（台本で使う", len(set(script_ids)), "枚＋サムネ）")


if __name__ == "__main__":
    main()
