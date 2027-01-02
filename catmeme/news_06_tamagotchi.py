"""ニュース解説の猫ミーム #6：たまごっちを作りすぎたバンダイ（12/27 ユーザー指定：日本の候補10）。

python3 catmeme/news_06_tamagotchi.py → out/news_06_tamagotchi.mp4（--sheet N で見本だけ・--audio で音だけ直す）
事実（検索の要約で確認・12/27。記事の本文はこの環境から読めていない）：
- 1996年11月23日、バンダイが初代「たまごっち」を発売
- 大ブームに。買えないという問い合わせが1日1万件をこえた。半日ならんでも買えない行列ができた
- 発売から8か月で国内外の累計1000万個。2年半で4000万個（1998年春の時点で、国内と海外で約2000万個ずつ）
- 買う人が複数の店で重ねて予約したため、予約の数字が実際より大きく見え、作りすぎにつながったと説明されている
- ブームが下り坂になると、店から売れ残りが箱ごと返品された。その間も、部門どうしの連絡不足で新しいシリーズを作りつづけていた（テレビ番組での紹介による）
- 1999年3月期：売上2322億円、経常損失47億円、当期純損失163億円（たまごっちの過剰在庫による特別損失60億円をふくむ）
- その後、新しいたまごっちは2004年まで出さなかった。2004年に赤外線通信つきで再開。立ち直りには約5年かかったとされる
- 2025年8月28日、国内外の累計出荷が1億個を突破（全38機種・50以上の国と地域。日本49%）。2026年11月で発売30年
12/27 ユーザー指定の直し（#4 と同じ）：「どうも、◯◯です」の役（たまごっち・予約・在庫）をなくす／売れた数のグラフと返品の山の図はやめて大きいメモに／同じ猫・同じBGMを続けない／連打は特徴のある音で
決まり：実在の人は猫で演じない（会社は団体として猫にする）。会話は想像。たまごっちのキャラクターの絵は出さない（名前だけ）。版権の音は使わない。
確かめられなかったので入れていない話：値段、在庫250万個（台湾の記事だけ）、売れ残りを埋めたという話、セガとの合併の話、社長の辞任、たまごっち目当ての犯罪。
"""
import os
import sys

import kaisetsu as N
import news_01_bitcoin as M
from dopa import cat
from kaisetsu import K, card
from news_01_bitcoin import C, HUH, IMG, _panel, _put, bg, duo, fact, pop, solo
from news_02_hoover import emo, monies, pace, ph, shout
from PIL import Image
from news_04_kura import (ALOHA, AWK, CALL, COUNT, CRY, DESK, DOGS, EXC, FLIP, GF, GLAD, GLARE, GRUMP, HAM, HUHC, IGN, KIT, LAUGH, LYING, MARM, MEOWK, MOP, NORM, OLD, PANIC, PARIN, PEEK, PHONE,
                          PUNCH, RAGE, RIZZ, SHOW, SMUG, STUN, SULK, SUR, TALK, THINK, WAIL, WIDE, YELL)

TOY, MEET, OFFICE, HOME = bg("", "bg96_hero_toys"), bg("", "bg78_agency_office"), bg("", "bg25_office_desk"), bg("", "bg02_room")
SOUKO, PLANT, PRESS = bg("", "bg18_backyard"), bg("", "bg03_jp_material_plant"), bg("", "bg07_press")
BD, TA, KY, TO, MS = "バンダイ", "担当", "お客さん", "友だち", "お店"
TIRED = "sleepy_sleepy_cat"   # お店：へとへと。ほかの猫は news_04_kura と同じ持ち役（役ごとに何匹も用意して、ほぼ1コマごとに変える・12/27 ユーザー指定）
N.SCALE.update({CALL: 1.05})
JPF = N.bubble(N.flag("jp", 340), "r")
PH6 = os.path.join(N.D.HERE, "backgrounds", "news", "06_tamagotchi")   # 写真（12/29 ユーザー提供の4枚）。README.md に中身と注意
EGG, BOX = N.emoji("\U0001F95A", 230), N.emoji("\U0001F4E6", 260)
QM, RICE, BROOM, HEART = N.emoji("\u2753", 220), N.emoji("\U0001F35A", 220), N.emoji("\U0001F9F9", 220), N.emoji("\u2764", 200)


