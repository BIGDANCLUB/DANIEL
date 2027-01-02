"""ニュース解説の猫ミーム #9：外れ馬券は経費になるのか。最高裁まで争った裁判（1/2 ユーザー指定「外れ馬券と税金の裁判を8分以上で」）。

python3 catmeme/news_09_baken.py → out/news_09_baken.mp4（--sheet N で見本だけ・--audio で音だけ直す）
背景は AI の絵、小物は絵文字の仮置き（写真が届いたら差し替える）。1/2 ユーザー「動画にも入れる」→ 競馬の画像（自堕落#22 でもらった物）を入れた：0秒目の背景・コース・スタンド・パドック・馬券の切り抜き・馬の丸いシール。メモは make_news_sheets.py の 09_baken/*（15枚）。
事実（1/2 検索の要約で確認。裁判所と国税庁のサイトはこの環境から読めず、判決文の本文は読めていない）：
- 大阪の会社員の男性（当時）が、市販の競馬予想ソフトに独自の計算式を入れて改良し、2004年ごろから JRA のインターネット投票で、新馬戦と障害をのぞくほぼ全レースの馬券を自動的に大量に買っていた
- 2007〜2009年の3年間：馬券の購入 約28億7000万円、払戻金 約30億1000万円、利益 約1億4000万円（年別の利益は 約1億円・約2600万円・約1300万円）。男性は申告していなかった
- 大阪国税局は、払戻金から当たり馬券の購入費だけを引いた 約29億円を一時所得と認定。無申告加算税をふくめ 約6億9000万円を追徴課税し、所得税法違反で告発（日本経済新聞）。刑事裁判は 約5億7000万円の脱税として起訴。求刑は懲役1年
- 2013/5/23 大阪地裁：「娯楽ではなく資産運用の一種」。払戻金は雑所得で、外れ馬券もふくめた購入費の全部が経費。脱税額は 約5200万円に減額。無申告は有罪で、懲役2月・執行猶予2年
- 2014/5/9 大阪高裁：検察の控訴を棄却。2015/3/10 最高裁第三小法廷：検察の上告を棄却（確定）。「営利を目的とする継続的行為」かどうかは、期間・回数・頻度その他の態様、利益発生の規模・期間などを総合して判断する
- 課税そのものの裁判（民事）：2014年10月 大阪地裁が 約7億4000万円の課税を取り消し、約6600万円に。2015年4月、国も大阪高裁でこの判断を受け入れた（日本経済新聞）
- 国税庁はそれまで、馬券の払戻金を買い方や規模に関係なく一律に一時所得としていた。2015年に通達を改正し、ソフトで自動的に・網羅的に大量に買って毎年利益を上げているような場合は雑所得とした。ふつうの買い方は一時所得のまま
- 2人目：北海道の40代の公務員の男性。ソフトを使わず自分で予想。2005〜2010年の6年間で 計72億7000万円を買い、払戻金は 計78億4000万円、利益は 約5億7000万円（年に3億〜21億円を購入）。約1億9000万円の課税の取り消しを求め、2016年4月に東京高裁が認め、2017/12/15 最高裁第二小法廷が国の上告を棄却
- 同じ2017年12月、別の人の裁判は、東京高裁 2016/9/29 の「一時所得。外れ馬券は経費にならない」という判断が 12/20 に最高裁で確定（国税庁の案内）。2018年、国税庁は通達をもう一度改正した
- 一時所得の計算：（収入 − その収入を得るために使った金額 − 特別控除 最高50万円）× 1/2 が課税の対象。馬券では、引けるのは当たり馬券の購入費だけ
- JRA の馬券は、代金の約25%が先に引かれ、売上の10%は国庫に入る（第1国庫納付金）。払戻金にも税金がかかるので「二重課税では」という声がある一方、そう言い切れないという専門家もいる
- 2017年度の国庫納付金は 第1が約2760億円・第2が300億円（合わせて約3000億円。解説記事の数字）
- 2015年の通達改正のあと、同じ買い方をしていた人は所得税の還付の手続きができると国税庁が案内した
- 1000万円以上の高額の払戻金の約8割が申告されていなかった、と会計検査院の調べとして報じられた（報道。中身は未確認）
- ★宝くじの当せん金は、法律（当せん金付証票法）で所得税がかからない（自分の知識。公開前に確かめる）
- 自分の計算：30億1000万円 ÷ 28億7000万円 ≒ 1.05（100円が約105円）／1億4000万円 − 6億9000万円 ＝ −5億5000万円／計算の例（払戻100万円・当たり1万円・外れ99万円 →（100−1−50）÷2＝24万5000円）
決まり：実在の人は猫で演じない。裁判になった2人の男性は、字とメモだけで伝える（猫にしない・セリフを作らない）。猫は「競馬ファン」「友だち」と、国税・検察・弁護側・裁判所という「役」だけ。会話は想像。
どちらの肩も持たない（申告しなかったことは有罪になった、と必ず伝える）。税金の相談の動画ではない、と断る。版権の音は使わない。
"""
import os
import sys

import kaisetsu as N
import news_01_bitcoin as M
from PIL import Image
from kaisetsu import K, card
from news_01_bitcoin import C, HUH, IMG, bg, duo, fact, pop, solo
from news_02_hoover import emo, monies, pace, ph, shout
from news_04_kura import (ALOHA, AWK, CALL, COOK, COUNT, CRY, DESK, EAT, EXC, FLIP, GF, GLAD, GLARE, GRUMP, HAM, HUHC, IGN, KIT, LAUGH, LYING, MARM, MEOWK, MOP, NORM, OLD, PANIC, PARIN, PEEK,
                          PUNCH, RAGE, RIZZ, SHOW, SMUG, STUN, SULK, SUR, TALK, THINK, WAIL, WIDE, YELL)
from dopa import cat
from news_07_kome import _stamp, pops, rain, rise, slide_cats

