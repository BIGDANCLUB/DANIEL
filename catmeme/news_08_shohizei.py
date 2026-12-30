"""ニュース解説の猫ミーム #8：食料品の消費税が1%になると、外食はどうなるのか（12/30 ユーザー指定：最近のニュースの候補7）。

python3 catmeme/news_08_shohizei.py → out/news_08_shohizei.mp4（--sheet N で見本だけ・--audio で音だけ直す）
★いまは「最初の約35秒」だけ（12/28 ユーザー指定：最初の30秒とサムネを先に作って見せ、そのあとで残りを作る）。写真が届いたら絵文字の小物と AI の背景を差し替える。
事実（検索の要約で確認・12/30。記事の本文はこの環境から読めていない。台本の残りを書く前に調べ直す）：
- 2026/12/14 参議院本会議で消費税減税の関連法が可決・成立。2027/4/1〜2029/3/31 の2年間、飲食料品の消費税率を 8%→1%（国0.78%＋地方0.22%）
- 1989年に消費税が始まってから、税率が下がるのは初めて（日本経済新聞・税のしるべ）
- 対象は、いま 8% の対象になっている飲食料品と同じ。持ち帰り・出前は 1%。外食・ケータリング・酒類・医薬品は 10% のまま
- 2019年10月に消費税が10%になった時、飲食料品（外食・酒をのぞく）だけ 8% にのこした（軽減税率）。その時の差は 2%。今回は差が 9% になる
- 税収の減りは国と地方で年間およそ 4兆3000億円（10/8 首相の説明）。財源は特例公債に頼らず、租税特別措置や補助金・基金の見直しなどで確保すると説明
- 家計の負担は 1世帯あたり平均で年 約7.2万円 軽くなる（PwC の試算・2026年10月。政府の数字ではない）
- 外食の団体は「持ち帰れば1%、店内なら10%」の差に反対（2026年7月・外食4団体）。同じ税率か、食事券などの対策を求めた
- 政府：10/13 の報道では大規模な食事券は見送り。12/3 の報道では、商店街などが出す割引券（飲食代の7%・1回の上限105円・1店あたり約30万円）を補助する方針（数百億円・2026年度第2次補正予算案）。決定は未確認
- レジの改修：中小・小規模事業者に最大350万円を補助する方針（9/24 報道。大企業は対象外）
決まり：実在の人は猫で演じない（国・お店・お客さんは「役」として猫にする）。会話は想像。どちらの肩も持たず、決まったことと出ている意見だけを並べる（政策の話）。版権の音は使わない。
"""
import os
import sys

import kaisetsu as N
import news_01_bitcoin as M
from kaisetsu import K, card
from news_01_bitcoin import C, IMG, bg, duo, fact, pop, solo
from news_02_hoover import monies, pace, ph, shout
from news_04_kura import (ALOHA, AWK, CALL, COUNT, CRY, DESK, EAT, EXC, FLIP, GLAD, GLARE, GRUMP, HAM, HUHC, KIT, LAUGH, LYING, MOP, NORM, OLD, PANIC, PEEK, RAGE, SHOW, SMUG, STUN, SULK, SUR,
                          THINK, WAIL, WIDE, YELL)
from news_07_kome import _stamp, pops, rain, rise

SUPER, DIET, SHOP, KONBINI, HOME, MEET = bg("", "bg16_food_aisle"), bg("", "bg115_japan_diet"), bg("", "bg47_ramen_shop"), bg("", "bg15_convenience"), bg("", "st02_home_kitchen"), bg("", "bg78_agency_office")
KY, TO, MS, GS, KUNI = "お客さん", "友だち", "お店", "外食の店", "国"
JPF = N.bubble(N.flag("jp", 340), "r")
PH8 = os.path.join(N.D.HERE, "backgrounds", "news", "08_shohizei")   # 写真（ユーザー提供待ち）
BENTO, ONIGIRI, VEG, BREAD, RECEIPT, PARTY, BOWL = (N.emoji("\U0001F371", 260), N.emoji("\U0001F359", 230), N.emoji("\U0001F96C", 230), N.emoji("\U0001F35E", 230), N.emoji("\U0001F9FE", 260),
                                                    N.emoji("\U0001F389", 240), N.emoji("\U0001F35C", 260))
