"""異世界の主人公になろう 第2話（錆びた剣の鍛冶屋）の絵のリスト。prompts.md（画像生成用）と images.json（吹き出しの位置）を書き出す。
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
    "DORF": ("ドルフ（52歳・主人公・城の鍛冶屋）",
             "DORF: a 52-year-old blacksmith, broad shoulders and thick forearms, short cropped gray-black hair, a short gray beard, deep calm brown eyes, "
             "a small burn scar on his left cheek, weathered dignified face. Wears a dark brown linen shirt with rolled sleeves, a heavy scorched leather apron, "
             "leather gloves tucked in his belt, dark trousers, heavy boots; a hooded gray cloak outdoors."),
    "DORF_YOUNG": ("若いドルフ（15〜22歳・回想）",
                   "YOUNG DORF: the same man at about 20, lean, short black hair, no beard, earnest nervous eyes, a small patched apron over plain clothes."),
    "DORF_MID": ("中年のドルフ（32歳・回想）",
                 "DORF AT 32: the same man at 32, black hair, short dark beard, muscular, focused expression, leather apron."),
    "GILARD": ("ギラード（30歳・コネの騎士団長）",
               "GILARD: a 30-year-old nobleman knight captain, slim, slicked-back wavy golden hair, thin arrogant smile, narrow eyes, "
               "flashy gold-plated ornamental armor with a long crimson cape and too many medals, jeweled rings; looks like he has never fought."),
    "ZENINO": ("ゼニーノ（王都の商会長）",
               "ZENINO: a plump merchant in his 50s, oily slicked hair, thin mustache, small gold spectacles, a gaudy green-and-gold coat, many gold chains, rubbing his hands."),
    "RINE": ("リーネ（24歳・副団長で王女）",
             "RINE: a 24-year-old princess knight, tall and athletic, long straight silver-blonde hair in a high ponytail, determined blue eyes, "
             "practical silver plate armor with blue cloth and a small royal crest on the shoulder, a blue cape; carries a dark red-black longsword."),
    "RINE_CHILD": ("14歳のリーネ（回想）",
                   "YOUNG RINE: a 14-year-old girl, silver-blonde hair in a ponytail, bright determined eyes, a simple blue training tunic."),
    "DRAGON": ("竜王（竜の姿）",
               "DRAGON KING (dragon form): an enormous majestic crimson-red dragon with gold-edged scales, curved obsidian horns, glowing golden eyes, "
               "huge wings with ember-colored membranes, faint embers drifting from its scales."),
    "DRAGON_H": ("竜王（人の姿）",
                 "DRAGON KING (human form): a towering broad-shouldered man who looks about 45, wild long crimson-red hair like flames, golden slit-pupil eyes, "
                 "short red beard, small dark horns, a dark red and black robe with gold trim open at the chest showing a few red scales on his skin; commanding presence."),
    "KING": ("国王（老王）",
             "KING: an old king in his late 60s, white beard, kind tired eyes, a gold crown, deep blue royal robe with white fur trim and a hammer-and-flame crest."),
    "GANT": ("ガント（師匠・回想）",
             "GANT: an old master blacksmith around 70, bald with a long white beard, thick eyebrows, gruff face, burn-scarred huge hands, old leather apron."),
    "TOBI": ("トビ（12歳→22歳・弟子）",
             "TOBI: a 12-year-old boy, scruffy short brown hair, soot on his cheeks, big sparkling eyes, patched brown clothes, a too-big apron. "
             "As an adult (22): tall and strong, same brown hair tied back, leather apron, confident smile."),
    "MARQUIS": ("侯爵（ギラードの父）",
                "MARQUIS: Gilard's father, a portly nobleman in his 60s, golden-gray hair, pompous mustache, expensive purple robes."),
}
SETS = {
    "FORGE": "FORGE: a small old stone smithy behind the castle, a large brick furnace glowing with a deep red unusual flame, an anvil, hammers and tongs on the walls, "
             "racks of dark red-black swords, an open wooden door to the castle courtyard.",
    "CASTLE": "CASTLE: a gray-stone fortress castle on a hill in a medieval kingdom of iron and mountains, banners with a hammer-and-flame crest, a town below.",
    "THRONE": "THRONE ROOM: a stone throne room with tall windows, red carpet, hammer-and-flame crest banners, nobles and knights on both sides.",
    "GATE": "NORTH GATE: a massive stone gate and wall facing a dark rocky rift in the northern mountains, watch fires.",
    "MOUNTAIN": "FIRE MOUNTAIN: a tall volcanic mountain with steep cliffs and no road, glowing cracks, the summit plateau scattered with huge shed red dragon scales.",
}

IMAGES = [
 # ---- はじめに（冒頭。ほぼ全部 H3 で動かす。動き出す直前のコマで描く）
 ("A01_gilard_laugh", "ギラードが指さして大笑い（題名の場面）", "GILARD points at the viewer and laughs mockingly, head thrown back, inside the smithy, young knights snickering behind him.", ["GILARD", "FORGE"], {}),
 ("A02_swords_scrap", "赤黒い剣がくず鉄の荷車に投げこまれる", "Servants toss bundles of dark red-black swords into a scrap-metal cart outside the smithy; DORF watches silently from the doorway.", ["DORF", "FORGE"], {}),
 ("A03_forge_doused", "炉に水がかけられる（湯気）", "A servant throws a bucket of water into the glowing red furnace; a huge burst of white steam erupts.", ["FORGE"], {}),
 ("A04_dorf_rain_gate", "雨の中、火の壺を抱いて城の門を出るドルフ", "In cold rain, DORF walks out through the castle gate hugging a small clay fire pot wrapped in cloth, a faint red glow leaking out; seen from behind.", ["DORF", "CASTLE"], {}),
 ("A05_dragon_descend", "赤く染まる空から降りてくる竜王", "The sky over the castle turns red; the enormous DRAGON KING descends with wings spread, embers raining down, people looking up in awe.", ["DRAGON", "CASTLE"], {}),
 ("A06_dragon_king_human", "人の姿の竜王（怒り）", "Low angle: the DRAGON KING in human form stands in the castle square, crimson hair blowing like flames, golden eyes blazing with anger.", ["DRAGON_H", "CASTLE"], {}),
 ("A07_dorf_firepot", "火の壺を差し出すドルフ", "DORF holds out the small clay fire pot with both hands; the cloth is open and a small deep-red flame glows inside, lighting his calm face.", ["DORF", "CASTLE"], {}),
 ("A08_thousand_strikes", "夜の鍛冶場、火花の中でハンマーをふるうドルフ", "Night: DORF raises a hammer over a glowing red blade on the anvil, a fountain of bright sparks lighting the whole smithy like daylight.", ["DORF", "FORGE"], {}),
 ("A09_knights_awe", "鍛冶場の入口で見とれる騎士たちとリーネ", "Knights in armor crowd the smithy doorway at night, mouths open in awe, RINE in front, all lit orange by the sparks.", ["RINE", "FORGE"], {}),
 ("A10_gilard_pale", "青ざめるギラード", "GILARD hiding behind a pillar, face pale, sweat dripping, staring in disbelief.", ["GILARD", "CASTLE"], {}),
 # ---- 城の鍛冶場（B01〜B06 も冒頭1分15秒に入るので動かす前提）
 ("B01_kingdom_view", "アイゼル王国の全景と北の裂け目", "Wide view of a mountainous kingdom: the gray castle and town in a valley, far to the north a dark jagged rift in the mountains with mist.", ["CASTLE"], {}),
 ("B02_castle_morning", "朝のお城と裏の鍛冶場（煙）", "Morning: behind the castle, a small stone smithy with a chimney sending up smoke tinted faintly red, birds flying.", ["CASTLE", "FORGE"], {}),
 ("B03_dorf_intro", "鍛冶場で立つドルフ（自己紹介）", "DORF stands by the anvil holding a hammer, facing the viewer with a calm modest expression, the red furnace behind him.", ["DORF", "FORGE"], {}),
 ("B04_forge_fire", "赤く重い炉の火（アップ）", "Close-up of the furnace: an unusually deep crimson flame, heavy and slow, embers swirling.", ["FORGE"], {}),
 ("B05_dorf_hammer", "鉄を打つドルフ", "DORF hammers a glowing blade on the anvil, sparks flying, focused eyes.", ["DORF", "FORGE"], {}),
 ("B06_red_black_sword", "赤黒い剣（アップ）", "Close-up of a finished longsword with a dark red-black blade that looks almost rusty, a faint red sheen in the light, resting on the anvil.", [], {}),
 ("B07_knights_mock", "からかう若い騎士", "A young knight holds up a red-black sword with a teasing grin; DORF keeps working.", ["DORF", "FORGE"], {}),
 ("B08_rine_arrive", "鍛冶場に来たリーネ", "RINE strides into the smithy, firmly defending the sword, confident smile.", ["RINE", "FORGE"], {}),
 ("B09_rine_intro", "リーネの紹介（騎士の姿）", "Portrait of RINE in armor with her red-black sword at her hip, in the castle courtyard.", ["RINE", "CASTLE"], {}),
 ("B14_rine_child", "14歳のリーネが初めて鍛冶場に来る（回想）", "Flashback: YOUNG RINE stands at the smithy door with fists clenched, asking eagerly; DORF (42, darker hair) looks down at her.", ["RINE_CHILD", "FORGE"], {}),
 ("B15_rine_saved", "毒の牙を剣で受け止める若いリーネ（回想）", "Flashback battle: 16-year-old RINE blocks the venomous fangs of a giant serpent with a red-black sword; other knights' swords melting from poison.", ["RINE"], {}),
 ("B10_rine_sword_check", "刃を見せるリーネ", "RINE proudly shows her flawless red-black blade to DORF; he gives a small nod.", ["RINE", "DORF", "FORGE"], {}),
 ("B16_king_visit", "ひとりで鍛冶場をのぞきに来た国王", "The old KING in a plain cloak visits the smithy alone, looking at the crimson furnace with a gentle face; DORF bows by the anvil.", ["KING", "DORF", "FORGE"], {}),
 ("B11_spring_absence", "春、空っぽの鍛冶場", "Spring: the smithy is empty and closed, a cold anvil, cherry-like petals blowing in through the door.", ["FORGE"], {}),
 ("B12_knights_gossip", "うわさ話をする騎士たち", "Two young knights gossip snidely in front of the closed smithy.", ["FORGE"], {}),
 ("B13_dorf_silent", "だまって作業するドルフ", "DORF quietly sharpens a blade at a whetstone, saying nothing, his back to the knights.", ["DORF", "FORGE"], {}),
 # ---- コネの騎士団長
 ("C01_gilard_arrive", "金ぴかの鎧で城に着くギラード", "GILARD arrives at the castle on a white horse in gleaming gold armor, attendants and servants bowing.", ["GILARD", "CASTLE"], {}),
 ("C02_gilard_full", "気取って名乗るギラード", "GILARD poses with one hand on his hip, flipping his hair, in front of lined-up knights.", ["GILARD", "CASTLE"], {}),
 ("C03_gilard_father", "宰相に頼みこむ侯爵（コネ）", "A plush office: the MARQUIS hands a heavy purse to a sly chancellor while GILARD smirks behind.", ["MARQUIS", "GILARD"], {}),
 ("C04_rine_work", "訓練を指揮するリーネ", "RINE leads sword training in the courtyard, knights practicing in rows.", ["RINE", "CASTLE"], {}),
 ("C17_rine_night_patrol", "雪の夜、北の裂け目を見回るリーネたち", "Snowy night: RINE and a few knights patrol along the north wall with torches, facing the dark rift.", ["RINE", "GATE"], {}),
 ("C18_gilard_report", "手柄を自分のものとして報告するギラード", "In the throne room GILARD bows theatrically before the KING, smiling smugly; RINE stands quietly at the back.", ["GILARD", "KING", "RINE", "THRONE"], {}),
 ("C19_rine_endure", "くやしさをこらえるリーネ", "Close-up: RINE biting her lip, fists clenched, holding back frustration.", ["RINE"], {}),
 ("C05_gilard_lounge", "宴で酒を飲むギラード", "Night: GILARD lounges at a lavish banquet with wine, laughing with nobles.", ["GILARD"], {}),
 ("C20_gilard_armor", "金ぴかの鎧をみがかせるギラード", "GILARD lounges on a chair, legs crossed, while DORF polishes his gold armor; GILARD sneers down at him.", ["GILARD", "DORF", "FORGE"], {}),
 ("C06_zenino_meet", "商人を連れて鍛冶場に来るギラード", "GILARD enters the smithy with ZENINO, who carries a long velvet case.", ["GILARD", "ZENINO", "FORGE"], {}),
 ("C07_zenino", "もみ手のゼニーノ", "ZENINO bows and rubs his hands with an oily smile.", ["ZENINO", "FORGE"], {}),
 ("C08_gold_sword", "金ぴかの剣をかかげるギラード", "GILARD holds up a shiny gold-plated ornate sword with gems, admiring it.", ["GILARD", "FORGE"], {}),
 ("C09_gilard_mock_sword", "赤黒い剣をつまんで見下すギラード", "GILARD holds a red-black sword between two fingers with disgust.", ["GILARD", "FORGE"], {}),
 ("C10_dorf_explain", "落ちついて説明するドルフ", "DORF explains calmly, standing straight by the anvil.", ["DORF", "FORGE"], {}),
 ("C11_gilard_laugh", "腹をかかえて笑うギラード", "GILARD laughs loudly with his head back, pointing at DORF.", ["GILARD", "DORF", "FORGE"], {}),
 ("C12_rine_protest", "強く言うリーネ", "RINE steps forward and protests strongly to GILARD.", ["RINE", "GILARD", "FORGE"], {}),
 ("C13_gilard_wave", "手をふって黙らせるギラード", "GILARD waves his hand dismissively at RINE without looking at her.", ["GILARD", "RINE", "FORGE"], {}),
 ("C14_zenino_smile", "にやりと笑うゼニーノ（裏金）", "ZENINO smirks while secretly slipping a small bag of gold coins to GILARD behind his back.", ["ZENINO", "GILARD"], {}),
 ("C15_gilard_order", "炉を指さして命じるギラード", "GILARD points at the red furnace and gives an order.", ["GILARD", "FORGE"], {}),
 ("C16_dorf_shock", "ぼうぜんとするドルフ", "Close-up: DORF's face in shock, the red glow of the furnace on his face.", ["DORF", "FORGE"], {}),
 # ---- 三十年前（回想）
 ("D01_young_dorf", "22歳の見習いドルフ（回想）", "Flashback in warm sepia-tinted colors: YOUNG DORF at 22 working the bellows in the smithy.", ["DORF_YOUNG", "FORGE"], {}),
 ("D18_young_dorf_orphan", "15歳で鍛冶場に来たドルフ（回想）", "Flashback: a thin 15-year-old YOUNG DORF in ragged clothes stands at the smithy door in the rain; GANT looks at him.", ["DORF_YOUNG", "GANT", "FORGE"], {}),
 ("D19_gant_teach", "鉄の声を聞けと教えるガント", "Flashback: GANT taps a glowing blade with a hammer and points at his ear, teaching YOUNG DORF.", ["GANT", "DORF_YOUNG", "FORGE"], {}),
 ("D02_gant_dying", "病床のガントと若いドルフ", "Flashback night: GANT lies ill in a simple bed by the furnace; YOUNG DORF kneels at his side.", ["GANT", "DORF_YOUNG"], {}),
 ("D03_gant_secret", "盟約を語るガント", "Flashback: GANT grips YOUNG DORF's hand and speaks seriously, the furnace glowing red behind them.", ["GANT", "DORF_YOUNG"], {}),
 ("D04_flame_close", "竜のうろこが種火でやわらかくなる（アップ）", "Close-up: a large red dragon scale glowing and softening in the deep crimson flame of the furnace.", [], {}),
 ("D05_gant_hands", "やけどだらけのガントの手", "Close-up of GANT's huge burn-scarred hands holding YOUNG DORF's hands.", ["GANT"], {}),
 ("D06_gant_last", "最後の言葉を伝えるガント", "Flashback: GANT smiles faintly, eyes half closed, speaking his last words.", ["GANT", "DORF_YOUNG"], {}),
 ("D07_mountain_path", "道のない火の山を登る若いドルフ", "Flashback: YOUNG DORF climbs a steep rocky cliff on the fire mountain with a pack and rope, no path, smoke and glowing cracks around.", ["DORF_YOUNG", "MOUNTAIN"], {}),
 ("D08_dragon_king_first", "頂上で待つ巨大な赤い竜", "Flashback: on the summit plateau, the enormous DRAGON KING lies among huge shed scales, YOUNG DORF tiny before it.", ["DRAGON", "DORF_YOUNG", "MOUNTAIN"], {}),
 ("D14_dragon_eye_test", "のぞきこむ金色の目", "Flashback: the DRAGON KING's huge golden eye peers closely at YOUNG DORF, whose legs tremble.", ["DRAGON", "DORF_YOUNG", "MOUNTAIN"], {}),
 ("D15_young_dorf_kneel", "頭を下げる若いドルフ", "Flashback: YOUNG DORF bows deeply on one knee before the dragon.", ["DORF_YOUNG", "DRAGON", "MOUNTAIN"], {}),
 ("D09_young_dorf_bow", "面白そうに見る竜王", "Flashback: the DRAGON KING lowers its head with an amused look in its eyes.", ["DRAGON", "MOUNTAIN"], {}),
 ("D10_scales_pile", "ぬけかわったうろこの山", "Flashback: a pile of huge shining red dragon scales on the summit; the dragon points with a claw.", ["DRAGON", "MOUNTAIN"], {}),
 ("D11_young_dorf_failing", "うまく打てない若いドルフ", "Flashback: YOUNG DORF hammers a blade that cracks, frustration on his face.", ["DORF_YOUNG", "FORGE"], {}),
 ("D16_cracked_blades", "ひびの入った刃の山", "Flashback: a heap of cracked failed blades in the corner of the smithy.", ["FORGE"], {}),
 ("D17_dragon_king_patience", "静かに語る竜王（回想）", "Flashback: the DRAGON KING on the summit at sunset speaking calmly to the kneeling YOUNG DORF.", ["DRAGON", "DORF_YOUNG", "MOUNTAIN"], {}),
 ("D12_dorf_middle_age", "火が応えた日（32歳のドルフ）", "Flashback: DORF AT 32 hammering as the crimson flame leaps up toward his hammer as if responding, his eyes wide.", ["DORF_MID", "FORGE"], {}),
 ("D13_secret_rule", "国王と鍛冶屋だけの秘密", "A quiet scene: the KING and DORF talk alone in a small room by candlelight.", ["KING", "DORF"], {}),
 # ---- 火の壺
 ("E01_dorf_firepot_make", "種火を火の壺に移すドルフ", "DORF uses tongs to carefully move a small crimson ember from the furnace into a clay fire pot.", ["DORF", "FORGE"], {}),
 ("E02_dorf_pack", "道具を袋につめるドルフ", "DORF packs hammers and tongs into a cloth sack, the fire pot wrapped in cloth beside him.", ["DORF", "FORGE"], {}),
 ("E03_rine_worried", "あやまるリーネ", "RINE apologizes with a pained face; DORF shakes his head gently.", ["RINE", "DORF", "FORGE"], {}),
 ("E04_dorf_hand_sword", "剣をさし出すドルフ", "DORF holds out a red-black sword hilt-first to RINE.", ["DORF", "RINE", "FORGE"], {}),
 ("E05_rine_take_sword", "剣を受け取るリーネ", "RINE takes the sword with both hands, determined eyes.", ["RINE", "FORGE"], {}),
 ("E06_forge_doused_again", "炉に水をかける兵（湯気）", "Soldiers pour buckets of water into the furnace on GILARD's order; steam fills the smithy.", ["GILARD", "FORGE"], {}),
 ("E07_steam_dark_forge", "冷たく黒くなった炉", "The furnace is cold and black, wet ashes, the empty smithy in gray light.", ["FORGE"], {}),
 ("E08_dorf_rain_hut", "雨の町はずれの小屋", "A small old hut at the edge of town in the rain; through the window, a tiny red glow.", [], {}),
 ("E09_tobi_firewood", "まきを売りに来たトビ", "TOBI (12) carries a bundle of firewood on his back at the hut door, looking curiously at the fire pot on the table; DORF sits inside.", ["TOBI", "DORF"], {}),
 ("E10_tobi_curious", "火の壺をのぞきこむトビ", "TOBI peers into the fire pot with sparkling eyes, his face lit red.", ["TOBI"], {}),
 ("E12_rine_visit_hut", "夜、小屋をたずねるリーネ", "Night: RINE in a hooded cloak sits across from DORF in the small hut, speaking quietly, the fire pot glowing between them, her red-black sword on her lap.", ["RINE", "DORF"], {}),
 ("E11_dorf_night_fire", "夜、火の壺の前に座るドルフ", "Night inside the hut: DORF sits alone before the small glowing fire pot, deep in thought.", ["DORF"], {}),
 # ---- 魔物の群れ
 ("F01_north_gate", "北の裂け目から魔物の群れ", "Dawn: a horde of monsters pours out of the dark northern rift toward the stone gate; alarm bells.", ["GATE"], {}),
 ("F13_gilard_party", "前の晩の宴で上機嫌のギラード", "Night before: GILARD raises a gold sword and a wine glass at a party, drunk and boastful.", ["GILARD"], {}),
 ("F02_monsters", "岩の皮の大猪と毒の大蛇", "Giant boars with rock-like hides and huge venomous serpents charging the gate.", ["GATE"], {}),
 ("F03_gold_swords_break", "金ぴかの剣が折れる", "A knight's gold-plated sword snaps in half against a boar's rocky hide, gold flakes flying.", ["GATE"], {}),
 ("F04_knights_panic", "折れた剣を見てあわてる騎士", "A young knight stares at his broken gold sword in panic.", ["GATE"], {}),
 ("F05_gilard_flee", "悲鳴を上げるギラード", "GILARD screams in terror, dropping his broken gold sword.", ["GILARD", "GATE"], {}),
 ("F06_gilard_running", "馬で逃げ出すギラード", "GILARD flees on horseback away from the gate, cape flapping, comically terrified.", ["GILARD"], {}),
 ("F07_rine_fight", "門を守るリーネ", "RINE stands at the gate with her red-black sword, facing the monsters.", ["RINE", "GATE"], {}),
 ("F10_rine_command", "声をはり上げるリーネ", "RINE shouts commands, sword raised, knights rallying behind her.", ["RINE", "GATE"], {}),
 ("F11_knights_hold", "盾を並べて門をふさぐ騎士たち", "Knights without swords lock shields in a wall across the gate.", ["GATE"], {}),
 ("F08_rine_sword_shine", "赤黒い剣で魔物を押し返すリーネ", "RINE's red-black sword glows faintly red as she drives back a giant serpent.", ["RINE", "GATE"], {}),
 ("F09_boss_monster", "家ほどもある魔物の主", "From the rift rises a monstrous rock-hided beast as big as a house, glowing eyes.", ["GATE"], {}),
 ("F12_rine_wounded", "はね飛ばされるリーネ", "RINE is knocked back against a gate pillar by the beast's blow, still gripping her unbroken sword.", ["RINE", "GATE"], {}),
 # ---- 竜王の怒り
 ("G01_red_sky", "赤く染まる城の空", "The sky over the castle glows deep red, clouds lit like fire, people pointing upward.", ["CASTLE"], {}),
 ("G02_dragon_king_land", "城の広場に降りる竜王", "The DRAGON KING lands in the castle square, wings spread, cobblestones cracking, embers swirling.", ["DRAGON", "CASTLE"], {}),
 ("G03_dragon_transform", "炎に包まれて人の姿になる竜王", "The dragon is engulfed in a pillar of flame, shrinking into the silhouette of a tall man.", ["DRAGON", "CASTLE"], {}),
 ("G04_dragon_king_angry", "怒る竜王（人の姿）", "The DRAGON KING in human form glares, flames flickering around his hands.", ["DRAGON_H", "CASTLE"], {}),
 ("G05_king_rush", "あわててかけつける国王", "The old KING rushes into the square, pale, supported by attendants.", ["KING", "CASTLE"], {}),
 ("G06_dragon_king_ask", "問いつめる竜王", "The DRAGON KING looks down at the KING and asks sternly.", ["DRAGON_H", "KING", "CASTLE"], {}),
 ("G07_dorf_arrive", "火の壺を抱いて広場に入るドルフ", "DORF walks into the square through the crowd, hugging the cloth-wrapped fire pot.", ["DORF", "CASTLE"], {}),
 ("G08_dorf_firepot_show", "火の壺を差し出すドルフ", "DORF kneels and holds up the fire pot toward the DRAGON KING.", ["DORF", "DRAGON_H", "CASTLE"], {}),
 ("G09_firepot_glow", "布をほどくと赤く光る種火", "Close-up: the cloth falls away and a small crimson ember glows brightly inside the clay pot.", [], {}),
 ("G10_dragon_king_smile", "少し笑う竜王", "The DRAGON KING's stern face softens into a small smile.", ["DRAGON_H", "CASTLE"], {}),
 ("G11_king_relief", "へたりこむ国王", "The KING sinks to the ground in relief, attendants catching him.", ["KING", "CASTLE"], {}),
 ("G12_king_explain", "盟約を明かす国王", "The KING stands and addresses the knights and crowd with a solemn face.", ["KING", "CASTLE"], {}),
 ("G13_knights_shock", "自分の剣を見る騎士たち", "Knights look down at their red-black swords in astonishment.", ["CASTLE"], {}),
 ("G14_gilard_hiding", "物かげで青ざめるギラード", "GILARD hiding behind a cart, pale and sweating.", ["GILARD", "CASTLE"], {}),
 # ---- 千回打ち（主人公の見せ場）
 ("H01_scale_given", "胸からうろこをはがしてわたす竜王", "The DRAGON KING pulls a glowing red scale from his chest and hands it to DORF.", ["DRAGON_H", "DORF", "CASTLE"], {}),
 ("H02_forge_relit", "冷えた炉に種火を入れるドルフ", "DORF places the ember from the fire pot into the cold black furnace.", ["DORF", "FORGE"], {}),
 ("H03_fire_roar", "一気に燃え上がる赤い炎", "The furnace roars back to life with a tall crimson flame, lighting the whole smithy.", ["FORGE"], {}),
 ("H17_scale_melt", "炎の中でやわらかくなるうろこ", "Close-up: the dragon scale softens and glows on steel in the crimson flame.", [], {}),
 ("H04_dorf_strike", "ハンマーをふり下ろすドルフ", "DORF brings the hammer down on the glowing blade, a ring of sparks.", ["DORF", "FORGE"], {}),
 ("H05_sparks_night", "夜の鍛冶場から噴き出す火花", "Exterior at night: bright sparks burst from the smithy door into the dark courtyard.", ["FORGE", "CASTLE"], {}),
 ("H18_dragon_king_watch", "腕を組んで聞く竜王", "Night: the DRAGON KING in human form stands outside the smithy with arms folded, eyes closed, listening.", ["DRAGON_H", "FORGE"], {}),
 ("H19_dorf_sweat", "汗だくで打ち続けるドルフ（アップ）", "Close-up: DORF's sweat-drenched face lit by the fire, eyes focused, hammer mid-swing.", ["DORF", "FORGE"], {}),
 ("H06_knights_gather", "入口に集まる騎士たち", "Battle-worn knights gather quietly at the smithy entrance.", ["FORGE"], {}),
 ("H07_knights_awe", "見とれる騎士", "A young knight stares in awe, whispering, face lit by sparks.", ["FORGE"], {}),
 ("H08_rine_awe", "剣を下ろして見つめるリーネ", "RINE, bandaged, lowers her sword and gazes at DORF's hands, captivated.", ["RINE", "FORGE"], {}),
 ("H16_rine_memory", "思い出して語るリーネ", "Later, in daylight, RINE speaks softly with a gentle smile.", ["RINE", "CASTLE"], {}),
 ("H09_boy_watch", "入口のすみで目を輝かせるトビ", "In the corner of the doorway, TOBI watches with sparkling eyes.", ["TOBI", "FORGE"], {}),
 ("H21_dorf_gant_voice", "夜明け前、師匠の気配を感じるドルフ", "Pre-dawn blue light mixing with the crimson furnace glow: DORF mid-strike, and a faint translucent ghostly image of old GANT standing beside him, nodding.", ["DORF", "GANT", "FORGE"], {}),
 ("H10_thousand", "千回目の一撃", "Dawn light: DORF's final hammer blow, a burst of golden-red sparks.", ["DORF", "FORGE"], {}),
 ("H11_sword_glow", "朝日の中で赤く光る剣", "The finished red-black sword glows crimson in the morning sunlight, held up by DORF.", ["DORF", "FORGE"], {}),
 ("H12_hand_sword_rine", "剣をリーネにわたすドルフ", "DORF hands the new glowing sword to RINE.", ["DORF", "RINE", "FORGE"], {}),
 ("H13_rine_charge", "北の門へかけるリーネ", "RINE runs toward the north gate, cape flying, the new sword in hand.", ["RINE", "GATE"], {}),
 ("H14_rine_slay_boss", "ひと振りで魔物の主を斬るリーネ", "RINE leaps and slashes the giant beast; its rocky hide splits in two with a red flash.", ["RINE", "GATE"], {}),
 ("H15_monsters_retreat", "裂け目へ逃げる魔物たち", "The remaining monsters flee back into the rift under the rising sun.", ["GATE"], {}),
 ("H20_knights_cheer", "剣をかかげる騎士たち", "On top of the gate, knights raise red-black swords and cheer.", ["GATE"], {}),
 # ---- 金ぴかの剣の正体
 ("I01_throne_room", "玉座の間", "Wide shot of the throne room the next day, crowded with nobles and knights.", ["THRONE"], {}),
 ("I02_gilard_kneel", "ひざまずいて言いわけするギラード", "GILARD kneels, waving his hands, making excuses.", ["GILARD", "THRONE"], {}),
 ("I03_zenino_betray", "あわてて言い返すゼニーノ", "ZENINO kneeling next to GILARD, pointing at him and shouting back.", ["ZENINO", "GILARD", "THRONE"], {}),
 ("I04_broken_sword_close", "中が空っぽの金ぴかの剣（アップ）", "Close-up: a broken gold sword showing a hollow cheap iron core inside thin gold plating.", [], {}),
 ("I05_rine_ledger", "帳簿を差し出すリーネ", "RINE holds out an account ledger to the KING.", ["RINE", "THRONE"], {}),
 ("I06_king_cold", "冷たく問う国王", "The KING looks down coldly at GILARD.", ["KING", "THRONE"], {}),
 ("I07_gilard_silent", "答えられないギラード", "GILARD frozen, mouth open, unable to answer.", ["GILARD", "THRONE"], {}),
 ("I13_marquis_scold", "呼び出された侯爵", "The MARQUIS stands sweating beside his son before the throne.", ["MARQUIS", "GILARD", "THRONE"], {}),
 ("I14_marquis_bow", "床に頭をつける侯爵", "The MARQUIS prostrates himself on the floor.", ["MARQUIS", "THRONE"], {}),
 ("I08_king_sentence", "罰を言い渡す国王", "The KING pronounces judgment, pointing his scepter.", ["KING", "THRONE"], {}),
 ("I09_king_sentence2", "火の山への道を命じる国王", "The KING continues with a slight satisfied smile.", ["KING", "THRONE"], {}),
 ("I10_gilard_collapse", "くずれ落ちるギラード", "GILARD collapses onto all fours, ghost-white.", ["GILARD", "THRONE"], {}),
 ("I11_zenino_banish", "追放を言い渡されるゼニーノ", "ZENINO shrieks as guards grab his arms.", ["ZENINO", "THRONE"], {}),
 ("I15_rine_honor", "騎士団長に任じられるリーネ", "The KING places a captain's sash on RINE as she kneels.", ["KING", "RINE", "THRONE"], {}),
 ("I16_rine_bow", "凛として答えるリーネ", "RINE rises and answers with a dignified smile, glancing at DORF.", ["RINE", "DORF", "THRONE"], {}),
 ("I12_courtiers_laugh", "笑いをこらえる貴族たち", "Nobles hide laughter behind their hands.", ["THRONE"], {}),
 # ---- 鍛冶頭
 ("J01_king_dorf", "ドルフに語りかける国王", "The KING puts his hand on DORF's shoulder warmly.", ["KING", "DORF", "THRONE"], {}),
 ("J02_king_title", "鍛冶頭の証をさずける国王", "The KING presents DORF with a ceremonial hammer engraved with the royal crest.", ["KING", "DORF", "THRONE"], {}),
 ("J03_dorf_bow", "深く頭を下げるドルフ", "DORF bows deeply holding the ceremonial hammer.", ["DORF", "THRONE"], {}),
 ("J04_boy_appear", "前に出るトビ", "TOBI pushes out from the crowd, soot on his face, determined.", ["TOBI", "THRONE"], {}),
 ("J05_boy_ask", "弟子入りを頼むトビ", "TOBI bows deeply to DORF, shouting earnestly.", ["TOBI", "DORF", "THRONE"], {}),
 ("J06_dorf_smile", "ほほえむドルフ", "DORF smiles faintly down at TOBI.", ["DORF", "TOBI", "THRONE"], {}),
 ("J08_first_lesson", "鍛冶場を掃除するトビ", "TOBI sweeps the smithy floor eagerly; DORF teaches, tapping a blade and pointing to his ear.", ["TOBI", "DORF", "FORGE"], {}),
 ("J07_dragon_king_laugh", "楽しそうに笑う竜王", "The DRAGON KING in human form laughs, looking at DORF and TOBI.", ["DRAGON_H", "DORF", "TOBI", "FORGE"], {}),
 # ---- それから
 ("K01_gilard_road", "山道を作るギラード", "GILARD in dirty work clothes digs a mountain road with a pickaxe on the fire mountain.", ["GILARD", "MOUNTAIN"], {}),
 ("K02_gilard_sweat", "トカゲにおどろくギラード", "Comedic: GILARD jumps back screaming as lizards scurry out from under a rock.", ["GILARD", "MOUNTAIN"], {}),
 ("K03_road_progress", "少しずつのびる山道", "A newly built stone path winding up the fire mountain, workers in the distance.", ["MOUNTAIN"], {}),
 ("K10_zenino_fate", "金ぴかのなべを売るゼニーノ", "Comedic: ZENINO in a foreign market selling gaudy gold pots, nobody buying.", ["ZENINO"], {}),
 ("K09_gilard_dragon_visit", "上からのぞきこむ竜", "Comedic: the giant DRAGON KING peers down from a cliff at tiny terrified GILARD on the road.", ["DRAGON", "GILARD", "MOUNTAIN"], {}),
 ("K04_spring_festival", "春の打ち初めの祭り（町）", "Spring festival in the town: banners, flowers, crowds, smoke from many forges.", ["CASTLE"], {}),
 ("K05_festival_forge", "いっせいにハンマーを鳴らす鍛冶屋たち", "Smiths across the town square strike anvils in unison, sparks flying, DORF leading at the center.", ["DORF", "CASTLE"], {}),
 ("K06_dragon_over_festival", "祭りの上を飛ぶ竜王", "The crimson DRAGON KING flies over the festive town, people cheering and waving.", ["DRAGON", "CASTLE"], {}),
 ("K08_festival_crowd", "小さなハンマーで遊ぶ子どもたち", "Children with tiny wooden hammers imitate smiths among festival stalls.", ["CASTLE"], {}),
 ("K07_rine_sword_festival", "騎士団長になったリーネ", "RINE in captain's armor at the festival, the red-black sword at her hip, smiling.", ["RINE", "CASTLE"], {}),
 # ---- 弟子
 ("L01_years_later", "十年後の鍛冶場", "Ten years later: the same smithy, slightly expanded, with a new sign of the royal smith.", ["FORGE"], {}),
 ("L02_tobi_grown", "たくましくなったトビ（22歳）", "Adult TOBI (22) hammering at the anvil, strong and focused.", ["TOBI", "FORGE"], {}),
 ("L03_tobi_thousand", "千回打ちをやりとげたトビ", "Dawn: adult TOBI holds up a glowing red-black sword, exhausted and proud.", ["TOBI", "FORGE"], {}),
 ("L04_dorf_proud", "トビの肩をたたくドルフ（62歳）", "DORF, now 62 with white hair, pats adult TOBI's shoulder silently.", ["DORF", "TOBI", "FORGE"], {}),
 ("L05_tobi_mountain", "火の山へ出発するトビ", "Adult TOBI sets out with a pack toward the fire mountain; DORF sees him off.", ["TOBI", "DORF", "MOUNTAIN"], {}),
 ("L09_tobi_first_climb", "緊張するトビとドルフ", "At the foot of the mountain, a nervous adult TOBI listens to DORF's advice.", ["TOBI", "DORF", "MOUNTAIN"], {}),
 ("L06_road_done", "整った山道を登るトビ", "Adult TOBI walks up a well-built stone road winding up the fire mountain.", ["TOBI", "MOUNTAIN"], {}),
 ("L07_dragon_tobi", "頂上で待つ竜王とトビ", "On the summit, the DRAGON KING waits; adult TOBI bows deeply, sunlit scales around them.", ["DRAGON", "TOBI", "MOUNTAIN"], {}),
 ("L10_dragon_tobi_talk", "トビをのぞきこんで満足そうな竜王", "On the summit, the enormous DRAGON KING lowers its head close to adult TOBI with a pleased look in its golden eye; TOBI bows.", ["DRAGON", "TOBI", "MOUNTAIN"], {}),
 ("L08_dorf_forge_end", "炉の前に立つドルフ（夕方）", "Evening: old DORF stands before the glowing crimson furnace, peaceful smile.", ["DORF", "FORGE"], {}),
 # ---- 終わり
 ("M01_dorf_greeting", "あいさつするドルフ", "DORF faces the viewer with a warm smile by the anvil; TOBI and RINE peek in from the door.", ["DORF", "TOBI", "RINE", "FORGE"], {}),
 ("M02_endcard", "終わり画面の背景（ぼかして使う）", "Peaceful wide shot of the smithy at dusk, warm red glow from the door, empty space in the center.", ["FORGE"], {}),
 # ---- サムネ用（3:4）
 ("THUMB_L", "サムネ左：見下ろす竜王（人の姿）と青ざめるギラード", "Thumbnail left panel, vertical 3:4: the DRAGON KING in human form towers and looks DOWN with blazing golden eyes, crimson hair like flames, embers swirling, a huge red dragon silhouette behind him; DORF stands calmly beside him holding the glowing fire pot; at the bottom GILARD kneels pale and sweating with a broken gold sword. Bright red, gold and orange. Leave empty space at top-left for a big speech bubble.", ["DRAGON_H", "DORF", "GILARD", "CASTLE"], {}),
 ("THUMB_R", "サムネ右：指さして笑うギラードと落ちついたドルフ", "Thumbnail right panel, vertical 3:4: GILARD in gold armor laughing and pointing with a sneer, holding up a shiny gold sword; DORF stands calmly with a red-black sword and his apron, looking straight back; the red furnace behind. Leave empty space at the top for speech bubbles.", ["GILARD", "DORF", "FORGE"], {}),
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
    L = ["# 異世界の主人公になろう 第2話（錆びた剣の鍛冶屋） 絵のプロンプト", "",
         "## 作り方", "",
         "1. まず下の「人物の基準の絵」を作ってください（1人1枚、全身・正面＋横向き）。",
         "2. 各場面は、その基準の絵を参照画像として添えて、プロンプトを入れてください（同じ顔・服にそろえるため）。",
         "3. 大きさは横長 16:9（サムネ用の2枚だけ縦長 3:4）。文字や吹き出しは入れない（こちらで入れます）。",
         "4. できた絵は、ファイル名を **場面ID.png** にして、Google ドライブの第2話用のフォルダに入れてください。",
         "5. 右上は語りの縦書きの箱が入るので、ごちゃごちゃしない背景にしてもらえると助かります（プロンプトに入れてあります）。",
         "6. 冒頭（A01〜A10・B01〜B06）は全部 MiniMax H3 で動かす予定です。人物は、動き出す前の自然な姿勢で描いてください。ほかに千回打ち（H）・ざまぁ・祭りの場面も動かします。", "",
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
