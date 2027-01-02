"""サムネの「焼肉きんぐ型」（12/30 ユーザー指定「サムネは今後焼肉キングの動画のサムネと同じ構造にする」→ 見本の画像で「この形式で」）。

もとは 自堕落 #1 のA案「休日に1人焼肉きんぐ／きんぐカルビ3皿の末路」（make_thumb_long_ref.py の type_a）。構造：
  1. 上：写真を2枚ならべる（左＝場所・どこの話か、右＝物・何の話か）。それぞれに猫を1匹
  2. 左の写真の下に、白い札（赤い字）で短い小見出し
  3. 下：黄色い帯に、黒い太字を2行。大事な言葉だけ赤（1行目＝何の話か、2行目＝どうなったか）
ほかの物（吹き出し・シール・国旗・3匹目の猫）は足さない。
※ 最初に作った「写真1枚＋白い帯に赤い明朝1行」の形は取りちがえ。こちらが正しい。

python3 catmeme/make_thumb_king.py        → thumbs/news_07_thumb_k.png, news_08_thumb_k.png（写真は仮：届いたら差し替える）
"""
import os
import sys

import make_thumb_long_ref as T

R, BK = T.RED, T.BLACK
_bg0 = T.bg_path
T.bg_path = lambda n: n if os.path.exists(n) else _bg0(n)   # 背景は、名前（backgrounds の中の絵）でも写真のファイルのパスでもよい
BIG, WIDE, SURC, PANIC, CRY = "stare_big_eyes_tabby_kitten", "stare_tabby_wide_eyes_cat", "surprise_big_pupils_cat", "confused_i_dont_know_cat", "sad_banana_cat_cry"


def king(out, left_bg, right_bg, left_cat, right_cat, tag, line1, line2, split=620, size=118, lh=330, rh=300, lx=300, rx=1100, rflip=True):
    """焼肉きんぐ型のサムネを1枚作る。line1・line2 は [(文字, 色)] の並び（長いと自動で小さくなる）"""
    T.type_a(out, left_bg, right_bg, (left_cat, 0.6, lx, 410, lh, False), [(right_cat, 0.6, rx, 410, rh, rflip)], tag, line1, line2, split=split, size=size)


def photo(d, name, fallback):
    """届いた写真があればそれを、なければ仮の絵を使う"""
    for ext in (".jpg", ".png"):
        f = os.path.join(T.HERE, "backgrounds", "news", d, name + ext)
        if os.path.exists(f):
            return f
    return fallback


if __name__ == "__main__":
    only = sys.argv[1:]
    if not only or "07" in only:   # コメ：左＝コメ売り場、右＝田んぼか倉庫の米袋（写真が届いたら thumb_left / thumb_right の名前で置く）
        king("news_07_thumb_k.png", photo("07_kome", "thumb_left", "bg16_food_aisle"), photo("07_kome", "thumb_right", "bg63_hokkaido_field"), BIG, CRY,
             "過去最高から1年", [("コメが1年で", BK), ("4割安", R)], [("243万トン", R), ("余った理由", BK)])
    if "07abc" in only:   # 12/31 ユーザー指定「サムネを3案」：写真の組み合わせと言葉を変えた3通り（どれも焼肉きんぐ型）
        P7 = lambda n: os.path.join(T.HERE, "backgrounds", "news", "07_kome", n)
        king("news_07_thumb_a.png", P7("thumb_left.jpg"), P7("thumb_right.jpg"), BIG, CRY,
             "過去最高から1年", [("コメが1年で", BK), ("4割安", R)], [("243万トン", R), ("余った理由", BK)])
        king("news_07_thumb_b.png", P7("tana.jpg"), P7("souko.jpg"), "despair_dramatic_kitten", PANIC,
             "令和の米騒動から2年", [("足りなかった", R), ("コメが", BK)], [("243万トン", R), ("余った末路", BK)], rh=330)
        king("news_07_thumb_c.png", P7("fukuro.jpg"), P7("thumb_right.jpg"), SURC, CRY,
             "2026年のコメ", [("5キロ", BK), ("4416円", R), ("が", BK)], [("1年で", BK), ("2704円", R), ("に", BK)], lh=340)
    if not only or "08" in only:   # 消費税：左＝スーパーのレジ、右＝外食の店（牛丼など）
        king("news_08_thumb_k.png", photo("08_shohizei", "thumb_left", "bg16_food_aisle"), photo("08_shohizei", "thumb_right", "bg47_ramen_shop"), BIG, SURC,
             "2027年4月から", [("食料品の消費税が", BK), ("1%", R)], [("でも外食は", BK), ("10%", R), ("のまま", BK)], rh=330)


