"""第3話の絵のリスト。prompts.md（Imagegen 用）と images.json（吹き出しの位置）を書き出す。
pos: 人物の顔の位置（画面の横・縦の割合 0〜1）。吹き出しはこの横に出す。絵が届いたら POS で直す。
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

STYLE = ("Japanese seinen manga style digital illustration, clean confident black ink outlines, "
         "warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, "
         "natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) "
         "because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.")

CHARS = {
    "MASAO": ("中川正雄（66）主人公", "MASAO: Japanese man aged 66, tall and lean athletic build, short white-gray buzz cut, strong jaw, thick eyebrows, "
              "no glasses, sun-tanned, proud upright posture of a former PE teacher. Pilgrim outfit: white pilgrim vest (hakui) over a gray "
              "long-sleeve sports shirt, white wagesa stole around the neck, conical sedge hat (sugegasa), wooden pilgrim staff (kongozue), "
              "black sports trousers, running shoes, small white shoulder bag. At home: navy track jacket."),
    "HARUE": ("中川春江（63）妻", "HARUE: Japanese woman aged 63, small and slim, short neat gray-black hair, round wire glasses, gentle intelligent face, "
              "small smile. Pilgrim outfit: the same white pilgrim vest and wagesa, sedge hat, staff, light purple long-sleeve shirt, beige trousers, "
              "walking shoes, a small notebook in her vest pocket. At home: beige cardigan."),
    "SAKAMOTO": ("坂本（72）13回目のお遍路さん", "SAKAMOTO: Japanese man aged 72, stocky, white beard, deep laugh lines, faded white pilgrim vest covered with many "
                 "red temple stamps, well-worn sedge hat, old wooden staff worn short."),
    "KIYO": ("キヨ（80）みかん農家", "KIYO: tiny bent Japanese woman aged 80, white hair under a flowered farm bonnet, very wrinkled smiling face, "
             "indigo work clothes with arm covers, rubber boots."),
}
SET_SHIKOKU = ("SHIKOKU: rural Shikoku pilgrimage route in spring: old temple gates, stone steps, small fields, mountains and the sea.")
SET_HOME = ("THE HOME: a tidy Japanese living room with a low table, a small Buddhist altar with a framed photo of an old woman, bookshelves.")
SETS = {"SHIKOKU": SET_SHIKOKU, "HOME": SET_HOME}

IMAGES = [
 ("A01_okubo_gate", "山の中の八十八番札所の山門（遠景）", "Wide establishing shot of an old wooden mountain temple gate (sanmon) surrounded by fresh green forest in late May, stone steps, a few pilgrims in white walking up, soft light. Peaceful.", ["SHIKOKU"], {}),
 ("A02_notebook_freeze", "山門の前で手帳を両手に固まる正雄", "In front of the mountain temple gate: MASAO in full pilgrim outfit holds an open small notebook with both hands, frozen in shock. Medium shot, MASAO center-left.", ["MASAO", "SHIKOKU"], {"正雄": [0.38, 0.30]}),
 ("A03_notebook_closeup", "正雄の顔のアップ（手帳を見て呆然）", "Close-up of MASAO's shocked face under his sedge hat, eyes wide, the notebook at the bottom of the frame, temple gate behind.", ["MASAO", "SHIKOKU"], {"正雄": [0.40, 0.33, 1.3]}),
 ("A04_plan_page", "手帳の最初のページ（手書きの計算と地図、読めなくてよい）", "Top-down close-up of a small open notebook on a wooden bench: handwritten calculations and a tiny hand-drawn map of Shikoku island with dots (writing should be unreadable scribbles), a pencil beside it.", [], {}),
 ("A05_wife_smiles", "手帳を見る正雄と、となりで笑う春江（手にみかん1個）", "In front of the temple gate: MASAO (left) stares at the notebook in shock; HARUE (right) in pilgrim outfit smiles softly, holding one mandarin orange in her palm.", ["MASAO", "HARUE", "SHIKOKU"], {"正雄": [0.33, 0.30], "春江": [0.63, 0.30]}),
 ("A06_wife_closeup", "春江のアップ（やさしい笑顔、みかん）", "Close-up of HARUE smiling gently at her husband (off-screen left), holding the mandarin orange near her chest, temple greenery behind.", ["HARUE", "SHIKOKU"], {"春江": [0.48, 0.30, 1.3]}),
 ("B01_pe_teacher", "校庭を走る体育教師の正雄（若いころ）", "Flashback: MASAO (around 55) in a navy track suit with a whistle runs at the front of a line of junior high students on a school ground at dawn.", ["MASAO"], {"正雄": [0.40, 0.30]}),
 ("B02_librarian", "図書館で本を整理する春江（若いころ）", "Flashback: HARUE (around 55) in a library apron arranges books on a tall shelf in a city library, smiling.", ["HARUE"], {"春江": [0.45, 0.30]}),
 ("B03_mother_photo", "仏壇の母の写真", "A small Buddhist altar at THE HOME with a framed photo of a smiling old woman, a candle and flowers; a faded Shikoku pilgrimage guidebook lies beside it.", ["HOME"], {}),
 ("B04_living_talk", "居間で話す春江と、身をのりだす正雄", "THE HOME living room in winter: HARUE (right) looks at the altar photo and talks gently; MASAO (left) in a track jacket leans forward with shining eyes.", ["MASAO", "HARUE", "HOME"], {"正雄": [0.32, 0.30], "春江": [0.66, 0.30]}),
 ("B05_books", "テーブルに積まれた12冊の本と、1冊だけ読む正雄", "THE HOME: a stack of twelve library books about the pilgrimage on the low table; HARUE reads one with sticky notes everywhere; MASAO reads only one old yellowed book.", ["MASAO", "HARUE", "HOME"], {}),
 ("B05b_plan", "テーブルいっぱいの四国の地図を指でなぞる正雄", "Night at THE HOME: a large map of Shikoku spread over the low table; MASAO (left) traces the route with his finger confidently; HARUE (right) looks over with a notebook.", ["MASAO", "HARUE", "HOME"], {"正雄": [0.32, 0.30], "春江": [0.66, 0.30]}),
 ("B06_shoes", "玄関で靴の箱を2つ持つ春江と、あきれる正雄", "At the genkan entrance of THE HOME: HARUE (right) holds two shoe boxes and smiles; MASAO (left) holding one pair of new running shoes looks puzzled.", ["MASAO", "HARUE", "HOME"], {"正雄": [0.32, 0.30], "春江": [0.66, 0.30]}),
 ("C01_temple1", "一番札所の前で白衣を着て立つ2人", "Late March: at the gate of the first temple of the pilgrimage, MASAO (left) and HARUE (right) in brand-new white pilgrim outfits, sedge hats and staffs, MASAO proudly posing, HARUE amused.", ["MASAO", "HARUE", "SHIKOKU"], {"正雄": [0.35, 0.30], "春江": [0.63, 0.32]}),
 ("C02_first_day", "田んぼの道を大またで歩く正雄と、遠くうしろの春江", "A country road between rice fields: MASAO strides far ahead in the foreground; HARUE small in the distance behind him.", ["MASAO", "HARUE", "SHIKOKU"], {"正雄": [0.30, 0.30], "春江": [0.70, 0.40]}),
 ("C03_nokyo", "納経所で朱印をもらう2人", "At a temple stamp office (nokyosho): a monk writes in a stamp book with a brush and red seal; HARUE (right) looks at her notebook; MASAO (left) looks surprised at the fee.", ["MASAO", "HARUE", "SHIKOKU"], {"正雄": [0.30, 0.30], "春江": [0.66, 0.30]}),
 ("C04_temple_manner", "手水場で正雄の袖を引いて教える春江", "At a temple's water basin (temizuya): HARUE (right) gently tugs MASAO's sleeve and points to the basin and a bell; MASAO (left) stops, half embarrassed.", ["MASAO", "HARUE", "SHIKOKU"], {"正雄": [0.33, 0.30], "春江": [0.66, 0.30]}),
 ("D01_steep_path", "急な山道「遍路ころがし」", "A very steep forest mountain path with tree roots and stone steps (henro korogashi), pilgrims struggling up with staffs.", ["SHIKOKU"], {}),
 ("D02_husband_ahead", "ひとり先に峠に着いた正雄（振り返らない）", "MASAO reaches a mountain pass alone, catching his breath with pride, not looking back; the path behind him is empty among the trees.", ["MASAO", "SHIKOKU"], {"正雄": [0.40, 0.30]}),
 ("D03_sakamoto", "峠で話しかける坂本さんと正雄", "At the mountain pass bench: SAKAMOTO (left) wipes sweat and talks calmly; MASAO (right) stands proudly.", ["SAKAMOTO", "MASAO", "SHIKOKU"], {"坂本": [0.33, 0.33], "正雄": [0.66, 0.30]}),
 ("D04_wife_arrives", "杖にすがって登ってきた春江と、気まずい正雄", "HARUE (right) arrives at the pass leaning on her staff, out of breath but smiling teasingly; MASAO (left) looks guilty; SAKAMOTO watches in the back.", ["HARUE", "MASAO", "SAKAMOTO", "SHIKOKU"], {"正雄": [0.33, 0.30], "春江": [0.66, 0.35]}),
 ("E01_phone_booking", "夕方、宿に電話をかける正雄", "Evening at a roadside bench: MASAO calls on his phone with a frown; HARUE sits beside him checking her notebook.", ["MASAO", "HARUE", "SHIKOKU"], {}),
 ("E02_full_inn", "満室の民宿の玄関で頭を下げる女将", "At the entrance of a small country inn (minshuku): an inn lady in an apron (left) bows apologetically; tour bus parked outside; MASAO and HARUE (right) stand tired.", ["MASAO", "HARUE"], {"女将": [0.30, 0.30]}),
 ("E03_taxi", "タクシーの後部座席の2人（正雄は不満顔、春江はあきれ顔）", "Inside a taxi at dusk: MASAO (left) sulks with arms crossed; HARUE (right) talks with a wry smile holding her notebook.", ["MASAO", "HARUE"], {"正雄": [0.33, 0.33], "春江": [0.66, 0.33]}),
 ("E03b_laundry", "コインランドリーで小銭を数える正雄と、すまし顔の春江", "A small coin laundry at night: white pilgrim vests spinning in a washer; MASAO (left) counts coins with a sigh; HARUE (right) shows her notebook calmly.", ["MASAO", "HARUE"], {"正雄": [0.33, 0.33], "春江": [0.66, 0.30]}),
 ("E04_shukubo_dinner", "宿坊の大広間で、お遍路さんたちと夕ご飯", "A temple lodging (shukubo) tatami hall: pilgrims eat dinner at long low tables: a university student, a woman in her 40s, SAKAMOTO (left) sipping tea and grinning; MASAO (right) frowns; HARUE beside him.", ["SAKAMOTO", "MASAO", "HARUE"], {"坂本": [0.30, 0.33], "正雄": [0.68, 0.33]}),
 ("F01_rain_coast", "横なぐりの雨の海沿いの道を歩く2人", "A long coastal road in Kochi in heavy sideways rain: MASAO and HARUE in plastic rain ponchos over their white vests walk against the wind; rough sea.", ["MASAO", "HARUE", "SHIKOKU"], {}),
 ("F02_blisters", "宿の部屋で足のマメに顔をしかめる正雄と、あきれる春江", "Night in an inn room: MASAO sits with bandaged feet covered in blisters, grimacing but pretending to be fine; HARUE (right) holds tape, exasperated smile.", ["MASAO", "HARUE"], {"正雄": [0.33, 0.33], "春江": [0.68, 0.30]}),
 ("F02b_phone_daughter", "宿の部屋で電話する正雄（画面の奥に娘のイメージ）", "Night in the inn room: MASAO talks on his phone, his face getting smaller and awkward; inset: their daughter (35, short hair, office clothes) in a Tokyo apartment, scolding.", ["MASAO"], {"正雄": [0.35, 0.33], "娘": [0.75, 0.30]}),
 ("F03_seikotsu", "整骨院でひざを診てもらう正雄", "A small town bone-setter clinic: a middle-aged therapist in a white coat (right) examines MASAO's knee, wry smile; MASAO (left) sits on the treatment bed; HARUE behind.", ["MASAO", "HARUE"], {"正雄": [0.30, 0.30], "先生": [0.68, 0.30]}),
 ("F04_bus", "バスの窓から外の歩き遍路を見る正雄", "Inside a local bus: MASAO by the window looks out at walking pilgrims on the road, sad; HARUE beside him talks gently.", ["MASAO", "HARUE"], {"正雄": [0.33, 0.33], "春江": [0.66, 0.33]}),
 ("F05_cape", "岬の灯台と海を見て泣く春江、となりに立つ正雄", "Sunset at a cape with a white lighthouse and endless ocean: HARUE stands with tears in her eyes; MASAO stands silently beside her.", ["MASAO", "HARUE", "SHIKOKU"], {"春江": [0.60, 0.33]}),
 ("G01_mikan_road", "みかん畑の道で手招きするキヨさん", "A path between mandarin orange groves in Ehime: KIYO by the roadside waves the pilgrims over; MASAO and HARUE approach.", ["KIYO", "MASAO", "HARUE", "SHIKOKU"], {}),
 ("G02_kiyo_mikan", "みかんを差し出すキヨさんと、受け取る春江", "KIYO (left) holds out mandarin oranges with a big smile; HARUE (right) receives them with both hands, touched; MASAO behind.", ["KIYO", "HARUE", "MASAO"], {"キヨ": [0.30, 0.40], "春江": [0.63, 0.30]}),
 ("G03_kiyo_offer", "家のほうを指さすキヨさんと、疲れた正雄", "KIYO points toward her old farmhouse and annex; MASAO (right) looks tired holding his phone; HARUE smiles.", ["KIYO", "MASAO", "HARUE"], {"キヨ": [0.30, 0.40], "正雄": [0.66, 0.30]}),
 ("G04_hanare_night", "離れで夕ご飯を囲む3人（キヨさんが仏壇を見る）", "Night in a farmhouse annex tatami room: KIYO, HARUE and MASAO eat a simple home dinner at a low table; KIYO looks at a small altar with her late husband's photo.", ["KIYO", "HARUE", "MASAO"], {"キヨ": [0.33, 0.35], "春江": [0.66, 0.33]}),
 ("G05_husband_silent", "春江の手を両手で包むキヨさん、箸を止めた正雄", "KIYO holds HARUE's hand with both hands; HARUE has teary eyes; MASAO (right) has stopped eating, silent.", ["KIYO", "HARUE", "MASAO"], {"キヨ": [0.33, 0.35], "春江": [0.55, 0.33]}),
 ("G06_mikan_work", "みかんの箱を1箱ずつ運ぶ正雄と、笑うキヨさん", "Morning in the grove: MASAO in a borrowed work cap carries one crate of mandarins carefully; KIYO (left) laughs and waves her hand; stacks of crates.", ["MASAO", "KIYO"], {"キヨ": [0.30, 0.40], "正雄": [0.66, 0.30]}),
 ("G07_farewell", "出発の朝、キヨさんと別れる2人", "Morning at the farmhouse gate: KIYO (left) puts another mandarin into HARUE's hand; HARUE (right) holds a small paper pilgrim slip; MASAO bows.", ["KIYO", "HARUE", "MASAO"], {"キヨ": [0.30, 0.40], "春江": [0.63, 0.30]}),
 ("H01_knee_worse", "四十番の寺の石段に座りこむ正雄", "MASAO sits on temple stone steps holding his swollen knee in pain; HARUE kneels beside him.", ["MASAO", "HARUE", "SHIKOKU"], {}),
 ("H02_decision", "きっぱり話す春江と、悔しがる正雄", "On the temple steps: HARUE (right) speaks firmly but kindly; MASAO (left) clenches his fist, frustrated.", ["MASAO", "HARUE", "SHIKOKU"], {"正雄": [0.33, 0.35], "春江": [0.66, 0.30]}),
 ("H03_train_home", "新幹線の窓際で眠る正雄と、手帳に書く春江", "Inside a shinkansen: MASAO asleep by the window in normal clothes; HARUE writes numbers in her notebook.", ["MASAO", "HARUE"], {}),
 ("H04_rehab", "朝の川べりを並んでゆっくり歩く2人", "Early morning riverside path near home: MASAO and HARUE walk side by side slowly in casual clothes.", ["MASAO", "HARUE"], {}),
 ("H05_neighbors", "川べりで声をかける近所の人と、照れる正雄", "On the riverside path: a jogging neighbor in his 40s (left) waves; MASAO (right) walks with HARUE and answers embarrassed.", ["MASAO", "HARUE"], {"近所の人": [0.25, 0.30], "正雄": [0.62, 0.30]}),
 ("I01_restart", "遍路小屋で雨宿りしてノートに書く正雄", "A small wooden roadside rest hut (henro-goya) in the rain: MASAO writes a line in a guest notebook; HARUE beside him smiles.", ["MASAO", "HARUE", "SHIKOKU"], {}),
 ("I02_husband_behind", "春江のうしろを歩き、同じ花を見る正雄", "A spring mountain path with wildflowers: HARUE walks ahead and stops to look at flowers; MASAO walks behind her and looks at the same flowers.", ["MASAO", "HARUE", "SHIKOKU"], {}),
 ("I03_sakamoto_again", "山道で再会した坂本さんと、照れる正雄", "Mountain path: SAKAMOTO (left) points at the writing on MASAO's sedge hat (brush characters on the hat are fine but unreadable); MASAO (right) smiles shyly; HARUE beside.", ["SAKAMOTO", "MASAO", "HARUE", "SHIKOKU"], {"坂本": [0.30, 0.33], "正雄": [0.66, 0.30]}),
 ("I04_sakamoto_wife", "遠くを見て話す坂本さん、春江の手をとる正雄", "SAKAMOTO (left) looks far away while talking quietly; MASAO (right) takes HARUE's hand; HARUE surprised.", ["SAKAMOTO", "MASAO", "HARUE", "SHIKOKU"], {"坂本": [0.30, 0.33], "春江": [0.70, 0.30]}),
 ("J01_masao_standing", "山門の前に立つ正雄の全身", "Full-body shot of MASAO in his pilgrim outfit standing straight in front of the temple gate, facing the viewer, calm slightly embarrassed face.", ["MASAO", "SHIKOKU"], {}),
 ("K01_temple_gate", "山門を見上げる正雄", "MASAO looks up at the old temple gate, quiet reflective expression, late May light.", ["MASAO", "SHIKOKU"], {"正雄": [0.40, 0.33]}),
 ("K02_mikan_box", "届いたみかんの段ボールと手紙", "THE HOME genkan: an open cardboard box full of mandarins and a handwritten letter (unreadable) on top; HARUE reads it with a smile.", ["HARUE", "HOME"], {}),
 ("K03_walk_together", "夕方の川べりを並んで歩く2人", "Evening riverside path: MASAO and HARUE walk side by side at the same pace; HARUE (right) asks happily; MASAO (left) answers shyly.", ["MASAO", "HARUE"], {"正雄": [0.33, 0.33], "春江": [0.66, 0.33]}),
 ("K04_laugh", "いたずらっぽく笑う春江と、あわてる正雄", "Riverside at sunset: HARUE laughs mischievously; MASAO waves his hands in panic.", ["MASAO", "HARUE"], {"正雄": [0.33, 0.33], "春江": [0.66, 0.30]}),
 ("K05_final_wide", "引きの夕暮れの川べり（2人の後ろ姿）", "Wide calm shot: MASAO and HARUE walking side by side along the riverside at dusk, seen from behind, long shadows together.", ["MASAO", "HARUE"], {}),
 ("THUMB_main", "サムネ用：青ざめた正雄と、困った顔の春江（お遍路の道）", "Japanese manga style YouTube thumbnail illustration, bold outlines, vivid saturated colors. Foreground, chest up and large: MASAO in pilgrim outfit on the left-center in total shock, eyes wide, mouth open, the upper half of his face covered with a strong manga-style blue shadow with dark blue vertical lines across the forehead, cold sweat drops, holding an open small notebook. HARUE on the right with a troubled worried face, eyebrows drawn together, uneasy forced smile, one hand on her cheek, holding a mandarin. Background: a Shikoku temple gate and a steep mountain path. Leave the top 18% and bottom 25% less busy, and empty space beside MASAO's head for a speech bubble.", ["MASAO", "HARUE", "SHIKOKU"], {}),
]

POS = {}


def main():
    pos = {i[0]: {**i[4], **POS.get(i[0], {})} for i in IMAGES}
    json.dump(pos, open(os.path.join(HERE, "images.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    L = ["# 第3話 絵のプロンプト（Imagegen 用）", "",
         "## 作り方", "",
         "1. まず下の「人物の基準の絵」を4人ぶん作ってください（1人1枚、全身・正面＋横向き）。",
         "2. 各場面は、その基準の絵を参照画像として添えて、プロンプトを入れてください（同じ顔・服にそろえるため）。",
         "3. 大きさは横長 16:9。文字や吹き出しは入れない（こちらで入れます）。",
         "4. できた絵は、ファイル名を **場面ID.png** にして、Google ドライブの第3話用のフォルダに入れてください。",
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
