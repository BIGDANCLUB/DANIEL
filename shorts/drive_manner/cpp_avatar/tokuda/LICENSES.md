# 得田さん v1 の利用条件

作者は「ざまぁドライブ」です。利用は作者本人に限ります。ほかの人の利用と再配布は禁止です。個人の収益化に利用できます。GLB、小物、動き、確認素材も同じ扱いです。

| VRM 1.0 の項目 | 設定 |
| --- | --- |
| authors | ざまぁドライブ |
| avatarPermission | onlyAuthor |
| commercialUsage | personalProfit |
| allowRedistribution | false |
| licenseUrl | https://vrm.dev/licenses/1.0/ |

設定は [VRM の検査記録](out/structure.json) で確認できます。

## 使った素材とコード

- 第12話用の [原画 A](../../art/tokuda3d/plain/a.png) と [回転・表情・小物の資料](../../art/tokuda3d/spin/) を造形の基準にしました。原画は重ね合わせ画像にも使っています。顔、髪、服、小物、色とつやは [C++](src/) で生成しました。
- [キララ](../galmom/) の顔とまぶた、袖、骨の出力、データの組み立て、再生と検査のコードを改変しました。[金森](../kanamori/src/) のメッシュ、手、骨、表情、書き出しの処理を使っています。
- [運転席の計算](../mobs/rig.mjs)、[撮影用ベルト](../mobs/driver.mjs)、[歩行](../../sa3d/walk.mjs)、[照明](../v4/light.mjs) を利用しています。
- 撮影には [コンパクトカー](../../exit3d/LICENSES.md)、[水無瀬 v6](../v6/merge/README.md)、[キララ](../galmom/LICENSES.md)、[金森](../kanamori/README.md)、[モブ2](../mobs/LICENSES.md) を使いました。車とほかの人物は得田さんの VRM・GLB に含まれません。

## 制作・検査の道具

C++17、libpng、Node.js、three.js、@pixiv/three-vrm、three-mesh-bvh、glTF Validator、esbuild、Playwright、Chromium、Python、jsonschema、referencing、FFmpeg を使用しました。画像の見出しは Noto Sans CJK JP です。ツールの実行ファイルやフォントは同梱していません。
