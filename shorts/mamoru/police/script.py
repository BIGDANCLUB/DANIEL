"""MM-003「ニセ警察のビデオ通話詐欺」の台本。声は四国めたん あまあま（話者0）。
性的な被害の場面は描かない。言葉は直接的でない言い回しだけ（「身体検査」と称して撮影）。概要欄では触れない。
text の「/」は字幕の切れ目。red=True は赤い字幕。"""

LINES = [
    dict(scene="s01_open", text="知らない番号から/「警察です。/あなたの口座が/犯罪に/使われています」"),
    dict(scene="s02_video", text="LINEの/ビデオ通話に/切りかえると、/制服の警察官と/逮捕状が/映った"),
    dict(scene="s03_case", text="今年1月、/三重県の/20代の女性が、/警察官を名乗る男から/30万円を/だまし取られたとされる", red=True),
    dict(scene="s04_after", text="振り込んだあと、/男は/「これは詐欺です」と/電話してきた。/さらに/「身体検査」と称して/撮影した/疑いもある"),
    dict(scene="s04b_arrest", text="11月、/海外を拠点にした/詐欺グループの/男2人が/再逮捕された"),
    dict(scene="s05_rewind", text="", rewind=1.8),
    dict(scene="s06_why", text="「警察です」と/言われると、/だれでも/あわててしまう"),
    dict(scene="s07_video", text="本物の警察は、/ビデオ通話で/警察手帳や/逮捕状を/見せない"),
    dict(scene="s07b_line", text="LINEに/誘導されたら、/その時点で/詐欺"),
    dict(scene="s07c_check", text="警察が/ビデオ通話で/「身体検査」を/することも/ぜったいにない"),
    dict(scene="s08_money", text="警察が/お金を/振り込ませることは/ぜったいにない"),
    dict(scene="s08b_secret", text="「だれにも言うな」は/詐欺の合図。/すぐ/家族に話す"),
    dict(scene="s09_hangup", text="あやしいと/思ったら、/すぐに/電話を切る"),
    dict(scene="s09b_call", text="自分で調べた/警察署の番号か、/「#9110」に/かけ直す", kana=None),
    dict(scene="s10_number", text="「+」から始まる/知らない番号には/出ない"),
    dict(scene="s10b_bank", text="振り込んでしまったら、/すぐ/銀行と/警察に/連絡する"),
    dict(scene="s11_police", text="だまされても、/はずかしくない。/早く相談するほど、/取り戻せることも/ある"),
    dict(scene="s12_face", text="本物の警察は、/画面の向こうで/逮捕しない。/あなたなら"),
    dict(scene="s13_loop", text="その電話、/出ますか？"),
]
READ = {"#9110": "シャープきゅういちいちぜろ", "「+」": "「プラス」"}
REWIND_Q = "どうすればニセ警察を見破れたのか？"

SPEAKER = 0          # 四国めたん あまあま（固定）
SPEED = 1.22
PITCH = 0.0
INTONATION = 1.1
LEAD = 0.15
GAP = 0.24
PAUSE_AFTER_DEMO = 0.4
TAIL = 0.25
