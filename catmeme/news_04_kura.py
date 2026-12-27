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
from news_01_bitcoin import C, HUH, IMG, _panel, _put, bg, duo, fact, pop, solo, trio
from news_02_hoover import KITTEN, emo, pace, ph, shout
from news_03_pepsi import sheet
from PIL import ImageDraw

SUSHI, MEET, OFFICE, HOME = bg("", "bg46_sushi_counter"), bg("", "bg78_agency_office"), bg("", "bg25_office_desk"), bg("", "bg02_room")
SOUKO, TRADE = bg("", "bg86_product_shelf"), bg("", "bg01_us_ai_office")
KR, TA, KY, TO, MS = "くら寿司", "担当", "お客さん", "友だち", "お店"
KE, KB = "景品", "株価"
SMUG, PANIC, STUN, CRY, GLAD, PEEK = M.SMUG, M.PANIC, M.STUN, M.CRY, M.GLAD, M.PEEK
RIZZ, DESK, AWK = "slack_nail_filing_cat", M.DESK, "sad_looking_away_tabby"   # 担当は場面で猫を変える（ふつう PEEK／たくらむ RIZZ／数字を出す DESK／気まずい AWK）
NORM, SUR, HAPPY, WAIL = M.NORM, M.SUR, M.RICH, M.WAIL
THINK, GLARE, YELL, HUHC = M.THINK, M.GLARE, M.YELL, M.HUHC
CALL, CALC = "call_customer_service_cat", "work_dog_staring_computer"
N.SCALE.update({CALL: 1.05})
JPF = N.bubble(N.flag("jp", 340), "r")
PH4 = os.path.join(N.D.HERE, "backgrounds", "news", "04_kura")   # 実写の写真の置き場（あれば ph(…, d=PH4) のコマが出る）
GIFT, NOPE = N.emoji("\U0001F381", 260), N.emoji("\U0001F6AB", 300)


def gifts(n, x0, x1, y0, front=0):
    """景品の箱を n 個、ふわふわ浮かべる"""
    return [dict(img=GIFT, x=x0 + (x1 - x0) * k / max(1, n - 1), y=y0 + (k % 2) * 150, w=210 + (k % 3) * 40, mo="pop", ph=k * 0.23, wob=8, amp=16, t0=0.07 * k, front=k < front) for k in range(n)]


