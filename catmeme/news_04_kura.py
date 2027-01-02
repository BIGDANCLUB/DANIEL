"""ニュース解説の猫ミーム #4：くら寿司の「ちいかわ」コラボ中止（12/27 ユーザー指定）。

python3 catmeme/news_04_kura.py → out/news_04_kura.mp4（--sheet N で見本だけ・--audio で音だけ直す）
事実（検索の要約で確認・12/27。記事の本文はこの環境から読めていない。数字は報道による）：
- 2026年8月21日、くら寿司が人気キャラクター「ちいかわ」とのコラボを開始。9月30日までの予定だった
  中身：くじ「ビッくらポン！」のコラボ景品、湯のみと寿司皿のプレゼント、コラボメニュー
- フリマサイトに景品が大量に出品されていた。配り始める前からの出品もあった → 社内で調べると、1つの店で従業員が景品を持ち出していた
  （会社の発表は「当社の従業員による不正行為が判明」。報道は「景品を横領し、フリマサイトで売った疑い」）
- 9月5日に発表し、9月6日の営業開始から全部とりやめ（始まって16日。予定は41日間）
- おわびとして 9月6日・7日の2日間、全品10%引き。有人レジか店員の呼び出しで専用バーコードを読む方式で、セルフレジでは引かれず批判が出た
- 9月7日、警察への相談と、フリマの会社（メルカリ）が不正に手に入れた疑いのある出品を消していることを公表。被害額・被害届・処分の中身は公表していない
- 景品は鍵つきの倉庫で管理していたと報じられた。会社は「まだ発覚していない犯行の可能性も含めて調査」と回答
- 株価：9月7日は 1740円 → 1696円（-2.53%）。日経平均は2%超の上昇。出来高は7.8倍。翌8日は 1739円
- 配れなかった寿司皿は、LINEの抽選で100万名に。11月25日の初日に当選の枠がうまって終了
- 12月10日発表の2026年10月期決算：売上高 2587億9300万円（6年連続で過去最高）、営業利益 40億6200万円（25.6%減）、純利益 18億1900万円（49.6%減）
  コラボ中止の特別損失 4億5400万円（内訳は非公表。報道は「景品の仕入れや廃棄の費用など」）。純利益は2年前 36億円 → 今期 18億円 → 来期の予想 5億円
- 弁護士の解説：会社が従業員に損害賠償を求めることは考えられる
12/27 の調べ直し（検索の要約・記事の本文は未読）：
- コラボは4回目。くじの景品は フィギュア5種・缶バッジ8種・アクリルマグネット8種の全21種。会計 税込3000円ごとの先着プレゼントは ミニ巾着 → 湯のみ → 寿司皿の順（寿司皿は配る前に中止）
- 2026年10月期：純利益の会社予想は30億円だった。既存店の客数は 4.3%減。へった理由は 魚などの仕入れ値と人件費の上昇、コラボ中止（売る機会をなくした＋景品や食材の廃棄など）
- 2027年10月期の予想：売上高 2630億円（1.6%増）、営業利益 15億円（63.1%減）、純利益 5億円（約73%減）。市場の予想（31億円）を大きく下回り、12月11日の株価は一時 7.2%安
  理由（日経などの報道）：マグロなど魚の仕入れ値の上昇、人件費の増加、2027年4月に予定の飲食料品の消費税減税で外食が控えられる影響 → 来年へるのはコラボのせいではない、と動画の中で言う
12/27 ユーザー指定の直し：①コラボの中身を大きいメモでくわしく ②「どうも、◯◯です」は使わない（景品・株価の役はなくす） ③鍵つき倉庫の図はいらない ④同じ猫・同じBGMを続けない
  ⑤「…………前？」は特徴のある音の連打に ⑥中止の悪影響を大きく ⑦今年の成績は大きいメモで2ページ ⑧来年さらにへる理由を入れる ⑨ショッキングな曲・悲しい曲も使う
決まり：従業員は実在の人なので猫で演じない（字で伝えるだけ・「疑い」と書く）。会社は団体として猫にする。会話は想像。
「ちいかわ」の絵は出さない（名前だけ）。版権の音（game_ / anime_ / tv_ / store_）は使わない。
確かめられなかったので入れていない話：コラボ中の売上の伸び、店の行列、持ち出した数や人数、処分の中身。
"""
import os
import sys

import kaisetsu as N
import news_01_bitcoin as M
from dopa import cat
from kaisetsu import K, card
from dopa import renda
from news_01_bitcoin import C, HUH, IMG, _panel, _put, bg, duo, fact, pop, solo
from news_02_hoover import KITTEN, emo, pace, ph, shout
from PIL import ImageDraw

