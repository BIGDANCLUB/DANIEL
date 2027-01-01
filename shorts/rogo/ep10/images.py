"""第10話「帰りの寝台券が、ない」絵のリスト。prompts.md と images.json を書き出す。"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

SHEET_STYLE = "Full-color Japanese seinen manga for older readers. Fine expressive ink contours and delicate hatching over luminous painted colors, crisp cel shadows, subtle paper grain, warm highlights, natural proportions, expressive lived-in faces. Landscape widescreen 16:9, 1920x1080. No lettering of any kind, no numerals, logos, signatures, watermark, speech balloons, effects or captions."
STYLE = SHEET_STYLE + " One cinematic full-bleed narrative illustration set in Japan. Keep the upper right fifth simple, low contrast and free for vertical captions. Leave headroom. Natural hands with correct fingers, women never touch their cheeks. All paper, buttons, displays, signs and packages entirely unlettered, only simple faint ruling or abstract shapes. Use references only for identity, setting and art technique. Draw only the people and outfits specified in this scene. No borders or reference-sheet layout."

MASAHARU = "MASAHARU, 68, retired Japanese geography teacher, medium height, slim, gentle long oval face, high forehead, kind brown eyes behind round black-rimmed eyeglasses, short neatly side-parted white hair, clean shaven."
MIYOKO = "MIYOKO, 65, petite Japanese woman, cheerful round face, warm lively brown eyes, smile lines, fluffy chin-length salt-and-pepper bob with silver streaks and side-swept fringe."
CHARS = {
    "MASAHARU": ("野口正治（68・旅）", MASAHARU + " Light tan tweed flat cap, navy blazer over pale blue collared shirt, gray slacks, brown leather shoes, brown leather shoulder satchel on a diagonal strap."),
    "MIYOKO": ("野口美代子（65・旅）", MIYOKO + " No glasses. Mustard yellow knee-length coat with dark buttons, navy scarf, dark navy trousers, brown walking shoes, small red leather crossbody bag."),
    "M_HOME": ("正治（家）", MASAHARU + " Bareheaded in a burgundy knit cardigan over a pale blue collared shirt, gray trousers. No bag."),
    "Y_HOME": ("美代子（家）", MIYOKO + " Light lavender sweater, navy trousers. No glasses."),
    "Y_READ": ("美代子（帳面）", MIYOKO + " Light lavender sweater, navy trousers, thin oval metal reading glasses low on nose."),
    "M_TEACH": ("正治（教員時代）", "MASAHARU at age 50, slim, younger version of the same long kind face with round black glasses, neatly parted mostly black hair graying at temples. White dress shirt with sleeves rolled up, dark red necktie, charcoal slacks. Bareheaded."),
    "M_RETIRE": ("正治（退職の日）", "MASAHARU in his early sixties, slim, long kind face with round black glasses, neatly parted salt-and-pepper hair with plenty of black remaining. White dress shirt, burgundy necktie, charcoal slacks. Bareheaded."),
    "Y_PAJAMAS": ("美代子（シャワーのあと）", MIYOKO + " Fully clothed in pale pink buttoned pajamas under a soft oatmeal cardigan. No glasses or bag."),
    "M_BOY": ("小学生の正治と父", "Eight-year-old Japanese boy MASAHARU, black buzz cut, navy pullover and shorts, beside his father in a brown jacket and gray slacks."),
    "Y_SHOP": ("美代子（和菓子屋）", MIYOKO + " Thin reading glasses, ivory blouse under an indigo shop apron."),
    "M_CABIN": ("正治（車内）", MASAHARU + " Pale blue button-down shirt, gray slacks, no hat, outerwear or bag."),
    "Y_CABIN": ("美代子（車内）", MIYOKO + " Ivory turtleneck knit, navy pants, no outerwear or bag."),
    "M_INN": ("正治（宿）", MASAHARU + " Bareheaded in a pale blue yukata with dark indigo edging and sash, no shoes."),
    "Y_INN": ("美代子（宿）", MIYOKO + " Pale rose yukata with plum sash, no glasses or shoes."),
    "Y_BATH": ("美代子（温泉）", MIYOKO + " No glasses, hair pinned back."),
    "CLERK": ("駅員（30代）", "Japanese male ticket clerk aged 34, neat short black hair, oval face, plain navy peaked railway cap, navy uniform, white shirt and blue tie. No insignia."),
    "DRIVER": ("運転手（60代）", "Friendly Japanese taxi driver in his early sixties, broad smiling face, short graying crew cut, charcoal jacket, white shirt and green tie."),
    "OKAMI": ("おかみ（50代）", "Japanese inn hostess aged 55, graceful low dark bun, sage green kimono with small ivory leaf pattern, ochre obi."),
}

SETS = {
    "HOME": "Noguchis' modest living room in Chiba, honey oak table, muted moss-green sofa, warm ivory plaster, light oak bookcase at left, square window with cream drapes. Amber pendant light.",
    "NIGHT": "Late November night, deep indigo through the window, soft warm light on faces.",
    "BILLS": "Narrow blank white receipt slips of varying lengths, one pale yellow memo, gray calculator with empty display and blank keys, a blue clothbound ruled notebook.",
    "SCHOOL": "Sunny high school classroom in Chiba, dark green chalkboard with a simple white chalk outline map of the Japanese islands and a thin line along Honshu. No writing.",
    "COUNTER": "Bright Japanese railway ticket office. Oak service counter, clear glass partition with pass-through, dark monitor facing staff, no signage, morning light.",
    "TRAIN": "Japanese 285 series sleeper EMU, smooth tall rounded cream cab, wide dark wraparound upper windshield, small paired headlights, cream upper body, narrow gold stripe over deep wine-red lower half, two levels of evenly spaced rectangular sleeper windows. Completely unmarked.",
    "TOKYO": "Tokyo Station at night, well-lit covered platform, overhead lamps and steel beams receding, yellow tactile strip, distant blue city lights.",
    "INSIDE": "Night aboard the Japanese sleeper train, compact honey birch veneer interior, brushed steel fittings, warm recessed lights, blue darkness and streaks of city light outside.",
    "BERTH": "Extremely compact private Japanese sleeper compartment just one narrow single bed wide, white pillow, navy blanket, a huge window running along the mattress, rounded pale wood walls.",
    "IZUMO": "Elevated platform at Izumoshi Station with yellow tactile paving, low houses, distant hills and red and gold maple trees. Clear blue sky and brilliant late November morning light.",
    "AUTUMN": "Bright late November daylight in Izumo, clear air, scarlet Japanese maples and golden leaves.",
    "SHRINE": "Izumo Taisha worship hall, massive weathered timber pillars under a wide dark gabled roof, one huge horizontal golden straw shimenawa of two thick twisted strands, gently sagging between beams, three tapered straw tassels and folded white paper streamers hanging naturally above the steps.",
    "INN": "Riverside ryokan in Tamatsukuri Onsen. Tatami room, low dark table, open shoji overlooking a narrow river, stone banks and glowing red maples.",
}

SHEETS = dict.fromkeys(("MASAHARU", "MIYOKO"),
    "Character design sheet, exactly two views of the same person standing full length, front view and strict side profile side by side on plain white. Include entire shoes and head with ample margins. Arms relaxed at sides. Use the supplied art only to match the hand-drawn manga technique. Invent a new person using this description.")

IMAGES = [
 ("A01_receipts", "旅の予算を超えたレシートと寝台列車の写真", "Dramatic opening still life, close oblique view across the table. A glossy travel photograph of the cream and red sleeper approaching through autumn woodland lies partly buried under a fan of curling paper slips. Calculator in sharp focus at lower left, a pencil across an open route notebook. No people or other photos, railway only in the photo.", ["TRAIN","HOME","NIGHT","BILLS"], {}),
 ("A02_living_room", "帰宅翌日の夜、七枚を並べた居間の夫婦", "Wide establishing shot. Husband sits left looking uneasy, wife right patiently studies the table. A single tidy row of exactly seven separate slips between them, six white and the last pale yellow, two blue teacups beyond. See both faces and the entire tabletop.", ["M_HOME","Y_HOME","HOME","NIGHT","BILLS"], {"正治": [0.24, 0.33], "美代子": [0.7, 0.39, 1.1]}),
 ("A03_miyoko_calc", "合計に目を丸くし、正治のノートをたたく美代子", "Close on wife alone center-left, eyes widening at the total, lips part in surprise. She holds the calculator angled toward herself and taps the open notebook with the other index finger. Slips low in foreground.", ["Y_HOME","HOME","NIGHT","BILLS"], {"美代子": [0.34, 0.34, 1.55]}),
 ("A04_masaharu_shrink", "小さくなる正治と、老眼鏡をかけて一枚目を取る美代子", "Low angle just over the table. Husband left shrinks into his cardigan with an embarrassed downward glance, hunched shoulders. Wife right now wearing reading glasses picks up the first slip, intent and businesslike.", ["M_HOME","Y_READ","HOME","NIGHT","BILLS"], {"正治": [0.23, 0.44, 1.15], "美代子": [0.65, 0.4, 1.3]}),
 ("B01_masaharu_teacher", "地理の授業で日本地図に鉄道の線を引く若い正治", "Flashback. Medium side view of the teacher alone left, absorbed in tracing a railway line westward on a large map with a short white chalk stick. Afternoon sun catches floating chalk dust, a thick timetable on his desk below.", ["M_TEACH","SCHOOL"], {"正治": [0.29, 0.28]}),
 ("B01b_classroom", "夜行列車の話に笑い出す生徒たち", "Reverse angle from a front desk. Teacher near center turns from the board with a boyish broad grin, chalk down by his hip. Three Japanese teenage students in navy school uniforms in near foreground, seen in profile turning to each other with knowing laughter.", ["M_TEACH","SCHOOL"], {"正治": [0.43, 0.18]}),
 ("B02_timetable_dream", "時刻表を開く正治の胸に浮かぶ、父と見送った青い寝台列車", "Poetic memory in one continuous illustration. Present elderly MASAHARU left foreground looks up wistfully from a thick open train timetable with faint grids. Across the right half a soft dissolve into a 1960s platform at dusk, small boy and father seen from behind watching the twin red tail lamps of a departing old dark BLUE sleeper train. No panel division.", ["M_HOME","M_BOY"], {"正治": [0.21, 0.21, 1.45]}),
 ("B02b_retire_day", "退職の日、日本地図の前で花束と包みを受け取る正治", "Retirement day flashback. A moving medium wide shot. Teacher at left turns to the students, eyes moist and grateful, receiving a bouquet of spring flowers from a navy uniformed high school girl, while a boy in matching blazer beside her presents a small flat gift wrapped in plain paper and ribbon. Behind them across the whole green board is one large accurate white chalk outline map of Japan, ONE thin yellow chalk line on Honshu going west from Tokyo to Izumo on the San'in coast, no writing. Warm slanting afternoon sunlight and chalk motes.", ["M_RETIRE", "SCHOOL"], {"正治": [0.25, 0.37]}),
 ("B03_miyoko_intro", "和菓子屋で箱や包み紙の代金まで帳面につける美代子", "At the counter of a sunlit traditional wagashi shop near the station. Wife alone left of center holding a ballpoint pen, looks knowingly over her glasses from a small ruled account book. Pink and green seasonal sweets in a shallow tray, empty gift box and folded patterned wrapping paper. No price tags.", ["Y_SHOP"], {"美代子": [0.34, 0.26, 1.45]}),
 ("B04_retire_plan", "秋の居間で往復寝台の計画を得意げに話す正治", "Sunny October afternoon. Husband left sits tall, eagerly traces the curved route in his open blue notebook, a proud smile. Wife beside him on the right tilts her head quizzically. A thick timetable with yellow tabs, autumn leaves seen through glass.", ["M_HOME","Y_HOME","HOME"], {"正治": [0.28, 0.37, 1.15], "美代子": [0.67, 0.42, 1.1]}),
 ("B05_notebook_plan", "宿はゼロ泊と胸を張る夫、ひざをさする妻", "Side view from sofa height, clear view of knees. Wife left foreground in a chair rubs her aching knee through navy trousers, a doubtful half smile. Husband to right, chest out, confidently holds up his blue travel notebook. Sunny afternoon, no receipts.", ["M_HOME","Y_HOME","HOME"], {"正治": [0.69, 0.2], "美代子": [0.22, 0.33]}),
 ("C01_ticket_window", "ひと月前の朝、駅の窓口に並ぶ正治", "Wide diagonal view along a short queue one October morning. MASAHARU center left waits tensely at the head of the line clutching the strap of his bag. Two commuters from behind further left. Clerk beyond the glass on the right.", ["MASAHARU","CLERK","COUNTER"], {"正治": [0.39, 0.16], "駅員": [0.74, 0.27]}),
 ("C02_clerk", "売り切れの早さを申し訳なさそうに説明する駅員", "Customer POV. Sympathetic close portrait of the clerk alone behind the glass, brows lifted apologetically, slight bow as he explains. Hands by plain keyboard, monitor edge low left, soft reflections.", ["CLERK","COUNTER"], {"駅員": [0.47, 0.34, 1.7]}),
 ("C03_ten_oclock", "行きの個室が二つ取れて、こぶしを握る正治", "At the instant of success. Husband left in delighted profile makes a small fist near his chest. Relieved smiling clerk on right behind keyboard. Two plain pale green rectangular rail tickets and one narrow receipt in a tray on counter.", ["MASAHARU","CLERK","COUNTER"], {"正治": [0.38, 0.25], "駅員": [0.73, 0.37]}),
 ("C04_return_next_day", "翌朝、帰りの寝台を求めて再び窓口へ", "Next morning, view from inside looking out past the edge of a dark monitor. MASAHARU the first customer approaches the glass head on, glancing anxiously at his wristwatch. Strong morning sun from the entrance, blurred queue behind him. No tickets.", ["MASAHARU","COUNTER"], {"正治": [0.44, 0.22, 1.05]}),
 ("C05_masaharu_secret", "何も言わずに時刻表を閉じる正治", "Back home late morning, thoughtful close profile of the husband alone left of center, eyes hidden by the reflection on his round glasses, head dipped. He quietly closes a thick blue railway timetable with one hand. Slanting strip of sunlight on the page edges. No tickets.", ["M_HOME","HOME"], {"正治": [0.32, 0.32, 1.55]}),
 ("C06_packing", "前夜、荷物を詰める美代子に目をそらす正治", "Night before departure. Wife on left finishes packing a small open red overnight tote, folded clothes, slippers and a tiny earplug case, looking across at her husband. He sits at right with yellow sticky tabs in a thick timetable and averts his eyes. No tickets.", ["M_HOME","Y_HOME","HOME","NIGHT"], {"美代子": [0.23, 0.36, 1.1], "正治": [0.7, 0.35, 1.1]}),
 ("D01_tokyo_station", "夜の東京駅に停車中のクリームと赤の寝台特急", "Establishing hero shot from platform level, three-quarter front of the stopped double-decker sleeper facing left, nose left of center, long carriages recede to the right. Warm glowing berth windows reflected on polished rail. Empty platform, no people.", ["TRAIN","TOKYO"], {}),
 ("D02_sunrise_train", "憧れの列車の前で少年の顔になる正治を撮る美代子", "Eye-level medium two-shot on platform beside parked sleeper. Husband left beams with childlike excitement beside the sleeper on the same broad platform, its two levels of windows behind them, no tracks in frame, looking at his wife. Wife right in three-quarter profile smiles as she aims one smartphone horizontally at him. Phone held at chest height.", ["MASAHARU","MIYOKO","TRAIN","TOKYO"], {"正治": [0.29, 0.32, 1.3], "美代子": [0.74, 0.39, 1.3]}),
 ("D03_ekiben", "駅弁と飲み物の袋を二つ下げた美代子", "Wife alone stepping away from a small station food kiosk. Medium view, two small plain translucent shopping bags one in each hand with rectangular boxed meals and a bottled tea visible. Realization in her raised eyebrows. Cream and wine sleeper windows behind.", ["MIYOKO","TOKYO","TRAIN"], {"美代子": [0.41, 0.24]}),
 ("D02b_platform_people", "夜の東京駅で寝台特急を待つ若い人と家族、正治と美代子", "Wide ensemble scene on the platform beside the parked sleeper. A young adult rail fan in the left foreground aims a large black camera with a long lens towards the train. In midground a delighted little child stands holding a parent's hand, both gazing up at the glowing train. At center-right the elderly couple smile, Miyoko glancing around and Masaharu looking fondly at the happy travelers. Everyone safely back from platform edge, all on same side. No signs.", ["MASAHARU", "MIYOKO", "TRAIN", "TOKYO"], {"正治": [0.68, 0.3], "美代子": [0.79, 0.34]}),
 ("D05_departure", "発車のチャイムに、夫の腕を軽くたたく美代子", "Inside the moving train by a corridor window. Happy wife on right gently pats her husband's upper arm, husband left looks out as platform lights begin to slide away. Warm three-quarter faces, slight reflections in glass.", ["MASAHARU","MIYOKO","INSIDE"], {"正治": [0.31, 0.2], "美代子": [0.53, 0.28]}),
 ("D04_shower_card", "販売機の前でシャワーカードを二枚見せる美代子", "Wife alone, pleased with herself. At chest level she displays exactly TWO overlapping small pale blue rectangular shower cards in one hand, a pocket ledger with pen in the other. Compact wall-mounted vending machine at left with a single slot and plain illuminated button, no receipt.", ["MIYOKO","INSIDE"], {"美代子": [0.44, 0.2, 1.25]}),
 ("D04b_shower", "シャワー室の前で髪をタオルでふきながら笑う美代子", "11pm, in the narrow passage outside a tiny private shower cubicle, beside its partly open frosted door with a glimpse of a handheld shower fixture and drifting steam. Cheerful waist-up portrait of Miyoko alone chuckling as she dries the crown of her damp hair with a fluffy white towel. One hand on the towel above her head, the other holds its end at chest height. Keep hands far from face. Fully dressed. Corridor window to the left.", ["Y_PAJAMAS", "INSIDE"], {"美代子": [0.42, 0.36, 1.4]}),
 ("D06_lounge", "夜景の流れるロビーで駅弁を広げる二人", "Small lounge. Oblique view down the window counter. Couple side by side in two seats facing the big window, his profile left gazing out at city lights, she happily lifts the lid from her bento beside him. Two open compartmented Japanese railway meals with rice and colorful side dishes, tea. Outerwear stowed.", ["M_CABIN","Y_CABIN","INSIDE"], {"正治": [0.25, 0.36], "美代子": [0.37, 0.39]}),
 ("E01_upstairs", "二階への急な階段で手すりにつかまる正治", "Viewed from the top of a short, narrow, steep, straight stairway to the upper deck, parallel treads and one continuous metal handrail. Husband alone gingerly climbing toward us, gripping the rail, knee bent, a wince of surprise at the effort.", ["M_CABIN","INSIDE"], {"正治": [0.42, 0.28, 1.3]}),
 ("E02_single_room", "二階の個室で大きな窓に顔を寄せる正治", "Upper deck with a low curved ceiling. View in from the doorway. Husband alone sits on the single bunk and leans toward the broad side window, enthralled profile, glasses catching pinpoints of light. Let the window and the narrowness tell the story.", ["M_CABIN","INSIDE","BERTH"], {"正治": [0.42, 0.29, 1.05]}),
 ("E03_miyoko_room", "離れた一階の個室で夫にメッセージを打つ美代子", "Separate lower deck berth, low window with platform lights at eye level. Wife alone seated at left on her bed in thin metal reading glasses. She types on a smartphone held low in both hands, a lonely little smile. Screen hidden.", ["Y_CABIN","INSIDE","BERTH"], {"美代子": [0.32, 0.39, 1.2]}),
 ("E04_cannot_sleep", "低い天井を見つめ、眠れずに毛布を引く正治", "Very late night, dim blue window light and warm bedside lamp. Only one person, nobody seated. Looking down at sleepless husband lying on his back fully awake on white pillow at left, eyes up at the low ceiling with a wry smile, one hand pulling navy blanket to chest. Glasses removed and folded on a tiny shelf. Emphasize the close wall.", ["M_CABIN","INSIDE","BERTH"], {"正治": [0.17, 0.59, 1.05]}),
 ("E04b_okayama_split", "夜明け前の岡山駅で、切り離される列車を一階の窓から見る美代子", "Okayama Station at 6:30 am. Opposite platform with a plain modern canopy on slim steel pillars, distant low hills, indigo sky turning lavender pink on the horizon, warm platform lamps. Use the train reference for rolling stock only. No red brick station building, domes or skyscrapers. Exterior view looking diagonally down a single track from the covered platform. Two matching halves of the sleeper have just uncoupled on the SAME track. Two cream rounded cab ends face each other separated by a short visible gap left of center, exposed couplers and red tail lamps on the departing left half. Right half extends out of frame at right towards viewer. Show Miyoko's curious recognizable face through the glass of a warm lit LOWER level compartment window on the near right carriage looking left along the platform. She is inside behind the glass, wearing her thin reading glasses, no other people. No signage.", ["Y_CABIN", "TRAIN"], {"美代子": [0.82, 0.61]}),
 ("E05_sunrise_window", "一階の車窓から山の朝日を写真に残す美代子", "Dawn in a lower berth. Wife alone in luminous profile on the right, facing left, no glasses, transfixed by an orange sun just cresting layered indigo mountain ridges through the large window. One hand lightly touches the glass, faintly reflected, the other holds up a black smartphone toward the view. Rose gold sky and drifting mist.", ["Y_CABIN","BERTH"], {"美代子": [0.57, 0.26, 1.3]}),
 ("E06_daisen", "朝の車窓に雪をのせた伯耆大山、夫にメッセージを打つ美代子", "Bright late autumn morning in a lower sleeper berth. A huge picture window fills the left two thirds, framing majestic Mount Daisen of Tottori seen from its rugged side, thin first snow dusting the craggy ridgeline, long fluted slopes above a sparkling winding mountain river and russet wooded banks. Wife seated at right in three-quarter profile types a message to her husband on a single black smartphone held low with both hands, hopeful smile. Screen hidden. No other people.", ["Y_CABIN", "BERTH"], {"美代子": [0.59, 0.33, 1.25]}),
 ("E07_shinjiko_window", "晩秋の朝、寝台列車の窓いっぱいに広がる宍道湖", "Passenger's view from the same sleeper, looking straight out through one large window at the panorama of Lake Shinji just before arrival. No people, no hands or phones. Only a slim rounded honey wood window surround and sill at the edges. Vast expanse of calm blue water with a long glittering path of pale sunlight, distant low hills in silvery blue haze, clear sky and wisps of cloud, a few golden reeds low in foreground. Bright late November midmorning, tranquil. No sunset colors.", [], {}),
 ("F01_izumo_arrival", "朝十時、紅葉に囲まれた出雲市駅に到着", "Sweeping low diagonal establishing view in fresh sunlight. The full length of the cream and wine sleeper glows along the track with its nose to the right of center. At left the couple seen from behind have just stepped onto the platform. Long crisp shadows, hills in the distance.", ["MASAHARU","MIYOKO","TRAIN","IZUMO"], {}),
 ("F02_masaharu_tired", "ベンチにへたり込む寝不足の正治をのぞき込む美代子", "Medium two-shot. Husband slumps limply on a wooden station bench left, pale tired face with dark circles beneath his glasses, hands hanging by knees. Wife bends from the right to look closely into his eyes with concern, hands on her own bag.", ["MASAHARU","MIYOKO","IZUMO"], {"正治": [0.32, 0.33, 1.15], "美代子": [0.48, 0.32, 1.2]}),
 ("F03_ticket_window_izumo", "離れたベンチで待つ妻と、ひとり窓口に向かう夫", "Deep perspective inside the sunlit Izumoshi station hall. Wife seated at far left foreground in profile watches her husband from behind in middle distance, walking alone toward the glazed ticket counter. A small uniformed male clerk seated beyond glass. Autumn hills outside.", ["MIYOKO","MASAHARU","CLERK","COUNTER"], {"美代子": [0.17, 0.35, 1.15], "正治": [0.58, 0.28], "駅員": [0.89, 0.4]}),
 ("F04_miyoko_finds_out", "窓口で何を聞いたのかと尋ねられ、目をそらす正治", "Tight chest-up portrait outside station ticket office. Questioning wife left tilts her head toward her husband. He stands right, tired shadows under eyes, avoiding her gaze with a forced little smile. Counter far behind out of focus. No papers.", ["MIYOKO","MASAHARU","COUNTER","AUTUMN"], {"美代子": [0.31, 0.49, 1.95], "正治": [0.61, 0.36, 2]}),
 ("F05_taxi", "玉造温泉の宿を教えてくれるタクシー運転手", "View from the back seat of a stopped right-hand-drive Japanese taxi. Driver alone in the right front seat turns his smiling face back toward his passengers, one hand remaining on steering wheel. White lace headrest covers. Through windshield, tree-lined road toward the shrine.", ["DRIVER","AUTUMN"], {"運転手": [0.64, 0.36, 1.7]}),
 ("F06_taisha_day1", "大しめ縄の下で手を合わせる二人、正治はふらふら", "Three-quarter side angle on the approach, shrine on the left. Both people at right face LEFT toward the shrine. Wife left brings her palms neatly together at chest height, whispering. Husband to her right looks dazed, unsteady and utterly sleep deprived, hands together. His cap is off, white hair visible. Show the great rope clearly.", ["MIYOKO","MASAHARU","SHRINE","AUTUMN"], {"美代子": [0.67, 0.3], "正治": [0.75, 0.24]}),
 ("G01_tamatsukuri", "紅葉の川沿いに建つ玉造温泉の宿", "Bright late afternoon establishing landscape of Tamatsukuri Onsen. A shallow sparkling river between stone banks, a small arched vermilion bridge leading to a traditional three-storey riverside ryokan with tiled roof and wooden balconies. Scarlet maple branches frame the left, distant hazy hills, empty riverside path, no people.", ["AUTUMN"], {}),
 ("G02_okami", "宿の部屋でお茶を出してくれるおかみ", "Guest point of view, welcoming inn hostess alone kneeling slightly left of center, warm smile as she sets a small ceramic cup of green tea on a lacquer saucer on the table. A second cup and small teapot on tray. Bright afternoon sunlight.", ["OKAMI","INN","AUTUMN"], {"おかみ": [0.33, 0.21, 1.5]}),
 ("G03_masaharu_sleeps", "夫が眠る夕方、美代子はひとり川音を聞きながら温泉へ", "While her husband sleeps elsewhere, show only MIYOKO alone relaxing in the ryokan hot spring. Close portrait above an opaque milky waterline at her neck, body entirely concealed by steam and water. No clothes visible, no glasses. One cupped hand skims water in front, contented smile. River beyond stone bath, late afternoon maple light.", ["Y_BATH"], {"美代子": [0.38, 0.41, 2.35]}),
 ("G04_next_morning", "元気を取り戻した正治が川を見て、もう一泊を提案", "Clear morning. Rested husband left stands in profile gazing out of the open shoji toward the river, quietly determined, healthy pink cheeks again. Wife at right seated near window chuckles at his change of heart. Both in inn yukata.", ["M_INN","Y_INN","INN"], {"正治": [0.37, 0.15], "美代子": [0.78, 0.42]}),
 ("G04b_breakfast", "旅館の朝、しじみの味噌汁を両手で包む正治と笑う美代子、お盆を置くおかみ", "Morning, medium shot around the low breakfast table. Rested husband at left cups a steaming lacquer bowl of miso soup in both hands and sighs happily, eyes closed in relief. Wife in the middle laughs warmly looking at him. On right the smiling hostess kneels setting down a second breakfast tray for the wife. In its center clearly show a bowl of cloudy golden miso broth with small open black shijimi clam shells and scallion, surrounded by rice and a few small side dishes. Autumn light from the garden.", ["M_INN", "Y_INN", "OKAMI", "INN"], {"正治": [0.21, 0.32], "美代子": [0.47, 0.4], "おかみ": [0.74, 0.43]}),
 ("G05_phone_booking", "電話で航空券の値段を聞く美代子と、がっくりする正治", "Morning two-shot at low table. Wife right holds a single smartphone by its edges to her ear and looks sideways at husband, eyes wide at the fare. Fingers only on phone, palm away from cheek. Husband left droops in dismay, round glasses slipped down his nose. Small open pocket ledger and pen.", ["M_INN","Y_INN","INN"], {"正治": [0.36, 0.41, 1.35], "美代子": [0.71, 0.38, 1.5]}),
 ("H01_izumo_taisha", "体調が戻り、二人でゆっくり参拝する出雲大社", "Wide symmetrical architectural view across the forecourt on their second visit. Couple small at lower center seen from behind standing quietly together in prayer, his tan flat cap held down at his side. Give the impressive twisted sacred rope, timber hall and autumn trees full scale and breathing room.", ["MASAHARU","MIYOKO","SHRINE","AUTUMN"], {}),
 ("H01b_inasa", "稲佐の浜で先生の顔に戻る正治と笑う美代子", "Brilliant late November midday at Inasa beach. At the waterline husband left speaks with a geography teacher's enthusiasm, wife beside him laughs affectionately, scarf stirred by sea breeze. Beyond them on right the single tall rugged Benten rock rising directly from wet sand with one tiny wooden shrine and a tuft of pine on top. Turquoise Sea of Japan, white foam, open sky.", ["MASAHARU","MIYOKO"], {"正治": [0.21, 0.17], "美代子": [0.35, 0.22]}),
 ("H02_soba", "割子そばの一段目を持ち上げ、食べ方を楽しむ美代子", "Wife alone by a sunlit soba shop window, smiling down at Izumo warigo soba. Slightly elevated close view. Exactly THREE matching shallow, round cylindrical lacquer bowls, black exteriors with fine red rims and red interiors. Two stacked neatly on the tray, the third lifted level in her hands above them, filled with gray-brown buckwheat noodles. Small ceramic sauce pitcher and condiments beside stack. Red maples beyond.", ["MIYOKO"], {"美代子": [0.35, 0.25, 1.65]}),
 ("H02b_zenzai", "参道の店で紅白の餅が入ったぜんざいに目を輝かせる美代子と正治", "Intimate medium close-up of the couple side by side at a wooden table inside an Izumo shrine approach sweet shop. At left Miyoko looks down with sparkling open eyes and delight, cradling ONE steaming black lacquer bowl in both hands. Show contents clearly from above: glossy dark red azuki bean soup with exactly two round rice cakes, one pink and one pure white, floating side by side. At right Masaharu smiles tenderly at her. Scarlet maple leaves outside the lattice window. No noodles.", ["MIYOKO", "MASAHARU", "AUTUMN"], {"美代子": [0.32, 0.4, 1.45], "正治": [0.53, 0.3, 1.4]}),
 ("H03_shinjiko_sunset", "宍道湖の夕日と一そうの小舟を眺める夫婦", "Quiet cinematic panorama at Lake Shinji in late November. The couple shoulder to shoulder at far left in warm rim-lit three-quarter rear profile, peaceful eyes toward a brilliant low amber sun. Exactly one small fishing skiff crossing its long gold reflection. Distant hills in violet haze, open apricot sky fading to blue. Clear faces in warm reflected light.", ["MASAHARU","MIYOKO"], {"正治": [0.15, 0.18], "美代子": [0.24, 0.24]}),
 ("J01_airport", "翌日の昼、出雲の空港から帰りの飛行機へ", "Bright midday at small Izumo airport. Rear view of couple at left, walking to gate past tall terminal windows. Wife carries two blank boarding passes. On apron a single plain white twin-engine domestic passenger jet with blue tail, no markings, low hills with autumn foliage beyond. Strong sunlight and reflections.", ["MASAHARU","MIYOKO"], {"正治": [0.21, 0.22], "美代子": [0.33, 0.27]}),
 ("J02_plane_window", "飛行機の窓の下に線路を探す正治と美代子", "Intimate side view across a pair of navy seats inside a domestic passenger jet. Wife in foreground left gazes at husband next to the window. Husband at center leans forward pensively to look down through one oval window on right at sunlit cloud patches above mountains far below. Same travel outfits, bags stowed.", ["MIYOKO","MASAHARU"], {"美代子": [0.21, 0.32, 1.5], "正治": [0.59, 0.33, 1.35]}),
 ("K01_living_room_night", "夜のテーブルに旅の順で並ぶ七枚", "Straight overhead still life of table only, wood grain covering the entire frame. The key clue is a centered horizontal row of exactly SEVEN distinct paper slips. Six separate narrow vertical white receipts side by side with the seventh pale yellow memo at far right. A closed blue notebook and pencil below them, calculator at bottom left, two teacups at top left. No hands or people, no additional loose paper.", ["HOME","NIGHT","BILLS"], {}),
 ("K02_miyoko_points", "一枚目の行きの寝台から順に金額を確かめる美代子", "High oblique view of wife alone leaning over the table with a focused accountant's gaze. Her index finger indicates the first white receipt on the left of the row of six white slips and one yellow memo. A ballpoint lies across the open account book at her elbow.", ["Y_READ","HOME","NIGHT","BILLS"], {"美代子": [0.33, 0.38, 1.2]}),
 ("K02b_two_columns", "帳面に線を引き二列に分ける美代子と腕を組んでうなずく正治", "Slightly high angle over the table, intimate medium shot. At right the wife leans forward writing in her open blue ledger with a blue ballpoint. A single straight vertical blue ink line down the middle of one wide ruled page divides two columns: a few tiny blue dashes on the left, more dashes in the right column, no actual writing. At left her husband folds his arms across his chest, head tilted down thoughtfully nodding. A few blank slips at the edge of the shot, two blue cups of tea.", ["M_HOME", "Y_READ", "HOME", "NIGHT"], {"正治": [0.28, 0.37, 1.3], "美代子": [0.64, 0.5, 1.35]}),
 ("K03_missing_receipt", "帰りの一枚を問われ、観念して頭をかく正治", "Revelation, intimate face-to-face two-shot. Right, wife peers over reading glasses directly at husband, questioning head tilt, holding one slip low. Left, he finally meets her eyes and sheepishly scratches the back of his head with one hand, admitting the secret. Low blurred table edge.", ["M_HOME","Y_READ","HOME","NIGHT"], {"正治": [0.31, 0.39, 1.5], "美代子": [0.65, 0.44, 1.55]}),
 ("K04_answer", "窓口で帰りの寝台が取れなかった、あの日の答え", "Flashback to the second morning at the ticket office. The reason is clear now. Clerk right gives a regretful apologetic bow behind glass. Husband left looks down crestfallen at a conspicuously empty pale blue ticket tray between them, shoulders dropped. No money or tickets anywhere.", ["MASAHARU","CLERK","COUNTER"], {"正治": [0.31, 0.22], "駅員": [0.63, 0.39]}),
 ("K05_masaharu_sorry", "頭を下げる正治、夕日を思い出して許す美代子", "Medium side view. Husband left bows deeply in sincere apology at the table, both hands resting flat on the tabletop. Wife right gives him a forgiving, slightly amused smile over her reading glasses, cupping her blue teacup in both hands. A single row of six white slips and one yellow memo, no extra paper stacks.", ["M_HOME","Y_READ","HOME","NIGHT"], {"正治": [0.31, 0.46], "美代子": [0.7, 0.38, 1.1]}),
 ("L01_photo", "見逃した朝日の写真を夫に見せる美代子", "Intimate two-shot from slightly behind his shoulder. On right the wife smiles warmly, turning a single black smartphone toward her husband on left. He leans in curious. A golden sunrise above indigo mountain ridges visible on screen with no interface. Tea on the table.", ["M_HOME","Y_HOME","HOME","NIGHT"], {"正治": [0.31, 0.43, 1.75], "美代子": [0.64, 0.43, 1.6]}),
 ("L02_photo_closeup", "スマホいっぱいの山の朝日と、窓にかすかに映る美代子の手", "Extreme close-up. A single upright portrait-format black smartphone fills the central foreground, held by lavender cuffed hand. Its full screen shows the dawn photo, vivid orange sun rising over deep indigo mountain ridges, faint ghost reflection of fingertips on train glass at one edge. No interface. At left edge husband's recognizable bespectacled profile smiles ruefully as he peers in, warm reflections in his glasses. Wife off camera.", ["M_HOME","HOME","NIGHT"], {"正治": [0.16, 0.37, 2.8]}),
 ("L02b_photobook", "教え子からの写真集の表紙をなでる正治と、いたずらっぽく笑う美代子", "Tender medium two-shot by the bookshelves. Husband on left, touched and bashful, looks down and strokes the glossy front cover of a single CLOSED hardcover photography book just taken off the shelf. He holds the book tilted toward the viewer against his chest, fingertips resting lightly near the bottom of the cover. The whole cover is an unmistakable full-bleed photograph of the cream and red sleeper train on tracks, absolutely NO title or letters. Train appears only in the book photo. Wife beside him right gives him a mischievous teasing grin. Hands away from cheeks. Unmarked book spines.", ["M_HOME", "Y_HOME", "HOME", "NIGHT", "TRAIN"], {"正治": [0.3, 0.32, 1.35], "美代子": [0.54, 0.36, 1.3]}),
 ("L03_next_plan", "次の旅は二人で相談し、新しいノートに書き込む", "Warm medium portrait of the couple shoulder to shoulder, leaning over a fresh open green notebook. Husband left indicates a fresh line, smiling at his wife. Wife right in thin reading glasses writes with a blue ballpoint, amused, making plans together. Faint ruling only. No loose bills.", ["M_HOME","Y_READ","HOME","NIGHT"], {"正治": [0.33, 0.4, 1.45], "美代子": [0.59, 0.47, 1.45]}),
 ("L04_together", "二人の筆跡が並ぶ新しいノートと二つの湯のみ", "Closing shot, low still life across the tabletop. An open fresh forest green notebook in sharp foreground with two parallel lines of tiny abstract blue and graphite dashes, no legible writing, two distinct pens laid side by side across lower page. Two matching blue teacups beyond, steam curls in pendant light. Soft focus behind, couple seated close together exchanging happy smiles.", ["M_HOME","Y_READ","HOME","NIGHT"], {"正治": [0.36, 0.29, 1.2], "美代子": [0.56, 0.34, 1.2]}),
 ("THUMB_main", "サムネ用、出雲市駅で空のきっぷ入れに青ざめる正治とレシートを持つ美代子", "High-impact bright late autumn daytime thumbnail. On platform with the parked cream and red sleeper recognizable at left, open pale sky in upper left quadrant for a future balloon. Keep at least the top 18 percent clear sky above even the cap, bottom 25 percent simple low contrast clothing. Large chest-up couple in middle band. Husband near center stares down into an EMPTY open brown ticket wallet held just below his chin. Devastated, inner eyebrows raised and outer ends drooping, small open mouth, one bead of cold sweat on temple, dry eyes, absolutely NO tears. Very faint translucent pale cyan shading ONLY along top of forehead under cap. Rest of face entirely warm peach. Wife at right looks exasperated at him, one brow raised, holding a fan of blank white receipts at collarbone height, both hands well away from face. No balloon or symbols.", ["MASAHARU","MIYOKO","TRAIN","IZUMO"], {"正治": [0.44, 0.46, 1.5], "美代子": [0.69, 0.47, 1.45]}),
]

# 公開動画のコマから復元した絵に合わせた顔の中心
POS = {
    "E04_cannot_sleep": {"正治": [0.15, 0.56, 1.05]},
    "E04b_okayama_split": {"美代子": [0.84, 0.60]},
    "F03_ticket_window_izumo": {"駅員": [0.92, 0.39]},
    "H01b_inasa": {"正治": [0.19, 0.16], "美代子": [0.34, 0.21]},
    "H03_shinjiko_sunset": {"正治": [0.13, 0.17], "美代子": [0.23, 0.22]},
    "J01_airport": {"正治": [0.20, 0.20], "美代子": [0.32, 0.26]},
}


def references(iid, uses):
    refs = []
    for key in uses:
        if key in SHEETS:
            refs.append("CHAR_" + key)
        elif key.startswith("M_"):
            refs.append("CHAR_MASAHARU")
        elif key.startswith("Y_"):
            refs.append("CHAR_MIYOKO")
    if "HOME" in uses and iid not in ("A02_living_room", "A01_receipts", "L02_photo_closeup", "L04_together"):
        refs.append("A02_living_room")
    if "TRAIN" in uses and iid != "D01_tokyo_station":
        refs.append("D01_tokyo_station")
    extra = {
        "B02b_retire_day": ["B01b_classroom"],
        "D02b_platform_people": ["D02_sunrise_train"],
        "D04b_shower": ["D04_shower_card"],
        "E04b_okayama_split": ["E03_miyoko_room"],
        "E06_daisen": ["E05_sunrise_window"],
        "E07_shinjiko_window": ["E05_sunrise_window"],
        "G04b_breakfast": ["G04_next_morning", "G02_okami"],
        "H02b_zenzai": ["H02_soba"],
        "K02b_two_columns": ["K02_miyoko_points"],
        "B01b_classroom": ["B01_masaharu_teacher"],
        "C03_ten_oclock": ["C01_ticket_window", "C02_clerk"],
        "C04_return_next_day": ["C01_ticket_window"],
        "D04_shower_card": ["D05_departure"],
        "D06_lounge": ["E02_single_room"],
        "E01_upstairs": ["E02_single_room"],
        "E03_miyoko_room": ["E02_single_room"],
        "E04_cannot_sleep": ["E02_single_room"],
        "F02_masaharu_tired": ["F01_izumo_arrival"],
        "F04_miyoko_finds_out": ["F03_ticket_window_izumo"],
        "G04_next_morning": ["G02_okami"],
        "G05_phone_booking": ["G04_next_morning"],
        "H01_izumo_taisha": ["F06_taisha_day1"],
        "K04_answer": ["C01_ticket_window", "C02_clerk"],
        "L02_photo_closeup": ["L01_photo", "E05_sunrise_window"],
        "L04_together": ["L03_next_plan"],
    }
    if iid in ("B01b_classroom", "L02_photo_closeup", "L04_together"):
        return extra[iid]
    return list(dict.fromkeys(refs + extra.get(iid, [])))

def main():
    with open(os.path.join(HERE, "script.txt"), encoding="utf-8") as f:
        ids = [line[1:].strip() for line in f if line.startswith("@")]
    if len(ids) != 63 or len(set(ids)) != 63 or [row[0] for row in IMAGES] != ids + ["THUMB_main"]:
        raise ValueError("台本の63場面とサムネイルの順番を確認してください")
    pos = {i[0]: {**i[4], **POS.get(i[0], {})} for i in IMAGES}
    with open(os.path.join(HERE, "images.json"), "w", encoding="utf-8") as f:
        json.dump(pos, f, ensure_ascii=False, indent=1)

    L = ["# 第10話「帰りの寝台券が、ない」 絵のプロンプト（Imagegen 用）", "",
         "## 作り方", "",
         "1. 第9話の画風を参考に、正治と美代子の基準画を作ります。",
         "2. 居間はA02、寝台特急はD01を先に作ります。基準画で顔を、各場面の参照画で場所や服をそろえます。季節と登場人物は場面ごとの指定に合わせます。",
         "3. 右上は縦字幕のために空け、絵の中に文字や吹き出しを入れません。",
         "4. すべて1920×1080のPNGで、第10話の `images/<ID>.png` に保存します。", "",
         "## 共通の画風（各場面の末尾に含みます）", "", "```", STYLE, "```", "",
         "## 人物の基準画", ""]
    for k, spec in SHEETS.items():
        ja, en = CHARS[k]
        L += [f"### CHAR_{k}：{ja}", "", "```",
              f"{spec} {en} {SHEET_STYLE}", "```", ""]
    L += [f"## 場面の絵（{len(IMAGES)}枚。最後の1枚はサムネ用）", ""]
    for n, (iid, ja, en, uses, _) in enumerate(IMAGES, 1):
        unknown = set(uses) - CHARS.keys() - SETS.keys()
        if unknown:
            raise ValueError(f"{iid} の人物・場所を確認してください {unknown}")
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
