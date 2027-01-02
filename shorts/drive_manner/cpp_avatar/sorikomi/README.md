# 28話「あおる男」 sorikomi v1

[VRM 1.0](out/sorikomi_v1.vrm) ・ [原画と修正版](out/review/gap_v2.jpg) ・ [全身と顔の一周動画](out/review/turn.mp4) ・ [セダンの運転席](out/review/driving.jpg) ・ [全表情](out/review/expressions.jpg)

原画は [A案の回転図](../../art/sorikomi3d/spin/)。身長はサンダル込み約178cm。人型52本と補助骨3本は金森 v3 と同じ名前・親子関係・初期位置・向き。顔と手を動かす既存のコードを使える。作者は「ざまぁドライブ」。利用は作者のみ、商用は `personalProfit`、再配布不可。

## 読み込みと立ち姿

以下は `shorts/drive_manner/` の各話フォルダ内のモジュールから使う例。`file` は VRM の絶対 URL。`applyLook` は読み込み後、最初の描画前に人物だけに一度呼ぶ。

```js
import { person } from '../lot3d/cast.mjs'
import { file } from '../cpp_avatar/sorikomi/driver.mjs'
import { applyLook } from '../cpp_avatar/sorikomi/look.mjs'
import { plan } from '../omairi3d/gait.mjs'
import { walk } from '../cpp_avatar/sorikomi/walk.mjs'

const p = await person(file)
scene.add(p.r)
applyLook(p.r, { sun })
const gait = walk(p.r, p.b)

function standAt(t) {
  const step = plan(t, 0, 2, 1.1, 0.4)
  p.place(0, step.d, 0)
  gait.step(step)
  p.head(-0.17, 0.18, 0)
  p.face({ smug: 0.85 }, { amp: 0.5, w: { aa: 0.55 } })
}
```

- VRM を直接読む場合は `import { load } from '../sa3d/look.mjs'` と `const g = await load(file)`。ルートは `g.scene`、表情は `g.userData.vrm.expressionManager`。
- 毎コマ最初に `p.place(x, z, yaw)` で姿勢を戻す。手は `p.hand`、両手は `p.both`。内部は [reach](../../dm006/film/props.mjs)。[指さしなどの5姿勢](sheets.mjs) に実例がある。
- [legs](../../omairi3d/gait.mjs) はそのまま呼べる。金森の足首と膝は初期位置が前後にずれているため、接地を合わせる場合は、上の例のように `legs` を内部で呼ぶ `walk` を使う。距離と歩幅はメートル。足裏を固定する区間をテストし、かかとを上げる区間は計測から外した。

## 黒いセダン

```js
import { loadCar } from '../cars_v2/load.mjs'
import { sorikomi } from '../cpp_avatar/sorikomi/driver.mjs'
import { applyLook } from '../cpp_avatar/sorikomi/look.mjs'

const sedan = await loadCar('sedan', { color: 0x090b10 })
scene.add(sedan)
const car = sedan.getObjectByName('Car')
const d = await sorikomi(car)
applyLook(d.actor, { sun })
d.pose({ turnHead: -0.25, pitch: 0, lean: 0, steer: 0 }, { smug: 0.8, ih: 0.6 })
```

`driver(car)` も同じ関数。戻り値の `group` はすでに車に追加済みで、`actor` が人物、`vrm` が VRM 本体。腰と手は車の `driver_hip`、`steering_center`、`steering_axis`、`steering_radius` に合わせる。`pose` の角度はラジアンで、`steer` は手の位置を回す。車側のハンドルの回転は場面側で行う。

`pose` は両手と [liveBelt](../live_belt.mjs) を毎回更新する。別の演技を足す場合は、その後に `d.grip(角度)` で握りを戻せる。手を離す演技なら `grip` は省き、最後に `d.fit()` を呼ぶ。生の骨を動かした後で `vrm.update()` を呼ぶと正規化した姿勢で上書きされる。表情だけなら `expressionManager.update()` を使う。

## 表情

| 名前 | 動き |
| --- | --- |
| `smug` | 片方の口角を上げて見下す |
| `laugh` | 目を細め、歯を見せて笑う |
| `pale` | 黒目を小さくし、額に青い影を出す。look 適用時はまぶたまで青くなる |
| `sweat` | 額と両ほおに汗を出す |
| `aa ih ou ee oh` | 母音 |
| `blink blinkLeft blinkRight` | まばたき |
| `lookUp lookDown lookLeft lookRight` | 視線 |
| `angry happy sad surprised relaxed` | 金森 v3 と共通の表情 |

[litter3d の mouths と kFace](../../litter3d/cast.mjs) はそのまま使える。`mouths(actor)` は `aa` がある頬と唇の2描画部品、歯と舌の1描画部品を拾う。`kFace` の mood「smug」は従来の表情の合成で、口の重みも上書きする。新しい片笑いと母音を同時に使うときは上の `p.face`、`d.pose` または表情マネージャーでまとめて指定する。

## 確認

- [全身](out/review/overlay_body.jpg) と [顔](out/review/overlay_face.jpg) は左から原画、半透明の重ね合わせ、モデル。上から正面、45°、90°、背面。調整内容は [PROGRESS.md](PROGRESS.md)。
- [4方向の比較](out/review/gap_v2.jpg) は上が原画、下がモデル。[8組の拡大比較](out/review/angles_face.jpg) は各組の左が原画、右がモデル。最下段は水平の原画を参考に、モデルを下から30°、上から48°の角度で撮影。
- [立ち姿](out/review/standing.jpg) は左から怒鳴る、にやり、指さし、ぼうぜん、頭を抱える。[手と足](out/review/hands.jpg)、[水無瀬 v8・本人・金森 v3](out/review/compare_cast.jpg)、[追加の look なし](out/review/plain.jpg)。
- [運転席](out/review/driving.jpg) は前ガラス越し、開いた右窓、握り、後続車からの順。[車内正面](out/review/cabin.jpg) と [頭の隙間](out/review/clearance.json) も確認できる。隙間は車の天井と前席の面を1mmの格子に投影した近似値。
- [骨・口・Validator](out/review/checks.json)、[演技・歩行](out/review/motion.json)。[表情一覧](out/review/expressions.jpg) は無表情、全21表情、追加4表情と母音の20組を正面と斜めから撮影。

## 再生成

このフォルダで実行する。生成した VRM は一度 `.tmp/preview.vrm` にまとめ、骨・表情・Validator の検査後に `out/sorikomi_v1.vrm` と置き換える。C++17、libpng、Python 3、Node.js、Playwright と Chromium、FFmpeg を使う。Three.js、three-vrm、gltf-validator は既存の `../kanamori/.cache/v2/node_modules` またはローカルの `node_modules` を読む。元の金森のファイルは変更しない。

```sh
make model
make test
make review
make turn
```

`make all` は順番に実行する。動画は1080×1920、24fps、前半6秒が全身、後半6秒が顔。各フレームを直接 FFmpeg に渡す。出力先の `out/` はリポジトリの既存の Git 除外対象。

## 残る点

横顔に合わせたため、正面と背面では耳が原画より高く、正面のもみあげも短く見える。斜め前ではあごの線が原画より水平に近い。強く手を握ると親指の付け根に境目が出る。後続車からはヘッドレストで顔がほぼ隠れる。頭の隙間は正面・左右と28話の演技に合わせた6姿勢で計測した。全フレームの検査は行っていない。
