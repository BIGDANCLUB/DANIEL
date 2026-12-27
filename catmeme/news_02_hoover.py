"""ニュース解説の猫ミーム #2：フーバーの無料航空券キャンペーン（12/25 ユーザー決定：候補5）。

python3 catmeme/news_02_hoover.py → out/news_02_hoover.mp4（--sheet N で見本だけ）
事実（検索の要約で確認・12/25。Wikipedia はこの環境から開けない。数字は資料によって差がある）：
- 1992年夏（8月）、イギリスのフーバー（親会社はアメリカのメイタグ）が「100ポンド以上買うと往復航空券2枚（ヨーロッパ行き）」を始めた
- 11月（資料により12月）からアメリカ行きも追加。アメリカ行き2枚は約600ポンド以上の値うち
- 申し込みは見込み約5万件に対して約30万件（応募54万人とする資料もある）。飛べたのは約22万人とされる（会社は正式な数を出していない）
- 売上は約3000万ポンド、航空券の費用は約4800万〜5000万ポンド（1億ポンド超とする資料もある）
- 行きたい日が取れない・不便な空港・高い追加料金などで手続きが難しく、「わざと難しくした」と批判された
- 1993年にお客さんの団体（フーバー・ホリデーズ・プレッシャー・グループ、最大約8000人）ができ、少額の裁判を何百件も手伝った。裁判は1998年まで続いた
- イギリス法人の社長と幹部2人が解任。親会社は2000万ポンドの基金を出した
- 1995年、ヨーロッパ事業をイタリアのキャンディに約1億7000万ドルで売却（帳簿上は約1億3000万ドルの損）
円は 1ポンド＝約220円（1992年ごろ）で計算した目安。実在の人物は猫で演じない（会社は団体として猫にする）。会話は想像。
確かめられなかったので入れていない話：工場の残業、中古の掃除機があふれた話、修理の車を返さなかった客の話、王室御用達の話。
"""
import os
import sys

import kaisetsu as N
import news_01_bitcoin as M
from dopa import cat, renda
from kaisetsu import K, card
from news_01_bitcoin import C, CONAN, HUH, IMG, PARIN, _panel, _put, bg, duo, fact, pop, solo, trio
from PIL import Image, ImageDraw, ImageOps

MEET, OFFICE, SHOP, HOME = bg("", "bg78_agency_office"), bg("", "bg25_office_desk"), bg("", "bg20_counter"), bg("", "bg02_room")
DESK_, NEGO, AIR, COURT = bg("", "bg66_hotel_price"), bg("", "bg30_negotiation_room"), bg("", "bg45_airport_arrival"), bg("", "bg105_courtroom")
FV, TA, KY, TO, MA, MD, SA = "フーバー", "担当", "お客さん", "友だち", "親会社", "窓口", "裁判所"
SO, TK, DE = "掃除機", "航空券", "電卓"
SMUG, PANIC, STUN, CRY, GLAD, PEEK = M.SMUG, M.PANIC, M.STUN, M.CRY, M.GLAD, M.PEEK
NORM, SUR, HAPPY, RAGE = M.NORM, M.SUR, M.RICH, "rage_talking_cat"   # うれしい顔はお金を数える猫（joy_happy… は小さくぼやけるので使わない）
THINK, GLARE, YELL, HUHC, GRAY, MARMOT = M.THINK, M.GLARE, M.YELL, M.HUHC, M.GRAY, M.MARMOT
RIZZ, DESK, AWK = "slack_nail_filing_cat", M.DESK, "sad_looking_away_tabby"   # 12/27 ユーザー指定「社員の素材が前半ずっと変わらない」→ 担当は場面で猫を変える：ふつう PEEK／たくらむ・ドヤ RIZZ（爪をみがく黒猫。rizz_cat_rizz はぼやけるので使わない）／数字を出す・調べる DESK／気まずい・怒られる AWK
CALL, VAC, TIC, CALC = "call_customer_service_cat", "eat_pop_cat", "wave_waving_cat", "work_dog_staring_computer"
N.SCALE.update({CALL: 1.05, RAGE: 1.3})
GBF, JPF, USF, ITF = (N.bubble(N.flag(c, 340), "r") for c in ("gb", "jp", "us", "it"))


# ---------------- 図（全部こちらで描いたイメージ。実際の広告や券ではない） ----------------
def ad():
    im = _panel(900, 560, fill=(255, 250, 225, 255), line=(200, 30, 30, 255))
    _put(im, "100ポンド以上のお買い上げで", 54, 450, 90)
    _put(im, "往復航空券", 120, 450, 230, (210, 20, 20))
    _put(im, "2枚プレゼント！", 96, 450, 380, (210, 20, 20))
    _put(im, "※イメージ図（当時の広告ではありません）", 28, 450, 510, (120, 120, 120))
    return im