COURTOUT, COURT, CHISAI, COURT2 = bg("", "bg104_supreme_court"), bg("", "bg105_courtroom"), bg("", "bg84_courthouse"), bg("", "bg85_courtroom")
PCROOM, ZEIMU, IZAKAYA, HOKKAIDO = bg("", "bg23_hacker_room"), bg("", "bg25_office_desk"), bg("", "bg13_izakaya"), bg("", "bg63_hokkaido_field")
FAN, TO, KZ, KEN, BEN, SAI = "競馬ファン", "友だち", "国税", "検察", "弁護側", "裁判所"
JPF = N.bubble(N.flag("jp", 340), "r")
PH9 = os.path.join(N.D.HERE, "backgrounds", "news", "09_baken")   # 写真の置き場（届いたら bg_*.png を作って差し替える）


def _p(name, fallback):
    """届いた写真で作った背景があればそれを、なければ仮の絵を使う"""
    f = os.path.join(PH9, name)
    return f if os.path.exists(f) else fallback


COURTOUT, CHISAI, PCROOM, IZAKAYA = _p("bg_saikosai.png", COURTOUT), _p("bg_chisai.png", CHISAI), _p("bg_pc.png", PCROOM), _p("bg_izakaya.png", IZAKAYA)
KEIBA, TRACK, STAND, PADDOCK = _p("bg_keiba.png", COURTOUT), _p("bg_track.png", PCROOM), _p("bg_stand.png", IZAKAYA), _p("bg_paddock.png", IZAKAYA)
# 1/2 ユーザー指定：背景のイラストを MiniMax H3 で動画化。backgrounds/anim/ に同じ名前の .mp4 があれば、動く背景にする（なければ絵のまま）
COURTOUT, COURT, CHISAI, COURT2, PCROOM, ZEIMU, IZAKAYA, HOKKAIDO = [N.anim(x) for x in (COURTOUT, COURT, CHISAI, COURT2, PCROOM, ZEIMU, IZAKAYA, HOKKAIDO)]   # 1/2 競馬の画像（自堕落#22 でもらった物）
RACE, TICKET, PC, SCALE, DOC, BAG, PARTY, BOX = (N.emoji("\U0001F3C7", 280), N.emoji("\U0001F3AB", 230), N.emoji("\U0001F4BB", 300), N.emoji("\u2696\ufe0f", 300), N.emoji("\U0001F9FE", 240), N.emoji("\U0001F4B0", 260),
                                                 N.emoji("\U0001F389", 240), N.emoji("\U0001F4E6", 260))
for _n, _v in (("ticket_cut.png", "TICKET"), ("horse_cut.png", "RACE")):   # 1/2 馬券と馬は、絵文字をやめて画像に（馬券の切り抜き・馬の丸いシール）
    if os.path.exists(os.path.join(PH9, _n)):
        globals()[_v] = Image.open(os.path.join(PH9, _n)).convert("RGBA")
TICKET2 = Image.open(os.path.join(PH9, "ticket2_cut.png")).convert("RGBA") if os.path.exists(os.path.join(PH9, "ticket2_cut.png")) else TICKET
BANANA = "sad_banana_cat_cry"   # 泣くバナナ猫（声あり）
KAZEI, KEIHI, BATSU, ZATSU, ICHIJI, KAKUTEI, MOUKE = (_stamp("課税", (225, 30, 30, 255), 400), _stamp("経費OK", (30, 150, 70, 255), 460), _stamp("経費×", (90, 90, 90, 255), 440), _stamp("雑所得", (30, 150, 70, 255), 460),
                                                     _stamp("一時所得", (90, 90, 90, 255), 520), _stamp("確定", (240, 150, 0, 255), 380), _stamp("もうけ", (240, 150, 0, 255), 420))


def horses(n=5, y=300, vx=-900):
    """馬が右から左へ走りぬける（絵文字の馬は左向き）"""
    return [dict(img=RACE, x=N.W + 200 + 380 * k, y=y + (k % 3) * 70, w=250, mo="fly", vx=vx, wob=10, amp=16, ph=k * 0.3, front=False) for k in range(n)]


