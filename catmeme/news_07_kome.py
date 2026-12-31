"""ニュース解説の猫ミーム #7：過去最高だったコメが、1年で4割安になった話（12/30 ユーザー指定：最近のニュースの候補5）。

python3 catmeme/news_07_kome.py → out/news_07_kome.mp4（--sheet N で見本だけ・--audio で音だけ直す）
12/30 ユーザー「冒頭よし　作って」→ 全編を作った。12/31 ユーザー提供の写真9枚を入れた（スーパー・田んぼ・倉庫の背景は写真。家・コンビニ・国の背景は AI の絵のまま）。
事実（検索の要約で確認・12/30。記事の本文はこの環境から読めていない。台本の残りを書く前に調べ直す）：
- スーパーのコメ5キロの平均（農水省の調査）：2025/12/29〜2026/1/4 に 4416円（過去最高）→ 2026/7 初め 3458円 → 9/7〜13 に 2971円（約2年ぶりの2千円台）→ 11/30〜12/6 に 2704円（年間最安）→ 12/14〜20 は 2727円。年明けから約4割安
- 民間在庫：2024年6月末 156万トン（統計開始以来の最少・速報値。153万トンと書く記事もある）→ 2026年6月末 243万トン（適正は180万〜200万トン）。2026年10月末は380万玄米トン（前年同月＋73万トン）
- 2024年夏（令和の米騒動）：2023年の猛暑で出来が悪く流通がへった／外食の需要がもどった／8月の南海トラフ地震臨時情報で買いだめ。スーパーで売り切れ、1人1袋までの制限
- 2025年：春は5キロ4000円台。6/2〜8 の週を最後に4000円を下回り、9/1〜7 に4155円でまた4000円台（備蓄米の効果がうすれ、高い新米が出回った）。9月の平均は4210円
- 2025年産の新米：JA の前払い（概算金）が前年より3〜7割高く過去最高。主な産地で60キロ3万円超（前年比1万円超）。集める業者どうしの取り合いが原因。9月の卸値は60キロ 36895円（初の3万円台）
- 2025年産は収穫が約1割増。農水省は需要を最大50万トンほど上回る見通しを出していた。高い新米は売れ行きが落ちたと報じられた
- 2025年：値上がりが続き、政府が備蓄米を放出。5月に随意契約で30万トン（申し込み確定は22万トン）、店頭は5キロ税抜き2000円程度（税込2160円程度）
- 2025年産の収穫は前年より約10%増。2026年産の主食用米は 710万5千トンの見通し（前年比 7万6千トン減・10/13 農水省）
- 農家が受け取る前払い（概算金）：新潟の一般コシヒカリ 60キロ 3万円 → 1万8500円（約38%減）。全国平均でも約4割安。生産費の目安は60キロ 20535円とされ、下回る水準
- 政府は 12/4 に備蓄米10万トンの追加買い戻しを了承。農水省は2027年産の生産の目安を693万トンとする方向（目安に強制力はない）。2028年6月末の民間在庫は最大257万トンの試算（コメ余りが長引く見こみ）
12/30 ユーザー指定「8分半以上の動画にしたい」→ 話を足した（水増しではなく中身）。足した話の事実（検索の要約で確認・12/30）：
- 2024年8月、農水省は「民間在庫があり需給はひっぱくしていない。秋に新米が出回れば回復」と見ていた。秋に新米が出たあとも値上がりは続いた
- 備蓄米：適正な水準は100万トンほど。毎年20万トンほどを買い入れる運用。2025年3〜4月に入札で計31万トンを放出し、JA全農が9割超を落札。店では「備蓄米」と表示されない物が多かった（複数原料米）。2025年の放出は合計59万トン。2026年9月に21万トンの買い戻しを開始（初）。その時点の備蓄は32万トン
- 民間の輸入：2025年は9万6834トン（前年1015トンの約95倍・2000年以降で最多）。関税は1キロ341円。6〜7月に集中
- 国の方針：2025/8/5 増産に転じる考えを表明 → 10月、新しい内閣で「需要に応じた生産」へ。2026年産の目安は711万トン、備蓄米の買い入れも再開
- 1人あたりの消費量：1962年度118.3キロがピーク → 2024年は53.4キロ（概算）。2025年度は1人1か月4435グラムで前年より6.1%減、7年ぶりの低さ
- おこめ券（2025年末）：重点支援地方交付金で配るかどうかは自治体の判断。500円の券で使えるのは440円（60円は流通の経費）。見送る自治体が相次いだ（水道料金の免除などに回す例）
- 水稲を作る農家：2000年174万4千戸 → 2020年69万9千戸。農業全体の基幹的従事者の平均は67.7歳、65歳以上が69.6%（2025年）
- 減反（生産調整）：1971年に本格的に開始、2018年に廃止。その後も国が需要の見通し（目安）を出している
- 随意契約で出した備蓄米は 2022年産20万トン＋2021年産10万トン（古古米・古古古米と呼ばれた）
- コメの転売：2025/6/23 施行。買った値段をこえる値段で売ることを禁止（1年以下の拘禁刑か100万円以下の罰金・備蓄米をふくむ）。2026年1月、需給がゆるんだとして規定をなくす政令改正案が示された（公布の日付は未確認）
- コンビニ：大手の1社が2026年2月におにぎりや弁当など29品を平均9%値上げ。2026年後半には別の大手がおむすび4品を値下げ（コメの市場価格の低下が理由）
- コメ卸：大手の1社（ヤマタネ）は2026年4〜9月、コメ販売事業が18億3000万円の営業赤字（高値で調達した在庫の差損販売や評価損）
- 2026年産の概算金：JAグループが16道県で前年より2〜4割低く提示（2026年9月・共同通信）
- 「外国のコメはチャーハンに合う」「低い温度で保管」は一般に言われる話で、会話のネタ（数字の事実ではない）
決まり：実在の人は猫で演じない（国・お店・農家・お客さんは「役」として猫にする）。会話は想像。どちらの肩も持たず、起きたことだけを並べる（政策の話がからむ）。版権の音は使わない。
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
from news_04_kura import (ALOHA, AWK, CALL, COUNT, CRY, DESK, EAT, EXC, FLIP, GF, GLAD, GLARE, GRUMP, HAM, HUHC, IGN, KIT, LAUGH, LYING, MARM, MEOWK, MOP, NORM, OLD, PANIC, PARIN, PEEK, PUNCH,
                          RAGE, RIZZ, SHOW, SMUG, STUN, SULK, SUR, TALK, THINK, WAIL, WIDE, YELL)

SUPER, SOUKO, FIELD, HOME, MEET, ROAD = bg("", "bg16_food_aisle"), bg("", "bg18_backyard"), bg("", "bg63_hokkaido_field"), bg("", "st02_home_kitchen"), bg("", "bg78_agency_office"), bg("", "bg26_rural_road")
KY, TO, MS, NK, KUNI, GY = "お客さん", "友だち", "お店", "農家", "国", "業者"
DIET, KONBINI = bg("", "bg115_japan_diet"), bg("", "bg15_convenience")
JPF = N.bubble(N.flag("jp", 340), "r")
PH7 = os.path.join(N.D.HERE, "backgrounds", "news", "07_kome")   # 写真（12/31 ユーザー提供の5枚：売り場・田んぼ・棚田・稲刈り・米袋）。README.md に中身と注意


def _p(name, fallback):
    """届いた写真で作った背景があればそれを、なければ仮の絵を使う"""
    f = os.path.join(PH7, name)
    return f if os.path.exists(f) else fallback


def _card(name, w, edge=10):
    """写真に白いふちをつけた小物（なければ None）"""
    f = os.path.join(PH7, name)
    if not os.path.exists(f):
        return None
    im = Image.open(f).convert("RGBA")
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    fr = Image.new("RGBA", (im.width + 2 * edge, im.height + 2 * edge), (255, 255, 255, 255))
    fr.paste(im, (edge, edge))
    return fr


FIELD2 = _p("bg_tanada.png", FIELD)                                  # 棚田（田んぼの場面の2つ目）
SUPER, FIELD = _p("bg_uriba.png", SUPER), _p("bg_tanbo.png", FIELD)   # スーパーのコメ売り場・田んぼ（AI の絵をやめて写真に）
SUPER24 = _p("bg_tana.png", SUPER)                                    # 2024年の夏：コメのない棚（小さい写真なので、ぼかして背景に）。コメが山積みの売り場の写真だと話と合わないため
SOUKO = _p("bg_souko.png", SOUKO)                                     # 米袋が積まれた倉庫
FUKURO, FUKURO_S = _card("fukuro.jpg", 760), _card("fukuro.jpg", 520)   # 米袋と値札の写真
TANA = _card("tana.jpg", 430)                                          # コメのない棚（題名のコマ）
RICE, INE, DOWN, BOX, SUN, QUAKE = (N.emoji("\U0001F35A", 240), N.emoji("\U0001F33E", 240), N.emoji("\U0001F4C9", 260), N.emoji("\U0001F4E6", 260), N.emoji("\u2600", 240),
                                    N.emoji("\u26A0", 240))
if os.path.exists(os.path.join(PH7, "gohan_cut.png")):
    RICE = Image.open(os.path.join(PH7, "gohan_cut.png")).convert("RGBA")   # ごはんの小物は、炊きたてのごはんの写真（丸いシール）。絵文字の定義より後ろに置く
MONZETSU = "despair_dramatic_kitten"   # 悶絶する猫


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


def boxes_(n):
    """倉庫に箱がたまっていく"""
    return [dict(img=BOX, x=760 + 110 * (k % 4), y=560 + 120 * (k // 4), w=200, mo="pop", t0=0.05 * k, amp=6, wob=4, ph=k * 0.2, front=False) for k in range(n)]


def queue_(n):
    """行列：猫の顔を横にずらっと並べて、ゆっくり進ませる"""
    cats_ = (NORM, KIT, SUR, EXC, THINK, GLARE, LYING, ALOHA)
    return [dict(img=None, x=-150 + 250 * k, y=880 + (k % 2) * 26, w=250, mo="fly", vx=70, amp=10, ph=k * 0.31, front=False, head=(cats_[k % len(cats_)], 0, 0, 1.0, 0.62)) for k in range(n)]


def slide_cats(name, n, y=850, w=350):
    """同じ猫を n 匹、左右から順番にすべりこませて横に並べる"""
    xs = [N.W * (k + 0.5) / n for k in range(n)]
    order = sorted(range(n), key=lambda k: abs(k - (n - 1) / 2), reverse=True)   # 外側から内側へ
    return [dict(img=None, x=xs[k], y=y + (k % 2) * 30, w=w, mo="slide", t0=0.12 * i, st=0.3, amp=8, ph=k * 0.23, front=False, head=(name, 0, 0, 1.0, 1.0)) for i, k in enumerate(order)]


def cuts():
    b, bgm = [], []
    def music(f, ss=0.0, g=0.0): bgm.append((len(b), f, ss, g))
    MAIN, RUSH, WONDER, END = "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", "なんでしょう？.mp3", "未来を創る君たちへ.mp3"
    ABARE, CHASE, RECO = "暴れん坊.mp3", "コミカルに追いかけっこ.mp3", "リコーダー脱力小人の行進.mp3"
    KAMI, SAD, LOFI = "神の怒り.mp3", "手紙のさよなら.mp3", "2_23_AM.mp3"
    def md(a=NORM, m=CALL): return ((KY, a), (MS, m))            # 店：お客さん（左）とお店（右）
    def hm(a=NORM, f=THINK): return ((KY, a), (TO, f))           # 家：お客さん（左）と友だち（右）
    def nf(n=OLD, g=COUNT): return ((NK, n), (GY, g))            # 田んぼ：農家（左）とコメを集める業者（右）
    def big(name, bg_, roles, says, se=(), dur=3.1): return N.bigmemo("07_kome/" + name, bg_, roles, says, se, dur)   # メモは読む時間を長めに

    # ---- つかみ（12/31 ユーザー指定「最初の冒頭、令和の米騒動が起きて〜から始めて」：①2024年 令和の米騒動 ②値段が過去最高 ③1年で4割安 ④倉庫に余っている ⑤農家の受け取りもへった、の順） ----
    # 最初の35秒は、全部のコマで何かが動く（数字のカウント・札・降ってくるごはん・飛んでいくお金）
    music(ABARE, 0.0, -1)
    b += [
        # 0秒目は「何の話か・いつの話か」を絵で見せる：コメのない棚の写真と、題名「令和の米騒動が起きて……」
        K(SUPER24, [], None, "[[2024年]] 令和の米騒動が起きて……", [(0, "short_start_chirin", -6), (0.15, "shock_piano", -10, 1.6)], {"big", "zoom", "flash"}, 2.0, capy=965, place="2024年の夏・日本", note=IMG,
          sprites=([dict(img=TANA, x=960, y=430, w=TANA.width, mo="pop", t0=0.0, amp=8, wob=4, front=False)] if TANA is not None else []) + pops(SOLD, (400, 1520), (360, 560), 420, 0.35, True)),
        K(SUPER24, [(KY, WAIL, 330)], 0, "店から\nコメが消えた！", [(0, "kon", -6), cat(WAIL, 0.1, -6, 0.0, 1.6)], {"zoom", "still"}, 2.1, "red", font="brush",
          sprites=pops(LIMIT, (1380,), (620,), 620, 0.3, True)),
        K(SUPER, [(KY, SUR, 330)], 0, "そして コメ5キロ\n{n}円！？", [(0, "doon_heavy", -8), (0.2, "power_up", -12)], {"zoom", "still"}, 2.7, "red", font="brush", count=("{:,.0f}", 2000, 4416, 1.3), place="2026年1月・スーパー",
          sprites=pops(HIGH, (1420,), (500,), 520, 0.9, True) + ([dict(img=FUKURO_S, x=1320, y=790, w=FUKURO_S.width, mo="pop", t0=0.1, amp=8, wob=4, front=False)] if FUKURO_S is not None
                                                                 else pops(RICE, (1000, 1300, 1600), (700, 760, 700), 230))),
        # 12/31 ユーザー指定「悶絶する猫をスライドさせて複数登場させて」：悶絶する猫が左右から次々にすべりこむ（字は上に）
        K(HOME, [], None, "高すぎて\n手が出ない！", [(0.0, "whoosh_shu", -8), (0.12, "run_away_pyupyupyun", -12), cat(MONZETSU, 0.15, -5, 0.0, 2.1)], {"big", "dark"}, 2.5, capy=280,
          sprites=slide_cats(MONZETSU, 5)),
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
        duo(SUPER24, md(NORM, CALL), 1, "順番に見ていこう。\nまず [[2024年の夏]]", [(0, "pinpon_notice", -12, 1.4)], {"flash"}, 2.2, place="2024年8月・スーパー", note=IMG, pic=JPF, bubble=True,
            sprites=[dict(img=RICE, x=-200 - 340 * k, y=260 + (k % 3) * 60, w=170, mo="fly", vx=480, wob=14, amp=14, ph=k * 0.3, front=False) for k in range(6)]),
        ph("tana", md(WAIL, CALL), 0, "棚に\nコメがない！", [(0, "freeze_kochiin", -8)], 2.5, SUPER24, d=PH7, col="red", note="※写真はイメージです")   # 12/31 写真：コメのない棚
        or K(SUPER24, [(KY, WAIL, 330)], 0, "棚に\nコメがない！", [(0, "freeze_kochiin", -8)], {"zoom", "still"}, 2.1, "red", font="brush",
             sprites=pops(SOLD, (1250, 1580), (600, 830), 420, 0.2, True)),
        duo(SUPER24, md(SUR, MOP), 1, "1人\n1袋までです", [(0, "peta", -6)], (), 1.9, sprites=pops(LIMIT, (960,), (640,), 620, 0.2, True)),
    ]
    music(WONDER)
    b += [
        K(FIELD, [(NK, OLD, 330)], 0, "前の年の猛暑で\n出来が悪かった", [(0, "button_26", -8)], {"slide"}, 2.3, place="2023年の夏", sprites=pops(SUN, (1300, 1600), (330, 520), 300, 0.1)),
        K(HOME, [(KY, PANIC, C)], 0, "地震の注意が出て\n買いだめも起きた", [(0, "pc_warning", -2, 1.2)], {"shake"}, 2.3, place="2024年8月", sprites=pops(QUAKE, (400, 1520), (380, 380), 280, 0.1) + rise(RICE, 6)),
        fact(SUPER24, "旅行者がふえて 外食でも\nコメがよく売れた", [(0.0, "kote", -8)], 2.8),
        duo(SUPER24, md(SUR, MARM), 0, "となりの店は\nあるかな", [(0, "run_away_pyupyu", -12)], (), 1.7),
        duo(SUPER24, md(SULK, MEOWK), 1, "そっちも\nないそうです", [(0, "buzzer_wrong", -10)], (), 1.6),
        K(SOUKO, [], None, "在庫は [[{n}万トン]]。\n記録に残る中で最少", [(0, "fall_hyuu", -8), (1.0, "kon", -6)], {"big", "dark"}, 2.8, "yellow", count=("{:.0f}", 200, 156, 1.1), note="2024年6月末の民間在庫（速報値）",
          sprites=pops(BOX, (500, 1420), (430, 430), 300, 0.1)),
    ]
    b += [
        duo(DIET, ((KY, SUR), (KUNI, SHOW)), 0, "コメがないんですけど！", [(0, "bell_ring", -4)], {"flash"}, 1.8, place="2024年8月・国", note=IMG),
        duo(DIET, ((KY, NORM), (KUNI, DESK)), 1, "秋に新米が出れば\n落ち着きます", [(0, "button_03", -8)], (), 2.2),
        duo(DIET, ((KY, KIT), (KUNI, PEEK)), 0, "国も コメを\n持ってるんでしょ？", [(0, "question_hatena_maou", -8)], (), 2.0),
        *big("memo_bichiku", DIET, (KY, KUNI), [(1, "[[100万トン]]を目安に\n持っています", (NORM, SHOW)), (1, "不作や災害の時の\nためのコメです", (SUR, DESK), (0, "pikon", -8)),
                                               (0, "今は\nちがうのか……", (SULK, PEEK), (0, "deflate_hyororo", -10, 1.2))], [(0, "page_turn_02", -6)]),
        fact(SUPER, "2024年の秋、新米が出た。\nでも値段は下がらなかった", [(0.0, "taiko_dodon_02", -8)], 3.0),
    ]
    # ---- 2. 2025年：新米が出ても高い。国が備蓄米を出す ----
    music(CHASE, 0.0, -1)
    b += [
        duo(SUPER, md(SUR, CALL), 1, "新米が出ても\n値段は上がりました", [(0, "bell_ring", -4)], {"flash"}, 2.2, place="2025年の春・スーパー", note=IMG),
        duo(SUPER, md(PANIC, MEOWK), 0, "5キロ4000円！？\nごはんは ぜいたく品か", [(0, "boing_01", -8)], (), 2.3, sprites=pops(RICE, (960,), (620,), 260, 0.1)),
        solo(DIET, (KUNI, SHOW), "国の倉庫のコメを\n店に出します", [(0, "fanfare_pararappara", -12, 1.6)], {"zoom"}, 2.2, place="2025年・国", note=IMG, sprites=rise(BOX, 6)),
        fact(DIET, "2025年3月、国は備蓄米を\n入札で売りに出した", [(0.0, "gong_match_start", -10)], 2.8),
        duo(SUPER, md(EXC, CALL), 0, "備蓄米、\nどこにありますか？", [(0, "run_away_pyuun", -12)], {"flash"}, 1.9, place="2025年4月・スーパー"),
        duo(SUPER, md(EXC, MARM), 1, "袋に「備蓄米」とは\n書いてないんです", [(0, "boing_fail", -8)], (), 2.2),
        duo(SUPER, md(GLARE, MARM), 0, "じゃあ どれだ", [(0, "hatena_mono_tilt", -8)], (), 1.4),
        duo(SUPER, md(GLARE, MOP), 1, "……たぶん\nこの辺です", [(0, "silly", -8)], (), 1.7),
        *big("memo_nyusatsu", SUPER, (KY, MS), [(1, "入札の[[9割超]]を\n1つの団体が買いました", (SUR, CALL)), (1, "店に届くまで\n時間がかかりました", (SULK, MEOWK), (0, "cuckoo_pappo", -10)),
                                                (0, "それで 値段が\n下がらなかったのか", (NORM, WIDE), (0, "pikoon_retro", -10))], [(0, "card_flip", -6)]),
        solo(DIET, (KUNI, FLIP), "売り方を変えます。\n店に 直接 売ります", [(0, "sword_draw", -8)], {"zoom"}, 2.3, place="2025年5月・国"),
        fact(SUPER, "2025年5月、備蓄米が\n5キロ2000円ほどで店へ", [(0.0, "hyoshigi_01", -8)], 2.8),
        duo(SUPER, md(EXC, CALL), 0, "2000円！\nこれなら買える！", [(0, "power_up", -10)], (), 1.9, "yellow", sprites=pops(_stamp("2000円", (30, 150, 70, 255), 440), (960,), (640,), 440, 0.1, True)),
        duo(SUPER, md(NORM, MARM), 0, "これ、\nいつのコメ？", [(0, "question_hatena_maou", -8)], (), 1.6),
        duo(SUPER, md(NORM, CALL), 1, "2022年にとれた\n[[古古米]]です", [(0, "button_09", -8)], (), 1.9),
        duo(SUPER, md(SUR, MOP), 1, "こっちは 2021年の\n[[古古古米]]です", [(0, "boing_03", -8)], (), 2.0),
        duo(SUPER, md(PANIC, MOP), 0, "古が3つ！？", [(0, "gong_kaan", -9)], {"shake"}, 1.3, "red"),
        duo(SUPER, md(KIT, MEOWK), 1, "国の倉庫で 低い温度で\n保管していました", [(0, "aircon_beep", -8)], (), 2.3),
        duo(SUPER, md(GF, CALL), 0, "2000円なら\n古でもいい！", [(0, "jump_low", -8)], (), 1.7, "yellow"),
        K(SUPER, [], None, "売り場には\n行列ができた", [(0.0, "cheer_applause", -14, 1.6)], {"big", "dark"}, 2.3, sprites=queue_(8)),
        duo(HOME, hm(EXC, THINK), 0, "2000円で買って\n4000円で売れば……", [(0, "newtype_like", -8)], {"flash"}, 2.1, place="お客さんの家"),
        duo(HOME, hm(EXC, GLARE), 1, "それ、6月から\n禁止になったぞ", [(0, "siren_police", -14, 1.2)], (), 1.9),
        fact(DIET, "2025年6月23日、コメを買った値段より\n高く売ることが禁止された", [(0.0, "hyoshigi_01", -8)], 3.3),
        duo(HOME, hm(PANIC, LYING), 1, "やぶると 罰金は\n[[100万円以下]]だ", [(0, "doon_heavy", -6)], (), 2.1),
        duo(HOME, hm(SULK, LAUGH), 0, "……自分で食べます", [(0, "eat_paku", -8)], (), 1.6),
        *big("memo_2025", SUPER, (KY, MS), [(1, "6月には4000円を\n下回りました", (NORM, MOP)), (1, "でも秋の新米で\nまた[[4000円台]]です", (SUR, CALL), (0, "boing_fail", -8)),
                                            (1, "年末には 4416円。\n[[過去最高]]です", (WAIL, MEOWK), (0, "shock_piano", -8, 1.4))], [(0, "peta", -6)]),
        duo(SUPER, md(GLARE, MARM), 0, "なんで新米が\nそんなに高いんだ", [(0, "question_hatena_maou", -8)], (), 2.0),
        duo(SUPER, md(GLARE, MOP), 1, "それは 田んぼで\n聞いてください", [(0, "silly", -8)], (), 1.9),
    ]
    # ---- 2b. 外国のコメ ----
    music(WONDER)
    b += [
        duo(SUPER, md(NORM, CALL), 1, "外国のコメも\n入荷しました", [(0, "pinpon_notice", -12, 1.4)], {"flash"}, 2.0, place="2025年の夏・スーパー", note=IMG),
        duo(SUPER, md(SUR, CALL), 0, "外国のコメって\n税が高いんじゃ？", [(0, "question_mark_pop_confused_huh", -8)], (), 2.1),
        duo(SUPER, md(SUR, MEOWK), 1, "1キロ341円 はらっても\n国産より安いんです", [(0, "price_display", -8)], (), 2.5, "yellow"),
        *big("memo_yunyu", SUPER, (KY, MS), [(1, "前の年は\n1015トンでした", (NORM, MOP)), (1, "2025年は\n[[9万6834トン]]です", (PANIC, CALL), (0, "shock_piano", -8, 1.4)),
                                             (0, "[[95倍]]！？", (WAIL, MARM), (0, "gong_kaan", -9))], [(0, "peta", -6)]),
        duo(SUPER, md(KIT, WIDE), 0, "味は\nどうなんだ", [(0, "boing_01", -10)], (), 1.5),
        duo(SUPER, md(KIT, MOP), 1, "チャーハンには\n合うそうです", [(0, "frying_pan_kaan", -8)], (), 1.8),
        fact(SUPER, "国産が高すぎて\n外国のコメが割安になった", [(0.0, "hyoshigi_02", -8)], 2.9),
    ]
    # ---- 3. 新米の取り合い（農家と、コメを集める業者） ----
    music(RECO, 0.0, -3)
    b += [
        duo(FIELD, nf(OLD, COUNT), 1, "コメを売ってください。\n60キロ [[3万円]] 出します", [(0, "coin_chariin", -8)], {"flash"}, 2.6, place="2025年の秋・田んぼ", note=IMG),
        duo(FIELD, nf(SUR, COUNT), 0, "去年より\n1万円も高いぞ", [(0, "boing_03", -8)], (), 1.9),
        duo(FIELD, nf(SUR, RIZZ), 1, "うちは\nもっと出します！", [(0, "sword_shakiin", -10)], (), 1.7, "yellow", sprites=monies(4, 1100, 1700, 700, -260, 0, 0)),
        emo((NK, GLAD), "作れば作るだけ\nもうかるぞ！", "ureshii", [(0, "bravo_applause", -12, 2.0)], 2.1),
        duo(FIELD, nf(EXC, TALK), 0, "来年は もっと\n作るか！", [(0, "spring_byoin", -8)], (), 1.7),
        fact(FIELD, "足りなかったコメを\n業者が取り合った", [(0.0, "taiko_dodon_01", -8)], 2.6),
        fact(FIELD, "新米の前払いは\n過去最高になった", [(0.0, "bell_tower_goon", -10, 2.0)], 2.6),
        duo(SUPER, md(SULK, CALL), 1, "仕入れが高いので\n店も下げられません", [(0, "button_42", -8)], {"flash"}, 2.3, place="2025年の秋・スーパー"),
        K(SUPER, [(KY, STUN, C)], 0, "年末には\n{n}円……", [(0, "drumroll", -10, 1.2), (1.2, "doon_heavy", -6)], {"zoom"}, 2.6, "red", font="dela", count=("{:,.0f}", 4000, 4416, 1.2)),
    ]
    # ---- 3b. 国の方針も動いた ----
    music(CHASE, 20.0, -1)
    b += [
        solo(DIET, (KUNI, SHOW), "これからは コメを\nふやす方向で いきます", [(0, "fanfare_pararappara", -12, 1.6)], {"zoom"}, 2.5, place="2025年8月・国", note=IMG),
        duo(FIELD2, nf(GLAD, TALK), 0, "よし、来年は\n田んぼをふやすぞ！", [(0, "power_up", -10)], {"flash"}, 2.0, place="2025年8月・田んぼ"),
        solo(DIET, (KUNI, DESK), "やはり 食べる量に\n合わせて作りましょう", [(0, "button_42", -8)], {"zoom"}, 2.5, place="2025年10月・国"),
        duo(FIELD2, nf(STUN, AWK), 0, "……2か月で\n変わったぞ", [(0, "freeze_kochiin", -8)], {"flash"}, 1.9, place="2025年10月・田んぼ"),
        *big("memo_houshin", FIELD2, (NK, GY), [(0, "8月は\n[[ふやす]]と言ってた", (GRUMP, COUNT)), (1, "10月には\n[[需要に合わせる]]に", (SUR, TALK), (0, "boing_02", -8)),
                                              (0, "もう 苗の予定は\n立ててるんだぞ", (OLD, AWK), (0, "tear_drop", -6))], [(0, "page_turn_01", -6)]),
        duo(FIELD2, nf(GLARE, RIZZ), 1, "ふやす分は\nうちが買いますよ", [(0, "sword_shakiin", -10)], (), 1.9),
        duo(FIELD2, nf(SUR, RIZZ), 0, "……いくらで？", [(0, "hatena_mono_tilt", -8)], (), 1.4),
        duo(FIELD2, nf(SUR, AWK), 1, "それは\n秋に決まります", [(0, "silly", -8)], (), 1.7),
        card("※余って値段が下がることを\n心配する声が出ていました", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 2.8),
    ]
    b += [
        duo(KONBINI, hm(NORM, THINK), 0, "おにぎり\n買って帰るか", [(0, "pinpon_notice", -12, 1.2)], {"flash"}, 1.7, place="2026年2月・コンビニ", note=IMG, sprites=pops(RICE, (960,), (620,), 230, 0.1)),
        duo(KONBINI, hm(PANIC, LYING), 0, "……また\n上がってる！", [(0, "kon", -6)], {"shake"}, 1.5, "red"),
        fact(KONBINI, "コンビニの大手が おにぎりや弁当\n29品を 平均9%値上げした", [(0.0, "taiko_dodon_02", -8)], 3.2),
        duo(KONBINI, hm(SULK, ALOHA), 1, "おにぎりが\nぜいたく品になる日が来た", [(0, "chin_bell_failure_sad_ending", -8)], (), 2.4),
    ]
    # ---- 4. 余る（高くて売れない＋たくさんとれた） ----
    music(LOFI, 0.6)
    b += [
        duo(HOME, hm(SULK, THINK), 0, "高いから\nパンと めんにする", [(0, "pafu", -6)], {"flash"}, 2.1, place="お客さんの家", note=IMG),
        duo(HOME, hm(SULK, LYING), 1, "うちは 備蓄米が\nまだ残ってる", [(0, "button_13", -8)], (), 2.1),
        duo(HOME, hm(NORM, LYING), 0, "5キロ2000円のやつか。\nうまいのか？", [(0, "boing_01", -10)], (), 2.1),
        ph("gohan", hm(NORM, ALOHA), 1, "炊けば\nごはんだ", [(0, "tsukkomi_bishi", -6)], 2.0, HOME, d=PH7)   # 12/31 写真：炊きたてのごはん
        or duo(HOME, hm(NORM, ALOHA), 1, "炊けば\nごはんだ", [(0, "tsukkomi_bishi", -6)], (), 1.5),
        *big("memo_hanare", HOME, (KY, TO), [(1, "昔は 1人で年に\n[[118キロ]]食べてた", (NORM, THINK)), (1, "今は 半分以下の\n[[53キロ]]だ", (SUR, GLARE), (0, "fall_hyuu", -8)),
                                             (0, "高くなって\nさらに へったのか", (SULK, LYING), (0, "bleep_short_01", -10))], [(0, "card_place", -5)]),
        fact(SUPER, "高い新米は\n売れ行きが落ちた", [(0.0, "vibraslap", -8)], 2.5),
        ph("inekari", nf(GLAD, TALK), 0, "今年は たくさん\nとれたぞ！", [(0, "jump_low", -8)], 2.5, FIELD, d=PH7, place="2025年の秋・田んぼ", note="※写真はイメージです")   # 12/31 写真：稲刈り
        or duo(FIELD, nf(GLAD, TALK), 0, "今年は たくさん\nとれたぞ！", [(0, "jump_low", -8)], {"flash"}, 1.9, place="2025年の秋・田んぼ", sprites=rise(INE, 7)),
        fact(FIELD, "2025年のコメは\n前の年より 約1割多くとれた", [(0.0, "hyoshigi_02", -8)], 2.9),
        duo(SOUKO, ((MS, WIDE), (GY, TALK)), 1, "新米、\nまた届きました", [(0, "card_place", -5)], {"flash"}, 1.8, place="倉庫", note=IMG, sprites=boxes_(5)),
        duo(SOUKO, ((MS, PANIC), (GY, COUNT)), 0, "前のが\nまだ売れてないぞ！？", [(0, "boing_02", -8)], (), 2.0, sprites=boxes_(7)),
        *big("memo_why", SOUKO, (MS, GY), [(1, "とれた量が\n[[1割]]ふえました", (WIDE, TALK)), (0, "高くて\n[[売れない]]んだ", (SULK, COUNT), (0, "deflate_hyororo", -10, 1.2)),
                                          (1, "作る量が 食べる量を\n上回りました", (STUN, RIZZ), (0, "pikon", -8))], [(0, "card_flip", -6)]),
        K(SOUKO, [], None, "倉庫のコメは\n[[{n}万トン]]", [(0.0, "rumble_gogogo", -8, 2.2)], {"big", "dark"}, 2.8, "yellow", count=("{:.0f}", 156, 243, 1.5), note="6月末の民間在庫。ちょうどよい量は200万トンまでとされる",
          sprites=rain(BOX, 8, 420, RICE)),
        pop((MS, PANIC), "売れないのに\nどんどん届くーー！！", PARIN, "purple", 2.2),
    ]
    b += [
        K(None, [], None, "ここまで：[[足りない]] → 高い → 作る量がふえる → [[余る]]", [(0, "xylophone_transition", -8)], (), 3.6, recap=K(SOUKO, [(MS, PANIC, C)], 0, "売れないのに\nどんどん届くーー！！", col="red")),
    ]
    # ---- 4b. おこめ券 ----
    music(RECO, 30.0, -3)
    b += [
        ph("okomeken", hm(EXC, THINK), 0, "市役所から\nおこめ券が来た！", [(0, "chirin", -6)], 2.5, HOME, d=PH7, place="2025年の年末・お客さんの家", note="※写真は見本です")   # 12/31 写真：おこめ券（見本）
        or duo(HOME, hm(EXC, THINK), 0, "市役所から\nおこめ券が来た！", [(0, "chirin", -6)], {"flash"}, 1.9, place="2025年の年末・お客さんの家", note=IMG),
        duo(HOME, hm(EXC, LYING), 1, "500円って\n書いてあるな", [(0, "button_09", -8)], (), 1.7),
        duo(HOME, hm(KIT, ALOHA), 1, "でも使えるのは\n[[440円]]分だ", [(0, "boing_fail", -8)], (), 1.9),
        duo(HOME, hm(PANIC, ALOHA), 0, "60円は\nどこへ行った", [(0, "run_away_pyupyu", -12)], (), 1.7),
        duo(HOME, hm(SULK, IGN), 1, "券を作って\n配る費用だ", [(0, "tsukkomi_bashi", -6)], (), 1.7),
        fact(DIET, "物価高の対策で おこめ券を\n配るかは 市や町にまかされた", [(0.0, "hyoshigi_01", -8)], 3.2),
        fact(DIET, "「手間と費用がかかる」と\n見送る市や町が 相次いだ", [(0.0, "taiko_don", -8)], 3.0),
        duo(HOME, hm(GF, HUHC), 0, "うちの市は\n水道代が安くなった", [(0, "drink_gulp_gokugoku_thirsty_chug", -10, 1.2)], (), 2.1),
    ]
    # ---- 5. 2026年：値下がり ----
    music(RUSH, 0.0, -2)
    b += [
        duo(SUPER, md(NORM, CALL), 1, "在庫をへらしたいので\n値下げします", [(0, "price_display", -8)], {"flash"}, 2.2, place="2026年・スーパー", note=IMG, sprites=pops(DOWN, (960,), (620,), 280, 0.1)),
        duo(SUPER, md(SUR, MOP), 0, "先月も\n下げてなかった？", [(0, "question_mark_pop_confused_huh", -8)], (), 1.8),
        duo(SUPER, md(SUR, MEOWK), 1, "今月も\n下げます", [(0, "suupo", -8)], (), 1.5),
        *big("memo_now", SUPER, (KY, MS), [(1, "7月に 3458円、\n9月に [[2千円台]]です", (NORM, CALL)), (1, "12月には\n[[2704円]]まで下がりました", (EXC, MARM), (0, "pinpoon_correct", -10)),
                                           (0, "年明けの\n[[6割]]の値段か！", (GF, CALL), (0, "shine_kira_01", -10))], [(0, "page_turn_01", -6)]),
        ph("fukuro", md(EXC, MARM), 0, "新米が\n[[2千円台]]で並んでる！", [(0, "shine_kira_01", -10)], 2.8, SUPER, d=PH7, note="※写真はイメージです"),   # 12/31 写真：米袋と値札
        duo(SOUKO, ((MS, NORM), (GY, AWK)), 1, "高い時に仕入れたコメが\nまだ残ってます", [(0, "bleep_short_02", -10)], {"flash"}, 2.4, place="2026年・業者の倉庫", note=IMG, sprites=boxes_(8)),
        duo(SOUKO, ((MS, WIDE), (GY, DESK)), 0, "今の値段で\n売ると？", [(0, "thinking_time", -10, 1.0)], (), 1.6),
        duo(SOUKO, ((MS, WIDE), (GY, COUNT)), 1, "売るほど\n赤字です", [(0, "deflate_hyororo", -10, 1.2)], (), 1.6, "red"),
        fact(SOUKO, "大手のコメ卸の1社は、半年で\nコメの事業が 18億3000万円の赤字", [(0.0, "doon_movie", -8)], 3.5),
        card("※2026年4〜9月の決算。高い時に仕入れた在庫を\n安く売ることになったためと説明されています", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 3.3),
        fact(DIET, "コメを高く売ることの禁止も\n2026年に なくす方向になった", [(0.0, "kaan", -8)], 3.0),
        duo(KONBINI, hm(NORM, LYING), 1, "秋には おにぎりを\n値下げする店も出た", [(0, "shine_kiraan_maou", -10)], {"flash"}, 2.2, place="2026年の秋・コンビニ"),
        duo(KONBINI, hm(GLAD, IGN), 0, "おこめ券も\n前より たくさん買える！", [(0, "coin_chariin", -8)], (), 2.1),
        duo(KONBINI, hm(GLAD, PUNCH), 1, "440円分だけどな", [(0, "tsukkomi_bashi", -6)], (), 1.5),
        duo(SUPER, md(GF, WIDE), 1, "それでも 倉庫は\nまだ いっぱいです", [(0, "bleep_short_02", -10)], (), 2.1),
        emo((KY, EAT), "やっと\nおかわりできる！", "ureshii", [(0, "cheer_applause", -12, 1.8)], 2.0),
    ]
    # ---- 6. 農家：受け取りも4割へった ----
    music(SAD, 1.0)
    b += [
        duo(FIELD, nf(OLD, COUNT), 1, "今年の前払いは\n60キロ [[1万8500円]]です", [(0, "button_26", -8)], {"flash"}, 2.6, place="2026年・新潟の例", note=IMG),
        duo(FIELD, nf(SUR, AWK), 0, "去年は\n3万円だったぞ！？", [(0, "gong_kaan", -9)], {"shake"}, 1.9, "red"),
        duo(FIELD, nf(GLARE, AWK), 1, "コメが余ってるので\n高くは買えません", [(0, "bleep_short_01", -10)], (), 2.3),
        *big("memo_farm", FIELD, (NK, GY), [(0, "1年で\n[[4割]]もへったのか", (STUN, AWK)), (0, "作るのに 約2万円\nかかるんだぞ", (GRUMP, SULK), (0, "tear_drop", -6)),
                                           (1, "全国で 同じことが\n起きています", (CRY, TALK), (0, "chiin_01", -8))], [(0, "peta", -6)]),
        duo(FIELD, nf(GRUMP, TALK), 0, "肥料も 燃料も\n上がってるのに", [(0, "gugi", -8)], (), 1.9),
        duo(FIELD, nf(GLARE, DESK), 1, "コメだけ\n下がりました", [(0, "spo", -8)], (), 1.6),
        fact(FIELD, "16の道県で、前払いが\n前の年より 2〜4割下がった", [(0.0, "taiko_dodon_01", -8)], 3.0),
        fact(FIELD, "受け取りが 作る費用の\n目安を下回る所も出た", [(0.0, "taiko_don", -8)], 3.0),
        duo(FIELD, nf(RAGE, AWK), 0, "上がったり下がったり\nどうしろと言うんだ！！", [(0, "explosion_chudoon", -4, 1.9)], {"shake"}, 2.4, "red", emo="oko"),
    ]
    # ---- 6b. 作る人はへっている ----
    music(LOFI, 0.6)   # 悲しい曲は静かな所で音がとぎれたので、ここで曲を変える
    b += [
        *big("memo_nouka", FIELD2, (NK, GY), [(0, "コメ農家は 20年で\n[[半分以下]]になった", (OLD, TALK)), (0, "農業をする人の\n7割が[[65歳以上]]だ", (GRUMP, COUNT), (0, "chiin_01", -8)),
                                            (1, "やめる人が\nふえそうですね……", (CRY, AWK), (0, "cat_crying_sad", -8, 1.4))], [(0, "page_turn_02", -6)]),
        duo(FIELD2, nf(OLD, DESK), 0, "となりの田んぼも\n今年でやめるそうだ", [(0, "bell_tower_goon", -12, 1.8)], (), 2.5),
    ]
    # ---- 6c. なぜ、こんなに大きくゆれるのか（しくみ） ----
    music(WONDER, 30.0)
    b += [
        duo(HOME, hm(THINK, LYING), 0, "なんでコメは 急に\n足りなくなったり 余ったりするんだ", [(0, "thinking_time", -10, 2.0)], {"flash"}, 3.0, place="お客さんの家", note=IMG),
        duo(HOME, hm(THINK, GLARE), 1, "コメは 年に1回しか\n作れないからだ", [(0, "pikon_boot", -8)], (), 2.3),
        *big("memo_shikumi", HOME, (KY, TO), [(1, "作る量を決めるのは[[春]]。\n値段が分かるのは[[秋]]だ", (NORM, THINK)), (1, "高いのを見てふやしても\nとれるのは[[1年後]]", (SUR, ALOHA), (0, "cuckoo_clock", -10, 1.2)),
                                              (0, "そのころには\nもう余ってるのか！", (PANIC, LAUGH), (0, "frying_pan_kaan", -8))], [(0, "card_flip", -6)]),
        duo(HOME, hm(KIT, IGN), 0, "パンみたいに\n毎日作れたらいいのに", [(0, "pafu", -6)], (), 2.1),
        duo(HOME, hm(KIT, PUNCH), 1, "田んぼに言え", [(0, "tsukkomi_bishi", -6)], (), 1.4),
        duo(HOME, hm(NORM, THINK), 0, "じゃあ いつも多めに\n作っておけば？", [(0, "boing_01", -10)], (), 2.0),
        duo(HOME, hm(NORM, LYING), 1, "余ると 値段が下がって\n農家が困る", [(0, "button_17", -8)], (), 2.2),
        duo(HOME, hm(SULK, ALOHA), 0, "むずかしいな……", [(0, "tereterere", -10, 1.2)], (), 1.6),
        fact(FIELD, "国は 1971年から2018年まで\n作る量をおさえる政策を続けた", [(0.0, "taiko_dodon_01", -8)], 3.3),
        fact(FIELD, "今は 国が「目安」を出し、\n決めるのは産地と農家", [(0.0, "kote", -8)], 3.0),
    ]
    # ---- 7. これから（国） ----
    music(WONDER, 60.0)
    b += [
        fact(DIET, "2025年に出した備蓄米は\n合計59万トン", [(0.0, "kaan", -8)], 2.6),
        fact(DIET, "100万トンが目安の備蓄は\n32万トンまでへっていた", [(0.0, "fall_hyuu", -8)], 3.0),
        solo(DIET, (KUNI, SHOW), "まず [[21万トン]]を\n買い戻します", [(0, "coin_chariin", -8)], {"zoom"}, 2.3, place="2026年9月・国", note=IMG),
        solo(DIET, (KUNI, DESK), "余ったコメを 国が\n[[10万トン]] 買い戻します", [(0, "pinpon_notice", -12, 1.4)], {"zoom"}, 2.6, place="2026年12月4日・国", note=IMG),
        *big("memo_next", DIET, (NK, KUNI), [(1, "来年は 作る量を\nへらす目安です", (OLD, SHOW)), (1, "それでも 在庫は\n[[257万トン]]の見こみ", (SUR, DESK), (0, "boing_fail", -8)),
                                            (0, "まだ余るのか……", (CRY, PEEK), (0, "cat_crying_sad", -8, 1.4))], [(0, "card_flip", -6)]),
        duo(DIET, ((NK, GRUMP), (KUNI, SHOW)), 0, "へらせと言われても\n田んぼは急に止まれん", [(0, "car_brake", -10, 1.2)], (), 2.4),
        duo(DIET, ((NK, GLARE), (KUNI, PEEK)), 1, "目安なので\n決めるのは農家です", [(0, "button_17", -8)], (), 2.1),
        duo(HOME, hm(THINK, LYING), 0, "足りないと高くなり、\n高いと余って安くなる", [(0, "thinking_time", -10, 2.0)], {"flash"}, 2.8, place="お客さんの家"),
        duo(HOME, hm(THINK, HUHC), 1, "ちょうどいい年は\nないのか", [HUH], (), 1.8),
    ]
    # ---- 8. 総括 ----
    music(END)
    b += [
        K(None, [], None, "2024年 コメが[[足りなくなった]]", [(0, "button_26", -8)], (), 3.0, recap=K(SUPER24, [(KY, WAIL, 330)], 0, "棚に\nコメがない！", col="red")),
        K(None, [], None, "2025年 [[過去最高]]に。作る量もふえた", [(0, "button_26", -8)], (), 3.2, recap=duo(FIELD, nf(SUR, RIZZ), 1, "うちは\nもっと出します！", col="yellow")),
        K(None, [], None, "国産が高く、外国のコメは[[95倍]]に", [(0, "button_22", -8)], (), 3.0, recap=duo(SUPER, md(WAIL, MARM), 0, "95倍！？", col="red")),
        K(None, [], None, "2026年 余って[[4割安]]。農家の受け取りもへった", [(0, "button_26", -8)], (), 3.5, recap=duo(FIELD, nf(SUR, AWK), 0, "去年は\n3万円だったぞ！？", col="red")),
        K(None, [], None, "コメは[[年に1回]]。ふやしても とれるのは1年後", [(0, "button_39", -8)], (), 3.4, recap=duo(HOME, hm(KIT, PUNCH), 1, "田んぼに言え")),
        duo(HOME, hm(NORM, THINK), 0, "来年は\nどうなるんだ", [(0, "question_mark_pop_confused_huh", -8)], {"flash"}, 1.7, place="お客さんの家"),
        duo(HOME, hm(NORM, GLARE), 1, "在庫が多いから\nしばらくは安いだろう", [(0, "button_13", -8)], (), 2.3),
        duo(HOME, hm(EXC, ALOHA), 1, "でも 作る人がへれば\nまた足りなくなる", [(0, "bell_tower_goon", -12, 1.8)], (), 2.5),
        duo(SUPER, md(GLAD, CALL), 0, "安いうちに\n30キロ買っておこう", [(0, "beben", -8)], {"flash"}, 2.1, place="その後・スーパー", note=IMG, sprites=pops(RICE, (860, 960, 1060), (640, 600, 640), 200, 0.1)),
        duo(SUPER, md(GLAD, MOP), 1, "それ、2024年にも\n聞きました", [(0, "freeze_kochiin", -8)], (), 2.0),
        solo(SUPER, (KY, AWK), "…………", [(0, "mokugyo_pokupoku", -8, 1.0)], {"zoom"}, 1.2),
        pop((MS, PUNCH), "買いだめは\nやめろーー！！", [(0, "explosion_dokaan", -6, 1.6)], "purple", 2.1),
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
        N.sheet(b[k0:k0 + 48], os.path.join(N.D.HERE, "out", "news_07_sheet.jpg"), 6)
        print(len(b), round(sum(x["dur"] for x in b), 1))
    else:
        (N.remix if "--audio" in sys.argv else N.run)(b, os.path.join(N.D.HERE, "out", "news_07_kome.mp4"), bgm)
