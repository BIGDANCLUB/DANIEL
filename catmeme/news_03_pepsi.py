"""ニュース解説の猫ミーム #3：ペプシのCMの戦闘機を本気で注文した人（12/25 ユーザー決定：候補6）。

python3 catmeme/news_03_pepsi.py → out/news_03_pepsi.mp4（--sheet N で見本だけ）
事実（検索の要約で確認・12/25。Wikipedia はこの環境から開けない。数字は資料によって差がある）：
- 1996年、ペプシがポイントを集めて景品と替える「ペプシ・スタッフ」を開始。CMでは Tシャツ75点、革ジャン1450点と出たあと、
  高校生がハリアー戦闘機で学校に来て「700万ポイント」と出た。カタログに戦闘機はなかった
- ポイントは1点10セントで買えた（自分のポイントが15点あればよい）。700万点＝約70万ドル
- ある視聴者が出資者（4人または5人。資料で差）から約70万ドルを集め、15点分のラベルと 700,008.50ドル（送料10ドル込み）の小切手を送った
- ペプシは「戦闘機はカタログにない。CMの戦闘機は笑いのための演出」と断り、無料のクーポンを同封した（小切手は返した／換金しなかった、と資料で差）
- 国防総省は「非武装化しないと民間には売れない」と述べた
- 1999年8月、ニューヨークの連邦地裁（略式判決）でペプシの勝ち。理由は3つ：CMは契約の申し込みではない／まともな人なら本気の申し込みと思わない／書面の契約がない
  判決は、高校生が戦闘機で登校するというCMの調子そのものが冗談の証拠だとした。2000年4月、控訴審も同じ
- ハリアーの値段は約2300万ドル〜約3700万ドル（資料で差）
- ペプシはCMを「7億ポイント」に直し、「Just Kidding（冗談です）」と入れた。7億点＝7000万ドル
- 2022年、Netflix がドキュメンタリー「Pepsi, Where's My Jet?」を出した
円は 1ドル＝約109円（1996年ごろ）で計算した目安。注文した人は実在の個人なので名前を出さず、役は「視聴者」。会社・役所・裁判所は団体として猫にする。会話は想像。
確かめられなかったので入れていない話：サングラスの点数、CMの中のセリフ、注文した人の年や仕事、どちらが先に訴えたか。
"""
import os
import sys

import kaisetsu as N
import news_01_bitcoin as M
from dopa import cat, renda
from kaisetsu import K, card
from news_01_bitcoin import C, CONAN, HUH, IMG, PARIN, _panel, _put, bg, duo, fact, pop, solo, trio
from news_02_hoover import KITTEN, emo, monies, pace, ph, planes, shout
from PIL import Image, ImageDraw

MEET, OFFICE, HOME, POST = bg("", "bg78_agency_office"), bg("", "bg01_us_ai_office"), bg("", "bg02_room"), bg("", "bg17_post_office")
LOUNGE, ARMY, COURTOUT, COURT, STUDIO = bg("", "bg35_tower_lobby"), bg("", "bg05_meeting"), bg("", "bg104_supreme_court"), bg("", "bg105_courtroom"), bg("", "bg89_ad_studio")
PE, TA, SH, TO, SS, KB, SA = "ペプシ", "担当", "視聴者", "友だち", "出資者", "国防総省", "裁判所"
JT, TS = "戦闘機", "Tシャツ"
SMUG, PANIC, STUN, CRY, GLAD, PEEK = M.SMUG, M.PANIC, M.STUN, M.CRY, M.GLAD, M.PEEK
HARV = os.path.join(N.D.HERE, "backgrounds", "news", "03_pepsi", "harrier.mp4")   # 実写の映像（ハリアーが真上に浮かぶ・12/27 ユーザー提供）
HARV = HARV if os.path.exists(HARV) else None
HARN = "映像：USA Military Channel"
PH3 = os.path.join(N.D.HERE, "backgrounds", "news", "03_pepsi")   # 実写の写真（12/27 ユーザー提供）。README.md に中身と注意
_hc = os.path.join(PH3, "harrier_cut.png")
HAR = Image.open(_hc).convert("RGBA") if os.path.exists(_hc) else None   # ハリアーの写真を切り抜いたもの（正面）。風防の所に猫の顔を貼る
PHN, IMGN = "写真：USA Military Channel", "※写真はイメージです"