def tickets(dest):
    im = _panel(760, 560, fill=(0, 0, 0, 0), line=(0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, (x, y) in enumerate(((40, 30), (110, 250))):
        d.rounded_rectangle((x, y, x + 600, y + 230), 28, fill=(255, 255, 255, 255), outline=(20, 30, 60, 255), width=8)
        d.rectangle((x + 8, y + 8, x + 592, y + 70), fill=(30, 90, 200, 255))
        _put(im, "往復航空券", 44, x + 300, y + 40, (255, 255, 255))
        _put(im, dest, 76, x + 300, y + 135, (210, 20, 20))
        _put(im, "※イメージ図", 24, x + 500, y + 205, (120, 120, 120))
    pl = N.flag("plane", 170)
    im.alpha_composite(pl, (560, 0))
    return im


def bars():
    im = _panel(1180, 540)
    d = ImageDraw.Draw(im)
    _put(im, "掃除機などの売上", 40, 230, 70); d.rectangle((60, 105, 60 + 636, 195), fill=(60, 120, 230, 255)); _put(im, "約3000万ポンド", 60, 380, 150, (255, 255, 255))
    _put(im, "航空券の費用", 40, 190, 275); d.rectangle((60, 310, 60 + 1060, 400), fill=(225, 40, 40, 255)); _put(im, "約5000万ポンド", 70, 590, 355, (255, 255, 255))
    _put(im, "売るほど赤字！", 80, 590, 468, (210, 20, 20))
    return im


def count():
    im = _panel(1100, 520)
    d = ImageDraw.Draw(im)
    _put(im, "申し込みの見込み", 44, 250, 80); d.rectangle((60, 120, 60 + 163, 200), fill=(60, 120, 230, 255)); _put(im, "約5万件", 60, 400, 160, (30, 70, 180))
    _put(im, "実際の申し込み", 44, 230, 280); d.rectangle((60, 320, 60 + 980, 400), fill=(225, 40, 40, 255)); _put(im, "30万件以上", 64, 550, 360, (255, 255, 255))
    _put(im, "見込みの約6倍", 60, 550, 458, (210, 20, 20))
    return im


AD, TKE, TKU, BR, CN = ad(), tickets("アメリカ行き"), tickets("アメリカ行き"), bars(), count()


def sheet(name, bg_, lr, se, says, dur=2.6):
    """猫の形の手書きメモ（make_news_sheets.py で作った絵）を、画面のまん中に小さめに出す。猫は両はしに。なければ入れない（12/25 ユーザー指定：小道具）。
    says＝[(話す猫 0か1, セリフ[, 音]), …]：メモを出している間もしゃべる（12/26 ユーザー指定）。セリフ1つが1コマ。返すのはコマのリスト（台本では *sheet(…) と書く）"""
    f = os.path.join(N.D.HERE, "parts", "news", name + ".png")
    if not os.path.exists(f):
        return []
    im = Image.open(f).convert("RGBA")
    cats = [(lr[0][0], lr[0][1], 200), (lr[1][0], lr[1][1], 1720)]
    return [K(bg_, cats, sp, tx, se if k == 0 else list(rest[:1]), () if k == 0 else {"still"}, dur, pic=im, photo=True, memo=True) for k, (sp, tx, *rest) in enumerate(says)]


# ---- 12/26 参考（防衛費の回）の分析から：物を飛ばす・物に猫の顔を貼って並べる・お金のイラスト素材（絵文字）を飛ばす ----
PLANE = N.emoji("\u2708\ufe0f", 300)
PLANE_L = ImageOps.mirror(PLANE)
PH = os.path.join(N.D.HERE, "backgrounds", "news", "02_hoover")   # 実写の写真（12/27 ユーザー提供の5枚）。README.md に中身と注意
_pc = os.path.join(PH, "plane_cut.png")
RPLANE_L = Image.open(_pc).convert("RGBA") if os.path.exists(_pc) else None   # 実写の旅客機を空から切り抜いたもの（機首が左。映画の題名と航空会社のロゴは消してある）
RPLANE = ImageOps.mirror(RPLANE_L) if RPLANE_L else None
AIRP = os.path.join(PH, "airport.jpg") if os.path.exists(os.path.join(PH, "airport.jpg")) else None


def ph(name, lr, spk, text, se=(), dur=3.0, bg_=None, d=None, **kw):
    """実写の写真を真ん中に大きく、猫は両はしに（参考の形）。写真がなければ None（or でふつうのコマにする）。d＝写真の置き場（ほかの回から使うとき）"""
    f = os.path.join(d or PH, name + ".jpg")
    if not os.path.exists(f):
        return None
    im = Image.open(f).convert("RGB")
    k = min(1150 / im.width, 540 / im.height)   # たて長の写真は、下の字幕にかからない高さまで
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    fr = Image.new("RGBA", (im.width + 20, im.height + 20), (255, 255, 255, 255))
    fr.paste(im, (10, 10))
    return K(bg_ or MEET, [(lr[0][0], lr[0][1], 200), (lr[1][0], lr[1][1], 1720)], spk, text, se, {"dark"}, dur, pic=fr, photo=True, memo=True, **kw)   # memo＝写真を少し上に、字幕は写真の下に（写真に字幕がかぶらない）
MONEY = N.emoji("\U0001F4B8", 260)
KITTEN = "stare_big_eyes_tabby_kitten"


def planes(n, x0, y0, left=True, head=KITTEN, w=380, dy=165, speed=230, real=False):
    """猫の顔を貼った飛行機を n 機、横に飛ばす（left＝右から左へ）。real＝実写の旅客機（あれば）に猫の顔を貼る（参考の「実写の写真に猫の素材をくっつけて並べる」形）"""
    if real and RPLANE_L is not None:
        w = int(w * 1.5)
        return [dict(img=RPLANE_L if left else RPLANE, x=x0 + (k % 2) * 330 + k * 70, y=y0 + k * dy, w=w, mo="fly", vx=-speed if left else speed, ph=k * 0.31, amp=14,
                     head=(head, -0.40 if left else 0.40, 0.095, 0.23, 0.72)) for k in range(n)]
    return [dict(img=PLANE_L if left else PLANE, x=x0 + (k % 2) * 300 + k * 60, y=y0 + k * dy, w=w, mo="fly", vx=-speed if left else speed, ph=k * 0.31, amp=18,
                 head=(head, -0.2 if left else 0.2, -0.16, 0.36, 0.72)) for k in range(n)]


def monies(n, x0, x1, y0, vy=-150, vx=0, front=1):
    """羽のはえたお金を n 枚、飛ばす（vy＜0 で上へ）。front＝手前（猫より前）に出す枚数"""
    return [dict(img=MONEY, x=x0 + (x1 - x0) * k / max(1, n - 1), y=y0 + (k % 3) * 150, w=230 + (k % 3) * 40, mo="fly", vx=vx, vy=vy, ph=k * 0.23, wob=10, amp=10, t0=0.06 * k,
                 front=k < front) for k in range(n)]


def emo(who, text, kind, se=(), dur=2.2):
    """感情の山場：感情の背景エフェクト（fx_bg.py・12/26 ユーザー採用）の前に、話す猫のドアップと筆文字。12/26 ユーザー決定：ここで使うのは ureshii（虹色＋肉球）だけ。怒りは duo(…, emo="oko") で、2匹並びのまま背景を炎にする"""
    return K(OFFICE, [(who[0], who[1], C)], 0, text, se, (), dur, emo=kind)


def shout(b):
    """赤い字でゆれる叫びのセリフは、筆文字（赤に白ふち）で上のまん中に大きく出す（参考の「敵ドローン安いです！」の形）"""
    for x in b:
        if x["col"] == "red" and "shake" in x["fx"] and "pop" not in x["fx"] and x["cats"] and not x.get("font") and x.get("recap") is None and not x.get("memo") and not x.get("photo"):
            x["font"] = "brush"


def pace(b, k0):
    """会話は少しゆっくり読ませる（つかみ・図・声の場面はそのまま）。news_01 と同じ決まり"""
    for x in b[k0:]:
        if x["text"] and x.get("recap") is None and not any(e[1].startswith("cat:") for e in x["se"]):
            n = len(x["text"].replace("\n", "").replace("[[", "").replace("]]", ""))
            x["dur"] = max(x["dur"] * 1.15, 1.0 + 0.105 * n if n > 4 else 0)


def cuts():
    b, bgm = [], []
    def music(f, ss=0.0, g=0.0): bgm.append((len(b), f, ss, g))
    MAIN, RUSH, WONDER, END = "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", "なんでしょう？.mp3", "未来を創る君たちへ.mp3"
    def of(t=PEEK, v=SMUG): return ((TA, t), (FV, v))            # 会社：担当（左）とフーバー（右）
    def hm(a=NORM, f=THINK): return ((KY, a), (TO, f))           # 家：お客さん（左）と友だち（右）
    def md(a=NORM): return ((KY, a), (MD, CALL))                 # 窓口：お客さん（左）と窓口（右）
    def us(v=CRY, g=GRAY): return ((FV, v), (MA, g))             # 親会社：フーバー（左）と親会社（右）

    # ---- つかみ（0秒目から見せ場） ----
    music(RUSH)
    b += [
        # 12/26 冒頭を作り直し（参考の冒頭＝1カットの中で物が飛ぶ・お金が飛ぶ・赤い筆文字・集中線）
        # 12/27 ユーザー指定「冒頭がよくわからない。話の流れが繋がるような字幕に」→ ①何が起きた（掃除機に航空券がついてきた）②どこがおかしい（2万円に13万円のおまけ）③会社が困る（おまけの方が高い）④売るほど赤字、の順にする
        K(AIRP or AIR, [(KY, HAPPY, 330)], 0, "掃除機を買ったら\n航空券が2枚ついてきた！", [(0, "short_start_chirin", -6), (0.15, "whoosh_shu", -8), (1.2, "run_away_pyuun", -12)], {"zoom", "still"}, 2.9, "red", font="brush",
          sprites=planes(3, 1250, 400, real=True, dy=175)),
        K(AIRP or AIR, [(KY, HAPPY, 330)], 0, "[[約2万円]]の掃除機に\n[[約13万円]]のおまけ！", [(0, "chan_light_high", -8), (0.5, "run_away_pyupyupyun", -14)], (), 2.7,
          sprites=planes(2, 1500, 480, real=True, dy=170, w=330)),
        K(MEET, [(FV, PANIC, C)], 0, "おまけの方が\n高いじゃないか！", [(0, "pc_warning", 2), (0.3, "coin_chariin", -8)], {"slide", "shake"}, 2.5, "red", font="brush",
          sprites=monies(9, 150, 1770, 620)),
        duo(MEET, of(PEEK, PANIC), 0, "だから\n売るほど赤字です", [(0, "explosion_doon", -6)], {"lines", "big"}, 2.2, "red", font="dela"),
        duo(MEET, of(PEEK, STUN), 1, "は！？", [(0, "kon", -4)], {"shake"}, 1.0, "red"),
        fact(MEET, "売上 約3000万ポンド\n航空券 約5000万ポンド", [(0.0, "explosion_doon", -6)], 3.0, "yellow"),
        duo(MEET, of(DESK, PANIC), 0, "はい、1台売るたびに\n元気に赤字です", [(0, "spo", -5)], (), 2.3, "red"),
        card("なぜ、こんなキャンペーンを\n始めてしまったのか？", [(0.0, "don_hit", -8)], 2.9, "yellow", {"big"}),
    ]
    HOOK = len(b)
    # ---- 1. キャンペーンを決める ----
    music(MAIN)
    b += [
        duo(MEET, of(PEEK, SMUG), 1, "イギリスの\n[[家電メーカー]]です", [(0, "pinpon_notice", -12, 1.4)], {"flash"}, 2.4, place="1992年夏・イギリス フーバー", note=IMG, pic=GBF, bubble=True),
        duo(MEET, of(PEEK, SMUG), 1, "うちがどんな会社か、\n言ってみろ", [(0, "quiz_question_01", -10, 1.2)], (), 2.2),   # 12/26 ユーザー指定：「メモにしました」はメタ発言なので、場面の中のセリフに
        *sheet("02_hoover/memo_hoover", MEET, of(DESK, SMUG), [(0, "peta", -6)],
               [(0, "アメリカ生まれ、\n親会社はメイタグ"), (0, "イギリスでは\n掃除機の[[代名詞]]です", (0, "pinpoon_correct", -10))]),
        ph("vacuum", of(PEEK, SMUG), 1, "そう。掃除機と\n言えば[[うち]]だ", [(0, "hero_pose", -12, 1.2)], 2.4)
        or duo(MEET, of(PEEK, SMUG), 1, "そう。掃除機と\n言えばうちだ", [(0, "hero_pose", -12, 1.2)], (), 2.0, "yellow"),
        duo(MEET, of(PEEK, SMUG), 1, "掃除機も洗濯機も\nもっと売りたい！", [(0, "pafu", -6)], (), 2.2),
        duo(MEET, of(RIZZ, SMUG), 0, "いい案が\nあります", [(0, "idea_newtype_01", -8)], (), 1.5),
        duo(MEET, of(RIZZ, SMUG), 0, "[[100ポンド]]以上買ったら\n往復航空券を2枚あげます", [(0, "coin_chariin", -8)], (), 2.6),
        K(MEET, [(TA, RIZZ, 260)], None, "", [(0, "fanfare_pararappara", -8)], (), 2.8, pic=AD),
        duo(MEET, of(RIZZ, SMUG), 1, "気前がよすぎて\n逆にあやしいぞ", [(0, "question_hatena_maou", -8)], (), 1.6),
        duo(MEET, of(RIZZ, SMUG), 0, "大丈夫です。手続きを\n地獄みたいにします", [(0, "button_22", -8)], (), 2.3),
        duo(MEET, of(RIZZ, SMUG), 0, "ほとんどの人は\n途中で心が折れます", [(0, "deflate_hyororo", -16, 1.0)], (), 2.2),
        duo(MEET, of(RIZZ, GLAD), 1, "……お前、\n天才か", [(0, "shine_kira_01", -10)], (), 1.5, "yellow"),
        ph("shop", of(RIZZ, GLAD), None, "行き先はヨーロッパ。\n掃除機は[[飛ぶように]]売れた", [(0.0, "cheer_applause", -14, 1.8)], 2.8, SHOP, note="※写真はイメージです")
        or fact(SHOP, "行き先はヨーロッパ。\n掃除機は飛ぶように売れた", [(0.0, "cheer_applause", -14, 1.8)], 2.6),
        emo((FV, GLAD), "大成功だ！\nもっといこう！", "ureshii", [(0, "power_up", -8)], 2.0),
        ph("usa", of(PEEK, GLAD), 1, "次は\n[[アメリカ行き]]だ！", [(0, "gong_match_start", -8, 1.3)], 2.2, place="1992年11月")
        or duo(MEET, of(PEEK, GLAD), 1, "次は\n[[アメリカ行き]]だ！", [(0, "gong_match_start", -8, 1.3)], {"flash"}, 1.7, place="1992年11月"),
        duo(MEET, of(AWK, SMUG), 0, "あの、アメリカ行き2枚は\n[[600ポンド以上]]しますが", [(0, "button_42", -8)], (), 2.7),
        duo(MEET, of(AWK, SMUG), 1, "掃除機は\nいくらだ？", [(0, "button_03", -8)], (), 1.5),
        trio(MEET, (TA, PEEK), (SO, VAC), (FV, SMUG), 1, "どうも、主役の掃除機。\n約[[100ポンド]]です", [(0, "pikon", -8)], {"flash"}, 1.9),
        trio(MEET, (TA, PEEK), (TK, TIC), (FV, SMUG), 1, "おまけのぼくら、2枚で\n[[600ポンド以上]]です", [(0, "shine_kiraan_maou", -10)], (), 2.2),
        duo(MEET, of(DESK, SMUG), 0, "日本円だと 約2万円に\n約[[13万円]]のおまけです", [(0, "pinpoon_note", -8)], (), 2.7, pic=JPF, bubble=True),
        trio(MEET, (TA, AWK), (DE, CALC), (FV, SMUG), 1, "1人申し込むと\n約[[500ポンド]]の赤字です", [(0, "price_display", -8)], {"flash"}, 2.4),
        trio(MEET, (TA, AWK), (DE, CALC), (FV, SMUG), 2, "申し込むのは\n何人の予定だ？", [(0, "button_39", -8)], (), 1.8),
        trio(MEET, (TA, AWK), (DE, CALC), (FV, SMUG), 0, "ほんの少しの\nはずです", [(0, "eat_taberu_01", -8)], (), 1.6),
        *sheet("02_hoover/memo_math", MEET, of(AWK, SMUG), [(0, "card_place", -5)],
               [(0, "1人につき\n[[500ポンド]]の赤字ですが"), (1, "申し込まれなければ\nタダだ", (0, "shine_kira_01", -12))]),
        duo(MEET, of(PEEK, SMUG), 1, "なら大丈夫だ。\n人間は面倒くさがりだ", [(0, "whoosh_shu", -8)], (), 1.9),
        card("※人間、タダには\n本気を出します", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 1.6),
    ]
    # ---- 2. お客さん（お客さんと友だち） ----
    music(RUSH, 40.0)
    b += [
        duo(HOME, hm(), 0, "掃除機、\n買ってきた", [(0, "peta", -5)], {"flash"}, 1.6, place="お客さんの家"),
        duo(HOME, hm(), 1, "先月も\n買ってなかった？", [(0, "boing_01", -8)], (), 1.7),
        duo(HOME, hm(), 0, "掃除機？\nべつにいらない", [(0, "chirin", -8)], (), 1.5),
        duo(HOME, hm(NORM, HUHC), 1, "はぁ？", [HUH], (), 1.1),
        duo(HOME, hm(HAPPY, THINK), 0, "約2万円でアメリカに\n2人で行ける", [(0, "sparkle_kirakira_01", -10)], (), 2.3, "yellow"),
        K(HOME, [(KY, HAPPY, 400)], None, "", [(0, "pikoon_retro", -6)], {"flash"}, 2.2, pic=TKU),
        duo(HOME, hm(HAPPY, THINK), 1, "……ちょっと待て", [(0, "tereterere", -10)], (), 1.4),
        pop((TO, YELL), "おまけが\n掃除機じゃねえか！！", [(0, "scream_woman_shock_horror", -10, 1.6)], "orange", 1.9),
        duo(HOME, hm(NORM, GLARE), 0, "手続きが\n面倒らしいけど", [(0, "page_turn_01", -6)], (), 1.7),
        duo(HOME, hm(HAPPY, GLARE), 0, "アメリカのためなら\n書類100枚でも書く", [(0, "hero_pose", -10, 1.4)], (), 1.9, "yellow"),
        duo(HOME, hm(HAPPY, THINK), 1, "会社の計算、\nそこで外れてるな", [(0, "frying_pan_kaan", -8)], (), 2.2),
        duo(HOME, hm(HAPPY, THINK), 0, "家族の分も\nほしいな", [(0, "boing_03", -8)], (), 1.6),
        duo(HOME, hm(HAPPY, GLARE), 1, "まさか……", [(0, "gugi", -8)], (), 1.1),
        duo(HOME, hm(HAPPY, GLARE), 0, "掃除機、\nもう1台買ってくる", [(0, "run_away_pyuun", -10)], (), 1.9, "yellow"),
        duo(HOME, hm(HAPPY, YELL), 1, "うちは掃除機の\n展示場か！！", [(0, "tsukkomi_bishi", -5)], {"shake"}, 2.0, "red"),
        K(AIRP or AIR, [(KY, HAPPY, 330)], 0, "旅行がしたい人が\n掃除機を買いに来た", [(0.0, "taiko_dodon_01", -6), (0.3, "run_away_pyupyu", -12)], {"flash"}, 2.9, sprites=planes(4, 1150, 330, dy=150, w=300, real=True)),
        K(SHOP, [], None, "", [(0, "drumroll", -10, 2.6)], {"dark"}, 4.0, pic=CN),
    ]
    # ---- 3. 会社が気づく（担当とフーバー、電卓） ----
    music(WONDER, 60.0)
    b += [
        duo(OFFICE, of(AWK, SMUG), 0, "あの……\n申し込みが", [(0, "idea_newtype_01", -8)], {"flash"}, 1.6, place="フーバーの事務所"),
        duo(OFFICE, of(AWK, SMUG), 1, "5万件くらい\n来たか？", [(0, "button_13", -8)], (), 1.6),
        solo(OFFICE, (TA, AWK), "……30万件を\nこえました", [(0, "shock_piano", -6, 1.6)], {"dark"}, 1.8),
        solo(OFFICE, (FV, STUN), "…………30万？", [(0, "free_doubt_remix_a", -8)], {"zoom"}, 1.6),   # 12/27 ユーザー指定：版権の音の連打（コナン）をやめ、魔王魂の「ハテナ？」の連打に
        trio(OFFICE, (TA, DESK), (DE, CALC), (FV, PANIC), 2, "電卓！\nいくらかかる！？", [(0, "sword_shakiin", -10)], {"flash"}, 1.7),
        trio(OFFICE, (TA, DESK), (DE, CALC), (FV, PANIC), 1, "航空券だけで\n約[[5000万ポンド]]です", [(0, "armor_damage_hit", -10)], (), 2.3),
        trio(OFFICE, (TA, DESK), (DE, CALC), (FV, PANIC), 2, "売上は！？", [(0, "jan", -8)], (), 1.1),
        trio(OFFICE, (TA, DESK), (DE, CALC), (FV, PANIC), 1, "約[[3000万ポンド]]です", [(0, "bleep_short_01", -10)], (), 1.7),
        K(OFFICE, [], None, "", [(0, "doon_heavy", -6)], {"dark"}, 4.0, pic=BR),
        duo(OFFICE, of(DESK, PANIC), 0, "日本円だと 売上 約66億円、\n航空券 約[[110億円]]です", [(0, "pinpoon_correct", -8)], (), 2.9, pic=JPF, bubble=True),
        pop((FV, PANIC), "売るほど赤字じゃねえか！！", [(0, "explosion_chudoon", -4, 1.9)], "purple", 2.0),
        duo(OFFICE, of(AWK, PANIC), 1, "ほんの少しの\nはずだろ！？", [(0, "hit_dogo_maou", -8)], {"shake"}, 1.7, "red"),
        duo(OFFICE, of(AWK, STUN), 0, "みなさん、だれも\n心が折れませんでした", [(0, "tom_high_maou", -8)], (), 2.3),
        duo(OFFICE, of(PEEK, STUN), 0, "アメリカに\n行きたすぎて", [(0, "spring_byoin", -8)], (), 1.6),
        duo(OFFICE, of(PEEK, PANIC), 1, "今すぐ\nやめろ！！", [(0, "gong_dora_jaan", -5, 1.5)], {"shake"}, 1.6, "red", emo="oko"),
        duo(OFFICE, of(AWK, PANIC), 0, "もう約束\nしちゃってます", [(0, "bleep_short_02", -8)], (), 1.7),
        duo(OFFICE, of(PEEK, STUN), 1, "……あきらめて\nもらうしかない", [(0, "vibraslap", -8)], (), 1.9),
        fact(OFFICE, "会社は手続きを\nわざと難しくした、と批判された", [(0.0, "bell_tower_goon", -10, 2.0)], 2.9),
    ]
    # ---- 4. 窓口（お客さんと窓口） ----
    b += [
        duo(DESK_, md(), 0, "航空券を\nお願いします", [(0, "bell_ring", -4)], {"whip"}, 1.6, place="航空券の窓口", note=IMG),
        duo(DESK_, md(), 1, "ご希望の日は\n満席です", [(0, "buzzer_wrong", -8)], (), 1.6),
        duo(DESK_, md(), 0, "じゃあ\n別の日で", [(0, "button_17", -8)], (), 1.3),
        duo(DESK_, md(), 1, "その日も満席です。\nふしぎですね", [(0, "cuckoo_pappo", -10)], (), 1.5),
        duo(DESK_, md(), 0, "……いつなら\n空いてるの", [(0, "question_mark_pop_confused_huh", -8)], (), 1.7),
        duo(DESK_, md(), 1, "だれも行きたくない日\nなら空いてます", [(0, "silly", -8)], (), 2.3),
        duo(DESK_, md(), 1, "空港は、家から\n遠い所だけです", [(0, "boing_02", -8)], (), 2.0),
        duo(DESK_, md(), 1, "あと、追加料金が\nかかります", [(0, "card_place", -5)], (), 1.9),
        duo(DESK_, md(SUR), 0, "無料じゃ\nないの！？", [(0, "glass_break_01", -10)], {"shake"}, 1.5),
        duo(DESK_, md(SUR), 1, "航空券は\n無料です", [(0, "pa", -8)], (), 1.4),
        duo(DESK_, md(SUR), 1, "そのほかは\n全部 別料金です", [(0, "snare_maou", -8)], (), 1.8),
        pop((KY, RAGE), "行かせる気\nないだろ！！", [(0, "punch", -8, 1.0)], "red", 1.8),
        fact(DESK_, "「日にちも空港も選べない」\n苦情があいついだ", [(0.0, "siren_police", -14, 1.8)], 2.7),
    ]
    # ---- 5. 怒り（お客さんの団体）→ 親会社 ----
    music(MAIN, 20.0)
    b += [
        fact(HOME, "1993年\nお客さんたちが団体を作った", [(0.0, "hyoshigi_01", -8)], 2.4),
        duo(HOME, hm(RAGE, THINK), 0, "仲間が\n[[約8000人]]になった", [(0, "taiko_don", -6)], (), 2.0),
        duo(HOME, hm(RAGE, THINK), 1, "掃除機を買った人の\n集まりとは思えん", [(0, "kote", -6)], (), 2.3),
        duo(HOME, hm(RAGE, GLARE), 0, "裁判も\nやる", [(0, "sword_draw", -8)], (), 1.3, "red"),
        duo(NEGO, us(), 1, "ちょっと\nそこ座りなさい", [(0, "rumble_gogogo", -10, 1.6)], {"flash"}, 1.9, place="アメリカの親会社 メイタグ", pic=USF, bubble=True),
        duo(NEGO, us(), 1, "イギリスで\n何をやった？", [(0, "quiz_den", -8)], (), 1.6),
        duo(NEGO, us(), 0, "掃除機を……\nたくさん売りました", [(0, "chiin_01", 0, 1.6)], (), 1.7),
        duo(NEGO, us(), 1, "航空券は\nいくらかかった？", [(0, "kaan", -8)], (), 1.7),
        duo(NEGO, us(), 0, "5000万\nポンドです", [(0, "puni", -6), (0.05, "doon_heavy", -8)], {"lines", "big"}, 2.0, "red", font="dela", sprites=monies(6, 300, 1620, 700, front=0)),
        duo(NEGO, us(CRY, HUHC), 1, "はぁ？", [HUH], (), 1.1),
        duo(NEGO, us(), 1, "掃除機より\n高いじゃねえか！！", [(0, "explosion_bokaan", -10)], {"shake"}, 2.1, "red", emo="oko"),
        fact(NEGO, "イギリス法人の社長と\n幹部2人が解任された", [(0.0, "gong_match_end", -10, 1.6)], 2.7),
        duo(NEGO, us(), 1, "約束は守る。\n[[2000万ポンド]]を出す", [(0, "boon_small", -6)], (), 2.3),
        duo(NEGO, us(), 0, "はい……", [(0, "boing_fail", -8)], (), 1.1),
        duo(NEGO, us(), 1, "アメリカから\n人を送る", [(0, "cymbal_light_maou", -8)], (), 1.5),
        duo(NEGO, us(), 1, "約束した分は\n飛ばせ", [(0, "taiko_dodon_02", -6)], (), 1.9),
        fact(AIR, "飛べたのは 約22万人\n（会社は正式な数を出していない）", [(0.0, "chime_announce", -12, 1.8)], 3.0),
        emo((KY, HAPPY), "アメリカ、\n行ってきた！", "ureshii", [(0, "bravo_applause", -12, 2.0)], 2.2),
        duo(AIR, hm(HAPPY, GLARE), 1, "……行けたんかい", [(0, "tsukkomi_bashi", -6)], (), 1.5),
    ]
    # ---- 6. その後 ----
    b += [
        card("でも、話は\nまだ終わらない", [(0.0, "shakiin_01", -6)], 2.0),
        duo(COURT, ((KY, RAGE), (SA, MARMOT)), 0, "ぼくの航空券は\nまだ来てない", [(0, "gong_kaan", -10)], {"whip"}, 1.9, place="イギリスの裁判所"),
        fact(COURT, "団体は、少額の裁判を\n何百件も手伝った", [(0.0, "taiko_kaka", -8)], 2.5),
        fact(COURT, "裁判は 1998年まで続いた", [(0.0, "doon_movie", -8, 1.8)], 2.2),
        duo(NEGO, us(), 1, "もうヨーロッパは\n手放す", [(0, "suupo", -8)], {"whip"}, 1.8, place="1995年"),
        duo(NEGO, us(), 1, "イタリアの会社に\n売ることにした", [(0, "papa", -8)], (), 2.0, pic=ITF, bubble=True),
        duo(NEGO, us(), 0, "いくらで……？", [(0, "button_26", -8)], (), 1.3),
        duo(NEGO, us(), 1, "約[[1億7000万ドル]]。\n約1億3000万ドルの損だ", [(0, "crack", -8)], (), 2.8),
        duo(NEGO, us(), 0, "掃除機のおまけの\nせいで……", [(0, "tear_drop", -6)], (), 1.9),
        duo(NEGO, us(), 1, "おまけの方が\n本体だったな", [(0, "beben", -8)], (), 1.9, "yellow"),
    ]
    # ---- 7. 総括 → オチ ----
    music(END, 0.78)
    b += [
        card("まとめ", [(0.0, "hyoshigi_02", -8)], 1.2, "yellow", {"big"}),
        *sheet("02_hoover/memo_after", NEGO, us(), [(0, "card_flip", -6)],
               [(1, "1993年に団体、\n1995年に[[売却]]"), (0, "裁判は1998年まで\n続きました……", (0, "tear_drop", -8))]),
        K(None, [], None, "100ポンドの買い物に[[600ポンド]]の航空券をつけた", [(0, "button_09", -8)], (), 3.6,
          recap=trio(MEET, (TA, PEEK), (TK, TIC), (FV, SMUG), 1, "おまけの方が\n[[6倍]]高いです")),
        K(None, [], None, "申し込みは、見込みの[[約6倍]]の30万件以上", [(0, "pi", -9)], (), 3.5,
          recap=duo(HOME, hm(HAPPY, THINK), 0, "掃除機は\n[[いらない]]")),
        K(None, [], None, "費用は売上をこえ、[[幹部3人]]が解任された", [(0, "cursor_move_01", -8)], (), 3.5,
          recap=duo(NEGO, us(), 1, "掃除機より\n[[高い]]じゃないか")),
        K(None, [], None, "3年後、ヨーロッパ事業は[[売却]]された", [(0, "click_tap_select_button", -8)], (), 3.3,
          recap=duo(NEGO, us(), 1, "約[[1億3000万ドル]]の\n損だ")),
        duo(HOME, hm(HAPPY, THINK), 1, "で、掃除機は\n使ってるの？", [(0, "thinking_time", -12, 1.4)], {"flash"}, 1.9, place="その後・お客さんの家"),
        duo(HOME, hm(HAPPY, THINK), 0, "まだ箱の中", [(0, "sit_cute_chokon", -6)], (), 1.4, "yellow"),
        pop((TO, YELL), "掃除しろーー！！", [(0, "explosion_02", -5, 1.6)], "purple", 1.8),
        duo(MEET, of(RIZZ, SMUG), 0, "次のおまけですが", [(0, "xylophone_transition", -10)], {"whip"}, 1.5, place="そのころ・会議室", note=IMG),
        duo(MEET, of(RIZZ, SMUG), 0, "月旅行は\nどうでしょう", [(0, "aura_02", -10, 1.4)], (), 1.6, "yellow"),
        duo(MEET, of(AWK, PANIC), 1, "お前は\n出入り禁止だ！！", [(0, "explosion_baan", -12)], {"shake"}, 1.7, "red"),
        K(M.SUB, [], None, "", [(0.0, "gong_dora", -12, 2.2)], (), 4.0),
    ]
    b = [x for x in b if x is not None]   # 資料がないコマは入れない
    shout(b)
    pace(b, HOOK)
    return b, bgm


if __name__ == "__main__":
    b, bgm = cuts()
    if "--sheet" in sys.argv:
        k0 = int(sys.argv[sys.argv.index("--sheet") + 1])
        N.sheet(b[k0:k0 + 48], os.path.join(N.D.HERE, "out", "news_02_sheet.jpg"), 6)
        print(len(b), round(sum(x["dur"] for x in b), 1))
    else:
        (N.remix if "--audio" in sys.argv else N.run)(b, os.path.join(N.D.HERE, "out", "news_02_hoover.mp4"), bgm)   # --audio＝音だけ直す
