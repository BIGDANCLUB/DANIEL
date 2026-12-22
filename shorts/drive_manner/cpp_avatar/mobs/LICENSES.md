# DM-007　ドライバー3人の素材と利用設定

## 3人と原画

3人はこの回のために作った架空の人物です。本人の写真、実在人物の顔、他の作品のキャラクター画像、外部の人体モデル、衣装モデル、音声、モーションデータは取り込んでいません。

外見を決めるための8方向の絵は、ChatGPT 内蔵の画像生成で1人1枚ずつ作りました。実際に使った指示文は [モブ1](../../art/mob3d/mob1/spin/prompt.txt)、[モブ2](../../art/mob3d/mob2/spin/prompt.txt)、[モブ3](../../art/mob3d/mob3/spin/prompt.txt) に保存しました。原画の動画は各コマを順に表示する形式です。VRM の顔、目、髪、服、口の中は形状とテクスチャをコードで作り、原画を直接貼り付けていません。

## プロジェクト内の素材

- 骨格、表情の土台、肌の材質、輪郭線、人体の部品と VRM 出力は [店員 v2](../staff/README.md) の [src](../staff/src/)、[v2](../staff/v2/)、[staff_v2.vrm](../staff/out/staff_v2.vrm) を利用しました。不要なボーンの除去は [夫 v1](../husband/README.md) を参考にしました。
- 昼と車内の光は [v4 の照明](../v4/light.mjs) を基に調整しました。[並びの確認画像](out/lineup.jpg) に金森 v2、水無瀬 v6、警察官 v2、店員 v2、[モブ2の顔の比較](out/mob2_faces.jpg) に水無瀬 v6 と [姫野キララ v1](../galmom/README.md) を描画しました。これら5人の VRM ファイルは確認用 HTML に含めていません。
- 運転席のレンダリングと確認用 HTML には [DM-007 の舞台](../../exit3d/README.md) の銀のセダン、小型車、軽トラを使いました。車両は舞台側で生成したものです。車のモデル、舞台での試写に映る道路や背景、昼光の出典と利用条件は [舞台の素材表](../../exit3d/LICENSES.md) を参照してください。
- 首、手足、指、ベルトの位置と口のタイミングは本ディレクトリのコードで作成しました。音声と字幕は含みません。

## ファイルの扱い

3体とも VRM 1.0 のメタデータは店員モデルと同じ設定です。作者欄は「ざまぁドライブ」、利用者は作者のみ（`onlyAuthor`）、商用利用は個人の収益化の範囲（`personalProfit`）、再配布は不可（`allowRedistribution: false`）です。確認用の [preview.html](out/preview.html) には3体の VRM と車両データを含みます。これも手元での確認用です。プロジェクトのモデル・コード・画像・動画に新しい利用許諾は設定していません。

## ツール

[Three.js](../staff/.cache/node_modules/three/LICENSE) と [@pixiv/three-vrm](../staff/.cache/node_modules/@pixiv/three-vrm/LICENSE) の MIT ライセンス本文を確認用 HTML 内に保持しています。その他の制作・検査用ツール（libpng、Python の各パッケージ、esbuild、Playwright、Chromium、glTF Validator、FFmpeg など）の実行ファイルは同梱していません。各配布元の利用条件が適用されます。