# ===================== 焼肉きんぐ型＋セリフ・名札・国旗・エフェクト（12/31 ユーザー指定） =====================
# 参考のサムネ18枚（ユーザー提供）の共通点：
#   ・猫は2匹。左右に大きく。それぞれに白い名札（だれか）。国旗を角に
#   ・セリフが2〜3個。赤い字に白ふち＝いちばん言いたいこと／黄色い字に黒ふち＝相手の答え／白い字に黒ふち＝ふつうの説明
#   ・セリフは「言い分 → ツッコミ（または答え）」の2つで、話のおかしさが分かる
#   ・左上に小さく場所や時。物の写真や丸い記号などの小物
# これを、焼肉きんぐ型（上に写真2枚・左下に小見出し・下の黄色い帯に2行）に重ねる。帯の2行＋セリフ2つで、動画の大筋が伝わるようにする。
def _txt(text, size, fill, edge, sw=None, rot=0, edge2=None):
    """ふちつきの字（何行でも）。edge2 があれば、外側にもう1つふち（赤い字に白ふち＋黒ふち）"""
    from PIL import Image, ImageDraw
    import parts as P
    f = P.font("black", size)
    sw = sw or max(7, size // 7)
    o = sw + (6 if edge2 else 0)
    lines = text.split("\n")
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    w = int(max(d0.textlength(x, font=f) for x in lines)) + 2 * o + 16
    lh = int(size * 1.16)
    im = Image.new("RGBA", (w, lh * len(lines) + 2 * o + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, x in enumerate(lines):
        tx = (w - d0.textlength(x, font=f)) / 2
        if edge2:
            d.text((tx, o + k * lh), x, font=f, fill=edge2, stroke_width=o, stroke_fill=edge2)
        d.text((tx, o + k * lh), x, font=f, fill=fill, stroke_width=sw, stroke_fill=edge)
    return im.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else im


RED2, YEL, WH, BLK, BRN = (232, 28, 36), (255, 228, 0), (255, 255, 255), (0, 0, 0), (60, 30, 0)


def say(img, text, x, y, kind="red", size=62, rot=0, anchor="c"):
    """セリフ。kind：red＝赤に白ふち（いちばん言いたいこと）／yellow＝黄色に黒ふち（答え・ツッコミ）／white＝白に黒ふち（説明）"""
    t = {"red": lambda: _txt(text, size, RED2, WH, rot=rot, edge2=BLK), "yellow": lambda: _txt(text, size, YEL, BRN, rot=rot), "white": lambda: _txt(text, size, WH, BLK, rot=rot)}[kind]()
    x = x - t.width // 2 if anchor == "c" else (x - t.width if anchor == "r" else x)
    img.alpha_composite(t, (int(x), int(y)))


def tagbox(img, text, x, y, size=40, anchor="l", fill=WH, col=BLK):
    """名札（白い札に黒い字）"""
    from PIL import Image, ImageDraw
    import parts as P
    f = P.font("black", size)
    tw = int(ImageDraw.Draw(Image.new("RGBA", (8, 8))).textlength(text, font=f))
    box = Image.new("RGBA", (tw + 30, size + 22), fill + (255,))
    d = ImageDraw.Draw(box)
    d.rectangle((0, 0, box.width - 1, box.height - 1), outline=BLK + (255,), width=4)
    d.text((15, 6), text, font=f, fill=col + (255,))
    x = x - box.width if anchor == "r" else (x - box.width // 2 if anchor == "c" else x)
    img.alpha_composite(box, (int(x), int(y)))


def king2(out, left_bg, right_bg, left_cat, right_cat, tag, line1, line2, deco, split=620, size=112, lh=330, rh=310, lx=175, rx=1120, lflip=False, rflip=True, tag_w=640, lcx=0.5):
    """焼肉きんぐ型の土台（type_a と同じ並び）を自分で組んで、deco(img) でセリフ・名札・国旗・エフェクトを足す"""
    from PIL import Image, ImageDraw
    W, H, top_h = T.W, T.H, 410
    img = Image.new("RGBA", (W, H), T.WHITE)
    img.alpha_composite(T.fill_photo(left_bg, split, top_h, cx=lcx), (0, 0))
    img.alpha_composite(T.fill_photo(right_bg, W - split - 4, top_h), (split + 4, 0))
    T.put_cat(img, left_cat, 0.6, lx, top_h, lh, lflip)
    T.put_cat(img, right_cat, 0.6, rx, top_h, rh, rflip)
    t = T.runs([(tag, (T.RED, T.WHITE))], 50, 2, tag_w)   # 小見出しの札（焼肉きんぐ型）。長い時は tag_w で字を小さくして、左の名札の場所をあける
    box = Image.new("RGBA", (t.width + 50, t.height + 34), T.WHITE + (255,))
    ImageDraw.Draw(box).rectangle((0, 0, box.width - 1, box.height - 1), outline=T.BLACK, width=5)
    box.alpha_composite(t, (25, 17))
    box = box.rotate(2, expand=True, resample=Image.BICUBIC)
    deco(img, 14 + box.width + 10)   # 2つ目の引数＝小見出しの札の右はし（左の猫の名札は、そこから右に置く）
    img.alpha_composite(box, (14, top_h - box.height + 40))
    ImageDraw.Draw(img).rectangle((0, top_h + 18, W, H), fill=(255, 245, 60, 255), outline=T.BLACK, width=6)
    l1, l2 = T.runs(line1, size, 8, W - 40), T.runs(line2, size, 8, W - 40)
    img.alpha_composite(l1, ((W - l1.width) // 2, top_h + 40))
    img.alpha_composite(l2, ((W - l2.width) // 2, top_h + 50 + l1.height))
    T.save(img, out)


def kome3():
    """コメのサムネ 3案（12/31）。帯の2行＋猫のセリフ2つで、動画の大筋（足りない→高い→余る→安い→農家が困る）を伝える"""
    import kaisetsu as N
    from make_thumb_news06_jd import burst
    from PIL import Image
    P7 = lambda n: os.path.join(T.HERE, "backgrounds", "news", "07_kome", n)
    JP = N.flag("jp", 110)

    def flagbox(img, x, y):
        b = Image.new("RGBA", (JP.width + 16, JP.height + 10), (255, 255, 255, 255))
        b.alpha_composite(JP, (8, 5))
        img.alpha_composite(b, (x, y))

    def place(img, text, x, y=8):
        img.alpha_composite(_txt(text, 30, WH, BLK, sw=5), (x, y))

    # 案1「足りない → 余る」：2024年の からの棚 と、2026年の 山積みの倉庫
    def d1(img, hx):
        place(img, "2024年の夏・スーパー", 8); place(img, "2026年・倉庫", 632)
        flagbox(img, 1280 - JP.width - 24, 8)
        say(img, "コメが\nない！！", 455, 55, "red", 84, rot=4)
        say(img, "売れないのに\nどんどん届く！", 800, 95, "yellow", 50, rot=-3)
        b = burst("2年後", 250, 130, rot=-8); img.alpha_composite(b, (622 - b.width // 2, 235))
        tagbox(img, "お客さん", hx, 356); tagbox(img, "お店", 1272, 356, anchor="r")
    king2("news_07_thumb_n1.png", P7("tana.jpg"), P7("souko.jpg"), "despair_dramatic_kitten", PANIC, "米騒動から2年",
          [("足りなかった", R), ("コメが", BK)], [("243万トン", R), ("余った理由", BK)], d1, lx=150, lh=340, rx=1130, rh=330)

    # 案2「高い → 安い」：過去最高の値段と、1年後の値段
    def d2(img, hx):
        place(img, "2026年1月・スーパー", 8); place(img, "2026年12月・スーパー", 632)
        flagbox(img, 1280 - JP.width - 24, 8)
        say(img, "5キロ\n4416円！？", 448, 45, "red", 56, rot=4)
        say(img, "今は\n2704円です", 818, 70, "yellow", 58, rot=-3)
        b = burst("過去最高", 250, 125, rot=-8); img.alpha_composite(b, (350, 205))
        b = burst("4割安", 240, 125, rot=8); img.alpha_composite(b, (650, 225))
        tagbox(img, "お客さん", hx, 356); tagbox(img, "お店", 1272, 356, anchor="r")
    king2("news_07_thumb_n2.png", P7("fukuro.jpg"), P7("thumb_left.jpg"), SURC, "call_customer_service_cat", "過去最高から1年",
          [("コメが1年で", BK), ("4割安", R)], [("倉庫に", BK), ("243万トン", R), ("余った", BK)], d2, lx=160, lh=340, rx=1140, rh=330)

    # 案3「安くなって喜ぶ人 と 困る農家」
    def d3(img, hx):
        place(img, "2026年・スーパー", 8); place(img, "2026年・田んぼ", 632)
        flagbox(img, 1280 - JP.width - 24, 8)
        say(img, "やっと\n安くなった！", 460, 50, "yellow", 54, rot=4)
        say(img, "こっちは\n4割減だ！！", 810, 80, "red", 64, rot=-3)
        b = burst("2704円", 240, 125, rot=-6); img.alpha_composite(b, (360, 215))
        tagbox(img, "お客さん", 612, 356, anchor="r"); tagbox(img, "農家", 1272, 356, anchor="r")
    # 12/31 ユーザー指定：小見出しは「令和米騒動から2年」
    king2("news_07_thumb_n3.png", P7("thumb_left.jpg"), P7("thumb_right.jpg"), "excited_hodomoe_city_cat", CRY, "令和米騒動から2年",
          [("コメが1年で", BK), ("4割安", R)], [("農家の受け取りも", BK), ("4割減", R)], d3, lx=160, lh=340, rx=1140, rh=320, tag_w=350)



def shohizei3():
    """消費税のサムネ 3案（12/31）。焼肉きんぐ型＋セリフ・名札・国旗。帯の2行＋猫のセリフ2つで大筋を伝える"""
    import kaisetsu as N
    from make_thumb_news06_jd import burst
    from PIL import Image
    P8 = lambda n: os.path.join(T.HERE, "backgrounds", "news", "08_shohizei", n)
    JP = N.flag("jp", 110)

    def flagbox(img, x, y):
        b = Image.new("RGBA", (JP.width + 16, JP.height + 10), (255, 255, 255, 255))
        b.alpha_composite(JP, (8, 5))
        img.alpha_composite(b, (x, y))

    def place(img, text, x, y=8):
        img.alpha_composite(_txt(text, 30, WH, BLK, sw=5), (x, y))

    # 案1「食料品は1%、外食は10%のまま」
    def d1(img, hx):
        place(img, "2027年4月・スーパー", 8); place(img, "2027年4月・外食の店", 632)
        flagbox(img, 1280 - JP.width - 24, 8)
        say(img, "食料品が\n1%に！", 462, 55, "yellow", 68, rot=4)
        say(img, "うちは\n10%のまま！？", 800, 75, "red", 56, rot=-3)
        b = burst("差は9%", 250, 125, rot=-8); img.alpha_composite(b, (622 - b.width // 2, 235))
        tagbox(img, "お客さん", hx, 356); tagbox(img, "外食の店", 1272, 356, anchor="r")
    king2("news_08_thumb_n1.png", P8("thumb_left.jpg"), P8("thumb_right.jpg"), "excited_hodomoe_city_cat", "confused_i_dont_know_cat", "2027年4月から",
          [("食料品の消費税が", BK), ("1%", R)], [("でも外食は", BK), ("10%", R), ("のまま", BK)], d1, lx=160, lh=340, rx=1140, rh=330)

    # 案2「線引きがややこしい」：本みりんは10%、みりん風は1%
    def d2(img, hx):
        place(img, "2027年4月・スーパー", 632)
        flagbox(img, 1280 - JP.width - 24, 8)
        say(img, "本みりんは10%！？", 310, 2, "red", 50)   # びんのラベル（本みりん・みりん風調味料）が読めるように、セリフは上、猫は下のまん中
        say(img, "みりん風は\n1%です", 800, 75, "yellow", 60, rot=-3)
        b = burst("水道の水も10%", 300, 120, rot=6); img.alpha_composite(b, (640, 240))
        tagbox(img, "お客さん", hx, 356); tagbox(img, "お店", 1272, 356, anchor="r")
    king2("news_08_thumb_n2.png", P8("mirin.jpg"), P8("thumb_left.jpg"), SURC, "call_customer_service_cat", "2027年4月から",
          [("消費税", BK), ("1%", R), ("と", BK), ("10%", R), ("の", BK)], [("線引きが", BK), ("ややこしすぎる", R)], d2, lx=312, lh=215, rx=1140, rh=330)

    # 案3「公約はゼロ、結果は1%」：国とお客さん
    def d3(img, hx):
        place(img, "2027年4月・スーパー", 8); place(img, "2026年・国", 632)
        flagbox(img, 1280 - JP.width - 24, 8)
        say(img, "ゼロじゃ\nないの！？", 452, 55, "red", 58, rot=4)
        say(img, "レジが\n間に合いません", 818, 90, "yellow", 48, rot=-3)
        b = burst("2年だけ", 250, 125, rot=-8); img.alpha_composite(b, (622 - b.width // 2, 235))
        tagbox(img, "お客さん", hx, 356); tagbox(img, "国", 1272, 356, anchor="r")
    king2("news_08_thumb_n3.png", P8("thumb_left.jpg"), os.path.join(T.HERE, "backgrounds", "25_world", "bg115_japan_diet.png"), SURC, "work_typing_cat", "2027年4月から",
          [("公約は", BK), ("ゼロ", R), ("、結果は", BK), ("1%", R)], [("外食だけ", BK), ("10%", R), ("のまま", BK)], d3, lx=160, lh=340, rx=1140, rh=330)


def baken3():
    """外れ馬券の裁判のサムネ 3案（1/2）。焼肉きんぐ型＋セリフ・名札・国旗。
    1/2 ユーザー提供の参考（伸びたサムネのどこを真似るか）：見た目ではなく「だれの、どんな感情が動くか」から決める。数字は「前→後」で見せる。常識と現実のずれを見せる。
    案1＝理不尽（勝ったのに税金のほうが多い）／案2＝自分ごと（おれの外れ馬券は？）／案3＝数字の前→後（5.7億円→5200万円）"""
    import glob
    import kaisetsu as N
    from make_thumb_news06_jd import burst
    from news_04_kura import COUNT, GLAD, GLARE, OLD, PANIC, WAIL
    from PIL import Image
    B = lambda n: photo("09_baken", {"bg23_hacker_room": "thumb_pc", "bg25_office_desk": "thumb_zeimu", "bg13_izakaya": "thumb_izakaya", "bg105_courtroom": "thumb_court"}[n],
                        glob.glob(os.path.join(T.HERE, "backgrounds", "*", n + ".png"))[0])
    JP = N.flag("jp", 110)

    def flagbox(img, x, y):
        b = Image.new("RGBA", (JP.width + 16, JP.height + 10), (255, 255, 255, 255))
        b.alpha_composite(JP, (8, 5))
        img.alpha_composite(b, (x, y))

    def place(img, text, x, y=8):
        img.alpha_composite(_txt(text, 30, WH, BLK, sw=5), (x, y))

    # 案1 理不尽：「勝ったのに、税金のほうが多い」
    def d1(img, hx):
        place(img, "3年間のもうけ", 8); place(img, "国税の計算", 632)
        flagbox(img, 1280 - JP.width - 24, 8)
        say(img, "もうけは\n1.4億円！", 250, 45, "yellow", 62, rot=-4)   # 1/2 左は競馬の写真。走る馬（右）が見えるように、セリフは左上、猫は左下   # 猫は「競馬ファン」（見ている側）。裁判の男性本人は猫にしない
        say(img, "税金は\n5.7億円です", 812, 80, "red", 56, rot=-3)
        b = burst("勝ったのに？", 270, 125, rot=-8); img.alpha_composite(b, (622 - b.width // 2, 240))
        tagbox(img, "競馬ファン", hx, 356); tagbox(img, "国税", 1272, 356, anchor="r")
    RACE = os.path.join(T.HERE, "backgrounds", "jidaraku", "22_keiba", "t_bg_race.png")   # 1/2 ユーザー指定「A案で左側の写真を競馬の写真に」→ 自堕落#22（競馬）でもらった競馬の絵
    king2("news_09_thumb_n1.png", RACE, B("bg25_office_desk"), GLAD, COUNT, "実際にあった裁判",
          [("馬券で", BK), ("1.4億円", R), ("勝ったら", BK)], [("税金が", BK), ("5.7億円", R), ("きた", BK)], d1, lx=130, lh=250, rx=1140, rh=320, lcx=0.95)

    # 案2 自分ごと：「おれの外れ馬券は経費になる？」
    def d2(img, hx):
        place(img, "競馬ファンの疑問", 8); place(img, "国税の答え", 632)
        flagbox(img, 1280 - JP.width - 24, 8)
        say(img, "外れ馬券は\n経費だろ！？", 450, 60, "red", 56, rot=4)
        say(img, "なりません", 800, 70, "yellow", 62, rot=-3)
        b = burst("でも最高裁は…", 300, 120, rot=6); img.alpha_composite(b, (622 - b.width // 2, 245))
        tagbox(img, "競馬ファン", hx, 356); tagbox(img, "国税", 1272, 356, anchor="r")
    king2("news_09_thumb_n2.png", B("bg13_izakaya"), B("bg25_office_desk"), PANIC, GLARE, "馬券を買う人は注意",
          [("外れ馬券", R), ("は経費か？", BK)], [("最高裁", R), ("まで争った結果", BK)], d2, lx=160, lh=330, rx=1150, rh=285)

    # 案3 数字の前→後：「5.7億円 → 5200万円」
    def d3(img, hx):
        place(img, "国税の計算", 8); place(img, "2015年・最高裁", 632)
        flagbox(img, 1280 - JP.width - 24, 8)
        say(img, "外れ馬券は\n経費じゃない", 452, 60, "red", 52, rot=4)
        say(img, "この買い方なら\n経費です", 812, 85, "yellow", 52, rot=-3)
        b = burst("10分の1以下", 280, 125, rot=-8); img.alpha_composite(b, (622 - b.width // 2, 240))
        tagbox(img, "国税", hx, 356); tagbox(img, "裁判所", 1272, 356, anchor="r")
    king2("news_09_thumb_n3.png", B("bg25_office_desk"), B("bg105_courtroom"), COUNT, OLD, "外れ馬券の裁判",
          [("税金", BK), ("5.7億円", R), ("が", BK)], [("裁判で", BK), ("5200万円", R), ("に", BK)], d3, lx=160, lh=330, rx=1140, rh=320)


if __name__ == "__main__" and "09n" in sys.argv[1:]:
    baken3()
if __name__ == "__main__" and "07n" in sys.argv[1:]:
    kome3()
if __name__ == "__main__" and "08n" in sys.argv[1:]:
    shohizei3()
