# 姫野キララ v1 の素材と利用条件

## 人物と利用範囲

作者は「ざまぁドライブ」です。アバターの使用は作者本人に限ります。ほかの人の利用、再配布は禁止です。[VRM の記録](out/structure.json) は [VRM 1.0 の利用条件](https://vrm.dev/licenses/1.0/) に対応し、次の設定を持ちます。

| 項目 | 設定 |
| --- | --- |
| authors | ざまぁドライブ |
| avatarPermission | onlyAuthor |
| commercialUsage | personalProfit |
| allowRedistribution | false |

GLB は同じキャラクターの別形式です。確認用 HTML にも人物データが入っています。GLB、ポーズ、動き、確認用 HTML も作者の作業用として取り扱ってください。

## モデルと下絵

- 造形の基準はプロジェクト内の [spin のデザインと回転資料](../../art/galmom3d/spin/) です。ChatGPT 内蔵の画像生成ツールで作った追加の下絵と指示文は [PROMPTS.md](../../art/galmom3d/PROMPTS.md) にまとめています。資料の絵をそのままモデルに貼っていません。
- 顔、髪、服、靴、アクセサリー、ネイル、スマホは [C++ のソース](src/) から生成しました。モデルのテクスチャも計算で描きます。外部の人物・衣装・小物・モーション素材は使用していません。
- [金森](../kanamori/) から骨の階層、メッシュの作成、手の形、指のポーズ、glTF の出力処理を利用しました。肌の陰影と撮影の光は [水無瀬 v4](../v4/) に合わせました。動きの記録・再生・検査は [こわもて v1](../kowamote/) の方法を使っています。
- 車はプロジェクトの [ワゴン](../../wagon3d/LICENSES.md) と [金森のミニバン](../../cars3d/LICENSES.md) を使いました。車体、他の登場人物、背景はキララの VRM と GLB に含まれません。確認用 HTML は既存ワゴンの GLB を圧縮して内蔵しています。

## 撮影と表示

外部の美術素材は次の CC0 の環境光画像だけです。人物モデルには含めていません。

| 使用箇所 | 原作者・出典 | 条件 |
| --- | --- | --- |
| 今回の車内・車外の反射と背景 | Sergej Majboroda ／ [Studio Garden](https://polyhaven.com/a/studio_garden) の 2K HDR。既存の cars3d のキャッシュを使用 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| 上のキャッシュがない環境での代替 | Greg Zaal ／ [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy)。既存の [day.hdr](../../town3d/out/day.hdr) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |

[Poly Haven の素材利用条件](https://polyhaven.com/license) を参照してください。CC0 の範囲は上記の環境光画像です。

撮影用ベルト、床と接地影は [set.mjs](set.mjs) で描画しています。確認画像と動画の見出しには端末の Noto Sans CJK JP を使いました。フォントファイルは同梱していません。

生成・検査には C++17、libpng、Node.js、Playwright、Chromium、glTF Validator、VRM 1.0 のスキーマ、Python、FFmpeg を使います。オフライン表示には esbuild でまとめた three.js と @pixiv/three-vrm のコードを使います。両ソフトウェアの MIT ライセンスと著作権表示は [ビューアー](out/galmom_viewer.html) の末尾で確認できます。
