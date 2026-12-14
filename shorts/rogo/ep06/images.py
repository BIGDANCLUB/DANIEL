"""第6話（大人の休日倶楽部パス）の絵のリスト。prompts.md と images.json を書き出す。"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

STYLE = ("Japanese seinen manga style digital illustration, clean confident black ink outlines, "
         "warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, "
         "natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) "
         "because vertical captions will be placed there. No text, no letters, no logos, no speech bubbles, no captions, no watermark.")

CHARS = {
    "TAKASHI": ("村上隆（67）主人公", "TAKASHI: Japanese man aged 67, stocky, short white hair combed back, round face, gold-rimmed glasses, "
                "neat gray mustache, the careful look of a retired bank branch manager. Winter travel outfit: dark navy down jacket, "
                "gray scarf, brown corduroy trousers, a small leather shoulder bag with a pocket notebook and a pen. At home: brown cardigan."),
    "KAZUYO": ("村上和代（64）妻", "KAZUYO: Japanese woman aged 64, slim, short layered silver-gray hair, soft long face, gentle eyes, small pearl earrings. "
               "Winter travel outfit: camel wool coat, knitted dusty-pink scarf and matching beret, gloves, a canvas tote. At home: lavender sweater."),
    "SATO": ("佐藤（82）こけし職人", "SATO: very old Japanese man aged 82, small and thin, bald with white side hair, white stubble, kind deep-wrinkled smile, "
             "indigo samue work clothes with a white towel around the neck."),
}
SET_TOHOKU = ("WINTER TOHOKU: deep white snow in northern Japan, snowy rice fields, snow-covered mountains, old wooden towns.")
SET_HOME = ("THE HOME: a tidy Japanese house kitchen and living room with a dining table and a kotatsu.")
SETS = {"TOHOKU": SET_TOHOKU, "HOME": SET_HOME}

IMAGES = [
 ("A01_snow_shinkansen", "雪の田んぼの中を走る新幹線（遠景）", "Wide establishing shot: a sleek green-and-white bullet train (no logos) speeding through a vast snow-covered rice field under a bright blue winter sky, snowy mountains behind, powder snow blowing up. Bright and dazzling.", ["TOHOKU"], {}),
 ("A02_receipt_freeze", "仙台駅の新幹線ホームで、レシートの束を手に固まる隆", "A bullet train platform at a big station in late January, snow outside: TAKASHI stands holding a thick bundle of receipts and a pocket notebook, frozen in shock. Medium shot, TAKASHI center-left.", ["TAKASHI"], {"隆": [0.38, 0.30]}),
 ("A03_receipt_closeup", "隆の顔のアップ（レシートを見て呆然）", "Close-up of TAKASHI's shocked face behind gold-rimmed glasses, eyes wide, a light sweat drop, the bundle of receipts at the bottom of the frame.", ["TAKASHI"], {"隆": [0.42, 0.38, 2.0]}),
 ("A04_plan_page", "手帳の旅の計画と、緑色のパス、東北の地図（字は読めなくてよい）", "Top-down close-up: an open pocket notebook with handwritten plans and calculations (unreadable scribbles), a small map of Tohoku with red lines, two plain green rail-pass cards with no text, a pen, on a wooden table.", [], {}),
 ("A05_wife_smiles", "レシートを見る隆と、となりで笑う和代（手に赤い顔の小さなこけし）", "On the snowy station platform: TAKASHI (left) stares at the receipts in shock; KAZUYO (right) smiles softly, holding a small hand-painted kokeshi doll with a red smiling face.", ["TAKASHI", "KAZUYO"], {"隆": [0.33, 0.30], "和代": [0.64, 0.30]}),
 ("A06_wife_closeup", "和代のアップ（こけしを見せて、やさしい笑顔）", "Close-up of KAZUYO smiling gently at her husband (off-screen left), holding the small kokeshi doll near her face, soft snow light.", ["KAZUYO"], {"和代": [0.50, 0.33, 1.8]}),
 ("B01_bank", "銀行の支店で客に説明する支店長の隆（若いころ）", "Flashback: TAKASHI (around 57) in a dark suit as a bank branch manager explains a savings plan to an elderly customer at a counter, confident smile.", ["TAKASHI"], {"隆": [0.40, 0.30]}),
 ("B02_travel_agent", "旅行会社の窓口で客にパンフレットを渡す和代（若いころ）", "Flashback: KAZUYO (around 50) in a travel agency uniform behind a counter hands a colorful travel brochure with snowy scenery (no text) to an elderly couple, smiling; posters of mountains and trains on the wall (no text).", ["KAZUYO"], {"和代": [0.45, 0.30]}),
 ("B03_poster", "駅の大きな旅行ポスターの前で目を輝かせる隆と、笑う和代", "Inside a station concourse in autumn: TAKASHI (left) points excitedly at a big poster of a bullet train running through snow (no text); KAZUYO (right) laughs knowingly.", ["TAKASHI", "KAZUYO"], {"隆": [0.33, 0.33], "和代": [0.66, 0.33]}),
 ("B04_join", "申込書に判を押す隆と、あきれ顔の和代", "At the kitchen table: TAKASHI (left) firmly stamps a membership application form (no readable text); KAZUYO (right) watches with an amused, slightly exasperated smile.", ["TAKASHI", "KAZUYO", "HOME"], {"隆": [0.35, 0.33], "和代": [0.66, 0.30]}),
 ("B05_plan_night", "夜、時刻表と東北の地図を広げて電卓をたたく隆", "Night in the kitchen: TAKASHI (left) types on a calculator over a big map of Tohoku and an open timetable, drawing red lines with satisfaction; KAZUYO (right) peeks over his shoulder.", ["TAKASHI", "KAZUYO", "HOME"], {"隆": [0.35, 0.33], "和代": [0.66, 0.28]}),
 ("B06_wife_warns", "地図の上に手を置いて話す和代と、首をかしげる隆", "At the kitchen table: KAZUYO (right) places her hand on the map and explains gently with a mischievous smile; TAKASHI (left) tilts his head, puzzled.", ["TAKASHI", "KAZUYO", "HOME"], {"隆": [0.33, 0.33], "和代": [0.66, 0.30]}),
 ("B07_daughter_phone", "電話の娘（丸い枠の中）と、得意げな隆、となりで笑う和代", "Night in the living room: TAKASHI (right) on the phone looking proud; KAZUYO laughs next to him; in a round inset at the upper left, their daughter (about 38, bob hair, Osaka apartment) talks with an exasperated face.", ["TAKASHI", "KAZUYO", "HOME"], {"娘": [0.18, 0.30], "隆": [0.62, 0.35], "和代": [0.82, 0.38]}),
 ("C01_ticket_machine", "駅の窓口で緑色のパスを受け取る2人", "At a station ticket counter: a young male station clerk (right, navy uniform, no logo) hands two plain green pass cards (no text); KAZUYO (center) receives them with a teasing smile; TAKASHI (left) looks away awkwardly.", ["TAKASHI", "KAZUYO"], {"隆": [0.25, 0.33], "和代": [0.48, 0.33], "駅員": [0.78, 0.30]}),
 ("C02_six_times", "パスの説明の紙を見て目を丸くする隆と、指さす和代", "Close two-shot at the counter: TAKASHI (left) stares wide-eyed at an instruction leaflet (no readable text); KAZUYO (right) points to a part of it calmly.", ["TAKASHI", "KAZUYO"], {"隆": [0.35, 0.33], "和代": [0.66, 0.33]}),
 ("C03_plan_redo", "手帳を見て頭をかかえる隆と、くすくす笑う和代", "On a station bench: TAKASHI (left) holds his head over his notebook; KAZUYO (right) giggles behind her glove.", ["TAKASHI", "KAZUYO"], {"隆": [0.35, 0.35], "和代": [0.66, 0.33]}),
 ("C04_clerk", "パンフレットを指して説明する駅員（アップ）", "Close-up of the young station clerk apologetically pointing at a leaflet (no readable text) on the counter.", [], {"駅員": [0.50, 0.30]}),
 ("D01_platform_crowd", "年配の夫婦でいっぱいの新幹線ホーム", "A busy bullet train platform at a big Tokyo station in winter: many elderly couples in coats with suitcases, all holding the same plain green pass cards (no text); TAKASHI and KAZUYO among them, surprised.", ["TAKASHI", "KAZUYO"], {"隆": [0.40, 0.35], "和代": [0.55, 0.36]}),
 ("D02_seat_full", "券売機の画面の「満席」を見てあせる隆（画面の字は読めなくてよい）", "At a reserved-seat ticket machine: TAKASHI presses buttons anxiously, the screen showing a full seat map in red (no readable text); KAZUYO behind him shrugs.", ["TAKASHI", "KAZUYO"], {"隆": [0.40, 0.33], "和代": [0.70, 0.33]}),
 ("D03_wait_bench", "駅のベンチで2時間待つ2人", "A long station bench: TAKASHI and KAZUYO sit waiting with their suitcases, TAKASHI flipping a timetable, KAZUYO sipping tea from a can, clock on the wall (no numbers).", ["TAKASHI", "KAZUYO"], {"隆": [0.35, 0.35], "和代": [0.62, 0.36]}),
 ("D03b_senior_couple", "となりのベンチの先輩夫婦（山本さん）と話す2人", "At the station bench: an older couple (left: a cheerful bald man around 78 with a white beard and a tweed cap; his wife around 75 with curly white hair and a red scarf) chat with TAKASHI and KAZUYO (right).", ["TAKASHI", "KAZUYO"], {"山本": [0.18, 0.33], "山本の妻": [0.36, 0.36], "隆": [0.63, 0.33], "和代": [0.82, 0.36]}),
 ("D04_hotel_full", "ホテルのフロントで頭を下げる係と、スマホを見て青ざめる隆", "At a hotel front desk: a female receptionist (left, 30s) bows apologetically; TAKASHI (right) looks at his smartphone, pale; KAZUYO beside him.", ["TAKASHI", "KAZUYO"], {"フロント": [0.28, 0.30], "隆": [0.62, 0.33], "和代": [0.80, 0.35]}),
 ("D05_aomori_market", "青森の市場でのっけ丼を食べる2人（隆は時計を見る）", "Inside a lively fish market canteen in Aomori: KAZUYO (right) happily eats a rice bowl topped with colorful sashimi; TAKASHI (left) checks his wristwatch while eating in a hurry.", ["TAKASHI", "KAZUYO", "TOHOKU"], {"隆": [0.33, 0.33], "和代": [0.66, 0.33]}),
 ("E01_count_money", "新幹線の座席で手帳に金額を書く隆", "Inside a bullet train: TAKASHI writes numbers in his notebook with satisfaction; KAZUYO beside him looks out of the window at snowy fields.", ["TAKASHI", "KAZUYO", "TOHOKU"], {"隆": [0.35, 0.35], "和代": [0.68, 0.33]}),
 ("E01b_wanko", "わんこそばの店で真剣にそばを食べる隆と、吹き出す和代", "A traditional wanko soba restaurant in Morioka: a smiling server in a kimono tosses soba into TAKASHI's small bowl; TAKASHI (left) eats very seriously with many empty bowls stacked; KAZUYO (right) bursts out laughing and claps.", ["TAKASHI", "KAZUYO"], {"隆": [0.33, 0.35], "和代": [0.70, 0.33]}),
 ("E02_window_sleep", "新幹線の窓から雪山を撮る和代と、手帳を持ったまま眠る隆", "Inside the train: KAZUYO (right) takes a photo of the snowy mountains through the window with her phone; TAKASHI (left) sleeps with his mouth slightly open, notebook in hand.", ["TAKASHI", "KAZUYO", "TOHOKU"], {"隆": [0.33, 0.40], "和代": [0.66, 0.33]}),
 ("E03_kakunodate", "雪の武家屋敷通りを歩く2人（角館）", "A snowy samurai-house street in Kakunodate: black wooden fences, snow-laden weeping cherry branches; KAZUYO (right) looks around in wonder; TAKASHI (left) walks beside her.", ["TAKASHI", "KAZUYO", "TOHOKU"], {"隆": [0.33, 0.35], "和代": [0.66, 0.33]}),
 ("E04_count_again", "腕時計を見てあせる隆と、雪道を見てさびしそうな和代", "On the snowy street: TAKASHI (left) looks at his wristwatch, hurrying; KAZUYO (right) gazes back at the beautiful street, a little sad.", ["TAKASHI", "KAZUYO", "TOHOKU"], {"隆": [0.33, 0.33], "和代": [0.66, 0.35]}),
 ("E05_night_talk", "夜の宿の部屋で、窓の雪を見ながら話す隆と、布団を敷く和代", "Night in a Japanese inn room: TAKASHI (left) sits by the window holding a teacup, looking at falling snow, speaking quietly; KAZUYO (right) lays out futons and listens.", ["TAKASHI", "KAZUYO"], {"隆": [0.33, 0.35], "和代": [0.68, 0.40]}),
 ("F01_blizzard", "大雪の夜の駅と、止まった特急", "Night blizzard at a small snowy station: a stopped limited express train (no logos) covered in snow, platform lights, heavy snow falling.", ["TOHOKU"], {}),
 ("F02_announce", "運転見合わせの掲示板を見上げて青ざめる隆", "In a station concourse: TAKASHI looks up pale at an electronic departure board with red lines (no readable text); KAZUYO stands beside him calmly.", ["TAKASHI", "KAZUYO"], {"隆": [0.40, 0.33], "和代": [0.68, 0.36]}),
 ("F03_extra_night", "雪用の長ぐつを2足買う2人", "In a small local shop with snow outside: TAKASHI and KAZUYO each hold a pair of rubber snow boots, TAKASHI with a wry face.", ["TAKASHI", "KAZUYO"], {"隆": [0.35, 0.33], "和代": [0.66, 0.33]}),
 ("F03b_okami", "宿の女将がお茶を出し、窓の雪を見て話す", "In the inn's lounge with a big window of falling snow: a kind inn proprietress in her 60s (left, kimono) serves hot tea and talks; TAKASHI and KAZUYO (right) sit at a low table.", ["TAKASHI", "KAZUYO"], {"女将": [0.28, 0.33], "隆": [0.60, 0.36], "和代": [0.80, 0.36]}),
 ("F04_tired", "宿の部屋で電卓をたたく隆と、お茶を置いて見つめる和代", "Night in the inn room: TAKASHI (left) mutters over a calculator and notebook; KAZUYO (right) sets down a teacup and looks at him seriously, a little lonely.", ["TAKASHI", "KAZUYO"], {"隆": [0.35, 0.36], "和代": [0.66, 0.33]}),
 ("G01_naruko", "雪の鳴子温泉の温泉街と湯けむり", "A snowy hot-spring town in Naruko: steam rising from the streets, old wooden inns, kokeshi shop signs as shapes only (no text); TAKASHI and KAZUYO walking small in the distance.", ["TOHOKU"], {}),
 ("G02_kokeshi_shop", "こけし工房でろくろを止めて手招きする佐藤さん", "Inside a small kokeshi workshop: SATO (left) at a lathe stops and waves them in with a smile; shelves full of kokeshi dolls; TAKASHI and KAZUYO (right) at the door shaking off snow.", ["SATO", "TAKASHI", "KAZUYO"], {"佐藤": [0.30, 0.33], "隆": [0.66, 0.33], "和代": [0.82, 0.35]}),
 ("G03_paint", "筆でこけしに顔を描く佐藤さん（手元のアップ）", "Close-up: SATO's wrinkled hands paint a red smiling face on a white kokeshi doll with a fine brush, SATO's gentle face above.", ["SATO"], {"佐藤": [0.50, 0.25]}),
 ("G03b_sato_story", "たなのこけしを1本手にとって話す佐藤さんと、和代を見る隆", "In the workshop: SATO (left) holds one kokeshi with a woman's face and speaks quietly; TAKASHI (right) turns to look at KAZUYO beside him.", ["SATO", "TAKASHI", "KAZUYO"], {"佐藤": [0.28, 0.33], "隆": [0.62, 0.33], "和代": [0.80, 0.35]}),
 ("G04_kazuyo_paint", "こけしに顔を描く和代と、その横顔を見つめる隆", "In the workshop: KAZUYO (center) carefully paints a face on a kokeshi with a brush, smiling happily; TAKASHI (right) watches her profile, moved.", ["KAZUYO", "TAKASHI"], {"和代": [0.42, 0.35], "隆": [0.75, 0.33]}),
 ("G05_kokeshi_done", "できたこけしを手のひらにのせる和代と、笑う佐藤さん、照れる隆", "In the workshop: KAZUYO (center) holds the finished small kokeshi with a smiling red face on her palm; SATO (left) smiles; TAKASHI (right) looks shyly at her.", ["SATO", "KAZUYO", "TAKASHI"], {"佐藤": [0.22, 0.33], "和代": [0.50, 0.33], "隆": [0.78, 0.33]}),
 ("H01_close_timetable", "時刻表をかばんにしまって和代に向き合う隆", "Night in the inn room: TAKASHI (left) puts the timetable away in his bag and faces KAZUYO seriously; KAZUYO (right) looks surprised.", ["TAKASHI", "KAZUYO"], {"隆": [0.33, 0.33], "和代": [0.66, 0.33]}),
 ("H02_onsen_stay", "雪の温泉街をゆっくり歩く2人", "Daytime in the snowy hot-spring town: TAKASHI and KAZUYO stroll slowly arm in arm, steam rising, snow-covered roofs, peaceful.", ["TAKASHI", "KAZUYO", "TOHOKU"], {"隆": [0.40, 0.33], "和代": [0.58, 0.35]}),
 ("H03_yukimi", "露天風呂の休み処から雪の山を見る2人（浴衣に羽織）", "Evening at an inn's open-air bath rest area: TAKASHI and KAZUYO in yukata with padded haori sit side by side on a bench looking at snowy mountains, steam rising.", ["TAKASHI", "KAZUYO", "TOHOKU"], {"隆": [0.35, 0.35], "和代": [0.62, 0.36]}),
 ("I01_home_total", "家の台所で手帳をしめる隆", "Night in THE HOME kitchen: TAKASHI writes the total in his notebook with a calculator, receipts piled; the small kokeshi doll on the table.", ["TAKASHI", "HOME"], {"隆": [0.40, 0.30]}),
 ("I02_agency_window", "旅行会社の窓口におみやげを持っていく和代", "At a bright travel agency counter: KAZUYO (left) hands a box of local sweets to a cheerful former coworker in her 40s (right, uniform), both smiling.", ["KAZUYO"], {"和代": [0.33, 0.33], "元同僚": [0.68, 0.33]}),
 ("I03_video_call", "ビデオ電話で娘にこけしを見せる隆", "At THE HOME: TAKASHI holds the small kokeshi up to a tablet screen showing their smiling daughter (about 38); KAZUYO peeks in, laughing.", ["TAKASHI", "KAZUYO", "HOME"], {"隆": [0.35, 0.33], "娘": [0.70, 0.35]}),
 ("J01_calendar", "こけしを見ながら静かに話す隆", "At the kotatsu: TAKASHI looks at the small kokeshi in his hands with a calm, wry smile.", ["TAKASHI", "HOME"], {"隆": [0.40, 0.33]}),
 ("J02_next_plan", "カレンダーの前でペンを和代にわたす隆", "In front of a wall calendar: TAKASHI (left) hands a pen to KAZUYO (right), who takes it happily.", ["TAKASHI", "KAZUYO", "HOME"], {"隆": [0.33, 0.33], "和代": [0.66, 0.33]}),
 ("J03_banter", "地図を指でたたく和代と、困った顔の隆", "At the kotatsu: KAZUYO (right) taps a map with her finger, teasing; TAKASHI (left) frowns, troubled, then starts to smile.", ["TAKASHI", "KAZUYO", "HOME"], {"隆": [0.33, 0.33], "和代": [0.66, 0.33]}),
 ("J04_final_wide", "夕暮れの雪の温泉街を歩く2人（遠景）", "Wide shot at dusk: a snowy hot-spring town with warm lights and steam; small figures of TAKASHI and KAZUYO walking side by side.", ["TOHOKU"], {}),
 ("THUMB_main", "サムネ用：あわてる隆と笑う和代（雪の中の新幹線のホーム）", "Japanese manga style YouTube thumbnail illustration, bold outlines, vivid saturated colors, bright winter daylight, clear blue sky. Background, large and clearly visible: a snowy station platform with a sleek green-and-white bullet train (no logos), snow-covered mountains and blue sky. Foreground, chest up and large: TAKASHI (left-center) in a navy down jacket holding a bundle of receipts and a notebook, in total shock, eyes wide behind gold-rimmed glasses, mouth open, a subtle pale light-blue tint with a few thin vertical lines only on his upper forehead, highly transparent so his natural skin tone shows through (do not cover the eyes or cheeks), cold sweat drops. KAZUYO (right) in a camel coat and pink beret, smiling mysteriously and holding up a small kokeshi doll with a red smiling face (do NOT put her hand on her cheek). Leave the top 18% and bottom 25% less busy, and empty space beside TAKASHI's head for a speech bubble.", ["TAKASHI", "KAZUYO"], {}),
]

POS = {}

def main():
    pos = {i[0]: {**i[4], **POS.get(i[0], {})} for i in IMAGES}
    json.dump(pos, open(os.path.join(HERE, "images.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    L = ["# 第6話（大人の休日倶楽部パス） 絵のプロンプト（Imagegen 用）", "",
         "## 作り方", "",
         "1. まず下の「人物の基準の絵」を4人ぶん作ってください（1人1枚、全身・正面＋横向き）。",
         "2. 各場面は、その基準の絵を参照画像として添えて、プロンプトを入れてください（同じ顔・服にそろえるため）。",
         "3. 大きさは横長 16:9。文字や吹き出しは入れない（こちらで入れます）。",
         "4. できた絵は、ファイル名を **場面ID.png** にして、Google ドライブの第6話（大人の休日倶楽部パス）用のフォルダに入れてください。",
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