def cuts():
    b, bgm = [], []
    def music(f, ss=0.0, g=0.0): bgm.append((len(b), f, ss, g))
    MAIN, RUSH, WONDER, END = "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", "なんでしょう？.mp3", "未来を創る君たちへ.mp3"
    ABARE, CHASE, RECO = "暴れん坊.mp3", "コミカルに追いかけっこ.mp3", "リコーダー脱力小人の行進.mp3"
    KAMI, SAD, LOFI = "神の怒り.mp3", "手紙のさよなら.mp3", "2_23_AM.mp3"
    def iz(a=NORM, f=THINK): return ((FAN, a), (TO, f))          # 居酒屋：競馬ファン（左）と友だち（右）
    def ct(k=GLARE, v=NORM): return ((KEN, k), (BEN, v))         # 法廷：検察（左）と弁護側（右）
    def big(name, bg_, roles, says, se=(), dur=3.1): return N.bigmemo("09_baken/" + name, bg_, roles, says, se, dur)   # メモは読む時間を長めに

    # ---- つかみ（0秒目から見せ場。①もうけ1.4億円 ②税金5.7億円 ③外れ馬券は経費にならない ④なぜ、の順。字だけの場面は猫をすべりこませる。猫の声＝はぁ？の猫・悶絶する子猫・泣くバナナ猫・電話の猫） ----
    music(ABARE, 0.0, -1)
    b += [
        K(KEIBA, [], None, "[[2015年]] 外れ馬券は経費か？ 最高裁へ", [(0, "short_start_chirin", -6), (0.15, "whoosh_shu", -8)], {"big", "zoom", "flash"}, 1.8, capy=965, place="大阪の男性の裁判", note=IMG,
          sprites=pops(TICKET, (560,), (520,), 330, 0.2) + pops(TICKET2, (1360,), (520,), 330, 0.35)
          + [dict(img=None, x=190, y=700, w=320, mo="slide", t0=0.1, st=0.3, amp=8, front=False, head=(EXC, 0, 0, 1.0, 1.0)),
             dict(img=None, x=1730, y=700, w=320, mo="slide", t0=0.25, st=0.3, amp=8, ph=0.3, front=False, head=(SUR, 0, 0, 1.0, 1.0))]),
        K(PCROOM, [], None, "馬券で もうけ\n{n}億円！", [(0, "coin_chariin", -6), (0.9, "power_up", -8)], {"big", "zoom"}, 2.6, "yellow", font="dela", count=("{:.1f}", 0, 1.4, 1.0), place="3年間の合計", capy=260,
          sprites=monies(5, 300, 1620, 1000, -300, 0, 0) + slide_cats(GLAD, 5, y=850, w=330) + pops(MOUKE, (960,), (560,), 400, 1.0, True)),
        K(ZEIMU, [(KZ, COUNT, C)], 0, "税金は\n{n}億円です", [(0, "pc_warning", 2), (1.0, "armor_damage_hit", -10)], {"slide", "shake"}, 2.6, "red", font="brush", count=("{:.1f}", 0, 5.7, 1.0), place="国税の計算",
          sprites=pops(KAZEI, (1500,), (620,), 440, 1.0, True) + pops(DOC, (420,), (600,), 280, 0.1)),
        duo(IZAKAYA, iz(HUHC, PANIC), 0, "は！？", [(0, "kon", -8), HUH], {"shake"}, 1.2, "red"),
        K(ZEIMU, [], None, "もうけ 1.4億円に\n税金 5.7億円", [(0, "explosion_doon", -6)], {"big", "dark", "lines"}, 2.8, "yellow", capy=170,
          sprites=pops(BAG, (560,), (450,), 300, 0.0) + pops(DOC, (1360,), (450,), 320, 0.25) + slide_cats(PANIC, 5, y=985, w=235) + pops(MOUKE, (560,), (620,), 360, 0.5, True) + pops(KAZEI, (1360,), (620,), 380, 0.75, True)),
        K(ZEIMU, [(KZ, GLARE, C)], 0, "外れ馬券は\n経費になりません", [(0, "buzzer_wrong", -6), (0.3, "peta", -6)], {"slide"}, 2.5, "red", font="brush", place="国税の考え",
          sprites=pops(TICKET, (380, 520), (560, 720), 240, 0.1) + pops(BATSU, (1500,), (620,), 440, 0.4, True)),
        K(PCROOM, [(FAN, WAIL, C)], 0, "買った馬券は\n{n}億円 なのに！？", [(0, "shock_piano", -8, 1.6), cat(WAIL, 0.1, -5, 0.0, 2.3)], {"shake"}, 2.7, "red", font="brush", count=("{:.1f}", 0, 28.7, 1.0),
          sprites=rain(TICKET, 8, 620)),
        # 「なぜ〜のか？」は黒い画面に「？」にしない：最高裁を暗くして集中線、馬券と書類が降ってくる
        K(COURTOUT, [], None, "なぜ、もうけより多い\n税金がかかったのか？", [(0.0, "gong_dora", -10, 2.0), (0.1, "whoosh_shu", -8), cat(BANANA, 0.2, -9, 0.0, 2.6)], {"big", "dark", "zoom", "rays", "flash"}, 3.0, "yellow", font="brush",
          capy=300, sprites=rain(TICKET, 6, 560, DOC) + slide_cats(BANANA, 5, y=850, w=340)),
    ]
    HOOK = len(b)
    # ---- 1. 男性の買い方（居酒屋で、競馬ファンと友だちが話す） ----
    music(MAIN)
    b += [
        duo(IZAKAYA, iz(NORM, CALL), 1, "話は\n[[2004年ごろ]]から", [(0, "pinpon_notice", -12, 1.4), cat(CALL, 0.1, -10, 0.0, 2.0)], {"flash"}, 2.2, place="居酒屋・競馬ファンと友だち", note=IMG, pic=JPF, bubble=True,
            sprites=horses(6, 240, -700)),
        duo(IZAKAYA, iz(NORM, THINK), 1, "大阪の会社員の男性が\n馬券を買っていた", [(0, "button_26", -8)], (), 2.3),
        duo(IZAKAYA, iz(KIT, LYING), 0, "おれも\n毎週 買ってるぞ", [(0, "jump_low", -8)], (), 1.8, sprites=pops(TICKET, (960,), (620,), 240, 0.1)),
        duo(IZAKAYA, iz(KIT, GLARE), 1, "その人は\n[[ソフト]]に買わせてた", [(0, "pikon", -8)], (), 2.1, sprites=pops(PC, (960,), (600,), 280, 0.1)),
        duo(IZAKAYA, iz(SUR, THINK), 0, "ソフトが\n馬券を！？", [(0, "question_mark_pop_confused_huh", -8)], (), 1.7),
    ]
    music(WONDER)
    b += [
        *big("memo_kaikata", IZAKAYA, (FAN, TO), [(1, "市販の予想ソフトを\n自分で[[改良]]した", (SUR, LYING)), (1, "新馬戦と障害以外の\n[[ほぼ全レース]]だ", (PANIC, ALOHA), (0, "boing_02", -8)),
                                                  (0, "おれは 1日\n3レースで限界だ", (SULK, LAUGH), (0, "deflate_hyororo", -10, 1.2))], [(0, "page_turn_02", -6)]),
        fact(PCROOM, "条件に合う馬券を、ネット投票で\n自動的に 大量に買う", [(0.0, "taiko_dodon_01", -8)], 3.2),
        duo(IZAKAYA, iz(NORM, ALOHA), 0, "それ\nもうかるのか？", [(0, "question_hatena_maou", -8)], {"flash"}, 1.7),
        duo(IZAKAYA, iz(NORM, SMUG), 1, "3年間の数字が\nこれだ", [(0, "button_13", -8)], (), 1.8),
        *big("memo_suji", IZAKAYA, (FAN, TO), [(1, "[[28億7000万円]]\n買って", (SUR, THINK)), (1, "30億1000万円\nもどってきた", (PANIC, LYING), (0, "coin_chariin", -8)),
                                               (0, "もうけは\n[[1億4000万円]]か！", (EXC, GLARE), (0, "fanfare_pararappara", -12, 1.4))], [(0, "card_flip", -6)]),
        fact(PCROOM, "100円 買うと\n約105円 もどる計算", [(0.0, "price_display", -8)], 2.8, "yellow"),
        duo(IZAKAYA, iz(THINK, LAUGH), 0, "たった\n5%か", [(0, "hatena_mono_tilt", -8)], {"flash"}, 1.5),
        duo(IZAKAYA, iz(THINK, PUNCH), 1, "お前は\n毎年マイナスだろ", [(0, "tsukkomi_bishi", -6)], (), 1.9),
        solo(IZAKAYA, (FAN, CRY), "……それは\n言うな", [(0, "cat_crying_sad", -8, 1.2)], (), 1.6),
        fact(PCROOM, "年ごとのもうけは\n約1億円 → 約2600万円 → 約1300万円", [(0.0, "fall_hyuu", -10)], 3.4),
        duo(IZAKAYA, iz(SUR, ALOHA), 0, "だんだん\nへってるな", [(0, "boing_fail", -8)], {"flash"}, 1.7),
        duo(IZAKAYA, iz(SUR, LYING), 1, "勝ち続けるのは\nむずかしいんだ", [(0, "button_17", -8)], (), 2.0),
        fact(TRACK, "ほとんどの馬券は [[外れ]]。\n大量に買って、全体で少し勝つ", [(0.0, "kaan", -8)], 3.3),
        duo(IZAKAYA, iz(KIT, THINK), 0, "外れる前提で\n買うのか", [(0, "boing_01", -8)], {"flash"}, 1.8, sprites=rain(TICKET, 6, 500)),
        duo(IZAKAYA, iz(KIT, ALOHA), 1, "それが あとで\n大問題になる", [(0, "freeze_kochiin", -8)], (), 2.0),
    ]
    # ---- 2. 馬券の税金のしくみ（一時所得） ----
    music(RECO, 0.0, -3)
    b += [
        duo(IZAKAYA, iz(NORM, YELL), 1, "ところで 馬券のもうけには\n税金がかかる", [(0, "quiz_question_02", -10, 1.2)], {"flash"}, 2.4, "yellow"),
        duo(IZAKAYA, iz(PANIC, THINK), 0, "え、\nかかるの！？", [(0, "kon", -8)], (), 1.5),
        duo(IZAKAYA, iz(PANIC, GLARE), 1, "「[[一時所得]]」という\nあつかいだ", [(0, "peta", -6)], (), 2.1, sprites=pops(ICHIJI, (960,), (640,), 460, 0.1, True)),
        *big("memo_ichiji", IZAKAYA, (FAN, TO), [(1, "払戻金から [[当たり馬券]]の\n代金を引く", (NORM, THINK)), (1, "50万円を引いて\n残りの[[半分]]に税金だ", (KIT, LYING), (0, "pikon", -8)),
                                                 (0, "外れ馬券の分は？", (SUR, ALOHA), (0, "hatena_mono_tilt", -8))], [(0, "page_turn_01", -6)]),
        duo(IZAKAYA, iz(SUR, GLARE), 1, "引けない", [(0, "kote", -8)], (), 1.2),
        solo(IZAKAYA, (FAN, PANIC), "外れた分は\n自腹！？", [(0, "explosion_doon", -8)], {"shake"}, 1.8, "red"),
        *big("memo_rei", IZAKAYA, (FAN, TO), [(1, "100万円\n当たったとする", (GLAD, THINK)), (1, "外れを 99万円分\n買っていても", (SUR, LYING), (0, "boing_02", -8)),
                                              (0, "もうけゼロで\n所得 24万5000円！？", (WAIL, IGN), (0, "gong_kaan", -9))], [(0, "card_place", -5)]),
        card("※計算の例です。一時所得は、ほかの分と合わせて\n年50万円までなら 税金がかかりません", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 3.2),
        duo(IZAKAYA, iz(GLAD, THINK), 0, "年50万円までなら\nセーフか", [(0, "jump_low", -8)], {"flash"}, 1.9),
        duo(IZAKAYA, iz(GLAD, LAUGH), 1, "お前は そこまで\n当たらない", [(0, "tsukkomi_bashi", -6)], (), 1.8),
        duo(IZAKAYA, iz(SULK, ALOHA), 0, "……安心して\nいいのか これ", [(0, "deflate_hyororo", -10, 1.2)], (), 1.9),
        fact(IZAKAYA, "一時所得は「たまたま入ったお金」\nという考え方", [(0.0, "hyoshigi_02", -8)], 3.1),
        ph("stand", iz(NORM, PUNCH), 0, "競馬場で 10万円\n当てたら？", [(0, "quiz_question_01", -10, 1.2)], 2.6, IZAKAYA, d=PH9, note="※画像はイメージです")   # 1/2 競馬場のスタンドの画像
        or duo(IZAKAYA, iz(NORM, PUNCH), 0, "競馬場で 10万円\n当てたら？", [(0, "quiz_question_01", -10, 1.2)], {"flash"}, 1.9, sprites=horses(3, 300, -700)),
        duo(IZAKAYA, iz(NORM, LYING), 1, "ほかと合わせて\n50万円までなら かからない", [(0, "pinpoon_correct", -10)], (), 2.4),
        duo(IZAKAYA, iz(EXC, THINK), 0, "じゃあ 1000万円の\n大穴は？", [(0, "drumroll", -10, 1.2)], (), 1.9),
        duo(IZAKAYA, iz(EXC, GLARE), 1, "かかる。\n申告がいる", [(0, "buzzer_wrong", -10)], (), 1.6),
        duo(IZAKAYA, iz(THINK, SMUG), 1, "でも 28億円分\n買う人だと？", [(0, "thinking_time", -10, 1.4)], (), 2.0),
    ]
    # ---- 3. 国税の計算 ----
    music(KAMI, 0.2, -3)
    b += [
        K(ZEIMU, [(KZ, DESK, C)], 0, "3年分の申告が\n出ていませんね", [(0, "pinpon_notice", -10, 1.2)], {"slide"}, 2.2, place="国税（会話は想像）", note=IMG),
        fact(ZEIMU, "男性は 馬券のもうけを\n[[申告していなかった]]", [(0.0, "taiko_dodon_02", -8)], 2.9),
        K(ZEIMU, [(KZ, COUNT, C)], 0, "払戻金は\n{n}億円", [(0, "price_display", -8)], {"slide"}, 2.2, count=("{:.1f}", 0, 30.1, 0.9), sprites=pops(BAG, (420,), (600,), 280, 0.1)),
        K(ZEIMU, [(KZ, GLARE, C)], 0, "引けるのは\n当たり馬券の分だけ", [(0, "peta", -6)], (), 2.3, sprites=pops(BATSU, (1500,), (620,), 440, 0.3, True) + pops(TICKET, (400, 540), (560, 720), 230, 0.1)),
        *big("memo_kokuzei", IZAKAYA, (FAN, TO), [(1, "所得は [[約29億円]]と\nされた", (SUR, THINK)), (1, "追徴は\n約6億9000万円だ", (PANIC, LYING), (0, "pc_warning", -2)),
                                                  (0, "もうけ 1.4億円で\nどう払うんだ！", (WAIL, GLARE), (0, "kon", -6))], [(0, "card_flip", -6)]),
        duo(IZAKAYA, iz(RAGE, ALOHA), 0, "29億円も\nかせいでないだろ！", [(0, "tsukkomi_bishi", -6)], {"flash"}, 1.9),
        duo(IZAKAYA, iz(RAGE, THINK), 1, "計算の上では\nかせいだことになる", [(0, "button_03", -8)], (), 2.2),
        fact(ZEIMU, "差し引き\n約5億5000万円の マイナス", [(0.0, "doon_heavy", -6)], 2.7, "red"),
        duo(IZAKAYA, iz(STUN, LYING), 0, "勝ったのに\n借金！？", [(0, "freeze_kochiin", -8)], {"flash"}, 1.6),
        duo(IZAKAYA, iz(STUN, GLARE), 1, "しかも 脱税で\n裁判になった", [(0, "hyoshigi_01", -8)], (), 2.0),
        fact(CHISAI, "約5億7000万円を 脱税したとして\n起訴された（所得税法違反）", [(0.0, "bell_tower_goon", -10, 2.0)], 3.5),
        pop((FAN, PANIC), "もうけたら\n裁判ーー！？", PARIN, "purple", 2.1),
    ]
    # ---- 4. 一審（大阪地裁） ----
    music(CHASE, 0.0, -1)
    b += [
        fact(CHISAI, "舞台は\n[[大阪地方裁判所]]", [(0.0, "gong_match_start", -10)], 2.2, "yellow"),
        duo(COURT, ct(GLARE, NORM), 0, "馬券の払戻金は\n一時所得です", [(0, "hyoshigi_02", -8)], {"flash"}, 2.1, place="大阪地裁（会話は想像）", note=IMG, sprites=pops(ICHIJI, (960,), (640,), 440, 0.2, True)),
        duo(COURT, ct(COUNT, THINK), 0, "外れ馬券は\n当たりと関係ありません", [(0, "peta", -6)], (), 2.3),
        duo(COURT, ct(SMUG, YELL), 1, "外れを買わないと\n当たりも出ません！", [(0, "tsukkomi_bashi", -6)], (), 2.2),
        duo(COURT, ct(GRUMP, SHOW), 1, "全部まとめて\n1つの取り組みです", [(0, "button_22", -8)], (), 2.1, sprites=rain(TICKET, 6, 520)),
        duo(COURT, ct(RAGE, KIT), 0, "1レースずつ\n別の賭けです", [(0, "kote", -8)], (), 1.9),
        duo(COURT, ct(DESK, PUNCH), 1, "毎週 何百レースも\n機械的に買ってます", [(0, "pikon", -8)], (), 2.3, sprites=pops(PC, (960,), (600,), 260, 0.1)),
        *big("memo_iibun", COURT, (KEN, BEN), [(0, "[[一時所得]]です。\n求刑は 懲役1年", (GLARE, THINK)), (1, "[[雑所得]]です。\n外れも 経費です", (COUNT, YELL), (0, "tsukkomi_bishi", -6)),
                                               (1, "ここで 税額が\nけた違いに変わります", (SULK, SHOW), (0, "doon_heavy", -8))], [(0, "page_turn_02", -6)]),
    ]
    music(MAIN, 30.0)
    b += [
        duo(IZAKAYA, iz(NORM, THINK), 0, "雑所得だと\nなにがちがう？", [(0, "question_hatena_maou", -8)], {"flash"}, 1.9, place="居酒屋"),
        duo(IZAKAYA, iz(NORM, LYING), 1, "もうけるために使ったお金を\n全部 引ける", [(0, "button_13", -8)], (), 2.3, sprites=pops(ZATSU, (960,), (640,), 440, 0.1, True)),
        duo(IZAKAYA, iz(EXC, ALOHA), 0, "外れ馬券も！？", [(0, "shine_kira_01", -10)], (), 1.5),
        duo(IZAKAYA, iz(EXC, GLARE), 1, "それを 裁判所が\nどう見るかだ", [(0, "thinking_time", -10, 1.4)], (), 2.0),
        solo(COURT, (SAI, OLD), "判決を\n言いわたします", [(0, "drumroll", -8, 2.0)], {"zoom"}, 2.2, place="2013年5月23日・大阪地裁"),
        K(COURT, [(SAI, DESK, C)], 0, "これは 娯楽ではなく\n[[資産運用]]の一種です", [(0, "hyoshigi_01", -8)], (), 2.8),
        emo((BEN, GLAD), "外れ馬券も\n経費だーー！！", "ureshii", [(0, "fanfare_pararappara", -10, 1.6)], 2.3),
        *big("memo_isshin", IZAKAYA, (FAN, TO), [(1, "税額は 5.7億円から\n[[約5200万円]]に", (SUR, THINK)), (0, "10分の1以下\nじゃないか！", (EXC, LYING), (0, "bravo_applause", -12, 1.6)),
                                                 (1, "ただし 申告しなかった分は\n有罪だ", (NORM, GLARE), (0, "kaan", -8))], [(0, "card_place", -5)]),
        fact(COURT, "懲役2月・執行猶予2年\n（求刑は 懲役1年）", [(0.0, "taiko_dodon_01", -8)], 3.0),
        duo(IZAKAYA, iz(THINK, ALOHA), 0, "申告は\nしないとダメか", [(0, "boing_01", -8)], {"flash"}, 1.8),
        duo(IZAKAYA, iz(THINK, PUNCH), 1, "それは\n当たり前だ", [(0, "tsukkomi_bishi", -6)], (), 1.6),
    ]
    # ---- 5. 控訴・上告 ----
    music(RUSH, 0.0, -2)
    b += [
        solo(COURT, (KEN, GRUMP), "納得できません。\n控訴します", [(0, "whoosh_shu", -8)], (), 2.1, place="検察（会話は想像）", note=IMG),
        fact(CHISAI, "2014年5月 大阪高裁\n検察の控訴を 退ける", [(0.0, "hyoshigi_02", -8)], 2.9),
        solo(COURT2, (KEN, RAGE), "最高裁まで\n行きます！", [(0, "run_away_pyupyu", -10)], {"shake"}, 1.8, "red"),
        duo(IZAKAYA, iz(SUR, LYING), 0, "まだ\nやるのか", [(0, "boing_fail", -8)], {"flash"}, 1.5),
        duo(IZAKAYA, iz(SUR, SMUG), 1, "国のルールが\nかかってるからな", [(0, "button_17", -8)], (), 2.0),
        fact(ZEIMU, "国税庁は それまで 馬券の払戻金を\n一律に「一時所得」としていた", [(0.0, "taiko_dodon_02", -8)], 3.5),
        *big("memo_nagare", IZAKAYA, (FAN, TO), [(1, "地裁も 高裁も\n「外れも経費」", (NORM, THINK)), (1, "のこるは\n[[最高裁]]だけだ", (KIT, LYING), (0, "don_hit", -8)),
                                                 (0, "ドラマの最終回\nみたいだな", (EXC, ALOHA), (0, "shine_kira_01", -10))], [(0, "page_turn_01", -6)]),
    ]
    # ---- 6. 最高裁 ----
    music(KAMI, 0.2, -3)
    b += [
        fact(COURTOUT, "[[2015年3月10日]]\n最高裁判所", [(0.0, "gong_dora", -10, 2.0)], 2.5, "yellow"),
        solo(COURT2, (SAI, SHOW), "検察の上告を\n退けます", [(0, "hyoshigi_01", -8)], {"zoom"}, 2.2, place="最高裁（会話は想像）", note=IMG, sprites=pops(KAKUTEI, (1520,), (620,), 400, 0.5, True)),
        pop((BEN, EXC), "外れ馬券は\n経費で確定ーー！！", PARIN, "purple", 2.2),
    ]
    music(LOFI, 0.6)
    b += [
        *big("memo_saikosai", IZAKAYA, (FAN, TO), [(1, "見るのは 期間、回数、\n頻度だ", (NORM, THINK)), (1, "機械的に ほぼ全部\n買っていた", (KIT, LYING), (0, "pikon", -8)),
                                                   (0, "もはや\n仕事だな", (SUR, GLARE), (0, "boing_02", -8))], [(0, "card_flip", -6)]),
        fact(COURT2, "「もうけを目的に 続けている行為」\nと認められた", [(0.0, "kaan", -8)], 3.2),
        *big("memo_minji", IZAKAYA, (FAN, TO), [(1, "税金そのものの裁判も\nあった", (NORM, ALOHA)), (1, "約7億4000万円が\n[[取り消し]]だ", (EXC, LYING), (0, "coin_chariin", -8)),
                                                (0, "残りは\n約6600万円か", (GLAD, THINK), (0, "pinpoon_note", -10))], [(0, "page_turn_02", -6)]),
        fact(ZEIMU, "2015年4月、国も\nこの判断を 受け入れた", [(0.0, "hyoshigi_02", -8)], 2.8),
        K(ZEIMU, [(KZ, SULK, C)], 0, "……ルールを\n書きかえます", [(0, "deflate_hyororo", -10, 1.2)], {"slide"}, 2.1, place="国税（会話は想像）", note=IMG, sprites=pops(DOC, (420,), (600,), 280, 0.1)),
    ]
    # ---- 7. じゃあ、みんな経費になる？ ----
    music(CHASE, 0.0, -1)
    b += [
        duo(IZAKAYA, iz(EXC, THINK), 0, "じゃあ おれの外れ馬券も\n経費だな！", [(0, "fanfare_pararappara", -12, 1.4)], {"flash"}, 2.2, "yellow", place="居酒屋", sprites=rise(TICKET, 6)),
        duo(IZAKAYA, iz(EXC, GLARE), 1, "ならない", [(0, "kote", -8)], (), 1.2),
        duo(IZAKAYA, iz(PANIC, ALOHA), 0, "なんで！？", [(0, "kon", -8)], {"shake"}, 1.2, "red"),
        *big("memo_tsutatsu", IZAKAYA, (FAN, TO), [(1, "ソフトで 自動的に\n大量に買う人の話だ", (SUR, THINK)), (1, "毎年 [[利益]]が出ていることも\n条件だ", (PANIC, LYING), (0, "boing_fail", -8)),
                                                   (0, "おれ 毎年\nマイナスだ……", (CRY, ALOHA), (0, "cat_crying_sad", -8, 1.2))], [(0, "card_place", -5)]),
        duo(IZAKAYA, iz(SULK, LAUGH), 1, "お前の場合は\nそもそも当たってない", [(0, "tsukkomi_bashi", -6)], (), 2.1),
        solo(IZAKAYA, (FAN, WAIL), "それを\n言うなぁぁ", [(0, "chin_bell_failure_sad_ending", -10, 1.4)], {"shake"}, 1.8, "red"),
        fact(PADDOCK, "ふつうの競馬ファンの払戻金は\n今も [[一時所得]]のまま", [(0.0, "taiko_dodon_01", -8)], 3.3),
        fact(ZEIMU, "同じ買い方をしていた人は\n税金を返してもらう手続きができた", [(0.0, "coin_chariin", -8)], 3.4),
        duo(IZAKAYA, iz(GLAD, ALOHA), 0, "返って\nくるのか！", [(0, "shine_kira_01", -10)], {"flash"}, 1.6),
        duo(IZAKAYA, iz(GLAD, PUNCH), 1, "同じ買い方の\n人だけな", [(0, "tsukkomi_bishi", -6)], (), 1.7),
        duo(IZAKAYA, iz(NORM, THINK), 0, "じゃあ ソフトなしで\n大量に買う人は？", [(0, "question_hatena_maou", -8)], {"flash"}, 2.2),
        duo(IZAKAYA, iz(NORM, SMUG), 1, "それも\n裁判になった", [(0, "hyoshigi_01", -8)], (), 1.7),
    ]
    # ---- 8. 2人目（北海道の男性）と、分かれた判断 ----
    music(RUSH, 40.0, -2)   # 同じ曲（リコーダー）を2回使わない
    b += [
        fact(HOKKAIDO, "2人目は\n[[北海道]]の公務員の男性", [(0.0, "pinpon_notice", -10, 1.4)], 2.7),
        *big("memo_hokkaido", IZAKAYA, (FAN, TO), [(1, "ソフトは [[使わず]]\n自分で予想した", (SUR, THINK)), (1, "6年間で\n[[72億7000万円]]買った", (PANIC, LYING), (0, "explosion_doon", -10)),
                                                   (0, "おれの年収の\n何年分だ……", (STUN, ALOHA), (0, "freeze_kochiin", -8))], [(0, "page_turn_01", -6)]),
        fact(HOKKAIDO, "多い年は 21億円、\n少ない年でも 3億円を買っていた", [(0.0, "price_display", -8)], 3.3),
        fact(HOKKAIDO, "もうけは 6年間で\n約5億7000万円", [(0.0, "coin_chariin", -6)], 2.7, "yellow"),
        K(ZEIMU, [(KZ, GLARE, C)], 0, "ソフトを使っていない。\n一時所得です", [(0, "peta", -6)], {"slide"}, 2.4, place="国税の考え（会話は想像）", note=IMG, sprites=pops(ICHIJI, (1500,), (640,), 440, 0.3, True)),
        fact(ZEIMU, "約1億9000万円の課税を\n取り消すよう 男性が うったえた", [(0.0, "taiko_dodon_02", -8)], 3.3),
        fact(COURT2, "2016年4月 東京高裁が\n男性のうったえを 認める", [(0.0, "hyoshigi_02", -8)], 3.0),
        solo(COURT2, (SAI, OLD), "外れ馬券を買わないと\n利益は出せません", [(0, "hyoshigi_01", -8)], {"zoom"}, 2.6, place="2017年12月15日・最高裁（会話は想像）", note=IMG, sprites=pops(KEIHI, (1520,), (640,), 420, 0.5, True)),
        K(ZEIMU, [(KZ, PANIC, C)], 0, "2度目の\n敗訴……", [(0, "chiin_01", -8)], {"slide"}, 1.9, place="国税"),
        *big("memo_meian", IZAKAYA, (FAN, TO), [(1, "でも 5日後、別の人は\n[[認められなかった]]", (SUR, THINK)), (0, "同じ12月に\n明暗が！？", (PANIC, LYING), (0, "kon", -6)),
                                                (1, "買い方と もうけ方で\n結果が分かれる", (NORM, GLARE), (0, "button_03", -8))], [(0, "card_flip", -6)]),
        fact(ZEIMU, "2018年、国税庁は\nルールを もう一度 書きかえた", [(0.0, "kaan", -8)], 3.0),
    ]
    # ---- 9. 線引き ----
    music(WONDER, 60.0)
    b += [
        duo(IZAKAYA, iz(THINK, LYING), 0, "結局 どこからが\n「経費OK」なんだ？", [(0, "thinking_time", -10, 1.4)], {"flash"}, 2.2, place="居酒屋"),
        *big("memo_senbiki", IZAKAYA, (FAN, TO), [(1, "たまに当たる人は\n[[一時所得]]だ", (NORM, THINK)), (1, "何年も 大量に買って\n毎年プラスなら [[雑所得]]", (KIT, LYING), (0, "pikon", -8)),
                                                  (0, "ハードルが\n高すぎる", (SULK, ALOHA), (0, "deflate_hyororo", -10, 1.2))], [(0, "page_turn_02", -6)]),
        duo(IZAKAYA, iz(SULK, GLARE), 1, "年に何億円も\n買う世界の話だ", [(0, "button_17", -8)], (), 2.0),
        duo(IZAKAYA, iz(AWK, THINK), 0, "おれは\n年に何万円だ……", [(0, "tereterere", -10, 1.2)], (), 1.9),
        duo(IZAKAYA, iz(AWK, LAUGH), 1, "平和で\nいいじゃないか", [(0, "pinpoon_note", -10)], (), 1.8),
    ]
    # ---- 10. そもそも、馬券は買う時にも引かれている ----
    music(MAIN, 60.0)
    b += [
        duo(IZAKAYA, iz(NORM, THINK), 0, "でも 馬券って 買う時に\nもう引かれてないか？", [(0, "question_mark_pop_confused_huh", -8)], {"flash"}, 2.5, sprites=pops(TICKET, (960,), (620,), 240, 0.1)),
        duo(IZAKAYA, iz(NORM, SMUG), 1, "よく\n知ってるな", [(0, "pinpoon_correct", -10)], (), 1.5),
        *big("memo_kuni", IZAKAYA, (FAN, TO), [(1, "代金の[[約25%]]は\n先に引かれる", (SUR, THINK)), (1, "売上の[[10%]]は\n国に入る", (KIT, LYING), (0, "coin_chariin", -8)),
                                               (0, "そのうえ\n払戻金にも税金！？", (PANIC, GLARE), (0, "gong_kaan", -9))], [(0, "card_place", -5)]),
        fact(IZAKAYA, "「二重に取っている」という声も\n「そうとは言えない」という声もある", [(0.0, "hyoshigi_02", -8)], 3.6),
        fact(STAND, "2017年度は JRAから 国に\n約3000億円が 納められた", [(0.0, "price_display", -8)], 3.4),
        duo(IZAKAYA, iz(GLAD, SMUG), 0, "おれたち\n国を支えてるな", [(0, "jump_low", -8)], {"flash"}, 1.8),
        duo(IZAKAYA, iz(GLAD, LAUGH), 1, "お前の分は\nだいぶ多いな", [(0, "tsukkomi_bashi", -6)], (), 1.8),
        duo(IZAKAYA, iz(THINK, ALOHA), 0, "宝くじは\nどうなんだ", [(0, "boing_01", -8)], {"flash"}, 1.7),
        duo(IZAKAYA, iz(THINK, LYING), 1, "宝くじは 法律で\n税金がかからない", [(0, "button_13", -8)], (), 2.2),
        solo(IZAKAYA, (FAN, RAGE), "馬券も\nそうしてくれ！", [(0, "explosion_doon", -8)], {"shake"}, 1.8, "red"),
        fact(TRACK, "1000万円以上の払戻金の 約8割が\n申告されていなかった、と報じられた", [(0.0, "taiko_dodon_01", -8)], 3.7),
        duo(IZAKAYA, iz(SUR, GLARE), 1, "当たったら\n申告は わすれるな", [(0, "tsukkomi_bishi", -6)], {"flash"}, 2.0),
        duo(IZAKAYA, iz(SUR, LAUGH), 0, "当たったら\nな……", [(0, "deflate_hyororo", -10, 1.2)], (), 1.6),
    ]
    # ---- 11. もし負けていたら ----
    music(LOFI, 60.0)
    b += [
        duo(IZAKAYA, iz(NORM, THINK), 0, "もし 裁判で負けてたら\nどうなってた？", [(0, "question_hatena_maou", -8)], {"flash"}, 2.3),
        duo(IZAKAYA, iz(NORM, LYING), 1, "もうけ 1.4億円に\n税金 5.7億円のままだ", [(0, "doon_heavy", -8)], (), 2.5),
        duo(IZAKAYA, iz(STUN, ALOHA), 0, "勝つほど\n破産するのか", [(0, "freeze_kochiin", -8)], (), 1.8),
        duo(IZAKAYA, iz(STUN, GLARE), 1, "だから 最高裁まで\n争ったんだ", [(0, "hyoshigi_01", -8)], (), 2.1),
        fact(COURTOUT, "この裁判のあと、外れ馬券を経費にできる場合が\n初めて ルールに書かれた", [(0.0, "kaan", -8)], 3.6),
        card("※この動画は 税金の相談ではありません。\nくわしくは 税務署や税理士に ご確認ください", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 3.2),
    ]
    # ---- 12. 総括 ----
    music(END)
    b += [
        K(None, [], None, "3年で[[28.7億円]]買い、もうけは[[1.4億円]]", [(0, "button_26", -8)], (), 3.1, recap=duo(IZAKAYA, iz(EXC, GLARE), 0, "もうけは\n1億4000万円か！", col="yellow")),
        K(None, [], None, "国税の計算では 税金が[[5.7億円]]", [(0, "button_26", -8)], (), 3.0, recap=K(ZEIMU, [(KZ, COUNT, C)], 0, "税金は\n5.7億円です", col="red")),
        K(None, [], None, "一時所得では [[外れ馬券]]を引けない", [(0, "button_22", -8)], (), 3.0, recap=K(IZAKAYA, [(FAN, PANIC, C)], 0, "外れた分は\n自腹！？", col="red")),
        K(None, [], None, "2015年 最高裁「この買い方は[[雑所得]]」", [(0, "button_39", -8)], (), 3.2, recap=K(COURT2, [(SAI, SHOW, C)], 0, "検察の上告を\n退けます")),
        K(None, [], None, "税額は[[約5200万円]]に。無申告は有罪", [(0, "button_26", -8)], (), 3.2, recap=duo(IZAKAYA, iz(THINK, PUNCH), 1, "それは\n当たり前だ")),
        K(None, [], None, "ふつうの競馬ファンは 今も[[一時所得]]", [(0, "button_03", -8)], (), 3.1, recap=duo(IZAKAYA, iz(EXC, ALOHA), 1, "ならない")),
        duo(IZAKAYA, iz(GLAD, THINK), 0, "実は おれ、外れ馬券を\n全部 とってある", [(0, "beben", -8)], {"flash"}, 2.3, place="その後・居酒屋", note=IMG, sprites=pops(BOX, (960,), (620,), 280, 0.1)),
        duo(IZAKAYA, iz(GLAD, GLARE), 1, "……何年分だ？", [(0, "newtype_like", -8)], (), 1.5),
        solo(IZAKAYA, (FAN, SMUG), "30年分", [(0, "shine_kira_01", -10)], {"zoom"}, 1.3, sprites=rise(TICKET, 8)),
        pop((TO, PUNCH), "それは 経費じゃなくて\nゴミだーー！！", [(0, "explosion_dokaan", -6, 1.6)], "purple", 2.2),
        duo(IZAKAYA, iz(SULK, LYING), 0, "思い出なんだ……", [(0, "cat_crying_sad", -8, 1.2)], (), 1.7),
        duo(IZAKAYA, iz(SULK, LAUGH), 1, "じゃあ\n大事にしろ", [(0, "pinpoon_note", -10)], (), 1.6),
        solo(IZAKAYA, (FAN, WAIL), "……今週も\n外れた", [(0, "chiin_01", -8)], {"zoom"}, 1.8),
        K(M.SUB, [], None, "", [(0, "gong_dora", -12, 2.2)], (), 4.0),
    ]
    b = [x for x in b if x is not None]
    shout(b)
    pace(b, HOOK)
    return b, bgm


if __name__ == "__main__":
    b, bgm = cuts()
    if "--sheet" in sys.argv:
        k0 = int(sys.argv[sys.argv.index("--sheet") + 1])
        N.sheet(b[k0:k0 + 48], os.path.join(N.D.HERE, "out", "news_09_sheet.jpg"), 6)
        print(len(b), round(sum(x["dur"] for x in b), 1))
    else:
        (N.remix if "--audio" in sys.argv else N.run)(b, os.path.join(N.D.HERE, "out", "news_09_baken.mp4"), bgm)
