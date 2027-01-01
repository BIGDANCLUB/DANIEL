# 金森 v3

[VRM 1.0](out/kanamori_v3.vrm) ・ [運転席の正面](out/review/cabin.jpg) ・ [顔の斜め](out/review/angle.jpg) ・ [水無瀬 v8 と並べた画像](out/review/minase.jpg)

## 本編に入れる

金森の読み込み先を `cpp_avatar/kanamori/out/kanamori_v2.vrm` から `cpp_avatar/kanamori_v3/out/kanamori_v3.vrm` に替える。姿勢は今までの [poses.json](../kanamori/out/poses.json) を読む。元の作品は変更していない。

- 運転席は [oneway3d/cast.mjs](../../oneway3d/cast.mjs) の `kanamori()` が共通の入口。fumi3d と gas3d が使う。立ち姿などの直接読み込みは [gas3d](../../gas3d/cast.mjs)、[sa3d](../../sa3d/cast.mjs)、[omairi3d](../../omairi3d/cast.mjs) にもある。
- ファイルの差し替えだけで、毛束、ひげ、目、服、手の描き込みと演技を使える。three-vrm では顔の MToon に光が当たる。[追加の処理を使わない見え方](out/review/plain.jpg) も確認できる。
- 革や髪の光の帯、金属の反射を動かし、顔のふちに光を入れ、歯のすき間をうすい灰色にするときは、読み込み後、最初の描画前に [look.mjs](look.mjs) を一度呼ぶ。下は金森用。通常の GLTFLoader だけで読むと、MToon の影は出ない。

```js
import { applyLook } from './look.mjs'

// actor は金森の scene、sun は daylight(scene, renderer) が返した平行光源
const { light } = applyLook(actor, {
  sun,
  skinSource: [0xfed1b2, 0xe59361],
  colors: { skinBase: 0xfed1b2, skinShadow: 0xe59361, cheek: 0xff8859 },
  cheeks: [0.047, 1.609, 0.017, 0.010],
  blush: 0.235,
})
```

## 比較画像

左が v2、右が v3。両方に [highway3d の daylight](../../highway3d/studio.mjs) を使い、同じカメラで順に撮影。v2 は本番の材質、v3 は上の設定。車内は [van.glb](../../cars3d/out/van.glb) に座らせた確認用の構図。DM-021 の映像自体は差し替えていない。

| 見るところ | 画像 |
| --- | --- |
| 顔と髪 | [正面](out/review/front.jpg) ・ [斜め](out/review/angle.jpg) ・ [真横](out/review/side.jpg) ・ [後ろ](out/review/back.jpg) ・ [目と口のアップ](out/review/detail.jpg) |
| 姿勢と服 | [上半身](out/review/upper.jpg) ・ [手と時計](out/review/hand.jpg) ・ [全身](out/review/full.jpg) |
| 運転席 | [正面](out/review/cabin.jpg) ・ [ハンドルまで](out/review/drive.jpg) |
| 表情 | [怒り](out/review/angry.jpg) ・ [叫び](out/review/shout.jpg) ・ [にやける](out/review/smirk.jpg) ・ [泣き顔](out/review/cry.jpg) |
| 条件の確認 | [光を反転した顔](out/review/light_left.jpg) ・ [光を反転した上半身](out/review/upper_left.jpg) ・ [両方とも VRM 単体](out/review/plain.jpg) |

[水無瀬との比較](out/review/minase.jpg) だけは左が水無瀬 v8。カメラの距離と画角をそろえ、高さをそれぞれの顔に合わせた。水無瀬には v8 の look と minase8.mjs の車内の補助光、金森には上の設定を使った。絵柄を比べるための一枚。

## 作り直す

このフォルダで実行する。g++、C++17、libpng、make、Node.js 22、Playwright 1.63 と Chromium を使用。Three.js r180、three-vrm 3.4.2、glTF Validator 2.0.0-dev.3.10 は既存の `../kanamori/.cache/v2/node_modules/` を読み込む。手元にないときはこのフォルダの node_modules に同じ版を置ける。v2 のソース、VRM、姿勢、day.hdr、車と座席のデータをそのまま使う。

```sh
make model                  # 同梱の thumb.png で VRM を生成
make thumb                  # 今の正面を撮り直し、VRM 内のサムネイルを更新
make review                 # v2 / v3 の画像一式
make test                   # ファイルの照合と演技の確認
make time                   # 顔の描画時間を測る
make pair                   # 生成済みの ../out/minase_v8.vrm と並べる
# まとめて順番に実行する場合は make all
```

一部の角度だけを見る場合は、生成後に `TMPDIR="$PWD/.tmp" node render.cjs front angle side`。一度に使う描画画面は一つ。[studio.mjs](studio.mjs) の shots にカメラと表情の値をまとめた。`make` は [v2 の出力処理](../kanamori/v2/export.h) と [髪の中心線](../kanamori/src/hair.h) から必要部分を .tmp に取り出す。v2 の元ファイルは読み取りだけ。

### 見比べて直したところ

3回目の直しは服と顔に絞った。[各回の見比べ](REVIEW.md) に、6枚を毎回原寸で見て、5回確認した結果を記録した。

- [tailor.h](tailor.h) でうろこの大きさを v2 の約4分の3に戻し、上のふちに光、下のふちに影を描いた。わきやひじの深い影は、しわと一緒に動く。[look.mjs](look.mjs) で光源と見る向きから、袖とえりの丸みに沿う赤い反射を作る。黒シャツの胸には薄い光を足した。
- [portrait.h](portrait.h) で肌の地色を保ち、オレンジベージュの影を鼻、目元、ほお骨、下くちびる、髪、あごの下に置いた。重なる所は濃い方だけを使う。耳も同じ2色。鼻先とほおの赤みは薄く、鼻すじ、ほお、下くちびるに小さな光を残した。