def _card(name, w, edge=10):
    """写真に白いふちをつけた小物（なければ None）"""
    f = os.path.join(PH6, name)
    if not os.path.exists(f):
        return None
    im = Image.open(f).convert("RGBA")
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    if not edge:
        return im
    fr = Image.new("RGBA", (im.width + 2 * edge, im.height + 2 * edge), (255, 255, 255, 255))
    fr.paste(im, (edge, edge))
    return fr


TAMA, PACK1, KEYV = _card("tama_cut.png", 320, 0), _card("pack1.jpg", 470), _card("key.jpg", 1000)   # 本物のたまごっち（丸いシール）・1996年の箱・キャラクターの絵
KBLUE = os.path.join(PH6, "bg_blue.png")
EGG = TAMA or EGG   # 飛ぶ・わき出る・降ってくる小物は、本物のたまごっちの写真（なければ絵文字のたまご）


def pops(img, xs, ys, w, t0=0.0, front=False):
    """同じ小物を、少しずつずらしてポンポン出す"""
    return [dict(img=img, x=x, y=y, w=w, mo="pop", t0=t0 + 0.12 * k, amp=10, wob=8, ph=k * 0.27, front=front) for k, (x, y) in enumerate(zip(xs, ys))]


def queue(n, x0, y, dx):
    """行列：猫の顔を横にずらっと並べて、ゆっくり進ませる（お店に並ぶ人たち）"""
    cats_ = (NORM, KIT, SUR, EXC, THINK, GLARE, LYING, ALOHA)
    return [dict(img=None, x=x0 + dx * k, y=y + (k % 2) * 26, w=250, mo="fly", vx=70, amp=10, ph=k * 0.31, front=False, head=(cats_[k % len(cats_)], 0, 0, 1.0, 0.62)) for k in range(n)]


def pet(x, y, w=320, t0=0.0):
    """たまごっちの本体（本物の写真）。画面の所に猫の顔を貼る（画面の中のペット＝猫）。写真がなければ、たまごの絵文字に猫の顔"""
    if TAMA is not None:
        return dict(img=TAMA, x=x, y=y, w=w, mo="pop", t0=t0, amp=14, wob=8, front=False, head=(KIT, -0.04, 0.03, 0.3, 0.62))
    return dict(img=EGG, x=x, y=y, w=w, mo="pop", t0=t0, amp=14, wob=8, front=False, head=(KIT, 0.0, 0.06, 0.6, 0.62))


def _stamp(text):
    """「売り切れ」の赤い札（ななめ）"""
    im = _panel(520, 190, 26, fill=(225, 30, 30, 255), line=(255, 255, 255, 255))
    _put(im, text, 110, 260, 92, (255, 255, 255))
    return im.rotate(-9, expand=True, resample=Image.BICUBIC)


def eggs(n, x0, x1, y0, front=0):
    """たまごを n 個、ぽんぽん出す（たまごっちの絵は出さない）"""
    return [dict(img=EGG, x=x0 + (x1 - x0) * k / max(1, n - 1), y=y0 + (k % 2) * 140, w=200 + (k % 3) * 40, mo="pop", ph=k * 0.23, wob=10, amp=16, t0=0.07 * k, front=k < front) for k in range(n)]


def boxes(n, x0, x1, y0, vy=120, front=1):
    """段ボール箱を n 個、上から降らせる（返品の山）"""
    return [dict(img=BOX, x=x0 + (x1 - x0) * k / max(1, n - 1), y=y0 - (k % 3) * 170, w=230 + (k % 3) * 40, mo="fly", vy=vy, ph=k * 0.23, wob=8, amp=8, t0=0.06 * k, front=k < front) for k in range(n)]