# ---------------- 図（全部こちらで描いたイメージ。会社の資料や画面ではない） ----------------
def lockpic():
    im = _panel(900, 580, 40, fill=(255, 250, 235, 255))
    e = N.emoji("\U0001F512", 170)
    im.alpha_composite(e, (450 - e.width // 2, 36))
    _put(im, "景品の倉庫", 80, 450, 36 + e.height + 70)
    _put(im, "鍵つき・勝手に持ち出せない", 48, 450, 36 + e.height + 175, (200, 40, 40))
    _put(im, "※イメージ図", 26, 790, 548, (120, 120, 120))
    return im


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


LOCK, TL, STK, PF = lockpic(), timeline(), stock(), profit()


def cuts():
    b, bgm = [], []
    def music(f, ss=0.0, g=0.0): bgm.append((len(b), f, ss, g))
    MAIN, RUSH, WONDER, END = "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", "なんでしょう？.mp3", "未来を創る君たちへ.mp3"
    def of(t=PEEK, v=SMUG): return ((TA, t), (KR, v))            # 会社：担当（左）とくら寿司（右）
    def hm(a=NORM, f=THINK): return ((KY, a), (TO, f))           # お客さん（左）と友だち（右）
    def md(a=NORM): return ((KY, a), (MS, CALL))                 # 店：お客さん（左）とお店（右）

    # ---- つかみ（0秒目から見せ場。①何が起きた ②なぜ ③だれが ④いくらの損、の順） ----
    music(RUSH)
    b += [
        K(SUSHI, [(KY, HAPPY, 330)], 0, "ちいかわの景品を\nもらいに来た！", [(0, "short_start_chirin", -6), (0.2, "shine_kira_01", -10)], {"zoom", "still"}, 2.6, "red", font="brush",
          sprites=gifts(5, 880, 1760, 470)),
        K(SUSHI, [(MS, CALL, C)], 0, "コラボは今日で\n中止になりました", [(0, "pc_warning", 2), (0.35, "buzzer_wrong", -10)], {"slide", "shake"}, 2.6, "red", font="brush",
          sprites=[dict(img=NOPE, x=x_, y=560, w=300, mo="pop", t0=0.15 + 0.12 * k, amp=8, front=False) for k, x_ in enumerate((330, 1590))]),
        duo(SUSHI, md(SUR), 0, "は！？", [(0, "kon", -4)], {"shake"}, 1.0, "red"),
        duo(MEET, of(AWK, PANIC), 0, "景品が、配る前から\nフリマで売られてました", [(0, "shock_piano", -6, 1.6)], (), 2.9),
        duo(MEET, of(AWK, PANIC), 1, "だれが\n売ったんだ！？", [(0, "hit_dogo_maou", -8)], {"shake"}, 1.7, "red"),
        duo(MEET, of(AWK, STUN), 0, "……うちの\n従業員です", [(0, "explosion_doon", -6)], {"lines", "big"}, 2.2, "red", font="dela"),
        fact(MEET, "コラボは16日で中止。\n損失は 4億5400万円", [(0.0, "doon_heavy", -8)], 3.0, "yellow"),
        card("なぜ、こんなことに\nなってしまったのか？", [(0.0, "don_hit", -8)], 2.9, "yellow", {"big"}),
    ]
    HOOK = len(b)
    # ---- 1. コラボを決める（担当とくら寿司） ----
    music(MAIN)
    b += [
        duo(MEET, of(PEEK, SMUG), 1, "日本の\n[[回転ずしチェーン]]です", [(0, "pinpon_notice", -12, 1.4)], {"flash"}, 2.4, place="2026年夏・くら寿司", note=IMG, pic=JPF, bubble=True),
        duo(MEET, of(PEEK, SMUG), 1, "うちの名物を\n言ってみろ", [(0, "quiz_question_01", -10, 1.2)], (), 2.0),
        *sheet("04_kura/memo_kura", MEET, of(DESK, SMUG), [(0, "peta", -6)],
               [(0, "皿を5枚入れると\nくじが1回できます"), (0, "当たると[[景品]]が\n出てきます", (0, "pinpoon_correct", -10))]),
        duo(MEET, of(PEEK, GLAD), 1, "この夏は人気キャラの\n[[ちいかわ]]とコラボだ！", [(0, "power_up", -8)], (), 2.5, "yellow"),
        duo(MEET, of(RIZZ, GLAD), 0, "景品、湯のみ、寿司皿、\n限定メニューを用意しました", [(0, "coin_chariin", -8)], (), 2.7),
        trio(MEET, (TA, RIZZ), (KE, KITTEN), (KR, SMUG), 1, "どうも、景品です。\nここでしか もらえません", [(0, "pikon", -8)], {"flash"}, 2.2),
        duo(MEET, of(RIZZ, GLAD), 1, "ファンが店に\n来てくれるぞ", [(0, "hero_pose", -12, 1.2)], (), 1.8, "yellow"),
        duo(MEET, of(AWK, SMUG), 0, "ただ、人気の景品は\n[[高く転売]]されます", [(0, "button_42", -8)], (), 2.3),
        duo(MEET, of(AWK, SMUG), 1, "配る前に\n盗まれたら大変だ", [(0, "question_hatena_maou", -8)], (), 1.9),
        duo(MEET, of(DESK, SMUG), 0, "鍵つきの倉庫で\n厳重に管理します", [(0, "shield_block", -8)], (), 2.1),
        K(SOUKO, [(TA, DESK, 260)], None, "", [(0, "fanfare_pararappara", -8)], (), 2.8, pic=LOCK),
        duo(MEET, of(DESK, GLAD), 1, "よし、\n完ぺきだ", [(0, "sparkle_kirakira_01", -10)], (), 1.5, "yellow"),
        card("※外からの泥棒には、\n完ぺきでした", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 1.9),
        fact(SUSHI, "8月21日 コラボ開始。\n9月30日までの予定だった", [(0.0, "cheer_applause", -14, 1.8)], 2.8),
    ]
    # ---- 2. お客さん（お客さんと友だち） ----
    music(RUSH, 40.0)
    b += [
        duo(SUSHI, hm(HAPPY, THINK), 0, "ちいかわ、\n始まった！", [(0, "card_place", -5)], {"flash"}, 1.6, place="くら寿司の店", note=IMG),
        duo(SUSHI, hm(HAPPY, THINK), 1, "何皿\n食べる気だ？", [(0, "boing_01", -8)], (), 1.6),
        duo(SUSHI, hm(HAPPY, THINK), 0, "景品が\n出るまで", [(0, "chirin", -8)], (), 1.4, "yellow"),
        duo(SUSHI, hm(HAPPY, HUHC), 1, "はぁ？", [HUH], (), 1.1),
        duo(SUSHI, hm(HAPPY, THINK), 0, "5皿でくじ1回。\n20皿なら4回だ", [(0, "price_display", -8)], (), 2.1),
        duo(SUSHI, hm(HAPPY, GLARE), 1, "目的が寿司じゃ\nなくなってるぞ", [(0, "frying_pan_kaan", -8)], (), 2.0),
        emo((KY, HAPPY), "景品、\n当たった！", "ureshii", [(0, "bravo_applause", -12, 2.0)], 2.2),
        duo(HOME, hm(NORM, THINK), 0, "フリマだと\nいくらするんだろう", [(0, "cursor_move_01", -8)], {"flash"}, 2.0, place="その夜・お客さんの家"),
        duo(HOME, hm(SUR, THINK), 0, "景品が、もう\nたくさん出てる", [(0, "page_turn_01", -6)], (), 1.9),
        duo(HOME, hm(SUR, THINK), 1, "当てた人が\n売ってるんだろ", [(0, "cursor_move_02", -8)], (), 1.8),
        duo(HOME, hm(SUR, GLARE), 0, "……出品の日が、\n[[コラボの前]]だ", [(0, "freeze_kochiin", -8)], (), 2.2),
        pop((TO, YELL), "まだ配ってないだろ！！", [(0, "scream_woman_shock_horror", -10, 1.6)], "orange", 1.9),
        trio(HOME, (KY, SUR), (KE, KITTEN), (TO, GLARE), 1, "どうも、景品です。\nまだ倉庫にいるはずでした", [(0, "spring_byoin", -8)], (), 2.5),
    ]
    # ---- 3. 会社が気づく ----
    music(WONDER, 60.0)
    b += [
        duo(OFFICE, of(AWK, SMUG), 0, "あの……フリマに\n景品が大量に出てます", [(0, "idea_newtype_01", -8)], {"flash"}, 2.3, place="くら寿司の本社", note=IMG),
        duo(OFFICE, of(AWK, SMUG), 1, "転売だろ。\nそれは想定内だ", [(0, "button_13", -8)], (), 1.9),
        solo(OFFICE, (TA, AWK), "……コラボが始まる前の\n出品があります", [(0, "gong_dora_jaan", -6, 1.5)], {"dark"}, 2.4),
        solo(OFFICE, (KR, STUN), "…………前？", [(0, "free_doubt_remix_a", -8)], {"zoom"}, 1.6),
        duo(OFFICE, of(AWK, PANIC), 1, "まだ配ってないのに\nなぜ売られてる！？", [(0, "armor_damage_hit", -10)], {"shake"}, 2.1, "red"),
        duo(OFFICE, of(PEEK, PANIC), 1, "すぐ調べろ！", [(0, "taiko_dodon_02", -6)], (), 1.3),
        fact(SOUKO, "社内で調べると、1つの店で\n従業員が景品を持ち出していた", [(0.0, "bell_tower_goon", -10, 2.0)], 3.3),
        card("※フリマで売った疑い。\n会社は警察に相談した", [(0.0, "hyoshigi_02", -8)], 2.6),
        duo(OFFICE, of(AWK, PANIC), 1, "鍵つきの倉庫に\n入れてただろ！？", [(0, "punch", -8, 1.0)], {"shake"}, 2.0, "red"),
        duo(OFFICE, of(AWK, PANIC), 0, "どう持ち出したかは\nまだ調べてます", [(0, "bleep_short_01", -10)], (), 2.1),
        fact(OFFICE, "働く人は取材に「決まりは厳しかったが\n店によってはゆるい所もあった」", [(0.0, "page_turn_01", -6)], 3.4),
        duo(OFFICE, of(PEEK, PANIC), 1, "全部の店を\n見張れるか！", [(0, "kon", -4)], (), 1.7),
        duo(OFFICE, of(AWK, PANIC), 1, "泥棒は外じゃなくて\n中にいたのか！！", [(0, "explosion_chudoon", -4, 1.9)], {"shake"}, 2.3, "red", emo="oko"),
    ]
    # ---- 4. 中止を決める ----
    b += [
        duo(MEET, of(PEEK, PANIC), 0, "どうします？\nその店だけ止めますか", [(0, "xylophone_transition", -10)], {"whip"}, 2.3, place="9月5日・会議室", note=IMG),
        duo(MEET, of(PEEK, PANIC), 1, "ほかの店は\n大丈夫と言えるか？", [(0, "button_39", -8)], (), 2.0),
        duo(MEET, of(AWK, PANIC), 0, "……言い切れません。\nまだ調べてる途中です", [(0, "tom_high_maou", -8)], (), 2.4),
        duo(MEET, of(AWK, STUN), 1, "景品を正しく\n配れる保証がない", [(0, "vibraslap", -8)], (), 2.0),
        duo(MEET, of(RIZZ, STUN), 0, "やめると、仕入れた景品も\n食材もむだになります", [(0, "button_03", -8)], (), 2.6),
        duo(MEET, of(RIZZ, SMUG), 1, "信用をなくす方が\n高くつく", [(0, "sword_shakiin", -10)], (), 1.9),
        duo(MEET, of(PEEK, PANIC), 1, "全店で\n中止だ", [(0, "explosion_bokaan", -8)], {"lines", "big"}, 2.2, "red", font="dela"),
        fact(MEET, "9月5日に発表。\n9月6日の朝から全部とりやめ", [(0.0, "hyoshigi_01", -8)], 3.0, "yellow"),
        *sheet("04_kura/memo_stop", MEET, of(DESK, CRY), [(0, "card_flip", -6)],
               [(0, "景品も湯のみも、寿司皿も\n限定メニューもです"), (1, "まだ[[16日]]しか\nやってないぞ……", (0, "tear_drop", -6))]),
        K(MEET, [], None, "", [(0, "drumroll", -10, 2.6)], {"dark"}, 4.2, pic=TL),
    ]
    # ---- 5. 店（お客さんとお店） ----
    music(RUSH, 40.0)
    b += [
        duo(SUSHI, md(HAPPY), 0, "ちいかわの景品、\nください", [(0, "bell_ring", -4)], {"whip"}, 1.8, place="9月6日・くら寿司の店", note=IMG),
        duo(SUSHI, md(HAPPY), 1, "中止に\nなりました", [(0, "boing_fail", -8)], (), 1.5),
        duo(SUSHI, md(NORM), 0, "じゃあ、\n湯のみは？", [(0, "boing_02", -8)], (), 1.4),
        duo(SUSHI, md(NORM), 1, "中止です", [(0, "cuckoo_pappo", -10)], (), 1.1),
        duo(SUSHI, md(SUR), 0, "限定メニューは！？", [(0, "jan", -8)], (), 1.3),
        duo(SUSHI, md(SUR), 1, "中止です", [(0, "pi", -9)], (), 1.1),
        solo(SUSHI, (KY, WAIL), "ぼくのちいかわがぁぁ", [cat(WAIL, 0.0, -5, 0.0, 1.8)], {"shake"}, 1.8, "red"),
        trio(SUSHI, (KY, SUR), (KE, KITTEN), (MS, CALL), 1, "どうも、景品です。\n箱の中で出番を待ってます", [(0, "puni", -6)], (), 2.5),
        duo(SUSHI, md(SUR), 0, "出して\nあげて……", [(0, "eat_taberu_01", -8)], (), 1.4),
        duo(SUSHI, md(NORM), 1, "おわびに、2日間\n全品[[10%引き]]です", [(0, "pinpoon_note", -8)], (), 2.3),
        duo(SUSHI, md(NORM), 0, "景品のかわりが\n1割引……", [(0, "deflate_hyororo", -16, 1.0)], (), 1.9),
        fact(SUSHI, "割引は店員のいるレジだけ。\nセルフレジでは引かれず また批判", [(0.0, "gong_match_end", -10, 1.6)], 3.3),
        duo(HOME, hm(NORM, GLARE), 1, "おわびで\nまたおこられてる", [(0, "kote", -8)], {"flash"}, 1.9, place="お客さんの家"),
    ]
    # ---- 6. 後始末（担当とくら寿司、株価） ----
    music(WONDER, 60.0)
    b += [
        duo(OFFICE, of(PEEK, CRY), 0, "警察に\n相談しました", [(0, "siren_police", -14, 1.4)], {"flash"}, 1.8, place="9月7日・本社", note=IMG),
        duo(OFFICE, of(DESK, CRY), 0, "フリマの会社も\n出品を消しています", [(0, "switch_press", -8)], (), 2.1),
        trio(TRADE, (TA, DESK), (KB, CALC), (KR, CRY), 1, "どうも、株価です。\n今日は[[2.5%]]下がりました", [(0, "fall_hyuu", -8, 1.2)], {"flash"}, 2.5),
        trio(TRADE, (TA, DESK), (KB, CALC), (KR, PANIC), 2, "日経平均は\n上がってるのに！？", [(0, "gugi", -8)], (), 1.9),
        trio(TRADE, (TA, DESK), (KB, CALC), (KR, PANIC), 1, "なので、うちだけ\n目立ってます", [(0, "silly", -8)], (), 1.9),
        K(TRADE, [], None, "", [(0, "doon_movie", -8, 1.8)], {"dark"}, 4.0, pic=STK),
        duo(OFFICE, of(PEEK, CRY), 0, "次の日には\nほぼ戻りました", [(0, "pafu", -6)], (), 1.8),
        duo(OFFICE, of(PEEK, SMUG), 1, "株価は戻っても\n景品は戻らん", [(0, "papa", -8)], (), 2.0),
        fact(OFFICE, "ネットでは「バイトテロで\n一番大きな被害では」という声も", [(0.0, "boon", -8)], 3.2),
        duo(OFFICE, of(RIZZ, SMUG), 0, "残った寿司皿は\n抽選で配りましょう", [(0, "newtype_like", -8)], (), 2.2),
        fact(HOME, "11月25日 寿司皿を100万名に抽選。\n当選の枠は初日でうまった", [(0.0, "chime_announce", -12, 1.8)], 3.3),
        duo(HOME, hm(HAPPY, THINK), 0, "寿司皿、\n当たった！", [(0, "shine_kiraan_maou", -10)], {"flash"}, 1.6, "yellow"),
        duo(HOME, hm(HAPPY, THINK), 1, "景品は\nあきらめたのか", [(0, "button_17", -8)], (), 1.7),
        duo(HOME, hm(NORM, THINK), 0, "……フリマは\nもう見ない", [(0, "sit_cute_chokon", -6)], (), 1.7),
    ]
    # ---- 7. 決算 ----
    b += [
        duo(MEET, of(DESK, SMUG), 1, "今年の成績を\n言ってみろ", [(0, "quiz_den", -8)], {"whip"}, 2.0, place="12月10日・決算の発表", note=IMG),
        *sheet("04_kura/memo_loss", MEET, of(DESK, GLAD), [(0, "peta", -6)],
               [(0, "売上は[[過去最高]]の\n約2588億円です", (0, "pinpoon_correct", -10)), (1, "すごいじゃないか！", (0, "hero_pose", -12, 1.2)),
                (0, "利益は[[ほぼ半分]]の\n約18億円です", (0, "doon_heavy", -8))]),
        pop((KR, PANIC), "半分じゃねえか！！", [(0, "explosion_02", -5, 1.6)], "purple", 1.9),
        duo(MEET, of(DESK, PANIC), 0, "コラボの中止だけで\n[[4億5400万円]]の損です", [(0, "coin_chariin", -8)], (), 2.7),
        duo(MEET, of(DESK, CRY), 1, "配れなかった景品に\nお金がかかったのか……", [(0, "tear_drop", -6)], (), 2.4),
        K(MEET, [], None, "", [(0, "taiko_dodon_01", -6)], {"dark"}, 4.0, pic=PF),
        duo(MEET, of(AWK, CRY), 0, "来年の利益の予想は\n[[5億円]]です", [(0, "chiin_01", 0, 1.6)], (), 2.3),
        fact(MEET, "弁護士は「会社が従業員に損害賠償を\n求めることは考えられる」と解説", [(0.0, "page_turn_02", -6)], 3.6),
        duo(MEET, of(PEEK, CRY), 1, "それでもコラボは\nやめられん……", [(0, "jump_low", -8)], (), 2.0),
        duo(MEET, of(DESK, CRY), 0, "お客さんが\n来てくれますからね", [(0, "chan_light_high", -8)], (), 2.0),
    ]
    # ---- 8. 総括 → オチ ----
    music(END, 0.78)
    b += [
        card("まとめ", [(0.0, "taiko_don", -8)], 1.2, "yellow", {"big"}),
        K(None, [], None, "人気キャラとのコラボで、[[景品]]を用意した", [(0, "button_09", -8)], (), 3.2,
          recap=trio(MEET, (TA, RIZZ), (KE, KITTEN), (KR, SMUG), 1, "どうも、景品です。\nここでしか もらえません")),
        K(None, [], None, "景品は[[配る前]]から、フリマに出ていた", [(0, "button_22", -8)], (), 3.2,
          recap=duo(HOME, hm(SUR, GLARE), 0, "……出品の日が、\n[[コラボの前]]だ")),
        K(None, [], None, "調べると、[[1つの店の従業員]]が持ち出していた", [(0, "click_tap_select_button", -8)], (), 3.6,
          recap=duo(OFFICE, of(AWK, PANIC), 1, "鍵つきの倉庫に\n入れてただろ！？")),
        K(None, [], None, "コラボは[[16日]]で中止。損失は[[4億5400万円]]", [(0, "button_26", -8)], (), 3.6,
          recap=duo(MEET, of(PEEK, PANIC), 1, "全店で\n中止だ")),
        duo(MEET, of(PEEK, SMUG), 1, "次のコラボは\n鍵を増やすぞ", [(0, "thinking_time", -12, 1.4)], {"flash"}, 2.0, place="その後・会議室", note=IMG),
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