def harriers(n, x0, y0, w=560, dx=430, dy=70, vy=26, front=False):
    """猫の顔を貼った実写のハリアーを n 機、宙に浮かべる（ハリアーは真上に浮かべる戦闘機なので、横に飛ばさずふわふわ浮かせる）。写真がなければ絵文字の飛行機"""
    if HAR is None:
        return planes(n, x0, y0, left=False)
    return [dict(img=HAR, x=x0 + k * dx, y=y0 + (k % 2) * dy, w=w - (k % 2) * 90, mo="bob", amp=26, ph=k * 0.37, vy=vy, front=front,
                 head=(KITTEN, 0.12, -0.15, 0.17, 0.72)) for k in range(n)]
RIZZ, DESK, AWK = "slack_nail_filing_cat", M.DESK, "sad_looking_away_tabby"   # 12/27 ユーザー指定：担当は場面で猫を変える（ふつう PEEK／たくらむ・ドヤ RIZZ（爪をみがく黒猫。rizz_cat_rizz はぼやけるので使わない）／数字を出す DESK／気まずい・怒られる AWK）
NORM, SUR, RICH, WAIL, HAPPY = M.NORM, M.SUR, M.RICH, M.WAIL, M.RICH
THINK, GLARE, YELL, HUHC, GRAY, MARMOT, SCREAM = M.THINK, M.GLARE, M.YELL, M.HUHC, M.GRAY, M.MARMOT, M.SCREAM
INV, JET, TEE = "money_counting_orange_cat", "drive_driving_cat", "excited_hodomoe_city_cat"
USF, JPF = (N.bubble(N.flag(c, 340), "r") for c in ("us", "jp"))


# ---------------- 図（全部こちらで描いたイメージ。実際のCMや小切手ではない） ----------------
def tv(rows, hot):
    im = _panel(900, 600, 40, fill=(28, 30, 44, 255), line=(235, 235, 240, 255))
    _put(im, "ポイントで もらえる！", 54, 450, 70, (255, 225, 0))
    for k, (a, c) in enumerate(rows):
        last = hot and k == len(rows) - 1
        _put(im, a, 58 if last else 50, 300, 175 + 115 * k, (255, 110, 110) if last else (255, 255, 255))
        _put(im, c, 66 if last else 54, 690, 175 + 115 * k, (255, 110, 110) if last else (255, 255, 255))
    _put(im, "※イメージ図（実際のCMの画面ではありません）", 26, 450, 560, (170, 170, 170))
    return im


def check():
    im = _panel(980, 440, 24, fill=(238, 248, 238, 255))
    ImageDraw.Draw(im).rectangle((40, 250, 940, 256), fill=(20, 30, 60, 255))
    _put(im, "小切手", 60, 150, 70)
    _put(im, "ペプシ 御中", 48, 330, 175)
    _put(im, "$700,008.50", 110, 560, 330, (210, 20, 20))
    _put(im, "（戦闘機1機・送料10ドル込み）", 36, 660, 80, (90, 90, 90))
    _put(im, "※イメージ図", 26, 870, 410, (120, 120, 120))
    return im


def bars():
    im = _panel(1180, 540)
    d = ImageDraw.Draw(im)
    _put(im, "700万ポイントを買う値段", 40, 300, 70); d.rectangle((60, 105, 60 + 60, 195), fill=(60, 120, 230, 255)); _put(im, "約70万ドル", 60, 320, 150, (30, 70, 180))
    _put(im, "ハリアー戦闘機の値段", 40, 270, 275); d.rectangle((60, 310, 60 + 1060, 400), fill=(225, 40, 40, 255)); _put(im, "約2300万ドル以上", 66, 590, 355, (255, 255, 255))
    _put(im, "97%引き！？", 80, 590, 468, (210, 20, 20))
    return im


TV1 = tv([("Tシャツ", "75点"), ("革ジャン", "1450点"), ("ハリアー戦闘機", "700万点")], True)
TV2 = tv([("Tシャツ", "75点"), ("革ジャン", "1450点"), ("ハリアー戦闘機", "7億点")], True)
CK, BR = check(), bars()


