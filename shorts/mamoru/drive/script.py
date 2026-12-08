"""MM-002「先生がくれたカフェオレ」（運転講習で睡眠薬入りの飲み物）の台本。
方針：性的な接触を思わせる場面・言葉は使わない（飲み物・眠気・逮捕・対策だけ）。
text の「/」は字幕の切れ目。red=True は赤い字幕。"""

LINES = [
    dict(scene="s01_open", text="運転の/練習中、/先生が/「カフェオレだよ」と、/飲み物を/くれた"),
    dict(scene="s02_drowsy", text="飲んで/しばらくすると、/まぶたが/重くなった"),
    dict(scene="s03_case", text="今年6月、/東京近郊で、/ペーパードライバー講習を/受けていた/30代の女性が、/睡眠薬入りの/飲み物を/飲まされたとされる", red=True),
    dict(scene="s04_arrest", text="女性は/強い眠気で/運転を/代わった。/講師の男は/12月に/逮捕された。/男は/否認している"),
    dict(scene="s05_rewind", text="", rewind=1.8),
    dict(scene="s06_why", text="先生から/手わたされた/1杯を、/疑う人は/まずいない"),
    dict(scene="s07_choose", text="だから、/講習は/会社の/実態や/口コミを調べ、/女性の講師も/選べる所に"),
    dict(scene="s07b_share", text="受ける日時と、/講師の名前、/車のナンバーを、/家族に/伝えておく"),
    dict(scene="s07c_ride", text="1対1が/不安なら、/家族や友だちが/同乗できるか/聞いてみる"),
    dict(scene="s08_bottle", text="飲み物は、/自分で買った、/ふたの/開いていない物/だけ"),
    dict(scene="s08b_eye", text="目をはなした/飲み物は、/もう飲まない。/味や色が/おかしければ、/すぐやめる"),
    dict(scene="s09_stop", text="急に/強い眠気が/来たら、/薬を疑う。/車を止めて、/人のいる/お店へ"),
    dict(scene="s09b_key", text="運転は/代わらせない。/エンジンを切って、/キーを持って/降りる"),
    dict(scene="s10_call", text="家族に/電話して、/今いる場所を/伝える。/その車には/もどらない"),
    dict(scene="s10b_pickup", text="帰りは、/家族の迎えか、/タクシーで"),
    dict(scene="s10c_gps", text="スマホの/位置情報を、/家族と/共有しておけば、/もしもの時に/早く見つけてもらえる"),
    dict(scene="s11_police", text="おかしいと/思ったら、/すぐ/警察へ。/薬は/早いほど/見つかる。/この女性も、/翌日の検査で/成分が/見つかった"),
    dict(scene="s11b_cup", text="残った/飲み物や/コップは、/捨てずに/警察へ/持っていく"),
    dict(scene="s11c_friend", text="友だちが/急に/ふらついたら、/ひとりにしないで、/いっしょに/助けを呼ぶ"),
    dict(scene="s12_face", text="親切そうな/1杯こそ、/疑っていい。/あなたなら"),
    dict(scene="s13_loop", text="その1杯、/飲みますか？"),
]

SPEAKER = 0          # 四国めたん あまあま（ユーザー決定）
SPEED = 1.14
PITCH = 0.0
INTONATION = 1.1
LEAD = 0.15
GAP = 0.24
PAUSE_AFTER_DEMO = 0.4
TAIL = 0.25
