"""アニメ設定3D 第4話「別班の作り方」（VIVANT）の台本（59秒）。言い切り（だ・である）。出だしは「◯◯でも ◯◯すれば それはもう ◯◯だ。だが〜」。
「困ったこと → 対策 → でも また困る → 次の対策」を くり返す形。
  情報がほしい → 調べる部隊 → ばれる → 表向きはない部隊（別班） → 名簿でばれる → 記録を残さない
  → 自衛官では入れない → 表の仕事（表の顔） → 怪しまれる → 何年も本物の社員として働く → 家族からもれる → 家族にも言わない → 連絡で見つかる → 決めた合図 → 顔を覚えられる → 目立たない見た目
  → ひとりでは勝てない → 少人数のチーム → お金でばれる → 表に出ないお金 → 捕まったら国が困る → 国は知らないことにする → 完成
  → 手柄を立てても だれにもほめられない（頭へループ）
ドラマ『VIVANT』の基本の設定をもとにした作り話。映画の中身（ネタばれ）は入れない。
人物は自作の汎用キャラクター（俳優や役の見た目はまねない）。言い回しは自分で書いたもの。声は VOICEVOX 青山龍星。"""

LINES = [
    dict(text="ただの自衛官でも 海外の情報を集めれば", scene="s01_goal"),
    dict(text="それはもう 諜報部隊だ", scene="s01_goal"),
    dict(text="だが 自衛隊が動くと", scene="s02_found"),
    dict(text="外国に すぐ ばれる", scene="s02_found"),
    dict(text="そこで 表向きは ない部隊にする", scene="s03_ghost"),
    dict(text="これが 別班だ", scene="s03_ghost", label="別班", kana="コレガ'/ベッパンダ'"),
    dict(text="しかし 名簿や 給料の記録から", scene="s04_record", kana="シ'カシ/メエボヤ'/キュ'ウリョオノ/キロクカラ'"),
    dict(text="すぐに ばれてしまう", scene="s04_record"),
    dict(text="そこで 記録は いっさい残さない", scene="s05_burn"),
    dict(text="ところが 自衛官のままでは", scene="s06_border"),
    dict(text="外国に 入れない", scene="s06_border", kana="ガイコクニ'/ハイレナ'イ"),
    dict(text="そこで 商社マンなどの 表の仕事を持たせる", scene="s07_cover", kana="ソコデ'/ショオシャ'マンナドノ/オモテノ'/シゴトオ'/モタセ'ル"),
    dict(text="これが 表の顔だ", scene="s07_cover", label="表の顔", kana="コレガ'/オモテノ'/カオダ'"),
    dict(text="でも にわか仕込みでは", scene="s08_doubt"),
    dict(text="すぐ 怪しまれる", scene="s08_doubt"),
    dict(text="そこで 何年も 本物の社員として 働く", scene="s09_years"),
    dict(text="しかし 家族に 話せば", scene="s10_family"),
    dict(text="そこから もれる", scene="s10_family"),
    dict(text="そこで 家族にも 言わない", scene="s11_secret"),
    dict(text="だが 電話や メールで 連絡すれば", scene="s12_contact"),
    dict(text="敵に 見つかる", scene="s12_contact"),
    dict(text="そこで 決めた合図だけで やりとりする", scene="s13_signal"),
    dict(text="ところが 同じ場所で会えば 目をつけられる", scene="s13_signal"),
    dict(text="そこで 会う場所は 毎回変える", scene="s13_signal"),
    dict(text="でも 顔を 覚えられたら 動けない", scene="s13b_face"),
    dict(text="そこで 目立たない 見た目で 人ごみに まぎれる", scene="s13b_face"),
    dict(text="しかし ひとりでは 敵に勝てない", scene="s14_alone"),
    dict(text="そこで 少人数の チームで動く", scene="s15_team", kana="ソコデ'/ショオニ'ンズウノ/チ'イムデ/ウゴ'ク"),
    dict(text="だが 大きな金が動けば", scene="s16_money", kana="ダ'ガ/オ'オキナ/カネガ'/ウゴ'ケバ"),
    dict(text="金の流れから ばれる", scene="s16_money", kana="カネノ'/ナガレ'カラ/バレ'ル"),
    dict(text="そこで 表に出ない 金で動く", scene="s16_money", kana="ソコデ'/オモテニ'/デナイ'/カネデ'/ウゴ'ク"),
    dict(text="とはいえ もし 捕まったら", scene="s17_caught", kana="ト'ワイエ/モ'シ/ツカマ'ッタラ"),
    dict(text="国が 困る", scene="s17_caught"),
    dict(text="そこで 国は 知らないことにする", scene="s18_deny"),
    dict(text="これで", scene="s19_done"),
    dict(text="だれにも 見つからない 別班の完成だ", scene="s19_done", kana="ダ'レニモ/ミツカラナイ'/ベッパンノ'/カンセエダ'"),
    dict(text="ただし", scene="s20_out"),
    dict(text="手柄を立てても だれにも ほめられない", scene="s20_out", kana="テガラ'オ/タ'テテモ/ダ'レニモ/ホメラレナ'イ"),
]

TOTAL = 59.0
LEAD = 0.2
TAIL = 0.6
GAP = 0.22
SPEAKER = 13         # 青山龍星 ノーマル
PITCH = 0.0
INTONATION = 1.2
