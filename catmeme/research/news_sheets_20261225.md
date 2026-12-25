# ニュース解説の小道具「猫の形の手書きメモ」の中身と出どころ（12/25）
※最初は画面いっぱいの資料（会社紹介・グラフ・年表）で作ったが、ユーザーの指定（くわしくしない・画面の1/2〜1/3・猫っぽく・AIの資料らしさを出さない）で、3行だけの手書きメモに作り直した。下の事実のうち、メモに書いたのは一部だけ（メモの文は make_news_sheets.py の MEMOS）。
作るのは `make_news_sheets.py`（絵は parts/news/<回>/*.png）。ビッサムの会社紹介だけは別に作った（research/bithumb_profile_20261225.md）。
確認のしかた：検索結果の要約で確かめた。記事の本文はこの環境から開けないものが多い。数字は「約」をつけ、資料で差があるものは資料にそう書いた。

## #1 ビッサム
- btc_price（ビットコイン1枚の値段）
  - 年末の値段（ドル）：2015年 約431／2017年 約14,156／2018年 約3,743／2021年 約46,214／2022年 約16,528／2023年 約42,258／2024年 約93,381／2025年 約87,500
  - いちばん高かったのは2025年10月6日の約12.6万ドル（資料により 126,198〜126,272ドル）
  - 「10年で約200倍」＝2015年末 約431ドル → 2025年末 約87,500ドル（約203倍）を計算
  - 事件の日の値段 約9770万ウォン（約1000万円）＝動画本編で確認ずみの数字
  - 出どころ：https://www.davemanuel.com/bitcoin-price-history.php ／ https://www.cryptoclassic.org/bitcoin/price-history/ ／ https://metalcharts.org/bitcoin-price-history
  - 入れなかった：2020年末の値段（検索で確認できず）、事件の日のドルの値段（確認できず）
- night_timeline（あの夜の流れ）：全部、動画本編で確認ずみの数字（午後7時ごろ／約20分後／午後7時35〜40分／99.7%・61万8212枚／86人・1788枚／約17%下落・約5分で戻る）

## #2 フーバー
- hoover_profile（会社紹介）
  - 掃除機の事業は1908年、アメリカ・オハイオ州で始まった（会社の名前は何度か変わっている）／1919年にイギリスに事務所を開いた
  - ブランドの名前が掃除機や掃除機がけそのものを指すようになった（Wikipedia の説明）
  - 1989年にメイタグが親会社に／1990年代、ヨーロッパの本社はウェールズのマーサー・ティドビル／1995年にヨーロッパ事業をイタリアのキャンディに売却
  - 出どころ：https://www.fundinguniverse.com/company-histories/the-hoover-company-history ／ https://www.encyclopedia.com/books/politics-and-business-magazines/hoover-company-0 ／ https://en.wikipedia.org/wiki/The_Hoover_Company
  - 入れなかった：スコットランドの工場の話（確認できず）、「hoover が動詞として使われる」という細かい話（確認できたのは「代名詞になった」まで）
- hoover_math（なぜ赤字になる）：100ポンド・600ポンド以上・5万件→30万件以上は動画本編で確認ずみ。「約500ポンドの赤字」は 600−100 の計算。円は1ポンド＝約220円の目安
- hoover_timeline（年表）：全部、動画本編で確認ずみ（1992年夏・11月／1993年 団体・約8000人／1995年 売却／1998年 裁判が終わる／社長と幹部2人の解任／2000万ポンド）

## #3 ペプシ
- pepsi_profile（会社紹介）
  - 1893年に薬局で作られ、最初の名前は「Brad's Drink」。1898年に「ペプシコーラ」に（会社の公式ページ）。生まれた場所はノースカロライナ州ニューバーン
  - 1965年にお菓子の会社（フリトレー）と合併して、今の会社（ペプシコ）に
  - 売上は2024年度で約918.5億ドル（→「約920億ドル」）。2025年度の数字ははっきり確認できなかったので使っていない
  - アメリカではコーラの売上はコカ・コーラの方が多い
  - 出どころ：https://www.pepsico.com/en/newsroom/stories/2026/pepsi-history-brads-drink-iconic-american-brand ／ https://companieshistory.com/pepsico/ ／ https://fortune.com/company/pepsico/fortune500/
- harrier（ハリアーってどんな戦闘機）
  - 垂直に離着陸できる攻撃機（AV-8B ハリアーII）。試作機の初飛行は1978年11月、量産型は1981年
  - 2026年時点でアメリカ・イタリア・スペインが使っている
  - 速さは資料で差（時速 約940〜1070km）→「約1000km」
  - 値段：動画本編と同じ「約2300万ドル〜約3700万ドル（資料で差）」。Wikipedia は 1996年のドルで約2400万〜3000万ドル
  - 民間には、武器を外さないと売れない（国防総省の説明。動画本編で確認ずみ）
  - 出どころ：https://en.wikipedia.org/wiki/McDonnell_Douglas_AV-8B_Harrier_II ／ https://www.globalmilitary.net/aircraft/av-8b-harrier-ii ／ https://www.history.navy.mil/research/histories/naval-aviation-history/naval-aircraft/current-aircraft-inventory/av-8b-harrier-ii.html
  - 入れなかった：アメリカ海兵隊がいつまで使うか（確認できず）
- pepsi_timeline（年表）：全部、動画本編で確認ずみ（1996年 CM・注文／1999年8月 地裁／2000年4月 控訴審／2022年 Netflix／CMを7億ポイントに）。注文が届いた月は確認できていないので「1996年」とだけ書いた