def sheet(name, bg_, lr, se, says, dur=2.6):
    """猫の形の手書きメモ（make_news_sheets.py で作った絵）を、画面のまん中に小さめに出す。猫は両はしに。なければ入れない（12/25 ユーザー指定：小道具）。
    says＝[(話す猫 0か1, セリフ[, 音]), …]：メモを出している間もしゃべる（12/26 ユーザー指定）。セリフ1つが1コマ。返すのはコマのリスト（台本では *sheet(…) と書く）"""
    f = os.path.join(N.D.HERE, "parts", "news", name + ".png")
    if not os.path.exists(f):
        return []
    im = Image.open(f).convert("RGBA")
    cats = [(lr[0][0], lr[0][1], 200), (lr[1][0], lr[1][1], 1720)]
    return [K(bg_, cats, sp, tx, se if k == 0 else list(rest[:1]), () if k == 0 else {"still"}, dur, pic=im, photo=True, memo=True) for k, (sp, tx, *rest) in enumerate(says)]


def cuts():
    b, bgm = [], []
    def music(f, ss=0.0, g=0.0): bgm.append((len(b), f, ss, g))
    MAIN, RUSH, WONDER, END = "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", "なんでしょう？.mp3", "未来を創る君たちへ.mp3"
    def of(t=PEEK, v=SMUG): return ((TA, t), (PE, v))            # 会社：担当（左）とペプシ（右）
    def hm(a=NORM, f=THINK): return ((SH, a), (TO, f))           # 家：視聴者（左）と友だち（右）
    def iv(a=NORM): return ((SH, a), (SS, INV))                  # 出資者：視聴者（左）と出資者（右）
    def ct(a=NORM, m=MARMOT): return ((SH, a), (SA, m))          # 裁判所：視聴者（左）と裁判所（右）

    # ---- つかみ（0秒目から見せ場） ----
    music(RUSH)
    b += [
        # 12/26 冒頭を作り直し（参考の冒頭＝1カットの中で物が飛ぶ・お金が飛ぶ・赤い筆文字・集中線）
        K(HOME, [(SH, SUR, 330)], 0, "コーラを飲むと\n戦闘機！？", [(0, "short_start_chirin", -6), (0.15, "whoosh_shu", -8), (1.2, "run_away_pyuun", -12)], {"zoom", "still"}, 2.7, "red", font="brush",
          sprites=harriers(3, 760, 470)),
        K(MEET, [(PE, PANIC, C)], 0, "本当に注文が\n来ました！", [(0, "game_mgs_alert", -5), (0.3, "coin_chariin", -8)], {"slide", "shake"}, 2.5, "red", font="brush",
          sprites=monies(9, -500, 900, 300, vy=40, vx=420)),
        duo(MEET, of(AWK, PANIC), 0, "約25億円\nです", [(0, "explosion_doon", -6)], {"lines", "big"}, 2.0, "red", font="dela"),
        duo(MEET, of(PEEK, STUN), 1, "は！？", [(0, "kon", -4)], {"shake"}, 1.0, "red"),
        fact(MEET, "約7600万円で\n約25億円の戦闘機を注文", [(0.0, "explosion_doon", -6)], 2.9, "yellow"),
        duo(MEET, of(PEEK, PANIC), 1, "うちは\nコーラ屋だぞ！？", [(0, "hatena_mono_tilt", -6)], {"shake"}, 1.7, "red"),
        duo(MEET, of(DESK, PANIC), 0, "はい、在庫は\nコーラだけです", [(0, "spo", -5)], (), 1.9),
        card("この注文、\nどうなったのか？", [(0.0, "don_hit", -8)], 1.8, "yellow", {"big"}),
    ]
    HOOK = len(b)
    # ---- 1. CMを作る ----
    music(MAIN)
    b += [
        duo(MEET, of(PEEK, SMUG), 1, "世界的な\n[[コーラの会社]]です", [(0, "store_famima_entry_chime_arrive_welcome", -10)], {"flash"}, 2.3, place="1996年・アメリカ ペプシ", note=IMG, pic=USF, bubble=True),
        duo(MEET, of(PEEK, SMUG), 1, "うちの会社を\n3つで言ってみろ", [(0, "quiz_question_02", -10, 1.2)], (), 2.2),   # 12/26 ユーザー指定：「メモにしました」はメタ発言なので、場面の中のセリフに
        *sheet("03_pepsi/memo_pepsi", MEET, of(DESK, SMUG), [(0, "peta", -6)],
               [(0, "1893年生まれ、\nライバルはコカ・コーラ"), (0, "売上は\n約[[920億ドル]]です", (0, "pinpoon_correct", -10))]),
        ph("cola", of(PEEK, SMUG), 1, "[[ライバル]]のコーラに\n負けられない！", [(0, "game_smash_ready_go", -8, 1.2)], 2.4, MEET, d=PH3)
        or duo(MEET, of(PEEK, SMUG), 1, "ライバルのコーラに\n負けられない！", [(0, "game_smash_ready_go", -8, 1.2)], (), 2.0),
        duo(MEET, of(PEEK, SMUG), 1, "飲んでポイントを集めると\n景品がもらえるぞ！", [(0, "pafu", -6)], (), 2.5, "yellow"),
        duo(MEET, of(DESK, SMUG), 0, "Tシャツが[[75点]]、\n革ジャンが[[1450点]]です", [(0, "coin_chariin", -8)], (), 2.5),
        trio(MEET, (TA, PEEK), (TS, TEE), (PE, SMUG), 1, "どうも、Tシャツ。\nお手ごろの[[75点]]です", [(0, "pikon", -8)], {"flash"}, 1.6),
        duo(MEET, of(PEEK, SMUG), 1, "CMの最後に\n派手なのがほしい", [(0, "button_22", -8)], (), 2.0),
        ph("school", of(RIZZ, SMUG), 0, "高校生が戦闘機で\n学校に来る、はどうです？", [(0, "idea_newtype_01", -8)], 3.0, MEET, d=PH3, note=IMGN,
           sprites=harriers(1, 960, 300, w=520, vy=22, front=True))
        or duo(MEET, of(RIZZ, SMUG), 0, "高校生が戦闘機で\n学校に来る、はどうです？", [(0, "idea_newtype_01", -8)], (), 2.6),
        duo(MEET, of(PEEK, GLAD), 1, "最高だ！\n何点にする？", [(0, "power_up", -8)], (), 1.7, "yellow"),
        duo(MEET, of(RIZZ, GLAD), 0, "[[700万点]]で", [(0, "price_display", -8)], (), 1.3),
        trio(MEET, (TA, PEEK), (JT, JET), (PE, SMUG), 1, "どうも、景品の\n戦闘機です", [(0, "anime_yugioh_summon_powerful_appearance", -10, 1.6)], {"flash"}, 1.7),
        trio(MEET, (TA, PEEK), (JT, JET), (PE, SMUG), 2, "700万点も\n集めるやつ、いるか？", [(0, "question_hatena_maou", -8)], (), 2.1),
        trio(MEET, (TA, RIZZ), (JT, JET), (PE, SMUG), 0, "絶対いません", [(0, "button_42", -8)], (), 1.3),
        duo(MEET, of(RIZZ, SMUG), 0, "「冗談です」の字幕は\n入れますか？", [(0, "button_03", -8)], (), 2.1),
        duo(MEET, of(RIZZ, SMUG), 1, "いらん。だれも\n本気にしない", [(0, "eat_taberu_01", -8)], (), 1.9),
        duo(MEET, of(PEEK, SMUG), 1, "よし、\n放送だ！", [(0, "whoosh_shu", -8)], (), 1.4),
        K(STUDIO, [(TA, RIZZ, 260)], None, "", [(0, "fanfare_pararappara", -8)], (), 3.2, pic=TV1, place="テレビのCM"),
        card("※カタログに戦闘機はありません", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 1.9),
    ]
    # ---- 2. 視聴者（視聴者と友だち、出資者） ----
    music(RUSH, 40.0)
    b += [
        duo(HOME, hm(), 0, "戦闘機、\n700万点だって", [(0, "peta", -5)], {"flash"}, 1.7, place="ある視聴者の家"),
        duo(HOME, hm(), 1, "何年飲んでも\n先に歯がなくなる", [(0, "boing_01", -8)], (), 1.6),
        duo(HOME, hm(), 0, "カタログの小さい字まで\n全部読んだ", [(0, "page_turn_01", -6)], (), 1.5),
        duo(HOME, hm(), 0, "ポイントは1点\n[[10セント]]で買える", [(0, "chirin", -8)], (), 2.1, "yellow"),
        duo(HOME, hm(), 0, "自分で集めるのは\n[[15点]]だけでいい", [(0, "pinpoon_correct", -8)], (), 2.0),
        duo(HOME, hm(NORM, THINK), 1, "残りの\n699万9985点は？", [(0, "boing_03", -8)], (), 1.9),
        duo(HOME, hm(), 0, "全部、買う", [(0, "coin_chariin", -8)], (), 1.2, "yellow"),
        duo(HOME, hm(NORM, THINK), 1, "……ってことは？", [(0, "tereterere", -10)], (), 1.4),
        duo(HOME, hm(RICH, THINK), 0, "[[約70万ドル]]で\n戦闘機が買える", [(0, "shock_piano", -8, 1.5)], {"zoom"}, 2.0),
        duo(HOME, hm(RICH, THINK), 1, "戦闘機の値段は？", [(0, "kaan", -8)], (), 1.4),
        ph("harrier", hm(RICH, THINK), 0, "調べておいた。\nこれが[[ハリアー]]だ", [(0, "page_turn_01", -6)], 2.6, HOME, d=PH3, note=PHN)
        or duo(HOME, hm(RICH, THINK), 0, "調べておいた。\nこれがハリアーだ", [(0, "page_turn_01", -6)], (), 2.0),
        *([K(HARV, [(SH, RICH, 250), (TO, THINK, 1670)], 0, "飛んでる所も\n[[見つけた]]", [(0, "rumble_gogogo", -12, 2.6)], {"flash"}, 2.8, note=HARN),
           K(HARV, [(SH, RICH, 250), (TO, SUR, 1670)], 1, "……[[真上に]]\n浮いてるぞ！？", [(0, "question_hatena_maou", -8)], (), 2.6, note=HARN, bgt=2.8)] if HARV else []),   # 12/27 ユーザー提供の実写の映像
        *sheet("03_pepsi/memo_harrier", HOME, hm(RICH, THINK), [(0, "card_place", -5)],
               [(0, "1機 約[[2300万ドル]]\n以上だ"), (1, "「民間には売れない」\nとも書いてあるぞ", (0, "boing_01", -8))]),
        duo(HOME, hm(RICH, THINK), 0, "そこは\n見なかった", [(0, "taiko_don", -6)], (), 1.6),
        K(HOME, [], None, "", [(0, "doon_heavy", -6)], {"dark"}, 4.0, pic=BR),
        duo(HOME, hm(RICH, THINK), 1, "日本円だと 約7600万円で\n約[[25億円]]の戦闘機だ", [(0, "pinpoon_note", -8)], (), 2.9, pic=JPF, bubble=True),
        pop((TO, YELL), "97%引きじゃねえか！！", [(0, "scream_woman_shock_horror", -10, 1.6)], "orange", 1.9),
        duo(HOME, hm(NORM, GLARE), 0, "問題は、70万ドルが\nないこと", [(0, "boing_fail", -8)], (), 2.0),
        duo(HOME, hm(NORM, GLARE), 1, "いちばん\n大事な所だろ", [(0, "kote", -6)], (), 1.2),
        duo(HOME, hm(HAPPY, GLARE), 0, "お金持ちに\n相談してくる", [(0, "run_away_pyuun", -10)], (), 1.7, "yellow"),
        duo(LOUNGE, iv(), 0, "戦闘機が97%引きで\n買える話があります", [(0, "sparkle_kirakira_01", -10)], {"whip"}, 2.5, place="出資者のところ"),
        duo(LOUNGE, iv(), 1, "……どこで\n売ってるんだ？", [(0, "question_mark_pop_confused_huh", -8)], (), 1.7),
        duo(LOUNGE, iv(), 0, "コーラの会社です", [(0, "pa", -8)], (), 1.3),
        duo(LOUNGE, iv(), 1, "戦闘機、\nどこに置くんだ？", [(0, "hatena_mono_tilt", -6)], (), 1.7),
        duo(LOUNGE, iv(), 0, "届いてから\n考えます", [(0, "silly", -8)], (), 1.5),
        duo(LOUNGE, iv(HAPPY), 1, "よし、乗った", [(0, "game_coin_get_money_gain_happy", -6)], (), 1.3, "yellow"),
        fact(LOUNGE, "出資者から 約70万ドルを集めた\n（人数は4人とも5人とも）", [(0.0, "taiko_dodon_01", -6)], 2.9),
        K(POST, [(SH, HAPPY, 300)], None, "", [(0, "switch_press", -5)], {"flash"}, 3.0, pic=CK, place="郵便局"),
        duo(POST, hm(HAPPY, GLARE), 0, "ラベル15点分と\n小切手を送った", [(0, "card_place", -5)], (), 2.0),
        duo(POST, hm(HAPPY, GLARE), 1, "戦闘機の送料が\n10ドルなわけあるか", [(0, "boing_02", -8)], (), 2.0),
        emo((SH, HAPPY), "戦闘機、\n宅配で来るかな", "ureshii", [(0, "shine_kira_01", -10)], 2.2),
    ]
    # ---- 3. ペプシが気づく ----
    music(WONDER, 60.0)
    b += [
        duo(OFFICE, of(AWK, SMUG), 0, "あの……\n景品の注文ですが", [(0, "idea_newtype_01", -8)], {"flash"}, 1.8, place="ペプシの事務所"),
        duo(OFFICE, of(AWK, SMUG), 1, "Tシャツか？\n革ジャンか？", [(0, "button_13", -8)], (), 1.7),
        solo(OFFICE, (TA, AWK), "……戦闘機です", [(0, "game_undertale_encounter", -6)], {"dark"}, 1.5),
        solo(OFFICE, (PE, STUN), "…………戦闘機？", CONAN, {"zoom"}, 1.6),
        duo(OFFICE, of(AWK, STUN), 1, "いたずら\nだろ？", [(0, "button_17", -8)], (), 1.3),
        duo(OFFICE, of(DESK, STUN), 0, "小切手が\n[[70万8ドル50セント]]", [(0, "game_aceattorney_evidence_added", -8)], (), 2.3),
        duo(OFFICE, of(DESK, STUN), 1, "……送料まで払ってる。\nまじめか", [(0, "vibraslap", -8)], (), 1.6),
        pop((PE, PANIC), "本気じゃねえか！！", [(0, "anime_broly_dedeen", -7, 1.9, 2.0)], "purple", 2.0),
        trio(OFFICE, (TA, PEEK), (JT, JET), (PE, PANIC), 2, "戦闘機！\nうちに在庫は！？", [(0, "game_aceattorney_ping", -6)], {"flash"}, 1.9),
        trio(OFFICE, (TA, PEEK), (JT, JET), (PE, PANIC), 1, "ぼく、軍のものです。\n景品じゃないです", [(0, "bleep_short_01", -10)], (), 1.6),
        trio(OFFICE, (TA, PEEK), (JT, JET), (PE, PANIC), 2, "だよな！！", [(0, "tsukkomi_bashi", -5)], {"shake"}, 1.2, "red"),
        duo(OFFICE, of(AWK, PANIC), 1, "CMに「冗談です」は\n入れてなかったのか！？", [(0, "game_aceattorney_desk_slam", -4)], {"shake"}, 2.3, "red"),
        duo(OFFICE, of(AWK, PANIC), 0, "だれも本気に\nしないと……", [(0, "tom_high_maou", -8)], (), 1.6),
        duo(OFFICE, of(AWK, PANIC), 1, "「あれは冗談です」と\n返事を書け", [(0, "button_26", -8)], (), 2.2),
        duo(OFFICE, of(PEEK, SMUG), 0, "おわびに\n何か入れますか？", [(0, "button_09", -8)], (), 1.7),
        duo(OFFICE, of(PEEK, SMUG), 1, "コーラの無料券でも\n入れておけ", [(0, "papa", -8)], (), 1.9),
        fact(OFFICE, "ペプシの返事\n「戦闘機は笑いのための演出です」", [(0.0, "bell_tower_goon", -10, 2.0)], 3.0),
        duo(HOME, hm(HAPPY, THINK), 0, "ペプシから\n返事が来た！", [(0, "pikoon_retro", -8)], {"whip"}, 1.6),
        duo(HOME, hm(NORM, THINK), 1, "戦闘機は？", [(0, "jan", -8)], (), 1.0),
        duo(HOME, hm(NORM, THINK), 0, "コーラの無料券が\n入ってた", [(0, "chin_bell_failure_sad_ending", -8)], (), 1.5),
        duo(HOME, hm(NORM, HUHC), 1, "はぁ？", [HUH], (), 1.1),
        pop((SH, SUR), "戦闘機を\nよこせーー！！", [(0, "game_rockman_death_tiun_fail_game_over", -8)], "blue", 1.9),
    ]
    # ---- 4. 裁判 ----
    music(MAIN, 20.0)
    b += [
        card("争いは\n裁判所へ", [(0.0, "sword_draw", -8)], 1.7),
        duo(ARMY, ((TA, AWK), (KB, GRAY)), 0, "あの戦闘機、\n民間に売れますか？", [(0, "rumble_gogogo", -10, 1.6)], {"flash"}, 2.1, place="国防総省", note=IMG),
        duo(ARMY, ((TA, AWK), (KB, GRAY)), 1, "武器を全部外さないと\n[[売れません]]", [(0, "shield_block", -8)], (), 2.3),
        duo(ARMY, ((TA, AWK), (KB, GRAY)), 0, "ですよね……", [(0, "puni", -6)], (), 1.2),
        duo(COURT, ct(RICH), 0, "CMで700万点って\n言ったよね？", [(0, "gong_kaan", -10)], {"whip"}, 2.0, place="ニューヨークの連邦地裁"),
        duo(COURT, ct(RICH), 0, "払ったんだから\n戦闘機をください", [(0, "eat_paku", -6)], (), 2.1),
        duo(COURT, ct(RICH), 1, "理由は3つ\nあります", [(0, "quiz_den", -8)], (), 1.5),
        duo(COURT, ct(NORM), 1, "1つ目。CMは契約の\n[[申し込み]]ではありません", [(0, "taiko_kaka", -8)], (), 2.7),
        duo(COURT, ct(NORM), 1, "2つ目。まともな人なら\n[[本気]]だと思いません", [(0, "snare_maou", -8)], (), 2.6),
        duo(COURT, ct(NORM), 1, "3つ目。書面の\n[[契約]]がありません", [(0, "cymbal_light_maou", -8)], (), 2.3),
        duo(COURT, ct(SUR), 0, "でも「冗談です」って\n書いてなかった！", [(0, "meme_inmu_desk_slam", -8)], {"shake"}, 2.2, "red"),
        duo(COURT, ct(SUR), 1, "高校生が戦闘機で\n登校する時点で", [(0, "suupo", -8)], (), 2.1),
        duo(COURT, ct(SUR, SCREAM), 1, "冗談に\n決まってるでしょ！", [cat(SCREAM, 0.0, -6, 0.0, 1.2), (0, "game_aceattorney_desk_slam_02", -6)], {"shake"}, 2.0, "red", emo="oko"),
        ph("court", ct(SUR), None, "1999年8月 [[ペプシの勝ち]]\n2000年4月 控訴審も同じ", [(0.0, "doon_movie", -8, 1.8)], 3.1, COURT, d=PH3, note=IMGN)
        or fact(COURT, "1999年8月 ペプシの勝ち\n2000年4月 控訴審も同じ", [(0.0, "doon_movie", -8, 1.8)], 2.9),
        solo(COURT, (SH, WAIL), "ぼくの戦闘機がぁぁ", [cat(WAIL, 0.0, -5, 0.0, 1.8)], {"shake"}, 1.8, "red"),
        duo(COURT, ct(NORM), 0, "じゃあ、ぼくの\n70万ドルは？", [(0, "question_mark_pop_confused_huh", -8)], (), 1.9),
        duo(COURT, ct(NORM), 1, "小切手は\n[[使われていません]]", [(0, "pinpon_notice", -8)], (), 2.0),
        duo(COURT, ct(HAPPY), 0, "それは\nよかった……", [(0, "tear_drop", -6)], (), 1.5),
    ]
    # ---- 5. その後 ----
    b += [
        duo(MEET, of(PEEK, SMUG), 1, "勝ったが、\nもうこりごりだ", [(0, "boon_small", -6)], {"flash"}, 1.9, place="そのころ・ペプシ"),
        duo(MEET, of(PEEK, SMUG), 1, "CMを直せ", [(0, "jump_low", -8)], (), 1.1),
        duo(MEET, of(DESK, SMUG), 0, "何点に\nしますか？", [(0, "cursor_move_01", -8)], (), 1.4),
        duo(MEET, of(PEEK, SMUG), 1, "[[7億点]]だ", [(0, "explosion_bokaan", -10)], (), 1.3, "yellow"),
        K(STUDIO, [(TA, PEEK, 260)], None, "", [(0, "game_zelda_puzzle_solved_mystery_cleared", -10)], (), 3.2, pic=TV2, place="直したCM"),
        duo(MEET, of(PEEK, SMUG), 1, "「冗談です」とも\n入れておけ", [(0, "page_turn_02", -6)], (), 1.9),
        duo(MEET, of(DESK, SMUG), 0, "7億点は\n[[7000万ドル]]です", [(0, "bleep_short_02", -8)], (), 1.8),
        duo(MEET, of(RIZZ, STUN), 0, "これなら戦闘機が\n2機買えます", [(0, "silly", -8)], (), 2.0),
        duo(MEET, of(AWK, PANIC), 1, "買うな！！", [(0, "tsukkomi_bishi", -4)], {"shake"}, 1.4, "red", emo="oko"),
        fact(HOME, "2022年 この話は Netflix の\nドキュメンタリーになった", [(0.0, "chime_announce", -12, 1.8)], 3.0),
        duo(HOME, hm(NORM, THINK), 1, "26年たっても\n話題になってるぞ", [(0, "anime_shinchan_taraan", -8)], (), 2.0),
        duo(HOME, hm(HAPPY, THINK), 0, "戦闘機は\n来なかったけどね", [(0, "deflate_hyororo", -16, 1.0)], (), 1.9),
    ]
    # ---- 6. 総括 → オチ ----
    music(END, 0.78)
    b += [
        card("まとめ", [(0.0, "hyoshigi_01", -8)], 1.2, "yellow", {"big"}),
        *sheet("03_pepsi/memo_after", MEET, of(PEEK, SMUG), [(0, "card_flip", -6)],
               [(0, "1999年に\n勝ちました"), (1, "CMは[[7億ポイント]]に\n直したからな", (0, "beben", -8))]),
        K(None, [], None, "CMに「戦闘機 [[700万ポイント]]」と出した", [(0, "button_39", -8)], (), 3.4,
          recap=trio(MEET, (TA, PEEK), (JT, JET), (PE, SMUG), 0, "集める人は\n[[絶対いません]]")),
        K(None, [], None, "ポイントは買えたので、[[約70万ドル]]で注文が来た", [(0, "click_tap_select_button", -8)], (), 3.6,
          recap=duo(HOME, hm(RICH, THINK), 0, "[[97%引き]]で\n戦闘機が買える")),
        K(None, [], None, "裁判所は「[[冗談なのは明らか]]」とペプシを勝たせた", [(0, "cursor_move_02", -8)], (), 3.6,
          recap=duo(COURT, ct(SUR), 1, "まともな人なら\n[[本気]]だと思いません")),
        K(None, [], None, "ペプシはCMを[[7億ポイント]]に直した", [(0, "pi", -9)], (), 3.2,
          recap=duo(MEET, of(PEEK, SMUG), 1, "「[[冗談です]]」とも\n入れておけ")),
        duo(HOME, hm(NORM, THINK), 1, "7000万ドルあれば\nふつうに買えるな", [(0, "thinking_time", -12, 1.4)], {"flash"}, 2.2, place="その後・視聴者の家"),
        duo(HOME, hm(HAPPY, THINK), 0, "……集めるか", [(0, "sit_cute_chokon", -6)], (), 1.3, "yellow"),
        pop((TO, YELL), "やめろーー！！", [(0, "game_smash_finish", -8, 1.5)], "purple", 1.7),
        K(M.SUB, [], None, "", [(0, "tv_atsumori", -14, 1.0)], (), 4.0),
    ]
    b = [x for x in b if x is not None]   # 資料がないコマは入れない
    shout(b)
    pace(b, HOOK)
    return b, bgm


if __name__ == "__main__":
    b, bgm = cuts()
    if "--sheet" in sys.argv:
        k0 = int(sys.argv[sys.argv.index("--sheet") + 1])
        N.sheet(b[k0:k0 + 48], os.path.join(N.D.HERE, "out", "news_03_sheet.jpg"), 6)
        print(len(b), round(sum(x["dur"] for x in b), 1))
    else:
        (N.remix if "--audio" in sys.argv else N.run)(b, os.path.join(N.D.HERE, "out", "news_03_pepsi.mp4"), bgm)   # --audio＝音だけ直す
