"""ニュース解説の猫ミーム #7：過去最高だったコメが、1年で4割安になった話（12/30 ユーザー指定：最近のニュースの候補5）。

python3 catmeme/news_07_kome.py → out/news_07_kome.mp4（--sheet N で見本だけ・--audio で音だけ直す）
★いまは「最初の約35秒」だけ（12/28 ユーザー指定：最初の30秒とサムネを先に作って見せ、そのあとで残りを作る）。写真が届いたら絵文字の小物と AI の背景を差し替える。
事実（検索の要約で確認・12/30。記事の本文はこの環境から読めていない。台本の残りを書く前に調べ直す）：
- スーパーのコメ5キロの平均（農水省の調査）：2025/12/29〜2026/1/4 に 4416円（過去最高）→ 2026/7 初め 3458円 → 9/7〜13 に 2971円（約2年ぶりの2千円台）→ 11/30〜12/6 に 2704円（年間最安）→ 12/14〜20 は 2727円。年明けから約4割安
- 民間在庫：2024年6月末 156万トン（統計開始以来の最少・速報値。153万トンと書く記事もある）→ 2026年6月末 243万トン（適正は180万〜200万トン）。2026年10月末は380万玄米トン（前年同月＋73万トン）
- 2024年夏（令和の米騒動）：2023年の猛暑で出来が悪く流通がへった／外食の需要がもどった／8月の南海トラフ地震臨時情報で買いだめ。スーパーで売り切れ、1人1袋までの制限
- 2025年：値上がりが続き、政府が備蓄米を放出。5月に随意契約で30万トン（申し込み確定は22万トン）、店頭は5キロ税抜き2000円程度（税込2160円程度）
- 2025年産の収穫は前年より約10%増。2026年産の主食用米は 710万5千トンの見通し（前年比 7万6千トン減・10/13 農水省）
- 農家が受け取る前払い（概算金）：新潟の一般コシヒカリ 60キロ 3万円 → 1万8500円（約38%減）。全国平均でも約4割安。生産費の目安は60キロ 20535円とされ、下回る水準
- 政府は 12/4 に備蓄米10万トンの追加買い戻しを了承。農水省は2027年産の生産の目安を693万トンとする方向。2028年6月末の民間在庫は最大257万トンの試算（コメ余りが長引く見こみ）
決まり：実在の人は猫で演じない（国・お店・農家・お客さんは「役」として猫にする）。会話は想像。どちらの肩も持たず、起きたことだけを並べる（政策の話がからむ）。版権の音は使わない。
"""
import os
import sys

import kaisetsu as N
import news_01_bitcoin as M
from kaisetsu import K, card
from news_01_bitcoin import C, IMG, _panel, _put, bg, duo, fact, pop, solo
from news_02_hoover import monies, pace, ph, shout
from PIL import Image
from news_04_kura import (ALOHA, AWK, CALL, COUNT, CRY, DESK, EXC, FLIP, GLAD, GLARE, GRUMP, HAM, HUHC, KIT, LAUGH, LYING, MOP, NORM, OLD, PANIC, PEEK, RAGE, SHOW, SMUG, STUN, SULK, SUR,
                          THINK, WAIL, WIDE, YELL)

SUPER, SOUKO, FIELD, HOME, MEET, ROAD = bg("", "bg16_food_aisle"), bg("", "bg18_backyard"), bg("", "bg63_hokkaido_field"), bg("", "st02_home_kitchen"), bg("", "bg78_agency_office"), bg("", "bg26_rural_road")
KY, TO, MS, NK, KUNI = "お客さん", "友だち", "お店", "農家", "国"
JPF = N.bubble(N.flag("jp", 340), "r")
PH7 = os.path.join(N.D.HERE, "backgrounds", "news", "07_kome")   # 写真（ユーザー提供待ち）。届いたらここに入れて、下の絵文字と差し替える
RICE, INE, DOWN, BOX, SUN, QUAKE = (N.emoji("\U0001F35A", 240), N.emoji("\U0001F33E", 240), N.emoji("\U0001F4C9", 260), N.emoji("\U0001F4E6", 260), N.emoji("\u2600", 240),
                                    N.emoji("\u26A0", 240))


