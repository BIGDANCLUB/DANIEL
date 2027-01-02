"""ニュース解説の猫ミーム #8：食料品の消費税が1%になると、外食はどうなるのか（12/30 ユーザー指定：最近のニュースの候補7）。

python3 catmeme/news_08_shohizei.py → out/news_08_shohizei.mp4（--sheet N で見本だけ・--audio で音だけ直す）
12/30 ユーザー「冒頭よし　作って」→ 全編を作った。12/31 ユーザー提供の写真5枚を入れた（スーパー・外食の店・コンビニの背景は写真。国会の背景は10/24にもらった写真。家の背景は AI の絵のまま。小物は絵文字）。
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
- 0%でなく1%にした理由：0%だとレジの改修に1年ほどかかり、1%ならおおむね半年以内で対応できるとされた（報道）
- 首相は国会で「物価上昇の負担軽減」と説明し、2年後には確実に税率を戻すと答弁（2026年10月・政府答弁書）
- 牛丼の例（税抜き500円）は自分の計算：いま 店内550円・持ち帰り540円（差10円）→ 2027年4月から 店内550円・持ち帰り505円（差45円）
- 店が用意した席やベンチで食べる場合は「店内」と同じ10%（2019年からの軽減税率の決まり）
12/30 ユーザー指定「8分半以上の動画にしたい」→ 話を足した。足した話の事実（検索の要約で確認・12/30。★は自分の知識で入れたもので、公開前に国税庁のQ&Aなどで確かめる）：
- 12/31 ★の裏取り（検索）：確認できた＝水道水とミネラルウォーター／食用の氷と保冷用の氷・ドライアイス／出前（届けるだけ）とケータリング／一体資産（1万円以下・食品3分の2以上）／カラオケボックス（国税庁Q&A 問70）／2014年・2019年の税率／イギリスは食料品の多くが0%で外食は20%（gov.uk）。確認できなかった＝映画館の売店（Q&A 問71 の中身）、ノンアルコール飲料、ペットフード（問4 の答えの本文）、1989年・1997年の税率（広く知られた事実）
- 消費税の歴史★：1989年4月 3% → 1997年4月 5% → 2014年4月 8% → 2019年10月 10%（飲食料品と新聞は8%）
- 線引き（国税庁の軽減税率Q&A）：本みりんは酒類で10%、みりん風調味料（アルコール1%未満）は8%。医薬品・医薬部外品は対象外（栄養ドリンクは種類による）。★水道水10%・ミネラルウォーター8%／食用の氷8%・保冷用の氷やドライアイス10%／出前8%・ケータリング10%／映画館の売店8%（売店の席で食べると10%）／カラオケボックスでの飲食10%
- 店が用意した席・ベンチで食べさせるのは「食事の提供」で10%。店は売る時に意思確認をして税率を決める（スーパーなどは掲示でもよい）。税率差が広がると申告とちがう食べ方がふえる懸念（東洋経済）
- 経緯：2026年2月の衆院選で与党が「食料品の消費税を2年間ゼロ」を公約 → 超党派の社会保障国民会議で議論 → 0%だとレジ改修に最大10か月〜1年、1%なら最大5〜6か月（経産省の説明）→ 6月に1%案が有力 → 会議はまとまらず、7月30日に首相が方針を表明 → 10/9 閣議決定 → 12/14 成立。首相は給付付き税額控除までの「つなぎ」と位置づけ
- 外食の動き（2026年12月の報道）：ファミレス大手が宅配・持ち帰りに特化した店を出す方針／うどんチェーンが主力5商品を最大約11%値下げ／回転ずしでも値下げ。減税の前に値上げを急ぐ動きも報じられた（減税後は値上げしにくくなるとの見方）
- 2019年は税込の値段を店内と持ち帰りでそろえるチェーンが多かった。今回は差が9%で、本体価格で吸収するのは簡単ではないと指摘されている
- お店の準備：2027/2/1〜3/31 は1%で計算した新しい値段を先に表示できる。2027/1/1 より前に示した条件で 3/31 までに申し込みを受けた商品は、引き渡しが 4/1 以後でも8%（経過措置）
- 値段：食料品の価格への影響について政府は「確たることはお答えできない」と答弁。ドイツは2020年7〜12月に付加価値税を 19%→16%、7%→5% に下げ、スーパーの価格は約1.3〜2%下落（減税分の約7割〜ほぼ全部）。終わると価格はもどった。ドイツは2026年から外食の税率を19%→7%に下げた。★イギリスは食料品の多くが0%、外食は20%
- 地方の減収 年約1.6兆円は全額国費で補う考えを首相が説明
- ★一体資産：おまけつきの食品は、税抜1万円以下で食品の部分が3分の2以上なら全体が軽減税率（今回は1%）。ノンアルコール飲料は飲食料品で軽減税率、ペットフードは人の食べ物ではないので10%
- 外食の団体は 2026年9月、食事券と「本体価格＋税」の表記を認めることなどを求めた（日本食糧新聞）。割引券の補助は、事業者どうしの連携が条件で、1店だけでは出せないと報じられた
- 財源：特例公債に頼らず、租税特別措置・補助金・基金の見直しで確保すると説明。具体的な道筋は示されていないとの報道もある
- 家計の例（税抜きの食費 月7万円）は自分の計算：8%で5600円、1%で700円、差は月4900円・年5万8800円
- 2029年に税率がもどる時は、食料品のほぼ全部が同じ日に値上がりする（ITmedia）
決まり：実在の人は猫で演じない（国・お店・お客さんは「役」として猫にする）。会話は想像。どちらの肩も持たず、決まったことと出ている意見だけを並べる（政策の話）。版権の音は使わない。
"""
import os
import sys

