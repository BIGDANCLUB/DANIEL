# こわもての男 v1 の素材と利用条件

[VRM に記録した情報](out/structure.json) では、作者は「ざまぁドライブ」、商用利用は `personalProfit`、アバターの利用者は `onlyAuthor`、再配布は `allowRedistribution: false` です。ライセンスの参照先は [VRM 1.0](https://vrm.dev/licenses/1.0/) です。GLB と VRM は同じ人物の別形式です。

## モデルと動き

- 顔の色、眉と目、白髪まじりの髪、サングラス、スーツとネクタイ、体格、動きと表情の調整は DM-004 用に作成しました。人物写真、外部の人物モデル、購入した衣装やモーションは使っていません。
- プロジェクト内の [金森](../kanamori/README.md) の C++ コードから、骨、スキニング、顔面と目の土台、耳、口、手、袖、ズボン、靴、GLB 出力と基本姿勢を使いました。肌の陰影と照明は [水無瀬 v4](../v4/README.md) に合わせています。既存の人物の VRM は比較と検査に使い、新しいファイルには同梱していません。
- モデルの組み立てには C++ と libpng、描画には three.js と @pixiv/three-vrm、検査には glTF Validator と VRM 1.0 スキーマ、動画の出力には FFmpeg を使いました。これらの実行ファイルやライブラリはモデルに含まれません。

## 確認用の画像と動画

車と道路は [merge3d の素材表](../../merge3d/LICENSES.md) にあるプロジェクト内の素材です。車の映りこみと屋外の照明には Greg Zaal の [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy)（Poly Haven、CC0 1.0）を使いました。画像の見出しは Noto Sans CJK JP（SIL Open Font License 1.1）で描きました。HDR 画像とフォントファイルは人物モデルに含めていません。