SOLD = _stamp("売り切れ")


def cuts():
    b, bgm = [], []
    def music(f, ss=0.0, g=0.0): bgm.append((len(b), f, ss, g))
    MAIN, RUSH, WONDER, END = "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", "なんでしょう？.mp3", "未来を創る君たちへ.mp3"
    ABARE, CHASE, RECO = "暴れん坊.mp3", "コミカルに追いかけっこ.mp3", "リコーダー脱力小人の行進.mp3"   # 12/28 ユーザー提供の曲（ダースベイダーの曲は使わない）
    KAMI, SAD, LOFI = "神の怒り.mp3", "手紙のさよなら.mp3", "2_23_AM.mp3"   # ショッキングな場面・悲しい場面・落ち着いた場面（12/27 ユーザー指定：BGMをこまめに切り替える）
    def of(t=PEEK, v=SMUG): return ((TA, t), (BD, v))            # 会社：担当（左）とバンダイ（右）
    def hm(a=NORM, f=THINK): return ((KY, a), (TO, f))           # お客さん（左）と友だち（右）
    def md(a=NORM, m=CALL): return ((KY, a), (MS, m))            # 店：お客さん（左）とお店（右）
    def big(name, bg_, says, se=(), dur=2.7): return N.bigmemo("06_tamagotchi/" + name, bg_, (TA, BD), says, se, dur)

    # ---- つかみ（0秒目から見せ場。①買えない ②すごく売れた ③作りすぎて余った ④いくらの損、の順） ----
    # 12/28 ユーザー指定「最初の30秒が勝負」：最初の35秒は、全部のコマで何かが動く（売り切れの札・行列・数字のカウント・降ってくる箱・猫の顔のたまご・？マーク）
    music(ABARE, 0.0, -1)
    b += [
        # 12/29 ユーザー指定（#5 と同じ）：0秒目は「どの作品の話か・いつの話か」を絵で見せる。1996年の箱とキャラクターの絵、題名
        K(KBLUE if os.path.exists(KBLUE) else TOY, [], None, "[[1996年]] 大ブームになった たまごっち", [(0, "short_start_chirin", -6), (0.15, "shine_kira_01", -10)], {"big", "zoom", "flash"}, 1.8, capy=965, place="1996年・日本",
          note="©BANDAI",
          sprites=([dict(img=PACK1, x=420, y=455, w=PACK1.width, mo="pop", t0=0.0, amp=8, wob=4, front=False), dict(img=KEYV, x=1290, y=400, w=KEYV.width, mo="pop", t0=0.2, amp=8, front=False)]
                   if PACK1 is not None and KEYV is not None else eggs(5, 400, 1500, 450))),
        K(TOY, [(KY, SUR, 330)], 0, "たまごっちが\nどこにも売ってない！", [(0, "kon", -6), (0.2, "run_away_pyupyupyun", -12)], {"zoom", "still"}, 2.6, "red", font="brush",
          sprites=eggs(3, 900, 1300, 620) + pops(SOLD, (1180, 1560), (560, 800), 420, 0.35, True)),
        K(TOY, [], None, "半日ならんでも\n買えない！", [(0.0, "cheer_applause", -14, 1.6)], {"big", "dark"}, 2.2, sprites=queue(8, -150, 880, 250)),
        K(PLANT, [], None, "2年半で [[{n}万個]]。\n作っても作っても足りない", [(0.0, "shock_piano", -6, 1.6), (0.1, "power_up", -12)], {"big", "dark"}, 2.9, "yellow", count=("{:.0f}", 0, 4000, 1.6),
          sprites=[dict(img=EGG, x=140 + 235 * k, y=1150 + (k % 3) * 90, w=170 + (k % 3) * 30, mo="fly", vy=-330, wob=12, amp=10, ph=k * 0.21, t0=0.05 * k, front=False) for k in range(8)]),
    ]
    music(KAMI, 0.2, -3)
    b += [
        K(SOUKO, [(TA, AWK, C)], 0, "作りすぎて\n山ほど余りました", [(0, "pc_warning", 2), (0.3, "armor_damage_hit", -10)], {"slide", "shake"}, 2.5, "red", font="brush",
          sprites=boxes(9, 150, 1770, 300)),
        duo(MEET, of(AWK, PANIC), 1, "は！？", [(0, "kon", -4)], {"shake"}, 1.0, "red"),
        duo(MEET, of(WIDE, STUN), 0, "損は\n{n}億円です", [(0, "explosion_doon", -6)], {"lines", "big"}, 2.3, "red", font="dela", count=("{:.0f}", 0, 60, 1.0),
            sprites=monies(6, 380, 1540, 1050, -300, 0, 0)),
        # 12/28 ユーザー指定（#5 と同じ）「演出変えて」：黒い画面に「？」をやめた。倉庫を暗くして集中線、箱が上から降ってくる、字は筆文字で大きく
        K(SOUKO, [], None, "なぜ、売れすぎたのに\n大赤字になったのか？", [(0.0, "don_hit", -8), (0.1, "whoosh_shu", -8)], {"big", "dark", "zoom", "rays", "flash"}, 2.8, "yellow", font="brush",
          sprites=[dict(img=BOX if k % 3 else EGG, x=140 + 235 * k, y=-260 - (k * 97) % 330, w=210 + (k % 3) * 30, mo="fly", vy=560 + (k % 3) * 90, wob=18, amp=0, ph=k * 0.19, front=False) for k in range(8)]),
    ]
    HOOK = len(b)
    # ---- 1. 発売（担当とバンダイ） ----
    music(MAIN)
    b += [
        duo(MEET, of(PEEK, SMUG), 1, "日本の\n[[おもちゃ会社]]です", [(0, "pinpon_notice", -12, 1.4)], {"flash"}, 2.4, place="1996年・バンダイ", note=IMG, pic=JPF, bubble=True,
            sprites=[dict(img=EGG, x=-200 - 340 * k, y=260 + (k % 3) * 60, w=170, mo="fly", vx=480, wob=14, amp=14, ph=k * 0.3, front=False) for k in range(6)]),
        ph("pack1", of(RIZZ, SHOW), 0, "新しいおもちゃを\n作りました", [(0, "idea_newtype_01", -8)], 2.4, MEET, d=PH6, note="©BANDAI")   # 12/29 写真：1996年のたまごっち（箱入り）
        or duo(MEET, of(RIZZ, SHOW), 0, "新しいおもちゃを\n作りました", [(0, "idea_newtype_01", -8)], {"whip"}, 2.0, sprites=[pet(960, 640, 330, 0.2)]),
        duo(MEET, of(RIZZ, SMUG), 1, "どんな物か\n言ってみろ", [(0, "quiz_question_01", -10, 1.2)], (), 1.8, sprites=[pet(960, 640, 330)]),
        *big("memo_tama", MEET, [(0, "画面の中の\nペットを育てます", (TALK, SMUG)), (0, "世話をしないと\n[[いなくなります]]", (DESK, STUN), (0, "boing_fail", -8)),
                                 (0, "夜中でも\nピーピー呼びます", (RIZZ, GRUMP), (0, "pi_beep", -8))], [(0, "peta", -6)]),
        duo(MEET, of(PEEK, GRUMP), 1, "世話がいるのか。\nめんどうじゃないか？", [(0, "boing_03", -8)], (), 2.3, sprites=[pet(960, 660, 300)] + pops(RICE, (700,), (480,), 190, 0.3) + pops(BROOM, (1220,), (480,), 190, 0.5)),
        duo(MEET, of(RIZZ, FLIP), 0, "めんどうだから\nかわいいんです", [(0, "sword_shakiin", -10)], (), 2.0, sprites=[pet(960, 660, 320)] + pops(HEART, (760, 1160, 960), (470, 470, 380), 150, 0.2)),
        duo(MEET, of(PEEK, SMUG), 1, "こんな小さいのが\n売れるのか？", [(0, "question_hatena_maou", -8)], (), 2.0, sprites=eggs(1, 960, 960, 640)),
        duo(MEET, of(AWK, SHOW), 0, "……やってみないと\nわかりません", [(0, "button_42", -8)], (), 2.0),
        fact(TOY, "1996年11月23日 発売", [(0.0, "hyoshigi_01", -8)], 2.4),
    ]
    # ---- 2. 大ブーム（お客さんと友だち、お店） ----
    music(CHASE, 0.0, -1)
    b += [
        duo(TOY, md(EXC, CALL), 0, "たまごっち\nください", [(0, "bell_ring", -4)], {"flash"}, 1.6, place="1997年・おもちゃ屋", note=IMG),
        duo(TOY, md(EXC, MEOWK), 1, "売り切れです", [(0, "buzzer_wrong", -10)], (), 1.3),
        duo(TOY, md(SUR, CALL), 0, "次は\nいつ入るの？", [(0, "boing_01", -8)], (), 1.5),
        duo(TOY, md(SUR, MARM), 1, "わかりません", [(0, "cuckoo_pappo", -10)], (), 1.3),
        solo(TOY, (KY, WAIL), "半日ならんだのにぃぃ", [cat(WAIL, 0.0, -5, 0.0, 1.8)], {"shake"}, 1.9, "red"),
        fact(TOY, "半日ならんでも\n買えない行列ができた", [(0.0, "cheer_applause", -14, 1.8)], 2.8),
        fact(TOY, "買えないという問い合わせは\n1日に1万件をこえた", [(0.0, "bell_tower_goon", -10, 2.0)], 3.0),
    ]
    music(RECO, 0.0, -3)
    b += [
        duo(HOME, hm(KIT, ALOHA), 1, "うちの学校、\nみんな探してるぞ", [(0, "run_away_pyuun", -12)], {"flash"}, 2.0, place="お客さんの家"),
        duo(HOME, hm(SUR, THINK), 0, "持ってる子は\nヒーローだ", [(0, "shine_kira_01", -10)], (), 1.7),
        duo(HOME, hm(NORM, LYING), 0, "いい手を\n思いついた", [(0, "newtype_like", -8)], (), 1.7),
        duo(HOME, hm(GF, THINK), 0, "[[3つの店]]に\n予約してきた", [(0, "card_place", -5)], (), 1.9, "yellow"),
        duo(HOME, hm(GF, HUHC), 1, "はぁ？", [HUH], (), 1.1),
        duo(HOME, hm(NORM, GLARE), 1, "3つも\nほしいのか？", [(0, "button_13", -8)], (), 1.6),
        duo(HOME, hm(EXC, GLARE), 0, "1つ買えたら\nあとの2つは断る", [(0, "silly", -8)], (), 2.1),
        duo(HOME, hm(EXC, PUNCH), 1, "それ、1人なのに\n[[3人分]]に見えるぞ", [(0, "tsukkomi_bishi", -6)], (), 2.2),
        duo(HOME, hm(KIT, LAUGH), 1, "会社が\nかんちがいするぞ", [(0, "frying_pan_kaan", -8)], (), 1.9),
        duo(HOME, hm(HAM, IGN), 1, "……おれも\n5つの店に行ってくる", [(0, "run_away_pyupyu", -12)], (), 2.2, "yellow"),
        card("※2人なのに、予約は\n8人分になりました", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 2.2),
    ]
    # ---- 3. 会社は大よろこび ----
    music(WONDER, 60.0)
    b += [
        duo(OFFICE, of(DESK, SMUG), 0, "予約が\nすごい数です", [(0, "price_display", -8)], {"flash"}, 1.7, place="バンダイの本社", note=IMG),
        duo(OFFICE, of(PEEK, GLAD), 1, "全部 作れ！", [(0, "power_up", -8)], (), 1.3, "yellow"),
        duo(OFFICE, of(SULK, GLAD), 0, "工場が\n足りません", [(0, "button_03", -8)], (), 1.5),
        duo(OFFICE, of(PEEK, SHOW), 1, "ふやせ！\n作れば作るだけ売れる！", [(0, "hero_pose", -12, 1.2)], (), 2.2),
        duo(PLANT, of(TALK, GLAD), 0, "毎日 どんどん\n作ってます", [(0, "pafu", -6)], {"flash"}, 1.9, place="工場", note=IMG, sprites=eggs(5, 560, 1360, 600)),
        ph("pack2", of(DESK, SHOW), 0, "新しい種類も\n次々に出しました", [(0, "pikoon_retro", -10)], 2.5, PLANT, d=PH6, note="©BANDAI"),   # 12/29 写真：初代と、次の年に出た種類
    ]
    music(MAIN, 30.0)
    b += [
        *big("memo_boom", OFFICE, [(0, "発売から8か月で\n[[1000万個]]です", (DESK, GLAD), (0, "coin_chariin", -8)), (0, "2年半で\n[[4000万個]]です", (COUNT, SHOW), (0, "pinpoon_correct", -10)),
                                   (0, "海外でも同じくらい\n売れてます", (TALK, FLIP), (0, "pikon", -8))], [(0, "card_flip", -6)]),
        emo((BD, GLAD), "笑いが\n止まらん！", "ureshii", [(0, "bravo_applause", -12, 2.0)], 2.1),
        duo(OFFICE, of(AWK, GLAD), 0, "あの、予約は同じ人が\n何回も書いてるかも", [(0, "bleep_short_01", -10)], (), 2.5),
        duo(OFFICE, of(AWK, FLIP), 1, "売れてるんだから\n細かいことはいい", [(0, "papa", -8)], (), 2.1),
        card("※数えていたのは\n人数ではなく、予約の数でした", [(0.0, "hyoshigi_02", -8)], 2.4),
    ]
    # ---- 4. ブームが終わる ----
    music(LOFI, 0.6)
    b += [
        duo(HOME, hm(NORM, THINK), 0, "たまごっち、\nもうあきた", [(0, "deflate_hyororo", -16, 1.0)], {"flash"}, 1.7, place="1998年・お客さんの家"),
        duo(HOME, hm(NORM, GLARE), 1, "あんなに\nならんだのに！？", [(0, "kote", -8)], (), 1.8),
        duo(HOME, hm(KIT, LYING), 0, "もう みんな\n持ってるし", [(0, "puni", -6)], (), 1.6),
        duo(TOY, ((MS, CALL), (MS, TIRED)), 0, "たまごっちが\n売れなくなった……", [(0, "xylophone_transition", -10)], {"whip"}, 2.0, place="おもちゃ屋", note=IMG),
        duo(TOY, ((MS, MEOWK), (MS, TIRED)), 1, "たなに、まだ\nたくさんあります", [(0, "eat_taberu_01", -8)], (), 1.9),
        duo(TOY, ((MS, MOP), (MS, MARM)), 0, "会社に\n返します", [(0, "switch_press", -8)], (), 1.4),
        duo(OFFICE, of(AWK, SMUG), 0, "予約のキャンセルが\n止まりません", [(0, "cursor_move_01", -8)], {"flash"}, 2.0, place="バンダイの本社"),
        duo(OFFICE, of(SULK, STUN), 0, "3つ予約した人が\n2つ取り消してます", [(0, "jan", -8)], (), 2.2),
        duo(OFFICE, of(WIDE, STUN), 0, "それと……店から\n箱が帰ってきてます", [(0, "gugi", -8)], (), 2.2),
        K(SOUKO, [(BD, PANIC, C)], 0, "箱ごと\n帰ってきた！？", [(0, "fall_hyuu", -8, 1.2), (0.4, "doon_movie", -8, 1.6)], {"slide", "shake"}, 2.4, "red", font="brush", sprites=boxes(9, 150, 1770, 300)),
        duo(OFFICE, of(PEEK, RAGE), 1, "作るのを\n止めろ！", [(0, "taiko_dodon_02", -6)], (), 1.5),
        solo(OFFICE, (TA, AWK), "……工場では、新しいのを\nまだ作ってます", [(0, "gong_dora_jaan", -6, 1.5)], {"dark"}, 2.4),
    ]
    music(KAMI, 0.2, -4)
    b += [
        solo(OFFICE, (BD, STUN), "…………まだ？", PARIN, {"zoom", "shake"}, 2.0),
        duo(OFFICE, of(SULK, PANIC), 0, "売る人と作る人で\n話ができてませんでした", [(0, "tom_high_maou", -8)], (), 2.6),
        duo(OFFICE, of(WIDE, RAGE), 1, "となりの部屋だろ！\n話をしろーー！！", [(0, "explosion_chudoon", -4, 1.9)], {"shake"}, 2.3, "red", emo="oko"),
    ]
    music(SAD, 1.0, 2)
    b += [
        *big("memo_why", OFFICE, [(0, "予約の数を、ほしい人の\n数だと思ってました", (DESK, CRY)), (0, "ブームが終わると\n店から[[返品]]です", (AWK, DOGS), (0, "whoosh_shu", -6)),
                                  (1, "その間も工場は\n動いてたのか……", (SULK, OLD), (0, "tear_drop", -6))], [(0, "peta", -6)]),
    ]
    # ---- 5. 決算 ----
    b += [
        duo(PRESS, of(DESK, CRY), 1, "今年の成績を\n言ってみろ……", [(0, "quiz_den", -8)], {"whip"}, 2.0, place="1999年・決算", note=IMG),
        *big("memo_loss", PRESS, [(0, "在庫の損が\n[[60億円]]です", (COUNT, STUN), (0, "doon_heavy", -8)), (0, "会社ぜんぶでは\n[[163億円]]の赤字です", (AWK, PANIC), (0, "explosion_02", -5, 1.6)),
                                  (0, "売上は\n2322億円ありました", (TALK, DOGS), (0, "coin_chariin", -8))], [(0, "page_turn_02", -6)]),
    ]
    music(KAMI, 0.2, -4)
    b += [
        pop((BD, PANIC), "売れすぎて赤字かよ！！", [(0, "scream_woman_shock_horror", -10, 1.6)], "purple", 2.0),
    ]
    music(SAD, 40.0, 2)
    b += [
        duo(MEET, of(AWK, CRY), 1, "4000万個も\n売れたのに……", [(0, "cat_crying_sad", -10, 1.2)], (), 1.9),
        duo(MEET, of(DESK, OLD), 0, "売れた数より\n作った数が多すぎました", [(0, "bleep_short_02", -8)], (), 2.5),
        duo(MEET, of(SULK, DOGS), 1, "しばらく\nたまごっちは休みだ", [(0, "chiin_01", 0, 1.6)], (), 2.1),
        fact(MEET, "新しいたまごっちは\n2004年まで出なかった", [(0.0, "boon", -8)], 2.9),
    ]
    music(LOFI, 30.0)
    b += [
        duo(HOME, hm(NORM, ALOHA), 0, "そういえば たまごっち、\nどうなったんだろう", [(0, "page_turn_01", -6)], {"flash"}, 2.4, place="2003年・お客さんの家"),
        duo(HOME, hm(KIT, THINK), 1, "店で\n見なくなったな", [(0, "pi", -9)], (), 1.6),
    ]
    # ---- 6. 復活 ----
    music(RUSH, 40.0)
    b += [
        duo(MEET, of(RIZZ, SMUG), 0, "そろそろ\nもう一度やりましょう", [(0, "thinking_time", -12, 1.4)], {"flash"}, 2.2, place="2004年・バンダイ", note=IMG),
        duo(MEET, of(RIZZ, GRUMP), 1, "……また\n余らないだろうな", [(0, "vibraslap", -8)], (), 1.9),
        ph("plus", of(TALK, SMUG), 0, "今度は たまごっち同士が\n[[通信]]できます", [(0, "pikon_boot", -8)], 2.8, MEET, d=PH6, note="©BANDAI")   # 12/29 写真：2004年のたまごっち
        or duo(MEET, of(TALK, SMUG), 0, "今度は たまごっち同士が\n[[通信]]できます", [(0, "pikon_boot", -8)], (), 2.5),
        duo(MEET, of(PEEK, SHOW), 1, "友だちと\nあそべるのか！", [(0, "shine_kiraan_maou", -10)], {"flash"}, 1.9, "yellow", sprites=eggs(2, 860, 1060, 620)),
        *big("memo_after", MEET, [(0, "2004年に\nもう一度 出しました", (DESK, GLAD)), (0, "2025年に 累計\n[[1億個]]をこえました", (COUNT, SHOW), (0, "jingle_bell_maou", -10, 1.2)),
                                  (1, "30年 つづいたか……", (PEEK, OLD), (0, "sparkle_kirakira_01", -10))], [(0, "suupo", -6)]),
        duo(HOME, hm(HAM, THINK), 0, "たまごっち、\nまた買った", [(0, "chirin", -8)], {"flash"}, 1.7, "yellow", place="今・お客さんの家"),
        duo(HOME, hm(GF, GLARE), 1, "あきたんじゃ\nなかったのか", [(0, "boing_02", -8)], (), 1.8),
        duo(HOME, hm(EXC, LAUGH), 0, "今度は\n子どもの分", [(0, "sit_cute_chokon", -6)], (), 1.5),
    ]
    # ---- 7. 総括 → オチ ----
    music(END, 0.78)
    b += [
        card("まとめ", [(0.0, "taiko_don", -8)], 1.2, "yellow", {"big"}),
        K(None, [], None, "たまごっちは、[[買えない]]ほどの大ブームになった", [(0, "button_09", -8)], (), 3.4,
          recap=duo(TOY, md(SUR, MARM), 1, "売り切れです")),
        K(None, [], None, "買う人は、[[いくつもの店]]で予約した", [(0, "button_17", -8)], (), 3.2,
          recap=duo(HOME, hm(GF, THINK), 0, "[[3つの店]]に\n予約してきた", col="yellow")),
        K(None, [], None, "会社は予約を信じて作り、[[ブームが終わって]]余った", [(0, "click_tap_select_button", -8)], (), 3.7,
          recap=duo(OFFICE, of(WIDE, STUN), 0, "それと……店から\n箱が帰ってきてます")),
        K(None, [], None, "在庫の損は[[60億円]]。でも今は[[累計1億個]]", [(0, "button_26", -8)], (), 3.5,
          recap=duo(MEET, of(PEEK, SHOW), 1, "友だちと\nあそべるのか！", col="yellow")),
        duo(MEET, of(DESK, SMUG), 0, "新しいのに\n予約が殺到してます", [(0, "beben", -8)], {"flash"}, 2.1, place="その後・会議室", note=IMG),
        duo(MEET, of(PEEK, GLAD), 1, "よし、\n全部 作れ！", [(0, "jump_low", -8)], (), 1.5, "yellow"),
        solo(MEET, (TA, AWK), "…………", [(0, "freeze_kochiin", -8)], {"zoom"}, 1.2),
        pop((BD, PANIC), "ちがう！まず\n人数を数えろーー！！", [(0, "explosion_dokaan", -6, 1.6)], "purple", 2.1),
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
        N.sheet(b[k0:k0 + 48], os.path.join(N.D.HERE, "out", "news_06_sheet.jpg"), 6)
        print(len(b), round(sum(x["dur"] for x in b), 1))
    else:
        (N.remix if "--audio" in sys.argv else N.run)(b, os.path.join(N.D.HERE, "out", "news_06_tamagotchi.mp4"), bgm)   # --audio＝音だけ直す
