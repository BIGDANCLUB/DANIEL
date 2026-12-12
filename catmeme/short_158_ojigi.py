"""ショート158：日本vs世界　お辞儀の角度ごとの反応（world_short.py・段階でくらべる型・11/29 ユーザー指定：日本人の特徴と世界との差・ネタ全振り）。59.9秒。

python3 catmeme/short_158_ojigi.py → out/short_158_ojigi.mp4
- 11/28 自分のチャンネル分析：伸びるのは「全員に自分の数字がある」×「札が時間・気温などの段階」
- 11/28 伸びた動画の字幕の書き方に合わせる＝短い言い切りと具体的な行動の対比、段階が進むほど極端、最後は札をひねって（失神）とスマホ猫と踊る猫
- 11/28 ユーザー指定：コメントを増やすため、字幕は極端かつ具体的でウケ狙い（iPhone18ProMAX のように）
- 11/29 ユーザー修正：180° ストレッチいいね／土下座 上司の得意技・コンタクト探してる？／ハグ Hi（筆記体）・セクハラ逮捕／ハグ以外は日本→世界の順
- 右＝世界、左＝日本。ネタ全振り。※よくあるイメージです（国や人によって違います）
- Wd.vs_rows（少し前の形・左に移っても右の字幕は残す・右の字幕は赤）。どの地域・国・人もけなさない
"""
import os

import world_short as Wd

ST = 'bg05_meeting'


def cuts():
    # (札, 右の猫, 右の字幕, 左の猫, 左の字幕)
    rows = [
        ('5°', 'stare_interviewer_cat', '首\nこった？', 'work_typing_cat', '会釈\n1日300回', None, None, "J"),
        ('15°', 'wave_waving_cat', 'Hi', 'peek_what_happen_cat', 'エレベーターが\n閉まるまで\n会釈', None, None, "J"),
        ('30°', 'huh_huh_cat', '腰\n痛い？', 'call_customer_service_cat', '電話しながら\nお辞儀', None, None, "J"),
        ('45°', 'eat_chips_cat', '何か\n落とした？', 'stare_standing_marmot', '取引先の車が\n見えなく\nなるまで', None, None, "J"),
        ('60°', 'dance_edm_cat', 'ヨガ教室？', 'read_book_orange_kitten', '新人研修で\n分度器を使う', None, None, "J"),
        ('90°', 'scream_standing_marmot', '救急車を\n呼ぶ', 'sad_black_dog', '謝罪会見\nフルコース', None, None, "J"),
        ('180°', 'surprise_big_pupils_cat', 'ストレッチ\nいいね', 'punch_boxing_white_cat', '新入社員が\n張り切りすぎ', None, None, "J"),
        ('土下座', 'confused_i_dont_know_cat', 'コンタクト\n探してる？', 'despair_dramatic_kitten', '上司の\n得意技', None, None, "J"),
        ('ハグ', 'rizz_cat_rizz', '{fancyc}Hi', 'dance_filmed_by_gray_cat', 'セクハラ\n逮捕'),
    ]
    return Wd.vs_rows(ST, rows, heads=('日本', '世界'))


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}日本vs世界", 96, Wd.BLACK, 95), ("{y}お辞儀の角度ごとの反応", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_158_ojigi.mp4"), os.path.join(Wd.HERE, "out", "short_158_ojigi_preview"))
