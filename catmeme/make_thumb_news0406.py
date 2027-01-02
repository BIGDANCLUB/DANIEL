"""ニュース解説 #4（くら寿司のちいかわコラボ中止）・#5（マクドナルドの60秒）・#6（たまごっち）のサムネ 各2案（12/27）。#4 は写真を背景にした3案（12/28）。形は #2・#3（make_thumb_news0203.py）と同じ。

python3 catmeme/make_thumb_news0406.py [04 05 06] → thumbs/news_04_thumb_1〜2.png など（番号を書くと、その回だけ）
「ちいかわ」など作品の絵は入れない（名前だけ）。
"""
import os
import sys

from make_thumb_news0203 import one


def main():
    only = sys.argv[1:]
    if not only or "04" in only:
        # 12/28 ユーザー指定「くら寿司 サムネ3案」：もらった写真（看板・寿司皿・店内の提灯）を背景に使う。ちいかわの絵が入った写真は使わない（名前の字だけ）
        import news_04_kura as K4
        B4 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backgrounds", "news", "04_kura")
        one("news_04_thumb_1", os.path.join(B4, "thumb_sign.png"), [(K4.AWK, 760, 360, False), (K4.PANIC, 720, 1560, False)], "日本・2026年", (("景品が配る前から売られてます", "r"), ("うちの従業員でした", "l"), "犯人は中かよ！！"),
            ("担当", "くら寿司"))
        one("news_04_thumb_2", os.path.join(B4, "thumb_sushi.png"), [(K4.EXC, 700, 400, False), (K4.CALL, 780, 1500, False)], "日本・2026年", (("ちいかわの景品ください", "l"), ("コラボは中止になりました", "r"), "16日で中止かよ！！"),
            ("お客さん", "お店"))
        one("news_04_thumb_3", os.path.join(B4, "thumb_store.png"), [(K4.COUNT, 700, 380, False), (K4.GRUMP, 700, 1540, False)], "日本・2026年", (("ちいかわコラボを中止した結果", "l"), ("損失は4億5400万円です", "l"), "高すぎるだろ！！"),
            ("担当", "くら寿司"))
        # 12/28 ユーザー決定：案1（「犯人は中かよ！！」）をもとに、背景は案3（店内の提灯）、損害額も書く → news_04_thumb_final.png
        import make_thumb_news0203 as T23
        im, _ = T23.base(os.path.join(B4, "thumb_store.png"), [(K4.AWK, 760, 360, False), (K4.PANIC, 720, 1560, False)])
        T23.T1.where(im, "日本・2026年")
        # 12/28 ユーザー指定「ちいかわコラボの文言入れて」→ 左上に赤い札「ちいかわコラボ中止」（白い字）。上のセリフは札にかからない大きさに
        from PIL import Image, ImageDraw
        t = T23.M.S.text_img("ちいかわコラボ中止", 50, fill=T23.WHITE, stroke=0)
        tag = Image.new("RGBA", (t.width + 36, t.height + 22), (222, 30, 30, 255))
        ImageDraw.Draw(tag).rectangle((0, 0, tag.width - 1, tag.height - 1), outline=T23.BLACK + (255,), width=5)
        tag.alpha_composite(t, (18, 11))
        im.alpha_composite(tag, (14, 50))
        T23.say(im, "景品が配る前から売られてます", 54, T23.WHITE, T23.BLACK, (T23.W - 14, 56), anchor="r", max_w=T23.W - tag.width - 40)
        T23.say(im, "うちの従業員でした", 66, T23.YELLOW, T23.BROWN, (16, 150), anchor="l")
        T23.say(im, "犯人は中かよ！！", 118, T23.RED, T23.WHITE, (T23.W // 2, 440), max_w=T23.W - 20)
        T23.say(im, "損害 4億5400万円", 74, T23.YELLOW, T23.BLACK, (T23.W // 2, 606), max_w=700)
        T23.T1.role(im, "担当", 130); T23.T1.role(im, "くら寿司", 1110)
        im.convert("RGB").save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "thumbs", "news_04_thumb_final.png"))
    if not only or "05" in only:
        import news_05_mac60 as K5
        one("news_05_thumb_1", K5.DINER, [(K5.EXC, 720, 420, False), (K5.COOK, 820, 1480, False)], "日本・2013年", (("60秒で出なければ無料！", "l"), ("ポテト、塩抜きで", "l"), "先に言えーー！！"), ("お客さん", "お店"), "jp")
        one("news_05_thumb_2", K5.MEET, [(K5.AWK, 800, 400, False), (K5.PANIC, 760, 1480, False)], "日本・2013年", (("60秒で出せば客がふえます", "r"), ("売上は17%へりました", "l"), "へってるじゃねえか！！"), ("担当", "バーガー会社"), "jp")
        # 12/28 ユーザー指定「最初の30秒とサムネに力を入れる・どの会社かを絵で見せる」→ 案1（先に言えーー！！）をもとに、背景は青空の看板、まん中に当時の告知の絵、下にポテト → news_05_thumb_final.png
        import make_thumb_news0203 as T23
        from PIL import Image
        B5 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backgrounds", "news", "05_mac60")
        if os.path.exists(os.path.join(B5, "bg_sign.png")):
            im, _ = T23.base(os.path.join(B5, "bg_sign.png"), [(K5.EXC, 700, 330, False), (K5.COOK, 800, 1570, False)])
            T23.T1.where(im, "日本・2013年")
            web = Image.open(os.path.join(B5, "web_red.jpg")).convert("RGBA")
            web = web.resize((370, int(web.height * 370 / web.width)), Image.LANCZOS)
            fr = Image.new("RGBA", (web.width + 12, web.height + 12), (255, 255, 255, 255)); fr.paste(web, (6, 6))
            im.alpha_composite(fr, (T23.W // 2 - fr.width // 2, 192))
            T23.say(im, "60秒で出なければ無料！", 62, T23.WHITE, T23.BLACK, (16, 44), anchor="l")
            T23.say(im, "ポテト、塩抜きで", 66, T23.YELLOW, T23.BROWN, (16, 124), anchor="l")
            T23.say(im, "先に言えーー！！", 118, T23.RED, T23.WHITE, (T23.W // 2, 452), max_w=T23.W - 20)
            fries = Image.open(os.path.join(B5, "fries_cut.png")).convert("RGBA")
            fries = fries.resize((150, int(fries.height * 150 / fries.width)), Image.LANCZOS)
            im.alpha_composite(fries, (T23.W // 2 - 75, 720 - fries.height - 4))
            T23.T1.role(im, "お客さん", 130); T23.T1.role(im, "お店", 1110)
            im.convert("RGB").save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "thumbs", "news_05_thumb_final.png"))
    if not only or "06" in only:
        import news_06_tamagotchi as K6
        one("news_06_thumb_1", K6.MEET, [(K6.AWK, 800, 400, False), (K6.PANIC, 760, 1480, False)], "日本・1990年代", (("たまごっちが売れすぎです", "r"), ("作りまくったら余りました", "l"), "60億円の損かよ！！"), ("担当", "おもちゃ会社"), "jp")
        one("news_06_thumb_2", K6.TOY, [(K6.EXC, 720, 420, False), (K6.YELL, 760, 1480, False)], "日本・1990年代", (("どこにも売ってない！", "l"), ("1年後、山ほど余ってる", "l"), "どっちだよ！！"), ("お客さん", "友だち"), "jp")

        # 12/29 ユーザー指定「最初の30秒とサムネに力を入れる・どの作品かを絵で見せる」→ 案1（60億円の損かよ！！）をもとに、水色のしまの背景、まん中にたまごっちの絵、下に本物のたまごっち → news_06_thumb_final.png
        import make_thumb_news0203 as T23
        from PIL import Image
        B6 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backgrounds", "news", "06_tamagotchi")
        if os.path.exists(os.path.join(B6, "key.jpg")):
            im, _ = T23.base(os.path.join(B6, "bg_blue.png"), [(K6.AWK, 760, 350, False), (K6.PANIC, 720, 1570, False)])
            T23.T1.where(im, "日本・1990年代")
            key = Image.open(os.path.join(B6, "key.jpg")).convert("RGBA")
            key = key.resize((430, int(key.height * 430 / key.width)), Image.LANCZOS)
            fr = Image.new("RGBA", (key.width + 12, key.height + 12), (255, 255, 255, 255)); fr.paste(key, (6, 6))
            im.alpha_composite(fr, (T23.W // 2 - fr.width // 2, 214))
            T23.say(im, "たまごっちが売れすぎです", 60, T23.WHITE, T23.BLACK, (T23.W - 16, 46), anchor="r")
            T23.say(im, "作りまくったら余りました", 66, T23.YELLOW, T23.BROWN, (16, 126), anchor="l")
            T23.say(im, "60億円の損かよ！！", 118, T23.RED, T23.WHITE, (T23.W // 2, 452), max_w=T23.W - 20)
            tama = Image.open(os.path.join(B6, "tama_cut.png")).convert("RGBA")
            tama = tama.resize((150, int(tama.height * 150 / tama.width)), Image.LANCZOS)
            im.alpha_composite(tama, (T23.W // 2 - 75, 720 - tama.height - 4))
            T23.T1.role(im, "担当", 130); T23.T1.role(im, "バンダイ", 1110)
            im.convert("RGB").save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "thumbs", "news_06_thumb_final.png"))


if __name__ == "__main__":
    main()