前回から引き継いだ部分は次の通り。

- [detail.h](detail.h) で白目を明るくし、上まぶたと一緒に動く細い影を残した。歯のすき間からは口の中が見える。上下の歯が近い間だけ [look.mjs](look.mjs) でそこをうすい灰色にし、開くと舌の色が戻る。
- [groom.h](groom.h) で刈り上げにごく短い毛を散らし、下ほど地肌が見えるようにした。巻き髪の奥で交差する線を減らし、表面の細い毛束と先の細い毛は残した。

## 材質とほかの人物への広げ方

材質名は v2 と同じ16個。表では先頭の `Kanamori | ` を省いた。材質を兼用しているところだけ部品名も見る。

| 材質名 | look の役割 |
| --- | --- |
| skin and goatee | face。描き込んだ影とほおの赤み |
| Sunlit skin | skin。耳・首・手などの肌 |
| Mahogany、combed copper | hair。髪の流れと光の帯 |
| dark taper fade | crop。短い毛と地肌の色 |
| dark amber irises | eye。ひとみの奥の色と光 |
| Tailoring、Calfskin、ruby snakeskin | cloth。布・革の面とふちの光 |
| Two sided fabric | cloth。毛先・爪・首の線などの兼用箇所は元の色 |
| Jewellery | metal。鎖・時計・眼鏡の枠やバックル |
| Amber tint、Lens reflections | glass。レンズと反射の透け具合を保持 |
| Contour、jaw outline、Fine lines | line。既存の輪郭と表情の線を保持。白目部分は eye |

1. 新しい人物のルートだけに `applyLook` を呼ぶ。車と小道具は外す。`roleOf(材質名, 部品名)` が判定できない材質はそのまま残る。例外は `roles: { '制服のボタン': 'metal' }` のように渡す。
2. 人物ごとに `skinSource` に元の肌の色と影の色を順に渡す。`colors.skinBase` と `colors.skinShadow` が仕上がりの色。顔と首、耳、手に共通で、ほかの人物ではその人の絵にある影を使う。元の2色は緑の値が明るいほうを先にする。仕上がりの色を省略すると元の色を保つ。
   - `colors.cheek` はほおに混ぜる色。`blush` はその強さで、0〜1。`cheeks` は変形前のメートル単位で、顔の中心から片ほおまでの横幅、ほおの高さ、横半径、縦半径。位置を省略すると赤みを足さない。
   - 従来の `colors` の face、skin、hair、crop、eye、cloth、metal、glass は元の色に掛ける色。白なら元の色を保つ。
3. 光源を渡せば方向と色を追う。手動なら sun を省き、`light.keyDir.value.set(x, y, z).normalize()` で人物から光源への向きを決める。`outline: false` はふちの追加の暗さだけを切る。元の輪郭線は残る。
4. 警察官・店員・後ろの運転手・神主は、まず色とほおの位置を合わせて正面と横顔を確認する。帽子や制服のふちは別に調整する。キララの巻き髪は束の中心線と毛先の向きから作業する。毛束を細く分ける処理は共通にできるが、髪の形、目や口の位置、服の縫い目は各人の形に合わせる。ほかの人物の VRM は今回変更していない。

## 互換性と描画時間

[構造の照合](out/review/checks.json) では、骨55本の名前・親子関係・初期位置と逆バインド行列、揺れの設定、表情の割り当てが v2 と一致。25部品の名前、材質の順番、表情のある部分の元の頂点・骨の重み・三角形・75組の頂点移動量まで照合した。VRM の利用条件も元のまま。glTF Validator はエラー0件。肌に MToon と KHR_materials_unlit を併記するため、v2 と同じ警告が1件出る。

[演技の検査](out/review/motion.json) では、ブラウザ内で VRM の読み込み先だけを切り替えた。運転席の共通処理で90コマ、poses.json の7姿勢、母音5個を含む17操作で、骨の変換行列と表情の重みの最大差はともに0。各話の全カットや動画の書き出しは未確認。

最終ファイルは 18,812,196 バイト。263,875 頂点、441,990 三角形。輪郭を含む描画単位は v2 と同じ71個。

| 顔のアップ、1コマの中央値 | v2 | v3 と look.mjs | 比率 |
| --- | ---: | ---: | ---: |
| 1080 × 1920 | 260.40 ms | 304.45 ms | 1.17 倍 |

[全測定値](out/review/timing.json)。Chromium のソフトウェア描画（llvmpipe、3スレッド）を使った。各版とも最初の5コマを除き、同じ30コマを交互に描画。コマごとに先に描く版を入れ替えた。頭・視線・口の更新、描画、JPEG 変換までを計測した。読み込み、車、字幕、ファイル保存、動画の圧縮は含まない。端末やカットによって時間は変わる。

## 残る点

- 真横では、あごと首の影の色が近く、境が少し見えにくい。
- [VRM 単体](out/review/plain.jpg) では歯のすき間から舌の赤みが見える。灰色の線は `look.mjs` を使ったときに出る。
- 肩と袖のつなぎ目で柄の向きが変わる。手の甲と指の根元にも元の面の境目が少し残る。
- 泣き顔の涙は v2 と同じ表情の一部。髪の束は頭の骨に追従する。揺れを追加していない。
- 肌の色の指定は、ブラウザ上で2人分の色見本を同時に描いて、肌・影・ほおがそれぞれ指定色になることを確認した。ほかの5人の実際の顔や動画全体でのちらつきは未確認。
