"""ニュース解説 #4（くら寿司のちいかわコラボ中止）・#5（マクドナルドの60秒）・#6（たまごっち）のサムネ 各2案（12/27）。形は #2・#3（make_thumb_news0203.py）と同じ。

python3 catmeme/make_thumb_news0406.py [04 05 06] → thumbs/news_04_thumb_1〜2.png など（番号を書くと、その回だけ）
「ちいかわ」など作品の絵は入れない（名前だけ）。
"""
import sys

from make_thumb_news0203 import one


def main():
    only = sys.argv[1:]
    if not only or "04" in only:
        import news_04_kura as K4
        one("news_04_thumb_1", K4.MEET, [(K4.AWK, 800, 400, False), (K4.PANIC, 760, 1480, False)], "日本・2026年", (("景品が配る前から売られてます", "r"), ("うちの従業員でした", "l"), "犯人は中かよ！！"), ("担当", "回転ずし"), "jp")
        one("news_04_thumb_2", K4.SUSHI, [(K4.HAPPY, 720, 420, False), (K4.CALL, 800, 1480, False)], "日本・2026年", (("ちいかわの景品ください", "l"), ("コラボは中止になりました", "r"), "16日で中止かよ！！"), ("お客さん", "お店"), "jp")
    if not only or "05" in only:
        import news_05_mac60 as K5
        one("news_05_thumb_1", K5.DINER, [(K5.HAPPY, 720, 420, False), (K5.COOK, 820, 1480, False)], "日本・2013年", (("60秒で出なければ無料！", "l"), ("ポテト、塩抜きで", "l"), "先に言えーー！！"), ("お客さん", "お店"), "jp")
        one("news_05_thumb_2", K5.MEET, [(K5.AWK, 800, 400, False), (K5.PANIC, 760, 1480, False)], "日本・2013年", (("60秒で出せば客がふえます", "r"), ("売上は17%へりました", "l"), "へってるじゃねえか！！"), ("担当", "バーガー会社"), "jp")
    if not only or "06" in only:
        import news_06_tamagotchi as K6
        one("news_06_thumb_1", K6.MEET, [(K6.AWK, 800, 400, False), (K6.PANIC, 760, 1480, False)], "日本・1990年代", (("たまごっちが売れすぎです", "r"), ("作りまくったら余りました", "l"), "60億円の損かよ！！"), ("担当", "おもちゃ会社"), "jp")
        one("news_06_thumb_2", K6.TOY, [(K6.HAPPY, 720, 420, False), (K6.YELL, 760, 1480, False)], "日本・1990年代", (("どこにも売ってない！", "l"), ("1年後、山ほど余ってる", "l"), "どっちだよ！！"), ("お客さん", "友だち"), "jp")


if __name__ == "__main__":
    main()