MEET, OFFICE, HOME = bg("", "bg78_agency_office"), bg("", "bg25_office_desk"), bg("", "bg02_room")
SOUKO, TRADE, FLEA, POLICE, SNS, PRESS = bg("", "bg86_product_shelf"), bg("", "bg01_us_ai_office"), bg("", "bg90_phone_post"), bg("", "bg77_police_station"), bg("", "bg09_sns"), bg("", "bg07_press")
KR, TA, KY, TO, MS = "くら寿司", "担当", "お客さん", "友だち", "お店"
# 12/27 ユーザー指定「同じ素材が続きすぎ。もっと切り替えて」→ 役ごとに猫を何匹も用意して、ほぼ1コマごとに変える（だれなのかは名札で分かる）。「どうも、◯◯です」の物の役（景品・株価）はなくした
SMUG, PANIC, STUN, CRY, GLAD = M.SMUG, M.PANIC, M.STUN, M.CRY, M.GLAD                                        # くら寿司
SHOW, FLIP, RAGE, GRUMP, OLD, DOGS = "showoff_gojo_cosplay_cat", "flip_emo_cat_hair", "rage_talking_cat", "meow_ragdoll_chubby_cat", "sleepy_old_memories_cat", "sad_black_dog"
PEEK, RIZZ, DESK, AWK = M.PEEK, "slack_nail_filing_cat", M.DESK, "sad_looking_away_tabby"                    # 担当
TALK, WIDE, COUNT, SULK = "talk_orange_white_sitting_cat", "stare_tabby_wide_eyes_cat", "money_counting_orange_cat", "sulk_hungry_cat"
NORM, SUR, WAIL, KIT = M.NORM, M.SUR, M.WAIL, KITTEN                                                         # お客さん
EXC, EAT, EAT2, GF, HAM, PHONE = "excited_hodomoe_city_cat", "eat_pop_cat", "eat_crunchy_cat_luna", "happy_girlfriend_dance_cat", "happy_hamster_open_arms", "scream_phone_orange_cat"
THINK, GLARE, YELL, HUHC = M.THINK, M.GLARE, M.YELL, M.HUHC                                                  # 友だち
LYING, PUNCH, IGN, LAUGH, ALOHA = "stare_lying_tabby_cat", "punch_tabby_cat_reach", "ignore_orange_cat_sniffed", "laugh_laughing_dog", "stare_aloha_gray_cat"
CALL, COOK, MOP, MEOWK, WAVE, MARM = "call_customer_service_cat", "cook_wok_ladle_tabby_cat", "clean_mopping_orange_cat", "meow_gray_white_kitten", "wave_waving_cat", "stare_standing_marmot"   # お店
N.SCALE.update({CALL: 1.05})
JPF = N.bubble(N.flag("jp", 340), "r")
PH4 = os.path.join(N.D.HERE, "backgrounds", "news", "04_kura")   # 実写の写真（12/28 ユーザー提供：看板 sign・寿司皿 sushi・店内 store）。README.md に中身と注意
# 12/28 ユーザー指定：店の場面は、AIで作った寿司屋の絵（bg46_sushi_counter）を使わず、くら寿司の写真を背景にする。KSTORE＝店内（提灯）／KPLATE＝寿司皿／KSIGN＝看板／KFRONT＝店の入口（「使ってよい」と言われた写真）
KSTORE, KPLATE, KSIGN, KFRONT = (os.path.join(PH4, n + ".png") for n in ("bg_store", "bg_sushi", "bg_sign", "bg_front"))
GIFT, NOPE = N.emoji("\U0001F381", 260), N.emoji("\U0001F6AB", 300)
PARIN = renda("glass_break_01", 4, 0.13, 0.0, -3, cut=0.15) + [(0.5, "doon_heavy", -6)]   # 12/27 ユーザー指定「連打に力がない。もっと特徴的な音を」→ ガラスが割れる音の連打（パリパリパリパリーン）＋ドーン。版権の音ではない


def gifts(n, x0, x1, y0, front=0):
    """景品の箱を n 個、ふわふわ浮かべる"""
    return [dict(img=GIFT, x=x0 + (x1 - x0) * k / max(1, n - 1), y=y0 + (k % 2) * 150, w=210 + (k % 3) * 40, mo="pop", ph=k * 0.23, wob=8, amp=16, t0=0.07 * k, front=k < front) for k in range(n)]


def big(name, bg_, says, se=(), dur=2.7):
    """大きいメモ（kaisetsu.bigmemo）。猫は担当（左）とくら寿司（右）"""
    return N.bigmemo("04_kura/" + name, bg_, (TA, KR), says, se, dur)