import kaisetsu as N
import news_01_bitcoin as M
from kaisetsu import K, card
from news_01_bitcoin import C, HUH, IMG, bg, duo, fact, pop, solo
from news_02_hoover import emo, monies, pace, ph, shout
from news_04_kura import (ALOHA, AWK, CALL, COOK, COUNT, CRY, DESK, EAT, EXC, FLIP, GF, GLAD, GLARE, GRUMP, HAM, HUHC, IGN, KIT, LAUGH, LYING, MARM, MEOWK, MOP, NORM, OLD, PANIC, PARIN, PEEK,
                          PUNCH, RAGE, RIZZ, SHOW, SMUG, STUN, SULK, SUR, TALK, THINK, WAIL, WIDE, YELL)
from dopa import cat
from news_07_kome import _stamp, pops, rain, rise, slide_cats

SUPER, DIET, SHOP, KONBINI, HOME, MEET = bg("", "bg16_food_aisle"), bg("", "bg115_japan_diet"), bg("", "bg47_ramen_shop"), bg("", "bg15_convenience"), bg("", "st02_home_kitchen"), bg("", "bg78_agency_office")
KY, TO, MS, GS, KUNI = "お客さん", "友だち", "お店", "外食の店", "国"   # 「お店」はスーパーやコンビニの店員
JPF = N.bubble(N.flag("jp", 340), "r")
PH8 = os.path.join(N.D.HERE, "backgrounds", "news", "08_shohizei")   # 写真（12/31 ユーザー提供の5枚：牛丼店の店内・セルフレジ・コンビニの席・みりん・水）。README.md に中身と注意


def _p(name, fallback):
    """届いた写真で作った背景があればそれを、なければ仮の絵を使う"""
    f = os.path.join(PH8, name)
    return f if os.path.exists(f) else fallback


SUPER, SHOP, KONBINI = _p("bg_regi.png", SUPER), _p("bg_gaishoku.png", SHOP), _p("bg_konbini.png", KONBINI)   # スーパーのセルフレジ・外食の店・コンビニの席（AI の絵をやめて写真に）
BENTO, ONIGIRI, VEG, BREAD, RECEIPT, PARTY, BOWL = (N.emoji("\U0001F371", 260), N.emoji("\U0001F359", 230), N.emoji("\U0001F96C", 230), N.emoji("\U0001F35E", 230), N.emoji("\U0001F9FE", 260),
                                                    N.emoji("\U0001F389", 240), N.emoji("\U0001F35A", 260))   # どんぶりは、ラーメンではなく ごはんの絵文字（牛丼の店の写真に合わせる）
