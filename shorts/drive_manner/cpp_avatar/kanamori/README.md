# 金森 3Dアバター v1

[VRM 1.0](out/kanamori_v1.vrm)　[GLB](out/kanamori_v1.glb)　[オフライン確認画面](out/kanamori_viewer.html)　[顔のアップ](out/portrait.png)

水無瀬 v2 と同じアニメ調で作った「金森」です。VRMとGLBはどちらも腕を水平に広げたTポーズで、何も操作していないときは歯を見せてにやにやしています。

## すぐに見る

`out/kanamori_viewer.html` を保存してWebGL 2対応のブラウザで開くと、金森を回して見られます。このHTMLには書き出したVRMと表示に必要なデータを入れました。ネット接続やサーバーは不要です。

- 姿勢を選ぶと表情も切り替わります。「顔」「右手」で細部を拡大できます。ドラッグで回転、ホイールで拡大縮小、右ドラッグで移動します。
- 表情や口の形を選び、「強さ」で加減します。「姿勢に合わせる」でその姿勢の表情に戻ります。まばたきは同じボタンをもう一度押すと解除できます。
- 「透過PNGを保存」で、画面内のモデルを透明な背景で保存できます。人物だけを使うときは「座席・ハンドル・窓枠」を外してください。

| 見たいところ | 確認用の画像 |
| --- | --- |
| 全身 | [正面](out/front.png)・[斜め](out/three_quarter.png)・[横](out/side.png)・[後ろ](out/back.png)・[原画と同じく腕を隠した横](out/side_no_arms.png) |
| 顔と髪 | [正面](out/face_front.png)・[斜め](out/face_oblique.png)・[横](out/face_side.png)・[後ろ](out/face_back.png) |
| 原画との比較 | [顔と全身の4方向](out/comparison.jpg)・[笑い、おどろき、しょんぼり](out/expression_comparison.jpg) |
| 表情やポーズ | [表情と目線の一覧](out/expressions.jpg)・[6姿勢の一覧](out/poses.jpg)・[ハンドルや指の拡大](out/pose_details.jpg) |
| 水無瀬との比較 | [水無瀬 v2と同じカメラ、同じ縮尺で撮った全身](out/minase_v2_comparison.png)・[高さの測定値](out/height.json) |

## 作り方と大きさ

水無瀬のC++の曲面生成、骨、ファイル出力の仕組みをこのフォルダにコピーして使いました。金森の全身4方向と髪、体、表情3枚を読み取り、正面の幅と横から見た奥行きを合わせて、頭、胴、手足、服の曲面を作りました。全身図の靴底から髪のてっぺんまでを約180 cmとしています。上は +Y、前は +Z、単位はメートルです。

- 額に巻き込む赤茶色の毛束、刈り上げ、太い眉、あごひげと片側の上がった口元を作りました。薄い琥珀色のレンズと金ぶちは別の部品で、目がレンズの上から見えます。
- 黒いシャツの上に赤い上着を重ね、同じ形のうろこを繰り返しました。光沢やしわは布の面に沿って色を変え、柄にはランダムな斑点を加えていません。ネックレスの輪、左腕の金時計、ベルト、革靴のひもと靴底も立体です。
- 水無瀬 v2 に合わせ、頂点色、5枚の内蔵テクスチャ、輪郭線用の面と `KHR_materials_unlit` を使いました。照明を変えても絵柄が安定します。金属や革の光沢の位置は絵に合わせて固定しています。

| 項目 | 金森 v1 |
| --- | --- |
| 髪と靴を含めた高さ | 約180.1 cm。水無瀬 v2 は約167.9 cmで、差は約12.2 cm |
| 頂点数 | 205,591 |
| 三角形の数 | 354,436。形や模様が214,772、輪郭線が139,664 |
| メッシュ | 25個。描画単位は70個 |
| 人型の骨 | 52本。水無瀬 v2と名前と親子関係が一致。肩、指の各関節、つま先を含む |
| 揺れる部分 | ネックレスと上着の後ろの左右のすそに各1本。骨は合計55本。VRMには揺れの終端を示す3点も収録 |

## 表情

VRMは基本のにやにやに加えて17個の操作があります。左右は本人から見た方向です。頭を少し後ろに倒し、`happy` と `lookDown` を合わせると、見下した笑いになります。

| 使い方 | VRM の名前 |
| --- | --- |
| にやにや | 表情の値をすべて0にする |
| 見下した笑い、おどろき、しょんぼり、怒り、口を閉じる | `happy`、`surprised`、`sad`、`angry`、`relaxed` |
| あ・い・う・え・お | `aa`、`ih`、`ou`、`ee`、`oh` |
| 両目、左目、右目のまばたき | `blink`、`blinkLeft`、`blinkRight` |
| 左、右、上、下の目線 | `lookLeft`、`lookRight`、`lookUp`、`lookDown` |

眉、まぶた、瞳、口の周り、歯と口の中に、形を変えるデータを入れました。目線にはVRMの表情方式を使っています。GLBで両目を閉じるときは `blinkLeft` と `blinkRight` を一緒に動かします。VRMの感情表現は口の形を優先する設定です。セリフを言わせる間は感情の強さを下げると母音が見えやすくなります。

## 動画用の姿勢を使う

[poses.json](out/poses.json) に直立と指定の6姿勢を保存しました。各姿勢に52本の骨の回転と表情があります。静止したポーズのデータです。時間に沿って再生する動画やアニメーションクリップは含めていません。