# ---------------- 図（全部こちらで描いたイメージ。会社の資料や画面ではない） ----------------
def timeline():
    im = _panel(1280, 480)
    d = ImageDraw.Draw(im)
    x0, x1, y = 110, 1170, 250
    xs = x0 + (x1 - x0) * 16 / 41
    d.rounded_rectangle((x0, y - 26, x1, y + 26), 26, fill=(215, 220, 230, 255))
    d.rounded_rectangle((x0, y - 26, xs, y + 26), 26, fill=(225, 40, 40, 255))
    for x, a, c_ in ((x0, "8月21日", "コラボ開始"), (xs, "9月6日", "中止"), (x1, "9月30日", "終わる予定だった")):
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(20, 30, 60, 255))
        _put(im, a, 54, min(max(x, 200), 1070), y - 100)
        _put(im, c_, 48, min(max(x, 200), 1010), y + 90, (200, 40, 40) if c_ == "中止" else (20, 30, 60))
    _put(im, "41日の予定が、16日で終わった", 60, 640, 425, (200, 40, 40))
    return im


def stock():
    im = _panel(1180, 540)
    d = ImageDraw.Draw(im)
    pts = [(190, 190), (590, 300), (990, 195)]
    d.line(pts, fill=(60, 120, 230, 255), width=12, joint="curve")
    for (x, y), a, v, c_ in zip(pts, ("9月4日", "9月7日", "9月8日"), ("1740円", "1696円", "1739円"), ((20, 30, 60), (210, 20, 20), (20, 30, 60))):
        d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=c_ + (255,))
        _put(im, v, 72, x, y - 78 if c_[0] < 100 else y + 78, c_)
        _put(im, a, 42, x, 468, (90, 90, 90))
    _put(im, "くら寿司の株価（終値）", 44, 590, 60)
    _put(im, "※イメージ図", 26, 1070, 510, (120, 120, 120))
    return im


def profit():
    im = _panel(1180, 560)
    d = ImageDraw.Draw(im)
    _put(im, "くら寿司の純利益", 46, 590, 60)
    for k, (a, v, lab, c_) in enumerate((("2年前", 36, "約36億円", (60, 120, 230)), ("今年", 18, "約18億円", (225, 40, 40)), ("来年の予想", 5, "約5億円", (150, 150, 160)))):
        x = 230 + 360 * k
        h = int(300 * v / 36)
        d.rectangle((x - 80, 440 - h, x + 80, 440), fill=c_ + (255,))
        _put(im, lab, 56, x, 440 - h - 45, c_)
        _put(im, a, 42, x, 490)
    return im


TL, STK, PF = timeline(), stock(), profit()


