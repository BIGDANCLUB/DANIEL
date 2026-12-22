# 構成案: アニメの聖地を3D地図で巡る英語ショート

状態: **確認待ち**。台本の案（`script.md`）と3Dの試作（`3d/stills/`）まで作った。音声と本番の映像は作っていない。ディズニー編とは別の作品。

## 企画
- 外国人向け。英語の読み上げと英語の文字。1本で1作品、場面名ごとに実際の場所へ3D地図で飛ぶ。
- 縦 1080x1920・60fps。第1作は約55秒（YouTubeショートの上限は3分）。
- 第1作: **Slam Dunk in Real Life**（湘南、4か所）

## 第1作の流れ（約55秒）

| 時間 | 場面名（画面） | 場所 | 映像 | 読み上げの案（英語） | 意味 |
|---|---|---|---|---|---|
| 0:00 | – | 踏切 | 踏切へ真上から一気に寄る。電車が通る | You know this crossing. It's real. | この踏切、実在します |
| 0:03 | SLAM DUNK in Real Life | 湘南全体 | 引いて4か所にピンが立つ | Four Slam Dunk spots, one coastline near Tokyo. | 東京近くの海沿いに4か所 |
| 0:08 | 1 The Opening | 鎌倉高校前の踏切 | 低い角度で回り込み、海と江の島を見せる | Spot one: the opening. Kamakura-Koko-Mae, on the Enoden line. | オープニングの踏切 |
| 0:19 | 2 Ryonan High | 鎌倉高校 | 踏切から坂を上がる | Up the hill is Kamakura High, said to be the model for Ryonan. | 陵南のモデルと言われる学校 |
| 0:28 | 3 The Game Arena | 秋葉台文化体育館 | 内陸へ飛び、体育館へ降りる | Inland, Akibadai Gymnasium: the model for the game venue. | 試合会場のモデル |
| 0:38 | 4 The Final Chapter | 鵠沼海岸 | 海岸線に沿って低く飛ぶ | And Kugenuma Beach, said to be the setting of the final chapter. | 最終話の舞台とされる海岸 |
| 0:47 | Be a good fan | 踏切近くの公園 | 撮影エリアを光らせる | Please stay off the road. Use the photo area in the park. | 車道に出ず、公園の撮影エリアへ |
| 0:52 | Which anime next? | 全体 | 引いて終わり、冒頭の踏切へつながる | Which anime should we map next? | 次はどの作品？ |

- 断定できない場所は、読み上げで「said to be」、画面で「Reported」と出す。
- 江ノ電に沿って飛び、場所どうしの距離感を見せる。所要時間や距離は、出典か地図で測った値だけを使う。
- 話の結末は言わない。

## 画面の配置（縦）
- 上: 番号と場面名（極太・太い縁取り）。その下に場所の名前を英語と日本語で。
- 中央: 3D。場所の名前は1つだけ。
- 下寄り: 英語字幕2行。最下部と右端は、アプリのボタンと重なるので空ける。
- 小さく「Unofficial / Map data: PLATEAU, GSI」。
- 見た目はディズニー編と同じ。晴れた昼の直射光、くっきりした影、かすみなし。

## 権利
- アニメの画像・音楽・キャラクター・ロゴ・ユニフォームは使わない。作品名と場面名は文字だけ。
- 漫画の表紙や画面との並べ比べはしない。
- 「Unofficial」と、権利者と関係がないことを明記する。

## 声
VOICEVOXは日本語用なので、英語には別の声が要る。候補は Kokoro-82M（[公開ページ](https://huggingface.co/hexgrad/Kokoro-82M)、Apache-2.0、PCで動く）。声の種類と学習データの表示条件は、音声の段階で確かめる。

## 3Dの材料

| データ | 入手元 | サイズ | 状態 |
|---|---|---|---|
| PLATEAU 鎌倉市 2024年度 3D Tiles / CityGML | G空間情報センター | 300MB / 469MB | あり。どちらか一方でよい |
| PLATEAU 藤沢市 2025年度 3D Tiles / CityGML | 同上 | 556MB / 736MB | あり。どちらか一方でよい |
| 空中写真・標高 | 国土地理院 | 範囲を決めてから算出 | ディズニー編と同じ作り方 |

- 建物の高さをデータから取れるので、ディズニー編のような高さの推定を減らせる見込み。
- 取得は構成案の合意後、許可をもらってから。3D Tilesの2つなら合計856MB。
- 配布元（assets.cms.plateau.reearth.io）はクラウドの通信許可に入っていない。
- 利用条件はPLATEAUのSite Policy「3. 著作権について」による。本文は未読。

## 未確認の点
- 記事の本文は読めておらず、対応はすべて検索結果の抜粋で確かめた。制作の前に本文と照合する。
- 鎌倉高校＝陵南は、公式の裏付けが見つかっていない。
- 踏切近くの撮影エリアは2025年に実験が始まり、2026年7月の市議のブログでは誘導が続いている。公開前に市の最新の案内を確かめる。
- 「外国人に人気」の順位は、信頼できる作品別の最新データが見つかっていない。順位は言わない。

## シリーズの候補
`data/series.csv`。第2作は同じ地図データを使える『青春ブタ野郎』か、海外の記事で目立つ『君の名は。』を勧める。