def _stamp(text, col=(225, 30, 30, 255), w=520, fs=92):
    """ななめの札（「過去最高」「4割安」「売り切れ」など）"""
    im = _panel(w, 190, 26, fill=col, line=(255, 255, 255, 255))
    _put(im, text, 110, w // 2, fs, (255, 255, 255))
    return im.rotate(-9, expand=True, resample=Image.BICUBIC)


HIGH, CHEAP, SOLD, LIMIT = _stamp("過去最高"), _stamp("4割安", (30, 120, 225, 255), 420), _stamp("売り切れ"), _stamp("1人1袋まで", (40, 40, 40, 255), 640, 84)


def pops(img, xs, ys, w, t0=0.0, front=False):
    """同じ小物を、少しずつずらしてポンポン出す"""
    return [dict(img=img, x=x, y=y, w=w, mo="pop", t0=t0 + 0.12 * k, amp=10, wob=8, ph=k * 0.27, front=front) for k, (x, y) in enumerate(zip(xs, ys))]


def rain(img, n=8, vy=560, alt=None):
    """小物を上から降らせる"""
    return [dict(img=(alt if alt is not None and k % 3 == 0 else img), x=140 + 235 * k, y=-260 - (k * 97) % 330, w=210 + (k % 3) * 30, mo="fly", vy=vy + (k % 3) * 90, wob=18, amp=0, ph=k * 0.19, front=False)
            for k in range(n)]


def rise(img, n=8):
    """小物を下からわき出させる"""
    return [dict(img=img, x=140 + 235 * k, y=1150 + (k % 3) * 90, w=170 + (k % 3) * 30, mo="fly", vy=-330, wob=12, amp=10, ph=k * 0.21, t0=0.05 * k, front=False) for k in range(n)]


def cuts():
    b, bgm = [], []
    def music(f, ss=0.0, g=0.0): bgm.append((len(b), f, ss, g))
    MAIN, RUSH, WONDER, END = "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", "なんでしょう？.mp3", "未来を創る君たちへ.mp3"
    ABARE, CHASE, RECO = "暴れん坊.mp3", "コミカルに追いかけっこ.mp3", "リコーダー脱力小人の行進.mp3"
    KAMI, SAD, LOFI = "神の怒り.mp3", "手紙のさよなら.mp3", "2_23_AM.mp3"
    def md(a=NORM, m=CALL): return ((KY, a), (MS, m))            # 店：お客さん（左）とお店（右）
    def hm(a=NORM, f=THINK): return ((KY, a), (TO, f))           # 家：お客さん（左）と友だち（右）

    # ---- つかみ（0秒目から見せ場。①去年は過去最高 ②1年で4割安 ③倉庫に余っている ④農家の受け取りもへった、の順） ----
    # 最初の35秒は、全部のコマで何かが動く（数字のカウント・札・降ってくるごはん・飛んでいくお金）
    music(ABARE, 0.0, -1)
    b += [
        # 0秒目は「何の話か・いつの話か」を絵で見せる（写真が届いたら、コメ売り場と米袋の写真に差し替える）
        K(SUPER, [], None, "[[2026年]] コメの値段が4割下がった話", [(0, "short_start_chirin", -6), (0.15, "shine_kira_01", -10)], {"big", "zoom", "flash"}, 1.8, capy=965, place="2026年・日本", note=IMG,
          sprites=pops(RICE, (430, 960, 1490), (430, 380, 430), 330) + pops(INE, (700, 1230), (560, 560), 240, 0.3)),
        K(SUPER, [(KY, SUR, 330)], 0, "コメ5キロ\n{n}円！？", [(0, "kon", -6), (0.2, "shock_piano", -8, 1.6)], {"zoom", "still"}, 2.7, "red", font="brush", count=("{:,.0f}", 2000, 4416, 1.3), place="2026年1月・スーパー",
          sprites=pops(HIGH, (1420,), (560,), 520, 0.9, True) + pops(RICE, (1000, 1300, 1600), (700, 760, 700), 230)),
        K(HOME, [], None, "高すぎて\n手が出ない！", [(0.0, "run_away_pyupyupyun", -10)], {"big", "dark"}, 2.0,
          sprites=[dict(img=RICE, x=300 + 330 * k, y=520 + (k % 2) * 120, w=230, mo="fly", vx=520, vy=-120, wob=16, amp=10, ph=k * 0.3, front=False) for k in range(5)]),
    ]
    music(KAMI, 0.2, -3)
    b += [
        K(SUPER, [(MS, CALL, C)], 0, "それが12月には\n{n}円です", [(0, "fall_hyuu", -6), (0.9, "don_hit", -8)], {"slide"}, 2.9, "yellow", font="dela", count=("{:,.0f}", 4416, 2704, 1.2), place="2026年12月・スーパー",
          sprites=pops(CHEAP, (1520,), (620,), 440, 1.0, True) + pops(DOWN, (380,), (600,), 300, 0.2)),
        duo(SUPER, md(PANIC, CALL), 0, "は！？", [(0, "explosion_doon", -8)], {"shake"}, 1.0, "red"),
        K(SOUKO, [], None, "倉庫には コメが\n[[{n}万トン]]", [(0.0, "pc_warning", 0), (0.2, "armor_damage_hit", -10)], {"big", "dark"}, 2.8, "yellow", count=("{:.0f}", 156, 243, 1.5), note="6月末の民間在庫（2024年→2026年）",
          sprites=rain(BOX, 8, 420, RICE)),
        K(FIELD, [(NK, CRY, C)], 0, "コメを売ったお金も\n約4割 へった……", [(0, "chin_bell_failure_sad_ending", -8)], {"slide", "shake"}, 2.7, "red", font="brush", place="2026年・田んぼ",
          sprites=monies(6, 300, 1620, 900, -320, 0, 0)),
        # 「なぜ〜のか？」は黒い画面に「？」にしない：田んぼを暗くして集中線、ごはんと稲が降ってくる、字は筆文字で大きく
        K(FIELD, [], None, "なぜ、足りなかったコメが\n1年で余ったのか？", [(0.0, "gong_dora", -10, 2.0), (0.1, "whoosh_shu", -8)], {"big", "dark", "zoom", "rays", "flash"}, 2.9, "yellow", font="brush",
          sprites=rain(RICE, 8, 560, INE)),
    ]
    HOOK = len(b)
    # ---- 1. 2024年の夏：コメが棚から消えた ----
    music(MAIN)
    b += [
        duo(SUPER, md(NORM, CALL), 1, "話は\n[[2024年の夏]]から", [(0, "pinpon_notice", -12, 1.4)], {"flash"}, 2.2, place="2024年8月・スーパー", note=IMG, pic=JPF, bubble=True,
            sprites=[dict(img=RICE, x=-200 - 340 * k, y=260 + (k % 3) * 60, w=170, mo="fly", vx=480, wob=14, amp=14, ph=k * 0.3, front=False) for k in range(6)]),
        K(SUPER, [(KY, WAIL, 330)], 0, "棚に\nコメがない！", [(0, "freeze_kochiin", -8)], {"zoom", "still"}, 2.1, "red", font="brush",
          sprites=pops(SOLD, (1250, 1580), (600, 830), 420, 0.2, True)),
        duo(SUPER, md(SUR, MOP), 1, "1人\n1袋までです", [(0, "peta", -6)], (), 1.9, sprites=pops(LIMIT, (960,), (640,), 620, 0.2, True)),
    ]
    music(WONDER)
    b += [
        K(FIELD, [(NK, OLD, 330)], 0, "前の年の猛暑で\n出来が悪かった", [(0, "button_26", -8)], {"slide"}, 2.3, place="2023年の夏", sprites=pops(SUN, (1300, 1600), (330, 520), 300, 0.1)),
        K(HOME, [(KY, PANIC, C)], 0, "地震の注意が出て\n買いだめも起きた", [(0, "pc_warning", -2, 1.2)], {"shake"}, 2.3, place="2024年8月", sprites=pops(QUAKE, (400, 1520), (380, 380), 280, 0.1) + rise(RICE, 6)),
        K(SOUKO, [], None, "在庫は [[{n}万トン]]。\n記録に残る中で最少", [(0, "fall_hyuu", -8), (1.0, "kon", -6)], {"big", "dark"}, 2.8, "yellow", count=("{:.0f}", 200, 156, 1.1), note="2024年6月末の民間在庫（速報値）",
          sprites=pops(BOX, (500, 1420), (430, 430), 300, 0.1)),
    ]
    # ★ここから先（2025年の値上がり・備蓄米・増産・値下がり・農家・これから）は、最初の30秒とサムネが決まってから作る
    b = [x for x in b if x is not None]
    shout(b)
    pace(b, HOOK)
    return b, bgm


if __name__ == "__main__":
    b, bgm = cuts()
    if "--sheet" in sys.argv:
        k0 = int(sys.argv[sys.argv.index("--sheet") + 1])
        N.sheet(b[k0:k0 + 48], os.path.join(N.D.HERE, "out", "news_07_sheet.jpg"), 6)
        print(len(b), round(sum(x["dur"] for x in b), 1))
    else:
        (N.remix if "--audio" in sys.argv else N.run)(b, os.path.join(N.D.HERE, "out", "news_07_kome.mp4"), bgm)
