"""アニメ設定3D 第4話「別班の作り方」（VIVANT）の台本（59秒）。
「困ったこと → 対策 → でも また困る → 次の対策」を くり返す形。
  情報がほしい → 調べる部隊 → ばれる → 表向きはない部隊（別班） → 名簿でばれる → 記録を残さない
  → 自衛官では入れない → 表の仕事（表の顔） → 怪しまれる → 何年も本物の社員として働く → 家族からもれる → 家族にも言わない → 連絡で見つかる → 決めた合図 → 顔を覚えられる → 目立たない見た目
  → ひとりでは勝てない → 少人数のチーム → お金でばれる → 表に出ないお金 → 捕まったら国が困る → 国は知らないことにする → 完成
  → 手柄を立てても だれにもほめられない（頭へループ）
ドラマ『VIVANT』の基本の設定をもとにした作り話。映画の中身（ネタばれ）は入れない。
人物は自作の汎用キャラクター（俳優や役の見た目はまねない）。言い回しは自分で書いたもの。声は VOICEVOX 青山龍星。"""

LINES = [
    # 1) 情報がほしい → 調べる部隊
    dict(text="海外の テロ組織の 情報がほしい", scene="s01_goal"),
    dict(text="そこで 自衛隊の中に 調べる部隊を作ります", scene="s01_goal"),
    # 2) ばれる → 表向きはない部隊
    dict(text="でも 自衛隊が動くと", scene="s02_found"),
    dict(text="外国に すぐ ばれます", scene="s02_found"),
    dict(text="そこで 表向きは ない部隊にします", scene="s03_ghost"),
    dict(text="これが 別班です", scene="s03_ghost", label="別班", kana="コレガ'/ベッパンデ'ス"),
    # 3) 名簿でばれる → 記録を残さない
    dict(text="でも 名簿や 給料の記録から", scene="s04_record", kana="デ'モ/メエボヤ'/キュ'ウリョオノ/キロクカラ'"),
    dict(text="ばれてしまいます", scene="s04_record"),
    dict(text="そこで 記録を いっさい残しません", scene="s05_burn"),
    # 4) 自衛官では入れない → 表の仕事
    dict(text="でも 自衛官のままでは", scene="s06_border"),
    dict(text="外国に 入れません", scene="s06_border", kana="ガイコクニ'/ハイレマセ'ン"),
    dict(text="そこで 商社マンなどの 表の仕事を持たせます", scene="s07_cover", kana="ソコデ'/ショオシャ'マンナドノ/オモテノ'/シゴトオ'/モタセマ'ス"),
    dict(text="これが 表の顔です", scene="s07_cover", label="表の顔", kana="コレガ'/オモテノ'/カオデ'ス"),
    # 5) 怪しまれる → 本物の社員として何年も働く
    dict(text="でも にわか仕込みでは", scene="s08_doubt"),
    dict(text="すぐ 怪しまれます", scene="s08_doubt"),
    dict(text="そこで 何年も 本物の社員として 働きます", scene="s09_years"),
    # 6) 家族からもれる → 家族にも言わない
    dict(text="でも 家族に 話すと", scene="s10_family"),
    dict(text="そこから もれます", scene="s10_family"),
    dict(text="そこで 家族にも 言いません", scene="s11_secret"),
    # 7) 連絡で見つかる → 決めた合図
    dict(text="でも 電話や メールで 連絡すると", scene="s12_contact"),
    dict(text="敵に 見つかります", scene="s12_contact"),
    dict(text="そこで 決めた合図だけで やりとりします", scene="s13_signal"),
    # 7b) 顔を覚えられる → 目立たない見た目
    dict(text="でも 顔を 覚えられると 動けません", scene="s13b_face"),
    dict(text="そこで 目立たない 見た目で 人ごみに まぎれます", scene="s13b_face"),
    # 8) ひとりでは勝てない → 少人数のチーム
    dict(text="でも ひとりでは 敵に勝てません", scene="s14_alone"),
    dict(text="そこで 少人数の チームで動きます", scene="s15_team", kana="ソコデ'/ショオニ'ンズウノ/チ'イムデ/ウゴキマ'ス"),
    # 9) お金でばれる → 表に出ないお金
    dict(text="でも 大きなお金が動くと", scene="s16_money"),
    dict(text="お金の流れから ばれます", scene="s16_money"),
    dict(text="そこで 表に出ない お金で動きます", scene="s16_money", kana="ソコデ'/オモテニ'/デナイ'/オカネデ'/ウゴキマ'ス"),
    # 10) 捕まったら → 国は知らない
    dict(text="でも もし 捕まったら", scene="s17_caught"),
    dict(text="国が 困ります", scene="s17_caught"),
    dict(text="そこで 国は 知らないことにします", scene="s18_deny"),
    # 11) 完成 → ほめられない
    dict(text="おめでとうございます", scene="s19_done"),
    dict(text="だれにも 見つからない 別班の完成です", scene="s19_done", kana="ダ'レニモ/ミツカラナイ'/ベッパンノ'/カンセエデ'ス"),
    dict(text="ただし", scene="s20_out"),
    dict(text="手柄を立てても だれにも ほめられません", scene="s20_out", kana="テガラ'オ/タ'テテモ/ダ'レニモ/ホメラレマセ'ン"),
]

TOTAL = 59.0
LEAD = 0.2
TAIL = 0.6
GAP = 0.22
SPEAKER = 13         # 青山龍星 ノーマル
PITCH = 0.0
INTONATION = 1.2
