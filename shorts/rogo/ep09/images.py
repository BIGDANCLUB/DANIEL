"""第9話「キュウリ1本、500円」の絵のリスト。prompts.md と images.json を書き出す。"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

SHEET_STYLE = "Japanese seinen manga illustration for older readers. Fine confident black ink contours, gently hatched details, rich warm natural colors, luminous soft cel shading and delicate painted paper texture. Realistic proportions and expressive lived-in faces. Cinematic landscape 16:9 full bleed, 1920x1080. No text, labels, glyphs, digits, signatures, logos, balloons, captions or watermarks."
STYLE = SHEET_STYLE + (" Draw a single narrative scene in contemporary Japan, detailed realistic background, luminous faces with headroom. Keep the upper right fifth quiet, low contrast for later vertical captions. Natural hands, women never rest a hand on a cheek. Only depict props explicitly specified. Paper, keys, displays and packaging unlettered. Only the people specified for this scene, one of each. Reference sheets establish identities only; use the clothing specified for the scene. No sheet layout or borders.")

HARUE = "HARUE, Japanese retired school cook, 65, petite and plump, bright round face, smile lines, warm brown eyes, short softly layered salt-and-pepper pixie haircut, silver temples, no glasses."
KIYOSHI = "KIYOSHI, Japanese retired waterworks repairman, 68, tall and slim, long gentle face with a reserved half-smile, kind narrow eyes, short neatly combed white hair, clean shaven, no glasses or hat."
CHARS = {
    "HARUE": ("森本春江（65）畑", HARUE + " Farm clothes: wide straw hat with brown band, ivory short sleeve shirt, sky-blue arm covers, mustard yellow bib apron with two patch pockets, dark navy trousers tucked into plain white rubber boots."),
    "KIYOSHI": ("森本清（68）外出時", KIYOSHI + " Plain navy work jacket over a pale gray crew neck shirt, gray trousers and dark brown work shoes."),
    "H_HOME": ("春江（家・外出）", HARUE + " Bareheaded in a pale green cardigan over an ivory collared blouse and navy trousers. No farm gear."),
    "K_HOME": ("清（家）", KIYOSHI + " Brown crewneck sweater over a light collared shirt and gray trousers."),
    "K_READ": ("清（読書中）", KIYOSHI.replace("no glasses or hat", "thin reading glasses low on his nose, no hat") + " Brown sweater over a light shirt, gray trousers."),
    "H_COOK": ("春江（給食センター）", HARUE + " White school cook uniform and white sanitary cap covering her hair, plain white apron."),
    "ADVISOR": ("農園のアドバイザー（30）", "ADVISOR, cheerful tanned Japanese woman aged 30 with a high dark ponytail, green polo shirt and plain black bib apron, khaki pants, black rubber boots."),
    "OSHIMA": ("大島（70代）", "OSHIMA, jovial stocky sun-browned Japanese man aged 75, white hair, thick white eyebrows, white moustache, wide brim khaki canvas sun hat, olive fishing vest over rusty orange polo, tan work trousers."),
    "DAUGHTER": ("東京の娘（40）", "DAUGHTER, Japanese woman about 40, straight dark chin-length bob with side part, round eyes, coral top, on a phone call in her Tokyo apartment."),
    "GRANDKIDS": ("孫の兄妹（小2と5歳）", "Two Japanese grandchildren, an eight-year-old boy with short black hair in a sky blue T-shirt and navy shorts, and his little five-year-old sister with black pigtails and a pink sundress."),
    "HOST": ("子ども食堂の人（50代）", "HOST, welcoming Japanese woman of 55, dark hair in a low bun, brick red apron over a striped cream top."),
    "CHILD": ("子ども食堂の小学生", "CHILD, lively Japanese schoolboy aged nine in a red sweatshirt, tousled black hair."),
}

SETS = {
    "KITCHEN": "Morimotos' modest Japanese kitchen, honey oak dining table, pale wood cabinets, white square tiles, small window with cream curtains, copper pendant light. Warm even light on faces.",
    "BOOK": "One B5 teal cloth-bound ledger with faint ruled pages, no writing, dark gray desktop calculator with blank keys and display, blank white receipt slips.",
    "PORCH": "Wooden engawa overlooking a tiny Japanese garden, sliding glass doors and tatami room.",
    "ENTRY": "Japanese genkan, slatted wooden front door, gray tiled step, oak shoe cabinet with a small indigo vase.",
    "CENTER": "Daylit municipal school lunch center, big stainless kettles, high windows and clean light blue tiled walls.",
    "FARM": "Same small assisted allotment outside a Japanese town. Parallel 3 by 4 metre soil plots divided by dirt paths. At far left a cream tool shed with green gable roof, wooden bench and standpipe tap beside it. Low tiled roofs, wooded hills, open sky to right. Adapt crops and light to the stated month.",
    "STORE": "Bright Japanese home and garden store, green metal racks, unmarked merchandise, translucent roof, soft spring sunshine.",
    "BEDROOM": "Small Japanese tatami room at home, pale blue cotton futon, warm reading lamp and blue August night through a sliding window.",
    "CANTEEN": "Small neighborhood children's community kitchen, stainless counters, big soup pot, wooden dining tables, November maples outside tall windows.",
}

SHEETS = dict.fromkeys(("HARUE", "KIYOSHI"),
    "Character reference sheet. Exactly two poses of the same person, full length frontal and strict side profile side by side from head to shoes on plain white. Relaxed arms at sides, hands away from cheeks. Generous margins above and below. Match supplied picture's manga drawing technique only. Create a distinct new person.")

IMAGES = [
 ("A01_vegetable_basket", "野菜の山から手前に転がるキュウリ1本とレシート", "Opening still life, dramatic tabletop close-up. One long slim dark green cucumber prominent diagonally across a curl of receipts by a calculator, beyond it a shallow wicker basket of cucumbers, two tomatoes and one eggplant. Warm light on glossy produce against deep blue December night. No people.", ["KITCHEN", "BOOK"], {}),
 ("A02_kitchen_table", "12月の夜、レシートを広げ電卓をたたく春江", "Wide establishing shot, December night, dark blue cold window. HARUE alone seated left of center, serious, intent on adding up the year's costs, touching one calculator key. Receipt bundles and open ledger spread across the foreground in warm pendant light, steaming blue teacup.", ["H_HOME", "KITCHEN", "BOOK"], {"春江": [0.38, 0.34]}),
 ("A03_harue_calc", "野菜1個の値段に気づいて顔を上げる春江", "December night. Intimate frontal close-up of HARUE alone just lifting her eyes in quiet disbelief, mouth ajar, eyebrows raised. One fingertip still resting on a row in her open ledger, calculator beside it, foreground papers softly blurred. Warm skin.", ["H_HOME", "KITCHEN", "BOOK"], {"春江": [0.44, 0.27, 1.65]}),
 ("A04_kiyoshi_tea", "湯のみを口元で止める清と、ため息をつく春江", "December night, side angle across the table. KIYOSHI large on left pauses mid-sip with a blue ceramic tea cup just below his lips, dry astonishment in his eyes. HARUE at center right sighs over the ledger, shoulders sunk. Curl of tea steam between them.", ["K_HOME", "H_HOME", "KITCHEN", "BOOK"], {"清": [0.23, 0.26, 1.3], "春江": [0.52, 0.4, 1.15]}),
 ("B01_kyushoku_center", "3千人分の給食を作る朝、大釜をまぜる春江", "Bright morning flashback. Low angle from rim of a huge industrial kettle. HARUE proudly stirs vegetables with one long wooden paddle, steam rising, several identical kettles recede to the left, trays of diced carrots and potatoes. One cook in distant background seen from behind.", ["H_COOK", "CENTER"], {"春江": [0.45, 0.18, 1.25]}),
 ("B01b_kids_lunch", "教室の後ろから、カレーのおかわりと残ったピーマンを見守る春江", "Noon in a sunny Japanese primary school classroom. HARUE smiles knowingly from the open rear doorway at left. Near center two schoolchildren at desks enjoy curry rice on trays; one holds up his only plate, empty, for seconds, one nudges a piece of green pepper aside with a spoon. Plain milk cartons. No posters.", ["H_COOK"], {"春江": [0.13, 0.17]}),
 ("B02_retirement", "退職の日、花束と大きなエプロンを贈られる春江", "Spring sendoff. Bareheaded HARUE in the middle cradles a large pink and yellow bouquet, smiling wistfully. Two female coworkers in white kitchen uniforms offer a folded mustard bib apron tied with a simple ribbon. Cherry petals outside.", ["H_HOME", "CENTER"], {"春江": [0.55, 0.24, 1.2]}),
 ("B03_kiyoshi_intro", "長年の手つきで水道管の継ぎ目を直す清", "Flashback in morning sunlight. KIYOSHI alone crouched beside a concrete water meter recess in a Japanese lane. Focused, skillfully tightening the hex coupling of an exposed metal water pipe with one silver open-end spanner. Rolled sleeves, open toolbox to left. Medium view of face and task.", ["KIYOSHI"], {"清": [0.48, 0.21, 1.1]}),
 ("B04_empty_days", "朝5時の縁側、行き場のない春江と新聞を読む清", "Early spring dawn. HARUE sits on the wooden edge left, hands in lap, gazes up past the garden, melancholy in the first peach light. Further inside to right KIYOSHI reads a folded newspaper with only pale gray rectangular blocks. No shoes indoors.", ["H_HOME", "K_READ", "PORCH"], {"春江": [0.33, 0.24], "清": [0.73, 0.29]}),
 ("C01_flyer", "郵便受けから農園のチラシを取り出し、目を輝かせる春江", "Sunny April outside her Japanese front gate. HARUE by an open red mailbox on the left, eyes suddenly sparkling. She holds up a single colorful flyer showing a simple illustration of green vegetable rows, a watering can and seedlings, wholly graphic, no letters. Pink blossom bokeh.", ["H_HOME"], {"春江": [0.33, 0.21, 1.4]}),
 ("C02_city_farm_lottery", "市民農園の抽選に外れた日、結果を見て肩を落とす春江", "Bright municipal hall lottery flashback. HARUE on left looks down disappointed at a plain slip she drew. Wooden raffle drum and a model of very few miniature empty soil plots on the counter, long queue of hopeful applicants seen from behind fading into depth. No signs, symbols, food or produce.", ["H_HOME"], {"春江": [0.22, 0.24, 1.2]}),
 ("C03_harue_plan", "チラシの裏と家計簿で野菜代を比べ、自信満々の春江", "April night. HARUE alone sits upright, pleased and confident, pen poised over the blank reverse of a garden flyer, a corner turned up showing a tiny tomato illustration. Open ruled household accounts and calculator on table, dark blue window.", ["H_HOME", "KITCHEN", "BOOK"], {"春江": [0.38, 0.33, 1.1]}),
 ("C04_kiyoshi_nod", "老眼鏡でチラシを読む清に、自分の畑だと笑う春江", "April evening. KIYOSHI to left looks over low reading glasses at the flyer with a picture of planted rows. HARUE on right smiles at him with gentle but firm independence, arms folded loosely. Two cups of tea, night outside.", ["K_READ", "H_HOME", "KITCHEN"], {"清": [0.34, 0.35, 1.3], "春江": [0.74, 0.43, 1.25]}),
 ("D01_farm_first_day", "4月、物置を案内するアドバイザーと新品の長ぐつの春江", "Bright April morning, establishing view with both women head to boots. ADVISOR at left smiles with upright spade, gestures toward the shed. HARUE near center right smiles sheepishly down at her new white boots. Freshly turned bare beds, no crops or fruit yet, a few tiny starts, distant cherry blossoms. Clear view of shed, bench and faucet.", ["HARUE", "ADVISOR", "FARM"], {"アドバイザー": [0.34, 0.16], "春江": [0.56, 0.24]}),
 ("D02_tools_shop", "前日、長ぐつや道具を買いそろえる春江", "At checkout HARUE, bareheaded, beams at her cart full of new gear. A matching pair of white rubber boots, straw hat with brown band, folded sky blue sleeve covers and navy work clothes, small hand trowel and closed pruning shears in the cart. No fresh produce. She wears only her home clothes.", ["H_HOME", "STORE"], {"春江": [0.29, 0.2, 1.25]}),
 ("D03_first_seeds", "土を両手で寄せ、最初の苗を植える春江", "Late April, ground-level medium shot. Kneeling HARUE left cups loose earth around one tiny cucumber seedling, tender delighted smile. ADVISOR crouches to right giving advice. Three more small nursery pots and a green watering can set aside, fresh green leaves in sunlight, no fruit.", ["HARUE", "ADVISOR", "FARM"], {"春江": [0.39, 0.43, 1.15], "アドバイザー": [0.57, 0.34]}),
 ("E01_garden_center", "5月、黄色いミニトマトの苗までかごに入れる春江", "May. Eye level in a lush nursery aisle. Bareheaded HARUE delighted by a black pot with a tiny tomato seedling and a picture-only tag depicting yellow cherry tomatoes. She lowers it toward a green shopping basket with eggplant seedlings. No fruit growing on these starts.", ["H_HOME", "STORE"], {"春江": [0.4, 0.24, 1.35]}),
 ("E02_fertilizer", "増えた出費、肥料の袋と支柱、ネット、虫よけ", "Sunlit still life, high oblique angle. A flat garden trolley loaded with two plain bags of fertilizer bearing only a leaf picture, long bundled green stakes, folded trellis net, a small unbranded trigger spray bottle and a single curling blank receipt. Overhead still life of supplies alone, completely deserted, no produce.", ["STORE"], {}),
 ("E03_bus_stop", "麦わら帽子をかぶり、畑行きのバスを待つ春江", "Breezy May morning on a leafy Japanese suburban street. HARUE in farm clothes waits left by a simple round blank bus stop pole with empty canvas tote on her arm, looking expectantly down the road. Cream local bus with green stripe approaches in middle distance, blank destination panel and plates. Azaleas.", ["HARUE"], {"春江": [0.27, 0.22]}),
 ("F01_rain_weeds", "梅雨の晴れ間、抜いても生える草に汗をぬぐう春江", "June after rain. Low view through dripping weeds. HARUE squatting left, weary, wipes sweat off her brow under the brim with the back of a blue-covered forearm. Uprooted weeds in a pile by her boots, wet dark earth, puddles, blue hydrangeas, break of silver sunlight.", ["HARUE", "FARM"], {"春江": [0.35, 0.31, 1.1]}),
 ("F02_neighbor_plots", "隣の区画で笑い合う若い夫婦と小さな子ども", "June weekend after a shower. Young Japanese couple in their early thirties (mother with a chin-length bob and pink plaid work shirt, jeans, no apron) and their preschool child laugh together in the adjacent small plot. Child in yellow rain boots tips a little red watering can as parents crouch close. Lush young vines, puddles and hydrangeas. This young family only, no elderly farmers.", ["FARM"], {}),
 ("F03_kiyoshi_lunch", "ベンチでおにぎりを割ると、中から梅干しが二つ", "June noon under the eaves. HARUE alone relaxing on the wooden bench, chuckling down at a rice ball already split in two. One white rice half in each hand, exactly one red umeboshi visible in each half. Close shot showing both red centers, open bento cloth and flask beside her, wet foliage sparkling.", ["HARUE", "FARM"], {"春江": [0.29, 0.23, 1.2]}),
 ("F04_oshima_tiller", "奥の区画で小さな耕運機を止めて挨拶する大島", "Late June bright daylight. OSHIMA alone in far plot grins up in greeting, standing behind a stopped compact red walk-behind garden tiller with both grips and a small engine, rotary blades under a guard. Low three-quarter view, freshly tilled furrow, no other people.", ["OSHIMA", "FARM"], {"大島": [0.41, 0.16]}),
 ("F05_oshima_gear", "狭い区画にテントも散水ホースもそろえた大島", "Wide comic reveal on a sunny late June day. OSHIMA at center right proudly surveys his tiny over-equipped plot. HARUE left stares, wide-eyed. Behind them a small beige shade canopy, two folding chairs, coiled irrigation hose with sprinkler, parked small red garden tiller. Keep it all within one tiny plot.", ["HARUE", "OSHIMA", "FARM"], {"春江": [0.27, 0.27], "大島": [0.41, 0.16]}),
 ("F06_oshima_laugh", "千円のナスの冗談に、思わず笑う春江", "Sunny late June. Tight two-shot: OSHIMA left scratches the back of his head under his hat in sheepish laughter. HARUE on right bursts out laughing at his joke. One shiny purple Japanese eggplant hanging on its leafy stem low in foreground. Soft distant fields.", ["OSHIMA", "HARUE", "FARM"], {"大島": [0.35, 0.24, 1.1], "春江": [0.62, 0.35, 1.1]}),
 ("G01_harvest_cucumber", "7月、初収穫のキュウリを両手に掲げる春江", "Joyous July harvest. Waist up HARUE alone, grinning like a child, proudly lifting exactly two fresh slim dark green Japanese cucumbers, one in each hand, against sunlit trellis leaves and yellow flowers. Woven basket of freshly picked cucumbers at bottom left. Deep blue sky.", ["HARUE", "FARM"], {"春江": [0.41, 0.28, 1.45]}),
 ("G02_kitchen_flood", "キュウリづくしの食卓、箸が止まる清と苦笑いの春江", "Sunny summer lunch. KIYOSHI on left pauses with a pair of chopsticks looking resigned at dishes of thin cucumber pickles, cucumber salad and stir-fried cucumbers. HARUE right smiles awkwardly. Full cucumber basket close by, three brown ceramic pickle crocks by the counter. Lightweight summer knits.", ["K_HOME", "H_HOME", "KITCHEN"], {"清": [0.32, 0.31, 1.3], "春江": [0.65, 0.39, 1.15]}),
 ("G03_neighbor_gift", "お返しのお菓子とタオルが届き、紙袋に戸惑う春江", "Hot July daylight from front door. HARUE alone holds a pastel paper gift bag with neatly rolled towels peeking out, staring in puzzled embarrassment at a ribbon-tied confectionery box on the shoe cabinet. Light summer cardigan. Medium view.", ["H_HOME", "ENTRY"], {"春江": [0.35, 0.21, 1.35]}),
 ("G04_cool_box", "届いた野菜が多すぎると電話で恐縮する娘と寂しそうな春江", "July daylight phone conversation, two locations joined by a soft diagonal dissolve, no border. Left, HARUE listening sadly with an ivory landline receiver held by its stem at ear level. Right, DAUGHTER apologetic on a smartphone in a Tokyo flat, open insulated delivery carton full of cucumbers and eggplants in front of her. Fingers on phones only, no palms on cheeks.", ["H_HOME", "DAUGHTER", "KITCHEN"], {"春江": [0.31, 0.36, 1.3], "娘": [0.75, 0.41, 1.35]}),
 ("G05_grandkids", "夏休み、孫にかごを差し出す春江", "Sunny late July, child eye level. HARUE left bends down offering a small empty wicker basket to her astonished grandson at center, his little sister beside him to right. The two children gaze at clusters of ripe red cherry tomatoes at their height. Exactly three people.", ["HARUE", "GRANDKIDS", "FARM"], {"春江": [0.36, 0.39], "孫": [0.56, 0.45]}),
 ("G06_grandkids_harvest", "ミニトマトをほおばる孫の頭をなでる清と見守る春江", "Tight sunny July family group in tomato rows, exactly four people. Boy front center with tomato juice at corner of his broad grin; younger sister right savoring a cherry tomato. KIYOSHI behind left bends to gently pat boy's hair with one hand. HARUE behind right looks proudly at them. Red cherry tomatoes on vine at lower left.", ["KIYOSHI", "HARUE", "GRANDKIDS", "FARM"], {"孫": [0.47, 0.44], "清": [0.34, 0.21], "春江": [0.63, 0.29]}),
 ("H01_heat", "8月、朝から照りつける日差しの中で水をまく春江", "Wide August morning in punishing sun. HARUE alone hauling a heavy green watering can and pouring a sparkling arc onto dry soil under drooping vines. Sweating, hard shadows under her hat, shimmering hot air, towering white cloud far left. Sun bleached path.", ["HARUE", "FARM"], {"春江": [0.55, 0.26]}),
 ("H02_harue_dizzy", "じょうろを持ったままふらつく春江に水を差し出すアドバイザー", "Blazing August morning, urgent waist-up two-shot. Sweaty HARUE at left sways unsteadily, eyes unfocused, green watering can hanging low. Concerned ADVISOR on right hurries up offering a clear unlabeled water bottle toward her. Harsh sunlight rim, green vines.", ["HARUE", "ADVISOR", "FARM"], {"春江": [0.37, 0.27, 1.2], "アドバイザー": [0.62, 0.29, 1.2]}),
 ("H03_back_pain", "夜、布団から立ち上がろうとして腰を押さえる春江", "August night. Side view of HARUE alone wincing as she tries to rise from sitting at edge of futon. One hand braced against her lower back, other rests on her knee. Plain white compress packets beside her, electric fan, no shoes.", ["H_HOME", "BEDROOM"], {"春江": [0.55, 0.22, 1.2]}),
 ("H04_kiyoshi_massage", "うつぶせの春江の腰にそっと湿布を貼る清", "Gentle August night, low side view. HARUE lies prone on a futon, face turned left on pillow, eyes open in weary protest. KIYOSHI kneels to right tending to her sore lower back, smoothing a single small white rectangular compress just above her waistband under the edge of the raised cardigan. Modest framing, both clothed, no shoes.", ["H_HOME", "K_HOME", "BEDROOM"], {"春江": [0.14, 0.68, 1.25], "清": [0.48, 0.25, 1.15]}),
 ("J01_typhoon", "台風一過、倒れた支柱のそばでつぶれたトマトを拾う春江", "September morning after a typhoon. HARUE alone crouched in wet mud, grief-stricken as she lifts one bruised tomato. Ground-level view down snapped stakes, flattened tomato vines and collapsed net, scattered red tomatoes and puddles reflecting shafts of early sunshine through retreating clouds. Shed intact.", ["HARUE", "FARM"], {"春江": [0.39, 0.32, 1.15]}),
 ("J02_rebuild", "支柱のひもを結び直す清に感心する春江", "Bright September afternoon after storm. Focus on KIYOSHI left carefully pulling a twine knot snug around two crossed bamboo stakes holding up new trellis net. HARUE right watches his skilled hands with surprise and admiration. Recovering vines, still wet earth.", ["KIYOSHI", "HARUE", "FARM"], {"清": [0.35, 0.3], "春江": [0.57, 0.22]}),
 ("J03_gift_chain", "9月末、玄関の紙袋から出した梨にため息をつく春江", "Golden late September afternoon. Waist up HARUE alone sighing at a single round golden Japanese nashi pear held in her palm at chest level, more pears in an open paper bag on the shoe cabinet. Slanting light, autumn grasses in vase.", ["H_HOME", "ENTRY"], {"春江": [0.34, 0.23, 1.4]}),
 ("J04_department_store", "買ってきた菓子折りと増えた紙袋を眺める夫婦", "Back home in warm afternoon light after shopping at the department store. KIYOSHI on left tilts his head at a growing pile of elegant unmarked shopping bags on table. HARUE right gives a rueful smile, a shallow box of assorted wrapped sweets open, ledger beside it.", ["K_HOME", "H_HOME", "KITCHEN", "BOOK"], {"清": [0.35, 0.3, 1.2], "春江": [0.65, 0.37, 1.1]}),
 ("K01_notebook_night", "10月の夜、春からつけたノートを開く春江", "October night. High angle looking over HARUE's shoulder from behind, focus on well-used teal notebook as she opens it flat, orderly ruled columns, little paper tabs at page edges, neat stacks of receipts and a pen. Only back of short graying hair and green sleeve visible at lower left. Red maple leaves against blue night.", ["H_HOME", "KITCHEN", "BOOK"], {}),
 ("K02_harue_calc_again", "費目ごとにレシートを分けて足し直す春江", "October evening. Three-quarter medium side view of HARUE left, brow knit in fierce concentration, keying expenses into the calculator, the other hand turning one page. Several distinct sorted piles of receipts. Warm lamplight, red maple leaves visible in dark window.", ["H_HOME", "KITCHEN", "BOOK"], {"春江": [0.39, 0.38, 1.2]}),
 ("K03_harue_shock", "合計30万円、ペンが止まって声が震える春江", "October night, dramatic tight portrait. HARUE alone, eyes fixed downward in shock, lips quivering, frozen pen tip just above the ledger in lower foreground. Deep shadow at left, warm pendant light illuminates her eyes, background out of focus, natural skin color. Keep full head in frame.", ["H_HOME", "KITCHEN", "BOOK"], {"春江": [0.46, 0.35, 1.8]}),
 ("K04_kyushoku_memory", "キュウリ1本で給食2食分と気づき、苦笑いする春江", "Poetic October evening recollection in one continuous composition. HARUE at left smiles ruefully down at her ledger and a single cucumber lying beside it. In a soft luminous memory fading in across middle right, exactly two complete Japanese school lunch trays side by side, each with rice, side dish, soup and one plain milk carton. No frame, no bubbles.", ["H_HOME", "KITCHEN"], {"春江": [0.35, 0.4, 1.2]}),
 ("K05_harue_think", "食べる人数を決め忘れたと気づき、天井を見上げる春江", "Introspective October night, slightly low angle. HARUE alone center-left leans back and looks up toward the ceiling with sudden comprehension and a small self-aware smile. Both hands on the closed teal ledger in front of her, quiet lamplight, two empty chairs across the table.", ["H_HOME", "KITCHEN"], {"春江": [0.29, 0.28, 1.1]}),
 ("L01_new_plan", "11月の朝、来年は2人分と新しいページに書く春江", "Bright November morning. HARUE alone begins a fresh page in the teal notebook, pen in hand, renewed purpose in her smile. Exactly two matching tea cups beside it. Golden ginkgo leaves and red maples outside, sharp sunlight across table. No receipts.", ["H_HOME", "KITCHEN"], {"春江": [0.38, 0.35, 1.15]}),
 ("L02_child_kitchen", "子ども食堂で料理を頼まれ、エプロンを手にする春江", "Bright November visit. HARUE left smiles with quiet pride, holding a folded mustard apron against her chest. HOST to right leans toward her gratefully, a little hesitant in asking for help. A few last eggplants and green peppers in a small basket between the two women.", ["H_HOME", "HOST", "CANTEEN"], {"春江": [0.24, 0.2, 1.25], "子ども食堂の人": [0.52, 0.28, 1.2]}),
 ("L03_cooking_kids", "ピーマン入りカレーのおかわりに、うれしそうにおたまを持つ春江", "Sunny Saturday. HARUE left now wearing a mustard bib apron over her ivory blouse, sleeves rolled, white kitchen kerchief over short gray hair, happily raises a ladle of Japanese curry over a big pot. CHILD at center right eagerly offers an empty shallow plate in both hands for seconds. Two other children eat curry rice in background. Focus on shared grin, tiny diced green pepper in curry.", ["H_HOME", "CHILD", "CANTEEN"], {"春江": [0.25, 0.21, 1.25], "子ども": [0.59, 0.41, 1.25]}),
 ("M01_kitchen_again", "12月の夜に戻り、最後のページを見せる春江とお茶をいれる清", "Back to the same December night, medium two shot. HARUE seated left turns the open ledger toward her husband with a new amused smile. KIYOSHI at center right gently pours tea from a small ceramic teapot into a blue cup on the table, smiling. Cold bare branches outside.", ["H_HOME", "K_HOME", "KITCHEN", "BOOK"], {"春江": [0.33, 0.36, 1.2], "清": [0.7, 0.29, 1.25]}),
 ("M02_last_page", "子ども食堂の約束を小さな手帳で見せる春江と送迎を買って出る清", "December night, intimate closer angle. HARUE left shyly shows a small open red pocket planner with a faint empty calendar grid to KIYOSHI on right. He sets down his blue teacup and returns her smile. Teal ledger open to its very last page in foreground, three rows of tiny colored dots only. Faces lit warmly.", ["H_HOME", "K_HOME", "KITCHEN"], {"春江": [0.29, 0.35, 1.4], "清": [0.59, 0.25, 1.35]}),
 ("M03_phone_daughter", "娘の電話に、今度は野菜を送らないと笑う春江", "December night phone conversation with two interiors joined by soft diagonal dissolve, no border. Left HARUE laughing into her ivory landline receiver, right DAUGHTER wearing a coral sweater smiles brightly on her smartphone in Tokyo, distant city lights. Phones held at ears by their edges, hands clear of cheeks. No parcels, food or produce.", ["H_HOME", "DAUGHTER", "KITCHEN"], {"春江": [0.3, 0.34, 1.35], "娘": [0.75, 0.41, 1.4]}),
 ("N01_spring_farm", "翌4月、桜の道を歩いて半分の広さの区画へ向かう夫婦", "Next April. Wide front three-quarter tracking view of HARUE and taller KIYOSHI walking side by side toward the allotment entrance along a cherry tree lane, full figures in step. Morning light, floating petals, freshly tilled half-size beds, open sky. No mature crops.", ["HARUE", "KIYOSHI", "FARM"], {"春江": [0.49, 0.24], "清": [0.32, 0.13]}),
 ("N02_two_planting", "キュウリは苗3本だけ。くわを持つ清にきっぱり告げる春江", "Bright April. Medium shot at their new half-size bed. HARUE left proudly shows exactly THREE tiny cucumber seedlings: one in a black nursery pot held at chest level and two more pots side by side on a low plank in front. KIYOSHI right smiles wryly holding a long wooden hoe upright. Bare spring soil, cherry blossoms, no fruit.", ["HARUE", "KIYOSHI", "FARM"], {"春江": [0.32, 0.19], "清": [0.55, 0.11]}),
 ("N03_smile", "トウモロコシは孫の分も。畑で顔を見合わせ笑う2人", "Final intimate chest-up two-shot. HARUE left turns to meet KIYOSHI's eyes on right, both break into warm spontaneous laughter, his smile shy at first. A few small grass-like corn seedlings in a tray low foreground. Backlit April cherry petals, pale blue sky, soft spring fields. No mature vegetables.", ["HARUE", "KIYOSHI", "FARM"], {"春江": [0.33, 0.41, 1.55], "清": [0.58, 0.29, 1.55]}),
 ("THUMB_main", "サムネ用、山盛りのキュウリと電卓に青ざめる春江、苦笑する清", "Bright summer noon manga thumbnail. Large waist-up couple, basket high on a table, items held close to their collarbones. Leave top 18 percent pure blue sky, upper left quadrant open sky for a future balloon, bottom 25 percent simple and subdued. Main action in middle band. Big overflowing wicker basket of slim dark green cucumbers left. HARUE center, eyes wide and mouth open in shock, holding a teal notebook in one hand and a gray calculator with blank keys in the other at chest height. ONLY the very top of her forehead at hairline has faint translucent pale cyan tint with a few short fine vertical lines. Eyes, cheeks, nose and rest of face normal warm peach skin. Both hands far from face. Beside her KIYOSHI at right holds one cucumber with a rueful smile. Clear expressive silhouettes, lush green fields. No speech balloon.", ["HARUE", "KIYOSHI", "FARM"], {"春江": [0.4, 0.41, 1.6], "清": [0.7, 0.35, 1.45]}),
]

POS = {}


def references(iid, uses):
    refs = []
    for key in uses:
        if key in SHEETS:
            refs.append("CHAR_" + key)
        elif key.startswith("H_"):
            refs.append("CHAR_HARUE")
        elif key.startswith("K_"):
            refs.append("CHAR_KIYOSHI")
    if "KITCHEN" in uses and iid != "A02_kitchen_table":
        refs.append("A02_kitchen_table")
    if "FARM" in uses and iid not in ("D01_farm_first_day", "THUMB_main"):
        refs.append("D01_farm_first_day")
    extra = {
        "B01b_kids_lunch": "B01_kyushoku_center",
        "B02_retirement": "B01_kyushoku_center",
        "F05_oshima_gear": "F04_oshima_tiller",
        "F06_oshima_laugh": "F04_oshima_tiller",
        "G06_grandkids_harvest": "G05_grandkids",
        "H04_kiyoshi_massage": "H03_back_pain",
        "J03_gift_chain": "G03_neighbor_gift",
        "L03_cooking_kids": "L02_child_kitchen",
        "M03_phone_daughter": "G04_cool_box",
    }
    if iid in extra:
        refs.append(extra[iid])
    return refs


def main():
    with open(os.path.join(HERE, "script.txt"), encoding="utf-8") as f:
        ids = [line[1:].strip() for line in f if line.startswith("@")]
    if len(set(ids)) != 53 or [row[0] for row in IMAGES] != ids + ["THUMB_main"]:
        raise ValueError("台本の53場面とサムネイルの順番を確認してください")
    pos = {i[0]: {**i[4], **POS.get(i[0], {})} for i in IMAGES}
    with open(os.path.join(HERE, "images.json"), "w", encoding="utf-8") as f:
        json.dump(pos, f, ensure_ascii=False, indent=1)

    L = ["# 第9話「キュウリ1本、500円」 絵のプロンプト（Imagegen 用）", "",
         "## 作り方", "",
         "1. 第8話の画風を参考に、春江と清の基準画を作ります。",
         "2. 台所はA02、農園はD01を先に作ります。基準画で顔を、各場面の参照画で場所や服をそろえます。季節と登場人物は場面ごとの指定に合わせます。",
         "3. 右上は縦字幕のために空け、絵の中に文字や吹き出しを入れません。",
         "4. すべて1920×1080のPNGで、第9話の `images/<ID>.png` に保存します。", "",
         "## 共通の画風（各場面の末尾に含みます）", "", "```", STYLE, "```", "",
         "## 人物の基準画", ""]
    for k, spec in SHEETS.items():
        ja, en = CHARS[k]
        L += [f"### CHAR_{k}：{ja}", "", "```",
              f"{spec} {en} {SHEET_STYLE}", "```", ""]
    L += [f"## 場面の絵（{len(IMAGES)}枚。最後の1枚はサムネ用）", ""]
    for n, (iid, ja, en, uses, _) in enumerate(IMAGES, 1):
        ctx = " ".join(CHARS[u][1] for u in uses if u in CHARS)
        st = " ".join(SETS[u] for u in uses if u in SETS)
        refs = references(iid, uses)
        L += [f"### {n}. {iid}：{ja}", ""]
        if refs:
            L += ["参照画像：" + "、".join(r + ".png" for r in refs), ""]
        L += ["```", " ".join(filter(None, [en, ctx, st, STYLE])), "```", ""]
    with open(os.path.join(HERE, "prompts.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(len(IMAGES), "枚")


if __name__ == "__main__":
    main()