| キー | 姿勢 |
| --- | --- |
| [stand](out/poses/stand.png) | 腕を下ろした直立 |
| [drive](out/poses/drive.png) | 座席に座って両手でハンドルを握る |
| [window](out/poses/window.png) | 左手でハンドルを握り、右の窓から顔を出す |
| [one](out/poses/one.png) | 右の人さし指を一本立てる |
| [point](out/poses/point.png) | 右手で指さす |
| [recline](out/poses/recline.png) | ふんぞり返って見下す |
| [down](out/poses/down.png) | 肩を落としてうつむく |

`bones` はVRM 1.0の正規化した骨に対するローカル回転で、クォータニオンの並びは x, y, z, w です。three-vrmで読み込んだ `vrm` と、JSONを読み込んだ `data` があれば、次のように姿勢を指定できます。

```js
const pose = data.poses.drive
vrm.humanoid.resetNormalizedPose()
vrm.humanoid.setNormalizedPose(pose.bones)
vrm.expressionManager.resetValues()
for (const [name, value] of Object.entries(pose.expressions)) {
  vrm.expressionManager.setValue(name, value)
}
vrm.update(0)
vrm.scene.updateMatrixWorld(true)
vrm.springBoneManager?.reset()
vrm.update(1 / 60)
```

座席、ハンドル、窓枠は確認用です。VRMとGLBの中には金森だけを入れました。検査時のハンドルの位置、角度、太さは `poses.json` の `steeringWheel` にあります。車内に置くときは、金森を移動した分だけハンドルの基準点も移して合わせます。

## 検査した範囲

- [GLB](out/validator_glb.json) と [VRMのglTF部分](out/validator_vrm.json) を glTF Validator で確認し、エラーと警告はどちらも0件でした。VRM専用の項目については、[VRM 1.0とSpringBoneのスキーマ検査](out/schema_vrm.json) で、骨、表情、揺れの参照先も確認しました。
- [GLBの読み込み](out/test_glb.json) と [VRMの動作テスト](out/test_vrm.json) では、全表情の反応と、頭・腰・胸・脚・まばたき・口を動かす240フレームを調べました。ネックレスと左右のすそはわずかに揺れます。髪は固定です。
- [姿勢ごとの検査](out/pose_checks.json) では、変形後の三角形を使い、手と服、指どうし、指先と手のひら、時計と袖、ネックレスと胸、体と座席・窓枠・ハンドルなどを調べました。記録した検査対象で突き抜けは0件です。袖の付け根と上着、靴とズボンのすそは内側で重ねてあり、別に記録しています。輪郭線や指の付け根など、重ねて作った部分は検査対象外です。
- [確認画面のテスト](out/test_viewer.json) は Chromium をオフラインで実行しました。別のVRMアプリ、別の車の寸法、自由な姿勢の間を補間した動きは未確認です。原画とは、横顔の角度、後ろ髪の分かれ方、靴の先の見え方などに少し差があります。

作者と利用条件は指定がなかったため、水無瀬 v2 と同じ仮設定です。作者は「未設定」、利用は作者本人、個人の非営利利用、再配布不可としています。公開や商用利用の前に、権利者の意向に合わせて [src/vrm.h](src/vrm.h) の `meta` を見直し、再出力してください。

## 再生成

`shorts/drive_manner/cpp_avatar/kanamori/` で実行します。生成物は `out/`、作業中のデータは `.tmp/`、ライブラリと検査用スキーマは `.cache/` に保存します。

| コマンド | 内容 |
| --- | --- |
| `make model` | C++でGLBを作成 |
| `make check` | GLBの作成と形式検査 |
| `make preview` | GLBを読み直して、全身と顔の画像、原画との比較、表情一覧を作成 |
| `make vrm` | 上記に続いてVRMを作り、検査、VRMの表情・姿勢と水無瀬との比較、オフライン確認画面まで生成 |
| `make viewer` | 生成済みのVRM、姿勢と確認画像からオフライン確認画面だけを再作成して検査 |

GLBの生成にはC++17対応のg++、make、libpngを使います。画像の作成と検査にはNode.js、npm、Playwright、Chromium、Python 3、Pillow、jsonschema、referencing、Noto Sans CJKを使います。比較用の原画は `../../art/kanamori3d/`、身長と骨の比較相手は `../out/minase_v2.vrm` です。キャッシュがない初回は、npmのライブラリと公開スキーマを取得します。

| ソース | 担当 |
| --- | --- |
| `src/main.cpp`、`mesh.h`、`paint.h` | 曲面、輪郭、色、模様の生成 |
| `face.h`、`ears.h`、`eyes.h`、`mouth.h`、`morph.h`、`glasses.h`、`hair.h` | 頭、表情、眼鏡、髪 |
| `shirt.h`、`jacket.h`、`sleeves.h`、`hands.h`、`trousers.h`、`shoes.h` | 体と服、手、時計、ネックレス、靴 |
| `rig.h`、`glb.h`、`vrm.h` | 骨、変形の重み、GLBとVRM出力 |
| `render.cjs`、`poses.js`、`fit.js`、`validate_vrm.py`、`compare.py` | 読み込み、ポーズ、交差の検査、比較画像 |
| `viewer.html`、`make_viewer.py`、`test_viewer.cjs` | オフライン確認画面のひな形、組み立て、操作のテスト |
