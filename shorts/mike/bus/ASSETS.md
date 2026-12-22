# BUS-001 素材台帳

| 種別 | 出どころと扱い |
|---|---|
| 乗客・主役 | 支給の `_work/mike/models/{npc_man,npc_woman,npc_a,npc_b,mike,emily}.blend`。同名コレクションを各カットの生成時にアペンド。読込検査結果は `_work/mike/models/assets.md` を参照。人物の素体はモデル README 記載の CC0 データに由来。姿勢は `shorts/mike/models/pose.py` を読み取り利用。シャツの裂け目・下地の非表示、衣服の色とすそ、髪、表情の調整、小物の非表示は描画シーン内だけに適用。 |
| 車体・車内 | `set_bus.py`、`crash.py`、`shots.py` で設計した架空の車両。行先、座席、ハッチ、留め具、非常窓、眼鏡、バッグ、電話もコード生成。実在のロゴ、社名は不使用。 |
| 夜道・玄関・サーカス | `shots.py`、`garden.py`、`home.py` で生成。木の枝葉、遠景の住宅、ひだのあるカーテンは手続き型の立体形状。薄暮の空と夜雲は `stage.py` の数値生成によるパノラマ。舗装、木、布、窓、金属は `stage.py` のシェーダー。Poly Haven、外部の HDRI・写真・テクスチャは使っていない。 |
| 炎・煙・雨 | `gas.py` の多重ノイズによる炎と煙。反射用の照明・車軸・水しぶき・破片は `crash.py` と `shots.py`、雨滴と光のにじみは `overlay.py`。屋外の炎は `gas.py` の噴流群。外部映像は不使用。 |
| 字幕・札 | 支給の `shorts/fonts/Figtree[wght].ttf` のウェイト900（SIL OFL、同ディレクトリの `OFL-Figtree.txt`）。チェック・バツ・矢印は自作。車内表示等は Blender 内蔵書体。 |
| 音楽・効果音 | `sound.py` で波形と乱数から合成。録音素材、外部音楽は不使用。 |
| 話速 | 既存の Gemini 3.8 Flash TTS（Charon）試し録音 `_work/mike/bus/speech/Charon.wav`。仮尺の算出専用。今回の下書きに人声は含めていない。 |
| 演出・安全表現 | 依頼書と `FACTS.md` に準拠。参考5本やサムネイルの画像・音声の転用なし。 |

## 概要欄用の注記

This is a simplified animation. Every crash is different. Follow the driver's and rescuers' instructions.