BANANA = "sad_banana_cat_cry"   # 泣くバナナ猫（声あり）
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
    def gk(g=COUNT, k=SHOW): return ((GS, g), (KUNI, k))         # 国会の前：外食の店（左）と国（右）
    def big(name, bg_, roles, says, se=(), dur=3.1): return N.bigmemo("08_shohizei/" + name, bg_, roles, says, se, dur)   # メモは読む時間を長めに

    # ---- つかみ（0秒目から見せ場。①食料品の税が1%に ②下がるのは初めて ③でも外食は10%のまま ④同じ食べ物で9%の差、の順） ----
    # 12/31 ユーザー指定：字だけの場面には猫をすべりこませる／最初の30秒は猫の素材の声も入れる（声は、曲の入っていない素材だけ＝はぁ？の猫・悶絶する子猫・泣くバナナ猫・電話の猫）
    music(ABARE, 0.0, -1)
    b += [
        # 0秒目は「何の話か・いつの話か」を絵で見せる（写真が届いたら、レシートやレジの写真に差し替える）
        K(SUPER, [], None, "[[2027年4月]] 食料品の消費税が1%に", [(0, "short_start_chirin", -6), (0.15, "shine_kira_01", -10)], {"big", "zoom", "flash"}, 1.8, capy=965, place="2026年12月14日 成立", note=IMG,
          sprites=pops(RECEIPT, (960,), (400,), 420) + pops(VEG, (520,), (330,), 240, 0.2) + pops(BREAD, (700,), (560,), 240, 0.3) + pops(ONIGIRI, (1230,), (560,), 240, 0.4) + pops(BENTO, (1410,), (330,), 260, 0.5)
          + [dict(img=None, x=190, y=690, w=320, mo="slide", t0=0.1, st=0.3, amp=8, front=False, head=(EXC, 0, 0, 1.0, 1.0)),
             dict(img=None, x=1730, y=690, w=320, mo="slide", t0=0.25, st=0.3, amp=8, ph=0.3, front=False, head=(SUR, 0, 0, 1.0, 1.0))]),
        K(SUPER, [(KY, EXC, 330)], 0, "食料品の消費税が\n{n}%に！", [(0, "fall_hyuu", -8), (0.9, "power_up", -8)], {"zoom", "still"}, 2.7, "yellow", font="dela", count=("{:.0f}", 8, 1, 1.0), place="2027年4月から・2年間",
          sprites=pops(T1, (1420,), (600,), 420, 1.0, True) + pops(ONIGIRI, (1050, 1320, 1600), (720, 780, 720), 220)),
        K(DIET, [], None, "消費税が下がるのは\n[[初めて]]", [(0.0, "cheer_applause", -12, 1.8), (0.0, "whoosh_shu", -10)], {"big", "dark"}, 2.4, note="1989年に消費税が始まってから", capy=250,
          sprites=rise(PARTY, 6) + slide_cats(GLAD, 5, y=840, w=340)),
        duo(HOME, hm(GLAD, COUNT), 1, "1000円の食料品なら\n税は80円→[[10円]]", [(0, "coin_chariin", -6)], {"flash"}, 2.6, sprites=monies(5, 300, 1620, 1000, -300, 0, 0)),
    ]
    music(KAMI, 0.2, -3)
    b += [
        K(SHOP, [(GS, PANIC, C)], 0, "でも外食は\n10%のままです", [(0, "pc_warning", 2), (0.3, "armor_damage_hit", -10)], {"slide", "shake"}, 2.5, "red", font="brush", place="外食の店",
          sprites=pops(T10, (1500,), (620,), 460, 0.3, True) + pops(BOWL, (420,), (600,), 300, 0.1)),
        duo(SHOP, gs(HUHC, PANIC), 0, "は！？", [(0, "kon", -8), HUH], {"shake"}, 1.2, "red"),
        K(KONBINI, [], None, "同じ弁当でも\n持ち帰りは1%、店内は10%", [(0, "explosion_doon", -6)], {"big", "dark", "lines"}, 3.0, "yellow", capy=170,
          sprites=[dict(img=BENTO, x=560, y=440, w=320, mo="pop", t0=0.0, amp=10, wob=6, front=False), dict(img=BENTO, x=1360, y=440, w=320, mo="pop", t0=0.25, amp=10, wob=6, front=False)]
          + slide_cats(PANIC, 5, y=985, w=235) + pops(T1, (560,), (610,), 360, 0.5, True) + pops(T10, (1360,), (610,), 400, 0.75, True)),
        K(SHOP, [(GS, WAIL, C)], 0, "差は {n}%。\nお客さんが来なくなる！", [(0, "shock_piano", -8, 1.6), cat(WAIL, 0.1, -5, 0.0, 2.3)], {"shake"}, 2.7, "red", font="brush", count=("{:.0f}", 2, 9, 1.0),
          sprites=[dict(img=None, x=900 + 250 * k, y=880 + (k % 2) * 26, w=240, mo="fly", vx=420, amp=10, ph=k * 0.31, front=False, head=((NORM, KIT, SUR, EXC)[k % 4], 0, 0, 1.0, 0.62)) for k in range(4)]),
        # 「なぜ〜のか？」は黒い画面に「？」にしない：国会を暗くして集中線、弁当とレシートが降ってくる
        K(DIET, [], None, "なぜ、同じ食べ物で\n税が9%もちがうのか？", [(0.0, "gong_dora", -10, 2.0), (0.1, "whoosh_shu", -8), cat(BANANA, 0.2, -9, 0.0, 2.6)], {"big", "dark", "zoom", "rays", "flash"}, 3.0, "yellow", font="brush", capy=300,
          sprites=rain(BENTO, 6, 560, RECEIPT) + slide_cats(BANANA, 5, y=850, w=340)),
    ]
    HOOK = len(b)
    # ---- 1. 2019年：食料品だけ8%にのこした ----
    music(MAIN)
    b += [
        duo(SUPER, md(NORM, CALL), 1, "話は\n[[2019年]]から", [(0, "pinpon_notice", -12, 1.4), cat(CALL, 0.1, -10, 0.0, 2.0)], {"flash"}, 2.2, place="2019年10月・スーパー", note=IMG, pic=JPF, bubble=True,
            sprites=[dict(img=RECEIPT, x=-200 - 340 * k, y=260 + (k % 3) * 60, w=170, mo="fly", vx=480, wob=14, amp=14, ph=k * 0.3, front=False) for k in range(6)]),
        K(SUPER, [(MS, SHOW, 330)], 0, "消費税が10%に。\n食料品だけ8%のまま", [(0, "button_26", -8)], {"slide"}, 2.6, sprites=pops(T8, (1250,), (600,), 400, 0.2, True) + pops(T10, (1600,), (830,), 420, 0.5, True)),
        duo(SHOP, gs(THINK, COUNT), 1, "店で食べると10%、\n持ち帰りは8%", [(0, "peta", -6)], (), 2.4, place="2019年10月・外食の店", sprites=pops(BOWL, (960,), (600,), 280, 0.1)),
    ]
    music(WONDER)
    b += [
        duo(SHOP, gs(NORM, SMUG), 0, "差は2%か。\nまあ、店で食べるよ", [(0, "jump_low", -8)], (), 2.3),
        K(SHOP, [(GS, STUN, C)], 0, "それが今度は\n差が {n}%に", [(0, "fall_hyuu", -8), (1.0, "don_hit", -8)], {"zoom"}, 2.7, "yellow", font="dela", count=("{:.0f}", 2, 9, 1.1), place="2027年4月から"),
    ]
    # ---- 1b. 消費税の歴史 ----
    b += [
        duo(HOME, hm(NORM, THINK), 0, "消費税って 今まで\n下がったこと あるのか？", [(0, "question_mark_pop_confused_huh", -8)], {"flash"}, 2.3, place="お客さんの家", note=IMG),
        duo(HOME, hm(NORM, GLARE), 1, "一度もない", [(0, "kote", -8)], (), 1.3),
        *big("memo_rekishi", HOME, (KY, TO), [(1, "1989年に\n[[3%]]で始まった", (SUR, THINK)), (1, "5%、8%、10%と\n上がってきた", (KIT, LYING), (0, "power_up", -12)),
                                              (0, "37年間\n上がるだけか……", (SULK, ALOHA), (0, "deflate_hyororo", -10, 1.2))], [(0, "page_turn_02", -6)]),
        duo(HOME, hm(EXC, IGN), 0, "じゃあ 今回は\n歴史的なのか！", [(0, "fanfare_pararappara", -12, 1.4)], (), 2.0, "yellow"),
        duo(HOME, hm(EXC, PUNCH), 1, "食料品だけ、\n2年だけ だけどな", [(0, "tsukkomi_bishi", -6)], (), 2.0),
    ]
    # ---- 2. なぜ外食は下がらないのか（お客さんと友だち） ----
    music(RECO, 0.0, -3)
    b += [
        duo(HOME, hm(NORM, THINK), 0, "なんで外食は\n下がらないんだ？", [(0, "question_hatena_maou", -8)], {"flash"}, 2.0, place="お客さんの家", note=IMG),
        duo(HOME, hm(NORM, LYING), 1, "今 8%の物だけを\n1%にするからだ", [(0, "button_13", -8)], (), 2.2),
        duo(HOME, hm(SUR, ALOHA), 1, "外食は 2019年から\nずっと10%だった", [(0, "pikon", -8)], (), 2.2),
        *big("memo_rule", HOME, (KY, TO), [(1, "[[2027年4月]]から\n2年間だ", (NORM, THINK)), (1, "法律は 12月14日に\n成立した", (KIT, LYING), (0, "hyoshigi_01", -8)),
                                           (0, "消費税が下がるの、\n[[初めて]]なのか", (SUR, ALOHA), (0, "shine_kira_01", -10))], [(0, "peta", -6)]),
        duo(HOME, hm(THINK, HUHC), 0, "じゃあ コンビニの\n弁当は？", [(0, "boing_01", -8)], (), 1.8, sprites=pops(BENTO, (960,), (620,), 260, 0.1)),
        *big("memo_line", HOME, (KY, TO), [(1, "持ち帰れば\n[[1%]]だ", (NORM, GLARE)), (1, "店の中で食べたら\n[[10%]]だ", (SUR, THINK), (0, "boing_fail", -8)),
                                           (0, "同じ弁当なのに！？", (PANIC, LAUGH), (0, "kon", -6))], [(0, "card_flip", -6)]),
        duo(HOME, hm(SULK, IGN), 0, "レジで毎回\n聞かれるやつか……", [(0, "deflate_hyororo", -10, 1.2)], (), 2.1),
    ]
    # ---- 2b. 線引きクイズ（2019年からの決まり。差が2%から9%になる） ----
    music(CHASE, 0.0, -1)
    b += [
        duo(HOME, hm(NORM, YELL), 1, "ここで問題だ", [(0, "quiz_question_02", -10, 1.2)], {"flash"}, 1.5, "yellow"),
        ph("mizu", hm(KIT, THINK), 1, "水道の水と ペットボトルの水。\n1%になるのは？", [(0, "thinking_time", -10, 1.6)], 3.0, HOME, d=PH8, note="※写真はイメージです")   # 12/31 写真：ペットボトルの水
        or duo(HOME, hm(KIT, THINK), 1, "水道の水と ペットボトルの水。\n1%になるのは？", [(0, "thinking_time", -10, 1.6)], (), 2.6),
        duo(HOME, hm(SUR, THINK), 0, "どっちも\n水だろ", [(0, "drink_gulp_gokugoku_thirsty_chug", -10, 1.0)], (), 1.5),
        duo(HOME, hm(SUR, LAUGH), 1, "ペットボトルだけだ。\n水道は10%のまま", [(0, "buzzer_wrong", -10)], (), 2.3),
        ph("mirin", hm(PANIC, LYING), 1, "次。本みりんと\nみりん風調味料は？", [(0, "quiz_question_01", -10, 1.2)], 2.8, HOME, d=PH8, note="※写真はイメージです")   # 12/31 写真：本みりんと みりん風調味料
        or duo(HOME, hm(PANIC, LYING), 1, "次。本みりんと\nみりん風調味料は？", [(0, "quiz_question_01", -10, 1.2)], (), 2.2),
        duo(HOME, hm(THINK, GLARE), 0, "……みりん風が\n1%？", [(0, "hatena_mono_tilt", -8)], (), 1.6),
        duo(HOME, hm(GLAD, ALOHA), 1, "正解。本みりんは\nお酒だから10%だ", [(0, "pinpoon_correct", -10)], (), 2.2),
        *big("memo_quiz1", HOME, (KY, TO), [(1, "食べる氷は1%、\n冷やす氷は10%だ", (NORM, THINK)), (0, "氷に\n聞いてくれ", (SULK, LAUGH), (0, "crack", -8)),
                                            (1, "栄養ドリンクは\nラベルを見ろ", (HAM, GLARE), (0, "pikon", -8))], [(0, "card_place", -5)]),
        *big("memo_quiz2", HOME, (KY, TO), [(1, "出前は1%、\nケータリングは10%", (KIT, LYING)), (1, "映画館の売店は1%、\nカラオケの部屋は10%", (SUR, ALOHA), (0, "boing_02", -8)),
                                            (0, "おぼえられるか！", (WAIL, IGN), (0, "gong_kaan", -9))], [(0, "page_turn_01", -6)]),
        duo(HOME, hm(NORM, THINK), 0, "おもちゃつきの\nお菓子は？", [(0, "boing_01", -10)], (), 1.7),
        duo(HOME, hm(NORM, GLARE), 1, "1万円以下で 3分の2以上が\n食べ物なら 1%だ", [(0, "button_03", -8)], (), 2.6),
        duo(HOME, hm(SUR, LYING), 0, "おもちゃが\n本体のやつは？", [(0, "hatena_mono_tilt", -8)], (), 1.6),
        duo(HOME, hm(SUR, ALOHA), 1, "10%だ", [(0, "kote", -8)], (), 1.1),
        duo(HOME, hm(KIT, THINK), 0, "ビールは？", [(0, "drink_gulp_gokugoku_thirsty_chug", -10, 0.9)], (), 1.2),
        duo(HOME, hm(KIT, LAUGH), 1, "お酒は10%。\nノンアルコールなら1%だ", [(0, "pinpoon_note", -10)], (), 2.3),
        duo(HOME, hm(EXC, THINK), 0, "じゃあ\nうちの猫のごはんは？", [(0, "cat_crying_sad", -10, 1.0)], (), 1.8),
        duo(HOME, hm(EXC, PUNCH), 1, "人の食べ物じゃないから\n10%だ", [(0, "tsukkomi_bishi", -6)], (), 2.0),
        solo(HOME, (KY, PANIC), "おれたちの ごはんが\n10%！？", [(0, "explosion_doon", -8)], {"shake"}, 1.9, "red"),
        fact(HOME, "この線引きは 2019年から同じ。\n差が 2%から9%になる", [(0.0, "taiko_dodon_01", -8)], 3.2),
        duo(HOME, hm(SULK, HUHC), 0, "2%なら笑い話、\n9%は笑えないな", [HUH], (), 2.2),
    ]
    # ---- 3. 牛丼の例（外食の店） ----
    music(MAIN, 20.0)   # 1/1 同じ曲を頭からもう一度流さない（前は コミカルに追いかけっこ を2回続けていた）
    b += [
        duo(SHOP, gs(NORM, CALL), 0, "500円の牛丼\nください", [(0, "bell_ring", -4)], {"flash"}, 1.8, place="2027年4月・外食の店（例）", note=IMG, sprites=pops(BOWL, (960,), (620,), 280, 0.1)),
        duo(SHOP, gs(NORM, COOK), 1, "店内ですか？\nお持ち帰りですか？", [(0, "quiz_question_01", -10, 1.2)], (), 2.0),
        duo(SHOP, gs(THINK, COUNT), 0, "……ちがいは？", [(0, "thinking_time", -10, 1.2)], (), 1.4),
        K(SHOP, [(GS, COUNT, C)], 0, "店内は\n[[{n}円]]です", [(0, "price_display", -8)], {"slide"}, 2.2, count=("{:.0f}", 500, 550, 0.8), sprites=pops(T10, (1500,), (620,), 440, 0.8, True)),
        K(SHOP, [(GS, MEOWK, C)], 0, "お持ち帰りは\n[[{n}円]]です", [(0, "coin_chariin", -8)], {"slide"}, 2.2, "yellow", count=("{:.0f}", 550, 505, 0.8), sprites=pops(T1, (1500,), (620,), 400, 0.8, True)),
        fact(SHOP, "同じ牛丼で\n45円の差", [(0.0, "doon_heavy", -6)], 2.3, "yellow"),
        duo(SHOP, gs(GF, CALL), 0, "……持ち帰りで", [(0, "run_away_pyuun", -12)], (), 1.5),
        solo(SHOP, (GS, WAIL), "店で食べていって\nくれぇぇ", [(0, "cat_crying_sad", -6, 1.6)], {"shake"}, 2.0, "red"),
        card("※税抜き500円の例。今の差は10円、\n2027年4月からは45円になります", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 3.0),
    ]
    music(RECO, 30.0, -3)
    b += [
        duo(SUPER, md(NORM, CALL), 0, "スーパーの弁当なら\n1%だよな？", [(0, "bell_ring", -4)], {"flash"}, 2.0, place="2027年4月・スーパー（例）", note=IMG, sprites=pops(BENTO, (960,), (620,), 260, 0.1)),
        duo(SUPER, md(NORM, MOP), 1, "はい。お総菜も\n1%です", [(0, "pinpoon_note", -10)], (), 1.8, sprites=pops(T1, (960,), (640,), 380, 0.1, True)),
        solo(SHOP, (GS, STUN), "うちの相手は\nスーパーだったのか……", [(0, "freeze_kochiin", -8)], {"zoom"}, 2.3, place="外食の店"),
        duo(KONBINI, md(KIT, MARM), 1, "店内で\n食べますか？", [(0, "pinpon_notice", -12, 1.2)], {"flash"}, 1.6, place="2027年4月・コンビニ（例）", note=IMG),
        duo(KONBINI, md(AWK, MARM), 0, "……持ち帰りで", [(0, "run_away_pyuun", -12)], (), 1.4),
        duo(KONBINI, md(EAT, WIDE), 1, "お客さん、そこ\n店の席です", [(0, "tsukkomi_bashi", -6)], (), 1.8),
        fact(KONBINI, "差が広がると、申告とちがう食べ方が\nふえる心配があると報じられた", [(0.0, "hyoshigi_02", -8)], 3.4),
        duo(SHOP, gs(GLARE, COUNT), 1, "店内も持ち帰りも\n同じ値段にするか……", [(0, "thinking_time", -10, 1.4)], {"flash"}, 2.3, place="外食の店"),
        duo(SHOP, gs(GLARE, CALL), 1, "それだと 9%分を\n店がかぶります", [(0, "price_display", -8)], (), 2.2),
        solo(SHOP, (GS, PANIC), "……むり！", [(0, "boing_fail", -8)], {"shake"}, 1.3, "red"),
        fact(SHOP, "2019年は 値段をそろえる店が多かった。\n今回は 差が大きく、むずかしいとされる", [(0.0, "kaan", -8)], 3.6),
    ]
    # ---- 3b. どうして1%になったのか（経緯） ----
    music(WONDER, 60.0)   # 1/1 同じ曲でも、毎回ちがう所から
    b += [
        duo(HOME, hm(THINK, LYING), 0, "そもそも なんで\nこうなったんだ", [(0, "question_hatena_maou", -8)], {"flash"}, 2.0, place="お客さんの家", note=IMG),
        duo(HOME, hm(THINK, ALOHA), 1, "2026年2月の\n選挙だ", [(0, "button_13", -8)], (), 1.7),
        fact(DIET, "選挙の公約は\n「食料品の消費税を 2年間ゼロ」", [(0.0, "gong_match_start", -10)], 3.2, "yellow"),
        duo(HOME, hm(SUR, GLARE), 0, "ゼロ！？\n1%じゃなくて？", [(0, "kon", -6)], {"shake"}, 1.7, "red"),
        duo(HOME, hm(SUR, THINK), 1, "0%だと レジの直しに\n10か月〜1年かかるそうだ", [(0, "pc_warning", -4, 1.0)], (), 2.6),
        duo(HOME, hm(KIT, LYING), 1, "1%なら\n5〜6か月で直せる", [(0, "pikoon_retro", -10)], (), 2.0),
        duo(HOME, hm(HUHC, LYING), 0, "レジの都合で\n1%……", [HUH], (), 1.6),
        *big("memo_keii", HOME, (KY, TO), [(1, "春から 各党が\n会議で話し合った", (NORM, THINK)), (1, "まとまらないまま、\n国が[[1%]]の方針を出した", (SUR, GLARE), (0, "hyoshigi_01", -8)),
                                           (1, "12月14日に\n法律が成立した", (KIT, ALOHA), (0, "jan", -8))], [(0, "peta", -6)]),
        duo(HOME, hm(SULK, IGN), 0, "公約はゼロで\n結果は1%か", [(0, "spo", -8)], (), 1.9),
        duo(HOME, hm(SULK, PUNCH), 1, "その1%は\nレジの時間だ", [(0, "tsukkomi_bishi", -6)], (), 1.8),
    ]
    b += [
        duo(SHOP, gs(NORM, COOK), 1, "うちは 昼の定食が\n命なんだ", [(0, "meat_grilling_sizzle", -12, 1.4)], {"flash"}, 2.0, place="外食の店"),
        duo(SHOP, gs(THINK, COOK), 0, "弁当にして\n売れば？", [(0, "pikon", -8)], (), 1.5),
        duo(SHOP, gs(THINK, GRUMP), 1, "できたてを 席で\n食べてほしいんだ", [(0, "tear_drop", -6)], (), 2.1),
    ]
    # ---- 4. 外食の団体の声 ----
    music(KAMI, 0.2, -3)
    b += [
        duo(DIET, gk(RAGE, PEEK), 0, "外食も 同じ税率に\nしてくれ！！", [(0, "explosion_chudoon", -4, 1.9)], {"shake"}, 2.3, "red", emo="oko"),
        *big("memo_gaishoku", DIET, (GS, KUNI), [(0, "差が 2%から\n[[9%]]になるんだぞ", (GRUMP, DESK)), (0, "「外食は高い」と\n思われてしまう", (CRY, PEEK), (0, "tear_drop", -6)),
                                                (0, "せめて 食事券を\n出してほしい", (SULK, SHOW), (0, "bleep_short_01", -10))], [(0, "peta", -6)]),
        duo(DIET, gk(COUNT, DESK), 0, "値段の書き方も\n「本体＋税」にさせてほしい", [(0, "button_42", -8)], (), 2.5),
        duo(DIET, gk(COUNT, PEEK), 1, "なぜですか", [(0, "hatena_mono_tilt", -8)], (), 1.2),
        duo(DIET, gk(SULK, PEEK), 0, "税込みで並べると\nうちだけ高く見える", [(0, "deflate_hyororo", -10, 1.2)], (), 2.3),
        fact(DIET, "外食の4つの団体が\n税率の差に反対した", [(0.0, "taiko_dodon_01", -8)], 2.8),
    ]
    # ---- 4b. 外食チェーンの動き ----
    music(RUSH, 0.0, -2)
    b += [
        solo(SHOP, (GS, GRUMP), "なげいても仕方ない。\n手を打つぞ", [(0, "sword_draw", -8)], {"zoom"}, 2.2, place="2026年の年末・外食の店", note=IMG),
        *big("memo_ugoki", SHOP, (KY, GS), [(1, "[[持ち帰りと宅配]]に\n力を入れます", (NORM, COUNT)), (1, "主力の商品を\n[[最大11%]]値下げ！", (EXC, COOK), (0, "price_display", -8)),
                                           (0, "下がる前から\n安くなった！", (GLAD, CALL), (0, "shine_kira_01", -10))], [(0, "card_flip", -6)]),
        duo(SHOP, gs(NORM, COOK), 1, "持ち帰りの窓口も\n作りました", [(0, "pafu", -6)], (), 1.9),
        duo(SHOP, gs(KIT, COUNT), 0, "じゃあ ここで\n食べていい？", [(0, "sit_cute_chokon", -8)], (), 1.7),
        duo(SHOP, gs(KIT, GLARE), 1, "ここは窓口だ。\n席はない", [(0, "shield_block", -8)], (), 1.8),
        fact(SHOP, "減税の前に 値上げを急ぐ動きも\n報じられた", [(0.0, "taiko_don", -8)], 3.0),
        card("※減税のあとは値上げしにくくなる、\nという見方によるものです", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 3.0),
    ]
    # ---- 5. 国の説明と対策 ----
    music(WONDER, 120.0)
    b += [
        solo(DIET, (KUNI, SHOW), "物価が上がった分の\n負担を軽くする減税です", [(0, "pinpon_notice", -12, 1.4)], {"zoom"}, 2.6, place="国", note=IMG),
        duo(DIET, gk(GLARE, DESK), 0, "外食は\nどうなるんだ", [(0, "button_42", -8)], (), 1.7),
        duo(DIET, gk(GLARE, SMUG), 1, "外食には\n別の支えを考えます", [(0, "sword_shakiin", -10)], (), 2.1),
        *big("memo_kuni", DIET, (GS, KUNI), [(1, "レジを直す費用を\n[[最大350万円]]補助", (COUNT, SHOW)), (1, "飲食代を[[7%]]引く\n割引券も支援します", (THINK, DESK), (0, "pinpoon_correct", -10)),
                                            (0, "7%引いても\n差は残るぞ……", (SULK, PEEK), (0, "boing_03", -8))], [(0, "page_turn_01", -6)]),
        duo(DIET, gk(THINK, SHOW), 1, "1500円の食事なら\n105円引きです", [(0, "price_display", -8)], (), 2.1),
        duo(DIET, gk(EXC, SHOW), 0, "うちも\n出したい！", [(0, "jump_low", -8)], (), 1.3),
        duo(DIET, gk(EXC, DESK), 1, "商店街などで\nまとまって出してください", [(0, "button_26", -8)], (), 2.3),
        duo(DIET, gk(STUN, DESK), 0, "1店だけでは\n出せないのか……", [(0, "chin_bell_failure_sad_ending", -8)], (), 2.0),
        card("※対策は「方針」として報道された内容です。\n決まった形とはちがう場合があります", [(0.0, "hyoshigi_02", -8)], 3.0),
    ]
    # ---- 5b. お店の準備 ----
    music(CHASE, 25.0, -1)
    b += [
        duo(SUPER, md(NORM, CALL), 1, "4月1日の朝までに\n値札を 全部かえます", [(0, "card_place", -5)], {"flash"}, 2.3, place="2027年3月・スーパー", note=IMG),
        duo(SUPER, md(SUR, CALL), 0, "何枚あるの？", [(0, "boing_01", -10)], (), 1.3),
        duo(SUPER, md(SUR, WIDE), 1, "……数えたくないです", [(0, "tear_drop", -6)], (), 1.6),
        *big("memo_junbi", SUPER, (KY, MS), [(1, "2月から 新しい値段を\n先に出せます", (NORM, MOP)), (1, "年明け前に受けた予約は\n4月の受け取りでも[[8%]]", (KIT, MEOWK), (0, "boing_03", -8)),
                                             (0, "ややこしい！", (PANIC, MARM), (0, "explosion_baan", -8))], [(0, "page_turn_02", -6)]),
        duo(SUPER, md(NORM, MOP), 0, "レジは？", [(0, "button_09", -8)], (), 1.1),
        duo(SUPER, md(NORM, CALL), 1, "直します。小さい店には\n国の補助が出るそうです", [(0, "coin_chariin", -8)], (), 2.5),
    ]
    b += [
        duo(HOME, hm(THINK, LYING), 0, "じゃあ 3月の終わりは\n買い物を待った方がいいな", [(0, "newtype_like", -8)], {"flash"}, 2.5, place="お客さんの家"),
        duo(HOME, hm(THINK, GLARE), 1, "みんな そう考えるぞ", [(0, "button_13", -8)], (), 1.5),
        duo(HOME, hm(SUR, ALOHA), 1, "3月の店はガラガラ、\n4月1日は大行列だな", [(0, "cheer_applause", -14, 1.4)], (), 2.4),
        duo(SUPER, md(SUR, WIDE), 1, "やめてください", [(0, "bleep_short_02", -10)], {"flash"}, 1.3, place="スーパー"),
        card("※3月と4月の買い物の動きは、\nまだだれにも分かりません（会話は想像です）", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 3.0),
    ]
    # ---- 5c. 本当に安くなるのか ----
    music(LOFI, 0.6)
    b += [
        duo(HOME, hm(THINK, LYING), 0, "で、本当に\n安くなるのか？", [(0, "question_mark_pop_confused_huh", -8)], {"flash"}, 1.9, place="お客さんの家", note=IMG),
        duo(HOME, hm(THINK, GLARE), 1, "値段を決めるのは\n店だ", [(0, "button_17", -8)], (), 1.7),
        duo(HOME, hm(SUR, GLARE), 0, "下がらないことも\nあるのか！？", [(0, "kon", -6)], (), 1.8),
        duo(HOME, hm(SUR, ALOHA), 1, "国も「確かなことは\n言えない」と答えてる", [(0, "bleep_short_01", -10)], (), 2.4),
        duo(HOME, hm(NORM, THINK), 1, "ドイツの例がある", [(0, "pikon_boot", -8)], (), 1.5),
        *big("memo_doitsu", HOME, (KY, TO), [(1, "2020年に 半年だけ\n税を下げた", (NORM, LYING)), (1, "スーパーの値段は\n[[1.3〜2%]]下がった", (KIT, THINK), (0, "fall_hyuu", -8)),
                                             (0, "ほぼ 税の分だけ\n下がったのか", (GLAD, ALOHA), (0, "pinpoon_correct", -10))], [(0, "card_flip", -6)]),
        duo(HOME, hm(GLAD, IGN), 1, "でも 終わったら\n値段も もどった", [(0, "spring_byoin", -8)], (), 2.0),
        duo(HOME, hm(SULK, IGN), 0, "そりゃそうだ", [(0, "silly", -8)], (), 1.3),
        card("※研究によって、税の分の7割〜ほぼ全部が\n値段に反映されたとされています", [(0.0, "kote", -8)], 3.4),
        *big("memo_sekai", HOME, (KY, TO), [(1, "イギリスは 食料品が\n[[0%]]だ", (SUR, THINK)), (1, "ドイツは 2026年から\n外食も[[7%]]に下げた", (EXC, GLARE), (0, "pikoon_retro", -10)),
                                            (0, "日本は\n外食だけ10%か……", (SULK, LYING), (0, "chiin_01", -8))], [(0, "peta", -6)]),
    ]
    b += [
        duo(HOME, hm(EXC, IGN), 0, "ドイツに\n引っこすか", [(0, "run_away_zazaza", -12, 1.0)], (), 1.6),
        duo(HOME, hm(EXC, LAUGH), 1, "あっちは ふつうの税が\n19%だぞ", [(0, "frying_pan_kaan", -8)], (), 2.1),
    ]
    # ---- 6. お金の話と、2年後 ----
    music(LOFI, 0.6)
    b += [
        *big("memo_money", HOME, (KY, TO), [(1, "国と地方の税収は\n年[[4兆3000億円]]へる", (NORM, THINK)), (0, "うちは 年7万円も\n軽くなるのか！", (GLAD, LYING), (0, "coin_chariin", -8)),
                                            (1, "民間の試算だ。\n家によってちがう", (EXC, GLARE), (0, "tsukkomi_bishi", -6))], [(0, "card_flip", -6)]),
        *big("memo_kakei", HOME, (KY, TO), [(1, "食費が 月7万円なら\n税は5600円だ", (NORM, THINK)), (1, "それが\n[[700円]]になる", (EXC, LYING), (0, "coin_chariin", -8)),
                                            (0, "月4900円、\n年に約6万円か！", (GLAD, GLARE), (0, "bravo_applause", -12, 1.6))], [(0, "page_turn_01", -6)]),
        duo(HOME, hm(GLAD, THINK), 0, "その分で\n外食しよう", [(0, "jump_low", -8)], (), 1.6),
        duo(HOME, hm(GLAD, LAUGH), 1, "10%だけどな", [(0, "tsukkomi_bashi", -6)], (), 1.4),
        fact(DIET, "国は この減税を、新しい給付の\nしくみができるまでの「つなぎ」と説明", [(0.0, "taiko_dodon_02", -8)], 3.5),
        fact(DIET, "地方の税収がへる分 約1兆6000億円は\n国がうめると説明された", [(0.0, "kaan", -8)], 3.3),
        duo(HOME, hm(GLAD, ALOHA), 1, "しかも 2年たったら\nもどる", [(0, "freeze_kochiin", -8)], (), 1.9),
        duo(HOME, hm(PANIC, ALOHA), 0, "は！？", [(0, "gong_kaan", -9)], {"shake"}, 1.0, "red"),
        fact(DIET, "2029年4月に\n8%へもどす予定", [(0.0, "bell_tower_goon", -10, 2.0)], 2.6),
        duo(HOME, hm(NORM, THINK), 0, "へった税収は\nどうするんだ", [(0, "question_hatena_maou", -8)], (), 1.8),
        duo(HOME, hm(NORM, LYING), 1, "国の借金には たよらず\n補助金などを見直すそうだ", [(0, "button_17", -8)], (), 2.6),
        duo(HOME, hm(SUR, GLARE), 0, "一度下げた税を\n2年後に上げられるのか？", [(0, "thinking_time", -10, 1.4)], (), 2.4),
        duo(HOME, hm(SUR, ALOHA), 1, "国は「確実にもどす」と\n答えてる", [(0, "hyoshigi_02", -8)], (), 2.1),
        fact(SUPER, "2029年4月、食料品の ほぼ全部が\n同じ日に 値上がりする", [(0.0, "doon_movie", -8)], 3.3),
        duo(HOME, hm(SULK, THINK), 0, "その日 スーパーに\n行きたくないな", [(0, "tereterere", -10, 1.2)], (), 2.0),
        duo(HOME, hm(SULK, LYING), 1, "前の日は\nこむだろうな", [(0, "cheer_applause", -14, 1.2)], (), 1.7),
        duo(SUPER, md(NORM, MOP), 1, "値札を 全部\nはりかえました", [(0, "card_place", -5)], {"flash"}, 2.0, place="2027年4月・スーパー", sprites=pops(T1, (960,), (640,), 380, 0.1, True)),
        duo(SUPER, md(SUR, WIDE), 0, "2年後に\nまた はりかえるの？", [(0, "boing_02", -8)], (), 1.9),
        pop((MS, PANIC), "それを\n言うなーー！！", PARIN, "purple", 2.1),
    ]
    # ---- 7. 総括 ----
    music(END)
    b += [
        K(None, [], None, "2027年4月から2年間、食料品は[[1%]]", [(0, "button_26", -8)], (), 3.0, recap=K(SUPER, [(KY, EXC, 330)], 0, "食料品の消費税が\n1%に！", col="yellow")),
        K(None, [], None, "外食とお酒は[[10%のまま]]。差は9%", [(0, "button_26", -8)], (), 3.0, recap=K(SHOP, [(GS, WAIL, C)], 0, "店で食べていって\nくれぇぇ", col="red")),
        K(None, [], None, "公約は[[ゼロ]]。レジの都合で[[1%]]になった", [(0, "button_22", -8)], (), 3.2, recap=duo(HOME, hm(SULK, PUNCH), 1, "その1%は\nレジの時間だ")),
        K(None, [], None, "値段を決めるのは店。ドイツでは[[ほぼ下がった]]", [(0, "button_39", -8)], (), 3.3, recap=duo(HOME, hm(SUR, GLARE), 0, "下がらないことも\nあるのか！？")),
        K(None, [], None, "税収は年[[4.3兆円]]へる。2年後にもどす予定", [(0, "button_26", -8)], (), 3.4, recap=duo(HOME, hm(PANIC, ALOHA), 0, "は！？", col="red")),
        K(None, [], None, "線引きは2019年と同じ。[[猫のごはん]]は10%", [(0, "button_03", -8)], (), 3.2, recap=K(HOME, [(KY, PANIC, C)], 0, "おれたちの ごはんが\n10%！？", col="red")),
        duo(SHOP, gs(GLAD, COUNT), 0, "牛丼、\n持ち帰りで", [(0, "beben", -8)], {"flash"}, 1.8, place="その後・外食の店", note=IMG, sprites=pops(BOWL, (960,), (620,), 260, 0.1)),
        duo(SHOP, gs(GLAD, GLARE), 1, "……店の前のベンチで\n食べる気ですね？", [(0, "newtype_like", -8)], (), 2.3),
        solo(SHOP, (KY, AWK), "…………", [(0, "mokugyo_pokupoku", -8, 1.0)], {"zoom"}, 1.2),
        pop((GS, PUNCH), "店のベンチは\n店内あつかいだーー！！", [(0, "explosion_dokaan", -6, 1.6)], "purple", 2.2),
        duo(SHOP, gs(SULK, COUNT), 0, "じゃあ\n公園で食べる", [(0, "run_away_pyupyu", -12)], (), 1.6),
        duo(SHOP, gs(SULK, CALL), 1, "それは1%です。\nごゆっくり", [(0, "pinpoon_correct", -10)], (), 2.0),
        solo(SHOP, (KY, WAIL), "……さむい", [(0, "chiin_01", -8)], {"zoom"}, 1.7),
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
        N.sheet(b[k0:k0 + 48], os.path.join(N.D.HERE, "out", "news_08_sheet.jpg"), 6)
        print(len(b), round(sum(x["dur"] for x in b), 1))
    else:
        (N.remix if "--audio" in sys.argv else N.run)(b, os.path.join(N.D.HERE, "out", "news_08_shohizei.mp4"), bgm)