T1, T10, T8, FIRST = _stamp("税 1%", (30, 150, 70, 255), 400), _stamp("税 10%", (225, 30, 30, 255), 440), _stamp("税 8%", (90, 90, 90, 255), 400), _stamp("初めて", (240, 150, 0, 255), 420)


def cuts():
    b, bgm = [], []
    def music(f, ss=0.0, g=0.0): bgm.append((len(b), f, ss, g))
    MAIN, RUSH, WONDER, END = "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", "なんでしょう？.mp3", "未来を創る君たちへ.mp3"
    ABARE, CHASE, RECO = "暴れん坊.mp3", "コミカルに追いかけっこ.mp3", "リコーダー脱力小人の行進.mp3"
    KAMI, SAD, LOFI = "神の怒り.mp3", "手紙のさよなら.mp3", "2_23_AM.mp3"
    def md(a=NORM, m=CALL): return ((KY, a), (MS, m))            # スーパー：お客さん（左）とお店（右）
    def gs(a=NORM, m=COUNT): return ((KY, a), (GS, m))           # 外食：お客さん（左）と外食の店（右）
    def hm(a=NORM, f=THINK): return ((KY, a), (TO, f))           # 家：お客さん（左）と友だち（右）

    # ---- つかみ（0秒目から見せ場。①食料品の税が1%に ②下がるのは初めて ③でも外食は10%のまま ④同じ食べ物で9%の差、の順） ----
    music(ABARE, 0.0, -1)
    b += [
        # 0秒目は「何の話か・いつの話か」を絵で見せる（写真が届いたら、レシートやレジの写真に差し替える）
        K(SUPER, [], None, "[[2027年4月]] 食料品の消費税が1%に", [(0, "short_start_chirin", -6), (0.15, "shine_kira_01", -10)], {"big", "zoom", "flash"}, 1.8, capy=965, place="2026年12月14日 成立", note=IMG,
          sprites=pops(RECEIPT, (960,), (400,), 420) + pops(VEG, (430,), (470,), 260, 0.2) + pops(BREAD, (700,), (560,), 240, 0.3) + pops(ONIGIRI, (1230,), (560,), 240, 0.4) + pops(BENTO, (1500,), (470,), 280, 0.5)),
        K(SUPER, [(KY, EXC, 330)], 0, "食料品の消費税が\n{n}%に！", [(0, "fall_hyuu", -8), (0.9, "power_up", -8)], {"zoom", "still"}, 2.7, "yellow", font="dela", count=("{:.0f}", 8, 1, 1.0), place="2027年4月から・2年間",
          sprites=pops(T1, (1420,), (600,), 420, 1.0, True) + pops(ONIGIRI, (1050, 1320, 1600), (720, 780, 720), 220)),
        K(DIET, [], None, "消費税が下がるのは\n[[初めて]]", [(0.0, "cheer_applause", -12, 1.8)], {"big", "dark"}, 2.2, note="1989年に消費税が始まってから",
          sprites=pops(FIRST, (960,), (800,), 440, 0.3, True) + rise(PARTY, 8)),
        duo(HOME, hm(GLAD, COUNT), 1, "1000円の食料品なら\n税は80円→[[10円]]", [(0, "coin_chariin", -6)], {"flash"}, 2.6, sprites=monies(5, 300, 1620, 1000, -300, 0, 0)),
    ]
    music(KAMI, 0.2, -3)
    b += [
        K(SHOP, [(GS, PANIC, C)], 0, "でも外食は\n10%のままです", [(0, "pc_warning", 2), (0.3, "armor_damage_hit", -10)], {"slide", "shake"}, 2.5, "red", font="brush", place="外食の店",
          sprites=pops(T10, (1500,), (620,), 460, 0.3, True) + pops(BOWL, (420,), (600,), 300, 0.1)),
        duo(SHOP, gs(SUR, PANIC), 0, "は！？", [(0, "kon", -4)], {"shake"}, 1.0, "red"),
        K(KONBINI, [], None, "同じ弁当でも\n持ち帰りは1%、店内は10%", [(0, "explosion_doon", -6)], {"big", "dark", "lines"}, 2.9, "yellow", capy=900,
          sprites=[dict(img=BENTO, x=560, y=400, w=380, mo="pop", t0=0.0, amp=10, wob=6, front=False), dict(img=BENTO, x=1360, y=400, w=380, mo="pop", t0=0.25, amp=10, wob=6, front=False)]
          + pops(T1, (560,), (640,), 380, 0.5, True) + pops(T10, (1360,), (640,), 420, 0.75, True)),
        K(SHOP, [(GS, WAIL, C)], 0, "差は {n}%。\nお客さんが来なくなる！", [(0, "shock_piano", -6, 1.6)], {"shake"}, 2.7, "red", font="brush", count=("{:.0f}", 2, 9, 1.0),
          sprites=[dict(img=None, x=900 + 250 * k, y=880 + (k % 2) * 26, w=240, mo="fly", vx=420, amp=10, ph=k * 0.31, front=False, head=((NORM, KIT, SUR, EXC)[k % 4], 0, 0, 1.0, 0.62)) for k in range(4)]),
        # 「なぜ〜のか？」は黒い画面に「？」にしない：国会を暗くして集中線、弁当とレシートが降ってくる
        K(DIET, [], None, "なぜ、同じ食べ物で\n税が9%もちがうのか？", [(0.0, "gong_dora", -10, 2.0), (0.1, "whoosh_shu", -8)], {"big", "dark", "zoom", "rays", "flash"}, 2.9, "yellow", font="brush",
          sprites=rain(BENTO, 8, 560, RECEIPT)),
    ]
    HOOK = len(b)
    # ---- 1. 2019年：食料品だけ8%にのこした ----
    music(MAIN)
    b += [
        duo(SUPER, md(NORM, CALL), 1, "話は\n[[2019年]]から", [(0, "pinpon_notice", -12, 1.4)], {"flash"}, 2.2, place="2019年10月・スーパー", note=IMG, pic=JPF, bubble=True,
            sprites=[dict(img=RECEIPT, x=-200 - 340 * k, y=260 + (k % 3) * 60, w=170, mo="fly", vx=480, wob=14, amp=14, ph=k * 0.3, front=False) for k in range(6)]),
        K(SUPER, [(MS, SHOW, 330)], 0, "消費税が10%に。\n食料品だけ8%のまま", [(0, "button_26", -8)], {"slide"}, 2.6, sprites=pops(T8, (1250,), (600,), 400, 0.2, True) + pops(T10, (1600,), (830,), 420, 0.5, True)),
        duo(SHOP, gs(THINK, COUNT), 1, "店で食べると10%、\n持ち帰りは8%", [(0, "peta", -6)], (), 2.4, place="2019年10月・外食の店", sprites=pops(BOWL, (960,), (600,), 280, 0.1)),
    ]
    music(WONDER)
    b += [
        duo(SHOP, gs(NORM, SMUG), 0, "差は2%か。\nまあ、店で食べるよ", [(0, "jump_low", -8)], (), 2.3),
        K(SHOP, [(GS, STUN, C)], 0, "それが今度は\n差が {n}%に", [(0, "fall_hyuu", -8), (1.0, "don_hit", -8)], {"zoom"}, 2.7, "yellow", font="dela", count=("{:.0f}", 2, 9, 1.1), place="2027年4月から"),
    ]
    # ★ここから先（なぜ外食は対象外か・外食の団体の声・国の対策・レジの改修・税収4.3兆円・家計・2年後）は、最初の30秒とサムネが決まってから作る
    b = [x for x in b if x is not None]
    shout(b)
    pace(b, HOOK)
    return b, bgm


if __name__ == "__main__":
    b, bgm = cuts()
    if "--sheet" in sys.argv:
        k0 = int(sys.argv[sys.argv.index("--sheet") + 1])
        N.sheet(b[k0:k0 + 48], os.path.join(N.D.HERE, "out", "news_08_sheet.jpg"), 6)
        print(len(b), round(sum(x["dur"] for x in b), 1))
    else:
        (N.remix if "--audio" in sys.argv else N.run)(b, os.path.join(N.D.HERE, "out", "news_08_shohizei.mp4"), bgm)