def cuts():
    b, bgm = [], []
    def music(f, ss=0.0, g=0.0): bgm.append((len(b), f, ss, g))
    MAIN, RUSH, WONDER, END = "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", "なんでしょう？.mp3", "未来を創る君たちへ.mp3"
    KAMI, SAD, LOFI = "神の怒り.mp3", "手紙のさよなら.mp3", "2_23_AM.mp3"   # 12/27 ユーザー指定：ほんわかした曲ばかり続けない。ショッキングな曲（神の怒り）・悲しい曲（手紙のさよなら）を場面で切り替える
    def of(t=PEEK, v=SMUG): return ((TA, t), (KR, v))            # 会社：担当（左）とくら寿司（右）
    def hm(a=NORM, f=THINK): return ((KY, a), (TO, f))           # お客さん（左）と友だち（右）
    def md(a=NORM, m=CALL): return ((KY, a), (MS, m))            # 店：お客さん（左）とお店（右）

    # ---- つかみ（0秒目から見せ場。①何が起きた ②なぜ ③だれが ④いくらの損、の順） ----
    music(RUSH)
    b += [
        K(KFRONT, [(KY, EXC, 330)], 0, "ちいかわの景品を\nもらいに来た！", [(0, "short_start_chirin", -6), (0.2, "shine_kira_01", -10)], {"zoom", "still"}, 2.6, "red", font="brush",
          sprites=gifts(4, 820, 1640, 760)),
    ]
    music(KAMI, 0.2, -3)
    b += [
        K(KSIGN, [(MS, CALL, 400)], 0, "コラボは今日で\n中止になりました", [(0, "pc_warning", 2), (0.35, "buzzer_wrong", -10)], {"slide", "shake"}, 2.6, "red", font="brush",
          sprites=[dict(img=NOPE, x=1590, y=620, w=320, mo="pop", t0=0.15, amp=8, front=False)]),
        duo(KSTORE, md(SUR, MARM), 0, "は！？", [(0, "kon", -4)], {"shake"}, 1.0, "red"),
        duo(MEET, of(AWK, PANIC), 0, "景品が、配る前から\nフリマで売られてました", [(0, "shock_piano", -6, 1.6)], (), 2.9),
        duo(MEET, of(WIDE, RAGE), 1, "だれが\n売ったんだ！？", [(0, "hit_dogo_maou", -8)], {"shake"}, 1.7, "red"),
        duo(MEET, of(AWK, STUN), 0, "……うちの\n従業員です", [(0, "explosion_doon", -6)], {"lines", "big"}, 2.2, "red", font="dela"),
        fact(MEET, "コラボは16日で中止。\n損失は 4億5400万円", [(0.0, "doon_heavy", -8)], 3.0, "yellow"),
        card("なぜ、こんなことに\nなってしまったのか？", [(0.0, "don_hit", -8)], 2.9, "yellow", {"big"}),
    ]
    HOOK = len(b)
    # ---- 1. コラボを決める（担当とくら寿司） ----
    music(MAIN)
    b += [
        duo(MEET, of(PEEK, SMUG), 1, "日本の\n[[回転ずしチェーン]]です", [(0, "pinpon_notice", -12, 1.4)], {"flash"}, 2.4, place="2026年夏・くら寿司", note=IMG, pic=JPF, bubble=True),
        ph("sign", of(RIZZ, SHOW), 1, "この看板が\n[[くら寿司]]だ", [(0, "don_hit", -10)], 2.3, MEET, d=PH4),   # 12/28 ユーザー提供の写真（看板）
        duo(MEET, of(PEEK, SHOW), 1, "うちの名物は\nくじの[[景品]]だ", [(0, "quiz_question_01", -10, 1.2)], (), 2.0),
        ph("sushi", of(TALK, SMUG), 0, "皿を5枚入れると\nくじが1回できます", [(0, "pinpoon_correct", -10)], 2.6, MEET, d=PH4)   # 12/28 ユーザー提供の写真（寿司皿）
        or duo(MEET, of(TALK, SHOW), 0, "皿を5枚入れると\nくじが1回できます", [(0, "pinpoon_correct", -10)], (), 2.2),
        duo(MEET, of(PEEK, GLAD), 1, "この夏は人気キャラの\n[[ちいかわ]]とコラボだ！", [(0, "power_up", -8)], (), 2.5, "yellow"),
        duo(MEET, of(RIZZ, GLAD), 0, "今年でもう\n[[4回目]]です", [(0, "coin_chariin", -8)], (), 1.9),
        *big("memo_collab", MEET, [(0, "期間は8月21日から\n[[9月30日]]までです", (DESK, SMUG)), (0, "くじの景品は\nフィギュアなど[[全21種]]", (TALK, FLIP), (0, "pikon", -8)),
                                   (1, "湯のみや寿司皿の\nおまけもあるぞ", (PEEK, SHOW), (0, "shine_kiraan_maou", -10))], [(0, "peta", -6)]),
        duo(MEET, of(RIZZ, GLAD), 1, "ファンが店に\n来てくれるぞ", [(0, "hero_pose", -12, 1.2)], (), 1.8, "yellow"),
        duo(MEET, of(AWK, SMUG), 0, "ただ、人気の景品は\n[[高く転売]]されます", [(0, "button_42", -8)], (), 2.3),
        duo(MEET, of(SULK, GRUMP), 1, "配る前に\n盗まれたら大変だ", [(0, "question_hatena_maou", -8)], (), 1.9),
        duo(MEET, of(DESK, SMUG), 0, "鍵つきの倉庫で\n厳重に管理します", [(0, "shield_block", -8)], (), 2.1),
        duo(MEET, of(PEEK, GLAD), 1, "よし、\n完ぺきだ", [(0, "sparkle_kirakira_01", -10)], (), 1.5, "yellow"),
        card("※外からの泥棒には、\n完ぺきでした", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 1.9),
        fact(KSIGN, "8月21日 コラボ開始。\n全国のくら寿司で", [(0.0, "cheer_applause", -14, 1.8)], 2.6),
    ]
    # ---- 2. お客さん（お客さんと友だち） ----
    music(RUSH, 40.0)
    b += [
        duo(KSTORE, hm(EXC, THINK), 0, "ちいかわ、\n始まった！", [(0, "card_place", -5)], {"flash"}, 1.6, place="くら寿司の店", note=IMG),
        duo(KPLATE, hm(EAT, LYING), 1, "何皿\n食べる気だ？", [(0, "boing_01", -8)], (), 1.6),
        duo(KPLATE, hm(EAT2, LYING), 0, "景品が\n出るまで", [(0, "eat_paku", -6)], (), 1.4, "yellow"),
        duo(KPLATE, hm(EAT, HUHC), 1, "はぁ？", [HUH], (), 1.1),
        duo(KPLATE, hm(NORM, THINK), 0, "5皿でくじ1回。\n20皿なら4回だ", [(0, "price_display", -8)], (), 2.1),
        duo(KSTORE, hm(EAT2, GLARE), 1, "目的が寿司じゃ\nなくなってるぞ", [(0, "frying_pan_kaan", -8)], (), 2.0),
        emo((KY, HAM), "景品、\n当たった！", "ureshii", [(0, "bravo_applause", -12, 2.0)], 2.2),
        duo(FLEA, hm(NORM, ALOHA), 0, "フリマだと\nいくらするんだろう", [(0, "cursor_move_01", -8)], {"flash"}, 2.0, place="その夜・お客さんの家"),
        duo(FLEA, hm(SUR, ALOHA), 0, "景品が、もう\nたくさん出てる", [(0, "page_turn_01", -6)], (), 1.9),
        duo(FLEA, hm(SUR, IGN), 1, "当てた人が\n売ってるんだろ", [(0, "cursor_move_02", -8)], (), 1.8),
    ]
    music(KAMI, 0.2, -5)
    b += [
        duo(FLEA, hm(KIT, GLARE), 0, "……出品の日が、\n[[コラボの前]]だ", [(0, "freeze_kochiin", -8)], (), 2.2),
        pop((TO, YELL), "まだ配ってないだろ！！", [(0, "scream_woman_shock_horror", -10, 1.6)], "orange", 1.9),
        duo(HOME, hm(PHONE, PUNCH), 0, "じゃあ、これ\nだれが出したんだ！？", [(0, "tsukkomi_bashi", -6)], {"shake"}, 2.0, "red"),
    ]
    # ---- 3. 会社が気づく ----
    music(WONDER, 60.0)
    b += [
        duo(OFFICE, of(AWK, SMUG), 0, "あの……フリマに\n景品が大量に出てます", [(0, "idea_newtype_01", -8)], {"flash"}, 2.3, place="くら寿司の本社", note=IMG),
        duo(OFFICE, of(AWK, FLIP), 1, "転売だろ。\nそれは想定内だ", [(0, "button_13", -8)], (), 1.9),
        solo(OFFICE, (TA, WIDE), "……コラボが始まる前の\n出品があります", [(0, "gong_dora_jaan", -6, 1.5)], {"dark"}, 2.4),
    ]
    music(KAMI, 0.2, -4)
    b += [
        solo(OFFICE, (KR, STUN), "…………前？", PARIN, {"zoom", "shake"}, 2.0),
        duo(OFFICE, of(SULK, RAGE), 1, "まだ配ってないのに\nなぜ売られてる！？", [(0, "armor_damage_hit", -10)], {"shake"}, 2.1, "red"),
        duo(OFFICE, of(PEEK, PANIC), 1, "すぐ調べろ！", [(0, "taiko_dodon_02", -6)], (), 1.3),
        fact(SOUKO, "社内で調べると、1つの店で\n従業員が景品を持ち出していた", [(0.0, "bell_tower_goon", -10, 2.0)], 3.3),
        card("※フリマで売った疑い。\n会社は警察に相談した", [(0.0, "hyoshigi_02", -8)], 2.6),
    ]
    music(WONDER, 75.0)
    b += [
        duo(OFFICE, of(AWK, RAGE), 1, "鍵つきの倉庫に\n入れてただろ！？", [(0, "punch", -8, 1.0)], {"shake"}, 2.0, "red"),
        duo(OFFICE, of(DESK, PANIC), 0, "どう持ち出したかは\nまだ調べてます", [(0, "bleep_short_01", -10)], (), 2.1),
        fact(OFFICE, "働く人は取材に「決まりは厳しかったが\n店によってはゆるい所もあった」", [(0.0, "page_turn_01", -6)], 3.4),
        duo(OFFICE, of(PEEK, GRUMP), 1, "全部の店を\n見張れるか！", [(0, "kon", -4)], (), 1.7),
        duo(OFFICE, of(WIDE, RAGE), 1, "泥棒は外じゃなくて\n中にいたのか！！", [(0, "explosion_chudoon", -4, 1.9)], {"shake"}, 2.3, "red", emo="oko"),
    ]
    # ---- 4. 中止を決める ----
    music(LOFI, 0.6)
    b += [
        duo(MEET, of(PEEK, PANIC), 0, "どうします？\nその店だけ止めますか", [(0, "xylophone_transition", -10)], {"whip"}, 2.3, place="9月5日・会議室", note=IMG),
        duo(MEET, of(PEEK, GRUMP), 1, "ほかの店は\n大丈夫と言えるか？", [(0, "button_39", -8)], (), 2.0),
        duo(MEET, of(AWK, STUN), 0, "……言い切れません。\nまだ調べてる途中です", [(0, "tom_high_maou", -8)], (), 2.4),
        duo(MEET, of(SULK, STUN), 1, "景品を正しく\n配れる保証がない", [(0, "vibraslap", -8)], (), 2.0),
        duo(MEET, of(COUNT, OLD), 0, "やめると、仕入れた景品も\n食材もむだになります", [(0, "button_03", -8)], (), 2.6),
        duo(MEET, of(RIZZ, SMUG), 1, "信用をなくす方が\n高くつく", [(0, "sword_shakiin", -10)], (), 1.9),
        duo(MEET, of(PEEK, RAGE), 1, "全店で\n中止だ", [(0, "explosion_bokaan", -8)], {"lines", "big"}, 2.2, "red", font="dela"),
    ]
    music(SAD, 1.0, 2)
    b += [
        fact(MEET, "9月5日に発表。\n9月6日の朝から全部とりやめ", [(0.0, "hyoshigi_01", -8)], 3.0, "yellow"),
        *big("memo_stop", MEET, [(0, "景品も湯のみも、寿司皿も\n限定メニューもです", (DESK, CRY)), (1, "まだ[[16日]]しか\nやってないぞ……", (AWK, DOGS), (0, "tear_drop", -6))], [(0, "card_flip", -6)]),
        K(MEET, [], None, "", [(0, "drumroll", -10, 2.6)], {"dark"}, 4.2, pic=TL),
        *big("memo_bad", MEET, [(0, "景品と食材は\n[[廃棄]]になります", (COUNT, CRY)), (1, "のこり25日ぶんの\n売上も消えた……", (SULK, OLD), (0, "chin_bell_failure_sad_ending", -8)),
                                (0, "あとで出た損失は\n[[4億5400万円]]です", (DESK, PANIC), (0, "gunshot_doon", -8))], [(0, "whoosh_shu", -6)], 2.9),
        pop((KR, GRUMP), "高すぎるだろ！！", [(0, "explosion_baan", -6, 1.6)], "purple", 1.8),
    ]
    # ---- 5. 店（お客さんとお店） ----
    music(RUSH, 40.0)
    b += [
        duo(KFRONT, md(EXC, CALL), 0, "ちいかわの景品、\nください", [(0, "bell_ring", -4)], {"whip"}, 1.8, place="9月6日・くら寿司の店", note=IMG),
        duo(KSTORE, md(EXC, MEOWK), 1, "中止に\nなりました", [(0, "boing_fail", -8)], (), 1.5),
        duo(KSTORE, md(NORM, CALL), 0, "じゃあ、\n湯のみは？", [(0, "boing_02", -8)], (), 1.4),
        duo(KSTORE, md(NORM, MEOWK), 1, "中止です", [(0, "cuckoo_pappo", -10)], (), 1.1),
        duo(KSTORE, md(SUR, CALL), 0, "限定メニューは！？", [(0, "jan", -8)], (), 1.3),
        duo(KSTORE, md(SUR, MARM), 1, "中止です", [(0, "pi", -9)], (), 1.1),
    ]
    music(SAD, 20.0, 2)
    b += [
        solo(KSTORE, (KY, WAIL), "ぼくのちいかわがぁぁ", [cat(WAIL, 0.0, -5, 0.0, 1.8)], {"shake"}, 1.8, "red"),
        duo(KPLATE, md(KIT, MOP), 1, "景品は、もう\nお出しできません", [(0, "puni", -6)], (), 2.0),
        duo(KSTORE, md(NORM, WAVE), 1, "おわびに、2日間\n全品[[10%引き]]です", [(0, "pinpoon_note", -8)], (), 2.3),
        duo(KPLATE, md(KIT, WAVE), 0, "景品のかわりが\n1割引……", [(0, "deflate_hyororo", -16, 1.0)], (), 1.9),
        fact(KSTORE, "割引は店員のいるレジだけ。\nセルフレジでは引かれず また批判", [(0.0, "gong_match_end", -10, 1.6)], 3.3),
        duo(HOME, hm(NORM, LAUGH), 1, "おわびで\nまたおこられてる", [(0, "kote", -8)], {"flash"}, 1.9, place="お客さんの家"),
    ]
    # ---- 6. 後始末（担当とくら寿司） ----
    music(LOFI, 30.0)
    b += [
        duo(POLICE, of(PEEK, CRY), 0, "警察に\n相談しました", [(0, "siren_police", -14, 1.4)], {"flash"}, 1.8, place="9月7日", note=IMG),
        duo(OFFICE, of(DESK, DOGS), 0, "フリマの会社も\n出品を消しています", [(0, "switch_press", -8)], (), 2.1),
    ]
    music(KAMI, 0.2, -5)
    b += [
        duo(TRADE, of(WIDE, CRY), 0, "株価が今日\n[[2.5%]]下がりました", [(0, "fall_hyuu", -8, 1.2)], {"flash"}, 2.3),
        duo(TRADE, of(WIDE, PANIC), 1, "日経平均は\n上がってるのに！？", [(0, "gugi", -8)], {"shake"}, 1.9, "red"),
        duo(TRADE, of(TALK, PANIC), 0, "なので、うちだけ\n目立ってます", [(0, "silly", -8)], (), 1.9),
        K(TRADE, [], None, "", [(0, "doon_movie", -8, 1.8)], {"dark"}, 4.0, pic=STK),
    ]
    music(LOFI, 60.0)
    b += [
        duo(OFFICE, of(PEEK, OLD), 0, "次の日には\nほぼ戻りました", [(0, "pafu", -6)], (), 1.8),
        duo(OFFICE, of(PEEK, GRUMP), 1, "株価は戻っても\n景品は戻らん", [(0, "papa", -8)], (), 2.0),
        fact(SNS, "ネットでは「バイトテロで\n一番大きな被害では」という声も", [(0.0, "boon", -8)], 3.2),
        duo(OFFICE, of(RIZZ, SMUG), 0, "残った寿司皿は\n抽選で配りましょう", [(0, "newtype_like", -8)], (), 2.2),
        fact(HOME, "11月25日 寿司皿を100万名に抽選。\n当選の枠は初日でうまった", [(0.0, "chime_announce", -12, 1.8)], 3.3),
        duo(HOME, hm(GF, THINK), 0, "寿司皿、\n当たった！", [(0, "jingle_bell_maou", -10, 1.2)], {"flash"}, 1.6, "yellow"),
        duo(HOME, hm(GF, LYING), 1, "景品は\nあきらめたのか", [(0, "button_17", -8)], (), 1.7),
        duo(HOME, hm(NORM, ALOHA), 0, "……フリマは\nもう見ない", [(0, "sit_cute_chokon", -6)], (), 1.7),
    ]
    # ---- 7. 決算（今年の成績 → なぜへった → 来年はなぜさらにへる） ----
    music(MAIN, 30.0)
    b += [
        duo(PRESS, of(DESK, SMUG), 1, "今年の成績を\n言ってみろ", [(0, "quiz_den", -8)], {"whip"}, 2.0, place="12月10日・決算の発表", note=IMG),
        *big("memo_year", PRESS, [(0, "売上は[[過去最高]]の\n2587億9300万円です", (DESK, GLAD), (0, "pikoon_retro", -10)), (1, "すごいじゃないか！", (PEEK, SHOW), (0, "hero_pose", -12, 1.2)),
                                  (0, "純利益は[[ほぼ半分]]の\n18億1900万円です", (AWK, STUN), (0, "taiko_don", -6)), (0, "お客さんの数も\n[[4.3%]]へりました", (SULK, PANIC), (0, "boon_small", -6))], [(0, "peta", -6)]),
    ]
    music(KAMI, 0.2, -4)
    b += [
        pop((KR, PANIC), "半分じゃねえか！！", [(0, "explosion_02", -5, 1.6)], "purple", 1.9),
        duo(PRESS, of(WIDE, RAGE), 1, "なぜ、そんなに\nへったんだ！？", [(0, "tsukkomi_bishi", -6)], {"shake"}, 1.9, "red"),
    ]
    music(SAD, 40.0, 2)
    b += [
        *big("memo_why", PRESS, [(0, "魚の仕入れ値と\n人件費が上がりました", (TALK, GRUMP)), (0, "そこにコラボ中止の損\n[[4億5400万円]]です", (COUNT, CRY), (0, "coin_chariin", -8)),
                                 (1, "配れなかった景品に\nお金がかかったのか……", (AWK, DOGS), (0, "tear_drop", -6))], [(0, "card_flip", -6)]),
        duo(MEET, of(SULK, CRY), 0, "来年の純利益の予想は\n[[5億円]]です", [(0, "chiin_01", 0, 1.6)], {"flash"}, 2.3),
        K(MEET, [], None, "", [(0, "taiko_dodon_01", -6)], {"dark"}, 4.0, pic=PF),
        duo(MEET, of(WIDE, RAGE), 1, "なぜ来年は\nさらにへるんだ！？", [(0, "gong_kaan", -8, 1.2)], {"shake"}, 2.0, "red"),
        *big("memo_next", MEET, [(0, "マグロなど魚の値段が\nまだ上がります", (TALK, PANIC)), (0, "人件費も\n上がります", (DESK, GRUMP), (0, "pa", -6)),
                                 (0, "食料品の消費税が下がると\n家で食べる人がふえます", (RIZZ, STUN), (0, "question_mark_pop_confused_huh", -8)),
                                 (1, "売上はふえるのに\n利益は[[73%減]]か……", (AWK, OLD), (0, "cat_crying_sad", -10, 1.4))], [(0, "suupo", -6)]),
        fact(TRADE, "この予想で、次の日の株価は\n一時 7.2%下がった", [(0.0, "rumble_gogogo", -10, 2.0)], 3.0),
        duo(MEET, of(PEEK, SMUG), 1, "来年へるのは、コラボの\nせいじゃないんだな", [(0, "hatena_mono_tilt", -8)], (), 2.4),
        duo(MEET, of(TALK, SMUG), 0, "はい。来年の理由は\n魚と人件費と税金です", [(0, "pi_beep", -10)], (), 2.4),
        fact(MEET, "弁護士は「会社が従業員に損害賠償を\n求めることは考えられる」と解説", [(0.0, "page_turn_02", -6)], 3.6),
        duo(MEET, of(PEEK, CRY), 1, "それでもコラボは\nやめられん……", [(0, "jump_low", -8)], (), 2.0),
        duo(MEET, of(DESK, FLIP), 0, "お客さんが\n来てくれますからね", [(0, "chan_light_high", -8)], (), 2.0),
    ]
    # ---- 8. 総括 → オチ ----
    music(END, 0.78)
    b += [
        card("まとめ", [(0.0, "taiko_kaka", -6)], 1.2, "yellow", {"big"}),
        K(None, [], None, "人気キャラとのコラボで、[[景品]]を用意した", [(0, "button_09", -8)], (), 3.2,
          recap=duo(MEET, of(RIZZ, GLAD), 1, "ファンが店に\n来てくれるぞ", col="yellow")),
        K(None, [], None, "景品は[[配る前]]から、フリマに出ていた", [(0, "button_22", -8)], (), 3.2,
          recap=duo(FLEA, hm(KIT, GLARE), 0, "……出品の日が、\n[[コラボの前]]だ")),
        K(None, [], None, "調べると、[[1つの店の従業員]]が持ち出していた", [(0, "click_tap_select_button", -8)], (), 3.6,
          recap=duo(OFFICE, of(AWK, RAGE), 1, "鍵つきの倉庫に\n入れてただろ！？")),
        K(None, [], None, "コラボは[[16日]]で中止。損失は[[4億5400万円]]", [(0, "button_26", -8)], (), 3.6,
          recap=duo(MEET, of(PEEK, RAGE), 1, "全店で\n中止だ")),
        K(None, [], None, "来年の利益がへるのは、[[魚・人件費・税金]]のため", [(0, "pikon_boot", -8)], (), 3.6,
          recap=duo(MEET, of(TALK, SMUG), 0, "はい。来年の理由は\n魚と人件費と税金です")),
        duo(MEET, of(PEEK, SHOW), 1, "次のコラボは\n鍵を増やすぞ", [(0, "thinking_time", -12, 1.4)], {"flash"}, 2.0, place="その後・会議室", note=IMG),
        duo(MEET, of(RIZZ, SMUG), 0, "鍵を増やすと、鍵を\n持つ人も増えますが", [(0, "beben", -8)], (), 2.5),
        solo(MEET, (KR, STUN), "…………", [(0, "crack", -8)], {"zoom"}, 1.3),
        pop((KR, PANIC), "じゃあ どうすれば\nいいんだーー！！", [(0, "explosion_dokaan", -6, 1.6)], "purple", 2.0),
        K(M.SUB, [], None, "", [(0, "gong_dora", -12, 2.2)], (), 4.0),
    ]
    b = [x for x in b if x is not None]   # 資料がないコマは入れない
    shout(b)
    pace(b, HOOK)
    return b, bgm


if __name__ == "__main__":
    b, bgm = cuts()
    if "--sheet" in sys.argv:
        k0 = int(sys.argv[sys.argv.index("--sheet") + 1])
        N.sheet(b[k0:k0 + 48], os.path.join(N.D.HERE, "out", "news_04_sheet.jpg"), 6)
        print(len(b), round(sum(x["dur"] for x in b), 1))
    else:
        (N.remix if "--audio" in sys.argv else N.run)(b, os.path.join(N.D.HERE, "out", "news_04_kura.mp4"), bgm)   # --audio＝音だけ直す
