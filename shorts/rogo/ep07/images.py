"""第7話（ジパング倶楽部・2組の夫婦）の絵のリスト。prompts.md と images.json を書き出す。"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

STYLE = ("Japanese seinen manga style digital illustration, clean confident black ink outlines, "
         "warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, "
         "natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) "
         "because vertical captions will be placed there. No text, no letters, no logos, no speech bubbles, no captions, no watermark.")

CHARS = {
    "TOMOKO": ("中川朋子（65）妹・主人公", "TOMOKO: Japanese woman aged 65, short and plump, energetic, permed short dark-brown hair with some gray, round cheerful face, small reading glasses on a beaded chain. "
               "Outfit: mustard cardigan over a striped blouse, navy trousers, a big floral tote bag with a coupon pouch. Lively, quick expressions."),
    "NOBORU": ("中川昇（67）妹の夫", "NOBORU: Japanese man aged 67, tall and thin, slightly stooped, thinning white hair, long gentle face, sleepy kind eyes, no glasses (reading glasses only when reading). "
               "Outfit: beige windbreaker over a checked shirt, gray slacks, a cap. Slow and easygoing."),
    "SHIZUE": ("大川静江（70）姉", "SHIZUE: Japanese woman aged 70, slim and upright, silver hair in a neat low bun, calm intelligent face, thin silver glasses, resembles her younger sister TOMOKO a little. "
               "Outfit: soft blue-gray knit, long navy skirt, a light scarf; at home a simple apron."),
    "OSAMU": ("大川修（73）姉の夫", "OSAMU: Japanese man aged 73, short and sturdy, round bald head with white side hair, thick white eyebrows, big warm smile, sun-tanned. "
              "Outfit: olive fishing-style vest over a white polo shirt, khaki trousers, a canvas shoulder bag with a well-used notebook."),
}
SET_HOME = ("THE SISTERS' HOME: a warm old Japanese house kitchen with a wooden dining table, a living room with a kotatsu and a TV.")
SETS = {"HOME": SET_HOME}
CLERK = "a young male station clerk in a navy uniform (no logo)"

IMAGES = [
 ('A01_two_notebooks', '台所のテーブルに並んだ2冊の家計簿と、2枚の会員手帳（字は読めなくてよい）', "Close-up on a wooden kitchen table on New Year's Eve: two open household account books side by side, one page crowded with many entries and red marks, the other with only a few neat lines; two small plain rail membership booklets (no text), a calculator, two cups of green tea, a bowl of mandarin oranges. Warm evening light.", ['HOME'], {}),
 ('A02_sisters_kitchen', '大みそかの台所で2冊の家計簿を並べる妹の朋子と姉の静江', "New Year's Eve night in THE SISTERS' HOME kitchen: TOMOKO (left) and SHIZUE (right) sit at the table comparing two account books; SHIZUE pours tea calmly.", ['TOMOKO', 'SHIZUE', 'HOME'], {'朋子': [0.33, 0.33], '静江': [0.66, 0.3]}),
 ('A03_tomoko_shock', '家計簿をのぞきこんで目を丸くする朋子（アップ）', 'Close-up: TOMOKO leans forward over the account book, eyes wide in shock behind her reading glasses, mouth open.', ['TOMOKO', 'HOME'], {'朋子': [0.45, 0.36, 1.8]}),
 ('A04_two_cards', '2組の手にある同じ会員手帳（字は読めなくてよい）', 'Close-up of two pairs of elderly hands, one pair in a mustard cardigan sleeve and one in a blue-gray knit sleeve, each holding the same small plain dark-red rail membership booklet (no text) over a table with a train timetable.', [], {}),
 ('A05_husbands_tv', '居間で紅白を見る2人の夫（昇は腰に湿布）', "The living room on New Year's Eve: NOBORU (left) sits stiffly at the kotatsu with a pain-relief patch visible on his lower back, wincing; OSAMU (right) relaxes with a smile, both watching a TV showing a colorful music show (no text).", ['NOBORU', 'OSAMU', 'HOME'], {'昇': [0.33, 0.36], '修': [0.66, 0.36]}),
 ('B01_supermarket', 'スーパーのレジで笑顔の朋子（若いころ）、特売のチラシ', 'Flashback: TOMOKO (around 50) as a cashier at a busy town supermarket register, cheerful, a stack of sale flyers beside her (no readable text), price tags as shapes only.', ['TOMOKO'], {'朋子': [0.45, 0.3]}),
 ('B02_noboru', '庭の盆栽に水をやる昇（ラジオつき）', 'A small garden of a modest house: NOBORU waters bonsai trees slowly with a watering can, a small radio on the porch, peaceful spring morning.', ['NOBORU'], {'昇': [0.45, 0.3]}),
 ('B03_join_form', 'パンフレットを広げる朋子と、老眼鏡をずらす昇', 'At the dining table at home: TOMOKO (right) spreads a rail discount pamphlet (no readable text) with sparkling eyes; NOBORU (left) slides down his reading glasses to look.', ['TOMOKO', 'NOBORU'], {'昇': [0.33, 0.33], '朋子': [0.66, 0.33]}),
 ('B04_calendar_marks', 'カレンダーに赤い丸をつけていく朋子と、不安そうな昇', 'Night: TOMOKO happily draws many red circles on a wall calendar (no readable numbers); NOBORU behind her looks at it uneasily.', ['TOMOKO', 'NOBORU'], {'朋子': [0.4, 0.33], '昇': [0.72, 0.3]}),
 ('C01_shizue_house', 'となり町の静江の家（庭と縁側）で、お茶を飲む静江と修', 'A neat old house in the next town in spring: SHIZUE (right) and OSAMU (left) sit on the engawa veranda with tea, a small vegetable garden in front.', ['SHIZUE', 'OSAMU'], {'修': [0.35, 0.35], '静江': [0.65, 0.33]}),
 ('C02_shizue_rule', '台所の壁の小さな紙を見上げる修と静江（紙の字は読めなくてよい）', "In THE SISTERS' HOME style kitchen of SHIZUE: a small handwritten paper (no readable text) taped on the wall; OSAMU and SHIZUE stand looking at it, smiling.", ['SHIZUE', 'OSAMU'], {'修': [0.38, 0.33], '静江': [0.62, 0.33]}),
 ('C03_rule_card', '地図帳を開く修と、迷わず指さす静江', "At SHIZUE's table: OSAMU (left) opens a big road atlas of Japan; SHIZUE (right) points without hesitation to the far south (Kagoshima), smiling.", ['SHIZUE', 'OSAMU'], {'修': [0.33, 0.35], '静江': [0.66, 0.33]}),
 ('C04_plan_two_months', '宿の本と古い大学ノートを並べて計画を立てる2人', 'SHIZUE and OSAMU plan a trip at their table: a thick inn guidebook, a stack of six worn college notebooks, a calendar two months ahead, calm and happy.', ['SHIZUE', 'OSAMU'], {'修': [0.35, 0.35], '静江': [0.65, 0.33]}),
 ('D01_window_tomoko', '駅の窓口に並ぶ朋子と昇', 'A station ticket office in April: TOMOKO (front) eagerly waits in line holding a membership booklet; NOBORU stands behind her, relaxed.', ['TOMOKO', 'NOBORU'], {'朋子': [0.4, 0.33], '昇': [0.68, 0.3]}),
 ('D02_clerk_explain', '窓口で申し訳なさそうに説明する駅員と、目を丸くする朋子', 'At the ticket counter: a young male station clerk in a navy uniform (no logo) (right) explains apologetically; TOMOKO (left) stares at the pamphlet wide-eyed.', ['TOMOKO'], {'朋子': [0.33, 0.33], '駅員': [0.7, 0.3]}),
 ('D03_tomoko_plan', '昇の腕をつかんで張りきる朋子と、目をぱちくりさせる昇', "In front of the ticket counter: TOMOKO grabs NOBORU's arm, determined and excited; NOBORU blinks in confusion.", ['TOMOKO', 'NOBORU'], {'朋子': [0.38, 0.33], '昇': [0.65, 0.3]}),
 ('D04_short_trips', '3つの町の小さな旅（温泉・お城・港）を1枚に（コラージュ風）', 'A cheerful three-panel style composition in one image: TOMOKO and NOBORU at a small hot-spring town, in front of a small castle, and at a fishing port, all in spring, TOMOKO energetic and NOBORU a bit tired.', ['TOMOKO', 'NOBORU'], {}),
 ('D05_noboru_tired', '旅館で浴衣の昇が腰をさすり、朋子がうれしそうに手帳を見る', 'A small inn room: NOBORU (left) in yukata rubs his lower back; TOMOKO (right) happily checks her membership booklet and notebook, many souvenir bags piled in the corner.', ['TOMOKO', 'NOBORU'], {'昇': [0.33, 0.36], '朋子': [0.66, 0.33]}),
 ('D06_kagoshima', '桜島が見える鹿児島の海辺を歩く静江と修', 'A bright early-June day in Kagoshima: Sakurajima volcano across blue water, palm trees; SHIZUE and OSAMU walk along the bay, smiling.', ['SHIZUE', 'OSAMU'], {'修': [0.38, 0.4], '静江': [0.58, 0.4]}),
 ('D07_ibusuki', '砂むし温泉で首だけ出して話す修と静江', 'Ibusuki sand bath on the beach: OSAMU and SHIZUE lie buried in warm black sand up to their necks wearing yukata hoods, chatting happily, the sea behind.', ['SHIZUE', 'OSAMU'], {'修': [0.38, 0.45], '静江': [0.62, 0.45]}),
 ('D08_inn_dinner', '鹿児島の宿の主人に晩ご飯に呼ばれる2人', 'A homely inn dining room in Kagoshima: a jolly innkeeper in his 60s (left, sun-tanned, headband) pours shochu; OSAMU and SHIZUE (right) laugh at a table full of local dishes.', ['SHIZUE', 'OSAMU'], {'宿の主人': [0.25, 0.3], '修': [0.58, 0.35], '静江': [0.8, 0.35]}),
 ('E01_gw_window', '窓口で会員手帳を出して張りきる朋子', 'At the ticket counter in late April: TOMOKO confidently presents her membership booklet, full of energy; NOBORU waits behind.', ['TOMOKO', 'NOBORU'], {'朋子': [0.4, 0.33], '昇': [0.72, 0.3]}),
 ('E02_clerk_sorry', '頭を下げる駅員と、手帳を持ったまま固まる朋子', 'At the counter: a young male station clerk in a navy uniform (no logo) (right) bows deeply in apology; TOMOKO (left) freezes holding her booklet.', ['TOMOKO'], {'朋子': [0.33, 0.33], '駅員': [0.7, 0.33]}),
 ('E03_full_price', 'ふつうの値段のきっぷを見てがっかりする朋子と昇', 'At the station: TOMOKO looks at two expensive regular tickets in her hand, disappointed; NOBORU sighs beside her.', ['TOMOKO', 'NOBORU'], {'朋子': [0.38, 0.33], '昇': [0.65, 0.3]}),
 ('E04_crowd_kanazawa', '連休の人ごみの兼六園で背のびする昇と苦笑いの朋子', 'Kenrokuen garden in Kanazawa during Golden Week, extremely crowded with tourists: NOBORU (left) stands on tiptoe to see over heads; TOMOKO (right) smiles wryly.', ['TOMOKO', 'NOBORU'], {'昇': [0.35, 0.28], '朋子': [0.62, 0.38]}),
 ('E05_shizue_garden', '連休に家の庭でトマトの苗を植える静江と修', "Golden Week at SHIZUE's house: SHIZUE (left) plants tomato seedlings with soil on her hands; OSAMU (right) waters them, both relaxed and smiling, quiet sunny garden.", ['SHIZUE', 'OSAMU'], {'静江': [0.35, 0.38], '修': [0.65, 0.35]}),
 ('F01_nozomi_platform', '夏の新幹線ホームで速い新幹線を待つ朋子と昇', 'A summer bullet train platform: a sleek white-and-blue bullet train (no logos) arriving; TOMOKO excited with a fan, NOBORU wiping sweat.', ['TOMOKO', 'NOBORU'], {'朋子': [0.4, 0.35], '昇': [0.65, 0.32]}),
 ('F02_ticket_check', 'きっぷを見くらべて首をかしげる朋子と、窓の外を見る昇', 'Inside the bullet train: TOMOKO (left) compares two tickets, puzzled and annoyed; NOBORU (right, window seat) gazes calmly out of the window.', ['TOMOKO', 'NOBORU'], {'朋子': [0.35, 0.35], '昇': [0.66, 0.33]}),
 ('F03_hikari_bento', 'ひかりの車内で駅弁を広げる修と静江', 'Inside a slower bullet train: OSAMU (left) opens a colorful ekiben lunch box with delight; SHIZUE (right) smiles, holding tea, relaxed.', ['SHIZUE', 'OSAMU'], {'修': [0.35, 0.35], '静江': [0.66, 0.33]}),
 ('F04_obon_house', 'お盆の田舎の実家で、スイカを切る静江と得意げな朋子', 'Obon at an old countryside family house: SHIZUE (right) stops cutting a watermelon; TOMOKO (left) speaks proudly; lanterns and a family altar in the background (no text).', ['TOMOKO', 'SHIZUE'], {'朋子': [0.35, 0.35], '静江': [0.66, 0.33]}),
 ('F05_osamu_story', '縁側でうちわをあおぎながら話す修と、目を丸くする朋子', 'On the engawa at the countryside house in summer: OSAMU (left) fans himself with an uchiwa and tells a story with a wry smile; TOMOKO (right) looks surprised; SHIZUE laughs in the back.', ['OSAMU', 'TOMOKO', 'SHIZUE'], {'修': [0.3, 0.35], '朋子': [0.62, 0.36], '静江': [0.82, 0.3]}),
 ('G01_tomoko_flyer', '駅のポスターの前で目を輝かせる朋子と、疲れ顔の昇', 'A station concourse in September: TOMOKO points eagerly at a poster of an autumn hot spring (no text); NOBORU looks tired.', ['TOMOKO', 'NOBORU'], {'朋子': [0.4, 0.33], '昇': [0.68, 0.33]}),
 ('G02_short_ticket', '窓口で説明する駅員と、パンフレットをめくる朋子', 'At the counter: a young male station clerk in a navy uniform (no logo) (right) explains politely; TOMOKO (left) is already flipping through a pamphlet for a farther destination; NOBORU blinks behind her.', ['TOMOKO', 'NOBORU'], {'朋子': [0.3, 0.35], '昇': [0.48, 0.3], '駅員': [0.75, 0.3]}),
 ('G02b_far_onsen', '山の温泉宿の帳場で請求書を見てぼそっとつぶやく昇と、目をそらす朋子', 'At the front desk of a mountain hot-spring inn in autumn foliage season: NOBORU (left) stares at a bill (no readable text); TOMOKO (right) looks away awkwardly.', ['TOMOKO', 'NOBORU'], {'昇': [0.35, 0.33], '朋子': [0.66, 0.35]}),
 ('G03_souvenirs', 'おみやげの紙袋を両手にさげて歩く昇', 'A station street: NOBORU walks unsteadily carrying many souvenir paper bags in both hands; TOMOKO ahead with her notebook full of marks.', ['TOMOKO', 'NOBORU'], {'昇': [0.4, 0.33], '朋子': [0.68, 0.33]}),
 ('G04_back_pain', '旅館の布団から起き上がれない昇と、心配そうな朋子', 'Morning in an inn room: NOBORU lies in futon unable to get up, grimacing with back pain; TOMOKO kneels beside him holding her notebook, worried.', ['TOMOKO', 'NOBORU'], {'昇': [0.35, 0.45], '朋子': [0.65, 0.33]}),
 ('G05_noboru_honne', '天井を見たまま静かに話す昇（アップ）', 'Close-up of NOBORU lying on the futon looking up at the ceiling, speaking quietly, a gentle sad smile.', ['NOBORU'], {'昇': [0.5, 0.4, 1.8]}),
 ('G06_tomoko_quiet', '手帳を持ったまま黙る朋子（アップ）', 'Close-up of TOMOKO sitting silently, holding her notebook, eyes lowered, thinking hard.', ['TOMOKO'], {'朋子': [0.48, 0.35, 1.8]}),
 ('G07_aomori_apples', '青森のりんご畑でりんごをもぐ静江と修', 'An apple orchard in Aomori in autumn, red apples, Mount Iwaki in the distance: SHIZUE picks an apple happily; OSAMU holds a basket, smiling.', ['SHIZUE', 'OSAMU'], {'静江': [0.38, 0.35], '修': [0.63, 0.35]}),
 ('H01_kitchen_again', '大みそかの台所で家計簿をはさんで話す姉妹', "New Year's Eve kitchen again: SHIZUE (right) gently offers tea; TOMOKO (left) answers in a small voice over the account books.", ['TOMOKO', 'SHIZUE', 'HOME'], {'朋子': [0.33, 0.36], '静江': [0.66, 0.33]}),
 ('H02_compare', '2冊の家計簿のアップ（片方は書きこみだらけ）', 'Close-up of the two account books side by side: the left one crowded with many small entries, red circles and receipts sticking out; the right one with only three neat entries and a pressed autumn leaf. No readable text.', ['HOME'], {}),
 ('H03_sisters_talk', '湯のみを両手で持ってしょんぼりする朋子と、やさしく笑う静江', 'At the kitchen table: TOMOKO (left) holds a teacup with both hands, downcast; SHIZUE (right) smiles kindly and speaks.', ['TOMOKO', 'SHIZUE', 'HOME'], {'朋子': [0.35, 0.36], '静江': [0.66, 0.33]}),
 ('J01_husbands', '年越しそばを食べる修と、腰をさすって苦笑いの昇', 'The living room: OSAMU (right) slurps toshikoshi soba happily; NOBORU (left) rubs his back with a wry smile, bowls of soba on the kotatsu.', ['NOBORU', 'OSAMU', 'HOME'], {'昇': [0.33, 0.36], '修': [0.66, 0.35]}),
 ('J02_map_four', 'こたつに日本地図を広げる4人', 'January 2nd: the four of them around a kotatsu with a big map of Japan spread out; OSAMU gestures to TOMOKO; TOMOKO looks at the map thoughtfully; NOBORU and SHIZUE watch warmly.', ['TOMOKO', 'NOBORU', 'SHIZUE', 'OSAMU', 'HOME'], {'昇': [0.18, 0.36], '朋子': [0.4, 0.38], '静江': [0.62, 0.36], '修': [0.83, 0.36]}),
 ('J03_new_calendar', '新しいカレンダーに赤い丸を1つだけつける朋子と、笑う昇', 'TOMOKO draws a single red circle on a brand-new calendar (no readable numbers), smiling; NOBORU laughs beside her.', ['TOMOKO', 'NOBORU', 'HOME'], {'朋子': [0.4, 0.33], '昇': [0.68, 0.3]}),
 ('K01_kochi_market', '高知の日曜市をゆっくり歩く4人', 'The Sunday street market in Kochi in May: rows of stalls with vegetables and fruits under white tents, palm trees; the four of them strolling slowly and happily.', ['TOMOKO', 'NOBORU', 'SHIZUE', 'OSAMU'], {'朋子': [0.3, 0.4], '昇': [0.45, 0.36], '静江': [0.62, 0.4], '修': [0.78, 0.4]}),
 ('K02_noboru_relaxed', 'かつおのたたきを食べてうれしそうな昇と、驚く朋子', 'An open-air market food stall: NOBORU (left) happily eats katsuo tataki, relaxed; TOMOKO (right) looks at him a little surprised and moved.', ['TOMOKO', 'NOBORU'], {'昇': [0.35, 0.33], '朋子': [0.66, 0.35]}),
 ('K03_tomoko_notebook', '帰りの列車で新しいノートを開く朋子と、眠る昇', 'Inside a limited express train, evening light: TOMOKO (right) opens a new notebook and writes one line, smiling softly; NOBORU sleeps peacefully on her shoulder.', ['TOMOKO', 'NOBORU'], {'昇': [0.35, 0.4], '朋子': [0.62, 0.35]}),
 ('J04_final_wide', '夕暮れの川べり（高知）を歩く4人（遠景）', 'Wide shot at dusk: a calm river in Kochi with a stone bridge and warm sky; four small figures walking side by side.', [], {}),
 ('THUMB_main', 'サムネ用：家計簿を見て驚く朋子と、腰をさする昇（明るい駅のホーム）', "Japanese manga style YouTube thumbnail illustration, bold outlines, vivid saturated colors, bright spring daylight, clear blue sky. Background, large and clearly visible: a bright station platform with a sleek bullet train (no logos) and cherry blossoms. Foreground, chest up and large: TOMOKO (left-center) holding an open account book crowded with entries and a membership booklet, in total shock, eyes wide behind reading glasses, mouth open, a subtle pale light-blue tint with a few thin vertical lines only on her upper forehead, highly transparent so her natural skin tone shows through (do not cover the eyes or cheeks), cold sweat drops. NOBORU (right) carrying many souvenir bags and rubbing his lower back with a tired wry smile. Leave the top 18% and bottom 25% less busy, and empty space beside TOMOKO's head for a speech bubble.", ['TOMOKO', 'NOBORU'], {}),
]

POS = {}

def main():
    pos = {i[0]: {**i[4], **POS.get(i[0], {})} for i in IMAGES}
    json.dump(pos, open(os.path.join(HERE, "images.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    L = ["# 第7話（ジパング倶楽部） 絵のプロンプト（Imagegen 用）", "",
         "## 作り方", "",
         "1. まず下の「人物の基準の絵」を4人ぶん作ってください（1人1枚、全身・正面＋横向き）。",
         "2. 各場面は、その基準の絵を参照画像として添えて、プロンプトを入れてください（同じ顔・服にそろえるため）。",
         "3. 大きさは横長 16:9。文字や吹き出しは入れない（こちらで入れます）。",
         "4. できた絵は、ファイル名を **場面ID.png** にして、Google ドライブの第7話（ジパング倶楽部）用のフォルダに入れてください。",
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
