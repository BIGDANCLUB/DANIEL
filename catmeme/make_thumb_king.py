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
