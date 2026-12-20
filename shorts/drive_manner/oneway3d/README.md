# DM-005「一方通行を 逆走した男」

[確認ページ](out/index.html)　[動きと音の確認動画](out/motion.mp4)　[見本16枚](out/overview.jpg)　[確認画像44枚](out/views/)　[素材の出どころ](LICENSES.md)

大通りと一方通行の道がつながった、ひと続きの丁字路です。**道路と町だけを使うときは [oneway.glb](out/oneway.glb)** を開きます。**人、車、信号、窓、後ろのカメラを一緒に動かすときは [stage.mjs](stage.mjs)** を読みます。車と人物は前の話のモデルを読み込みます。

[台本 v1](../dm005/script_v1.md) と今回の指定に合わせて、初期設定ではハザードと白い後退灯を使います。[第2稿](../dm005/script_v2.md) 用に白い後退灯だけで自転車を待ち、角の店の店員が誘導する設定も用意しました。確認動画は初期設定です。大通りへバックする場面は危険な行動を描いています。運転の手本にはしないでください。

[![交差点からセダンの左折まで](out/overview.jpg)](out/index.html)

## 見たい場面を開く

確認ページは同じフォルダに動画と画像を置いて、手元のブラウザで開けます。画像を選ぶと拡大します。左右キーで前後に移動し、Esc キーで閉じます。

| 場面 | 確認画像 |
| --- | --- |
| 片側2車線の大通り | [上から](out/views/above.jpg)・[丁字路全体](out/views/map.jpg)・[横から](out/views/side.jpg)・[車の高さ](out/views/avenue.jpg) |
| 信号と車列 | [青](out/views/green.jpg)・[黄](out/views/yellow.jpg)・[赤](out/views/red.jpg)・[停止線](out/views/queue.jpg) |
| 一方通行の道 | [入口](out/views/entrance.jpg)・[進入禁止](out/views/noEntry.jpg)・[一方通行](out/views/oneWay.jpg)・[路面の矢印](out/views/arrow.jpg)・[住宅と塀](out/views/lane.jpg) |
| 左折と鉢合わせ | [左折](out/views/into.jpg)・[逆走](out/views/wrongWay.jpg)・[真上](out/views/meet.jpg)・[鼻先](out/views/close.jpg)・[金森の目線](out/views/inside.jpg)・[セダンの窓越し](out/views/fromWindow.jpg) |
| こわもての男 | [閉じた窓](out/views/shut.jpg)・[半開き](out/views/half.jpg)・[顔を出す](out/views/window.jpg)・[腕組み](out/views/folded.jpg)・[サングラス](out/views/glasses.jpg) |
| バック | [振り向く](out/views/glance.jpg)・[ハザード](out/views/hazard.jpg)・[後ろの映像](out/views/monitor.jpg)・[停止中](out/views/waiting.jpg)・[曲がるガイド線](out/views/guides.jpg) |
| 43.6秒を同じ位置から比較 | [車が続き、待ったまま](out/views/constant.jpg)・[車が途切れ、バックで出る](out/views/backOut.jpg) |
| 大通りへ戻る | [車が途切れる](out/views/clear.jpg)・[向きを変える](out/views/turn.jpg)・[車線に沿って止まる](out/views/straight.jpg)・[前進](out/views/away.jpg)・[セダンの左折](out/views/legal.jpg) |
| 第2稿用 | [白い後退灯](out/views/reverseOnly.jpg)・[自転車を待つ](out/views/cyclist.jpg)・[店員](out/views/helper.jpg)・[誘導](out/views/guiding.jpg) |

## 道と車の置き方

長さは m、上は +Y です。道路の中心は X=0、Z=0 で交わります。モデル上の車の正面はローカルの +Z です。上から見るときに +Z を画面の上にすると、金森は左から右へ走り、左折して画面の上へ進みます。

- 大通りは X 軸に沿います。Z=5.25、1.75 は −X へ、Z=−1.75、−5.25 は +X へ走ります。入口側の縁石は Z=7.5 です。入口の角は丸く広げました。
- 細い道は +Z に伸び、奥から大通りへ向かう **−Z が正しい向き** です。直線部は縁石の間が3.40 mです。両側に戸建て、塀、門、電柱、架線、植栽、側溝を配置しました。
- 2台の停止位置はミニバンが (X=0.142, Z=22.50, Y回転=0)、セダンが (X=0, Z=28.45, Y回転=π) です。鼻先のすき間は約70 cmです。ミラーを含む幅は約2.34 mと約2.38 mで、横には並べません。
- ミニバンは車体中心が Z=13.40、後端が Z=10.90 でいったん停止します。後輪の軸を基準に、直進から旋回まで曲がり方を徐々に変えます。元の車線では X=6.63、Z=5.25、Y回転=−π/2 で止まり、前進に切り替えます。
- 丁字路自体には信号を置いていません。X=±32 の横断歩道に計4台の信号機があります。小型車、ワゴン、セダン、配送車、大型トラックが別々の速さと車間で走ります。赤になると手前の車は停止線で止まり、通過済みの車は先の横断歩道で止まります。

### 標識と路面の矢印

[標識令の別表第二・第六](https://laws.e-gov.go.jp/law/335M50004002003) と [国総研の標識の図](https://www.nilim.go.jp/lab/bcg/siryou/tnn/tnn0848pdf/ks084812.pdf#page=9) を参照し、[pavement.py](pavement.py) で板、白い縁、矢印、支柱と取付金具を作図しました。文字入りの補助標識はありません。

| GLB の名前 | 寸法と向き |
| --- | --- |
| `NoEntry303` | 車両進入禁止。直径60 cmの赤い円に幅50 cm、高さ12 cmの白い横棒。大通りから見て左に置き、近づく車から見えるように少し振りました。[警察庁の交通規制基準](https://www.npa.go.jp/laws/notification/koutuu/kisei/kisei20260316-2.pdf#page=71) |
| `OneWay326A` | 一方通行。横60 cm、縦35 cmの青い板に白い縁と長さ50 cmの白い矢印。Z=18.8 で道路と平行に置き、先端を −Z に向けています。[標識板の設置角度](https://www.kictec.co.jp/varieties-road-sign/installation-angle.php/) |
| `Direction204` | 白い直進矢印。全長5 m、先端部の幅45 cm、軸の幅15 cm。先端は Z=13.36、33.6、55.5、76.1 です。4本とも −Z を指します。[道路施設の矢印標示図](https://www.douroshisetsu.co.jp/wp-content/themes/douro-shisetsu/pdf/kukakusenzu.pdf#page=1) |

色は昼光の下で見分けやすい赤・青・白に調整しました。塗料の測色試験や反射性能の認証は行っていません。

## 撮影で使う

次の例は `shorts/drive_manner/` を起点にしています。three.js、three/ と @pixiv/three-vrm 用の import map は [render.cjs](render.cjs) にあります。書き出し用の全カメラは [views.mjs](views.mjs) の `shots` です。下の例はミニバンの運転席から見た2台の対面を描きます。

```js
import * as T from 'three'
import { daylight } from './highway3d/studio.mjs'
import { createSet, reflections } from './oneway3d/stage.mjs'

const scene = new T.Scene()
const renderer = new T.WebGLRenderer({ antialias: true })
renderer.setSize(1680, 1000)
document.body.appendChild(renderer.domElement)
const light = await daylight(scene, renderer, 3072)
const set = await createSet({ flow: 'signal' })
scene.add(set.root)
const probe = reflections(renderer, scene, set, 256)
const camera = new T.PerspectiveCamera(44, 1.68, 0.012, 450)

function draw(t) {
  set.pose(t, { pov: 'van' })
  probe.update()
  const point = (x, y, z) => set.van.localToWorld(new T.Vector3(x, y, z))
  camera.position.copy(point(-0.306, 1.486, 0.366))
  const target = point(0.058, 1.001, 5.77)
  camera.lookAt(target)
  light.focus(target.toArray(), 13)
  set.monitor.update(renderer, scene)
  renderer.render(scene, camera)
}
draw(10.79)
```

- `set.pose(t)` は秒数から全体を置き直します。ひとつ前のコマは不要です。戻り値の `state` が2台と人物の状態、`surrounding` が周囲の車、`vanLamps` と `sedanLamps` がそのコマで点灯している合図とブレーキです。
- `set.pose(set.sample(43.6, 'constant'))` は車が流れ続ける画です。`set.pose(set.sample(43.6, 'signal'))` は車が切れて金森が出る画です。`createSet({ flow: 'constant' })` なら最初から最後まで青で、金森は後退を再開せず待ち続けます。編集で待ち時間を延ばすときにも使えます。
- `set.signal.set('green')`、`'yellow'`、`'red'`、`'off'` で全灯器を切り替えられます。色だけ変えるときは `pose` の後に呼びます。次の `pose` で台本どおりに戻ります。車列も止める場合は `flow: 'signal'` を使います。
- `set.glass.set(0)` でセダン右前の窓を閉め、`set.glass.set(1)` で全開にします。途中の値も使えます。元の窓の湾曲に沿って上端と切り口を動かします。
- 運転席の目線では `pov: 'van'` または `pov: 'sedan'` でその運転手とベルトを隠します。顔も撮るときは `pov` を省きます。`set.pose(t, { kanamoriFace: { aa: 0.3 }, kowamoteFace: { angry: 0.8 } })` のように表情を上書きできます。`actors: false` で主役2人を省けます。
- `set.monitor.update(renderer, scene)` は後退中に、車体後端の `set.monitor.camera` から描いた映像をダッシュボードに反映します。モニターが映らない撮影では省略できます。ガイド線は後ろのカメラ専用のレイヤー5に置き、前輪の角度とホイールベースから曲がり方を計算します。使い終えたら `set.monitor.dispose()` と `probe.dispose()` を呼びます。
- `createSet({ hazards: false })` は白い後退灯だけを使います。`createSet({ version: 'v2' })` ではさらに [bicycle.glb](out/bicycle.glb) と店員を読み、車が途切れてから自転車を待ちます。自転車の通過と店員の動きは [crossing.mjs](crossing.mjs) にあります。`constant` での交通量比較では2人を非表示にします。

### 動きと効果音の秒数

秒数は [motion.mjs](motion.mjs) の実時間です。[out/cues.json](out/cues.json) の `cues` が主な節目、`events` が音ごとの開始秒と長さです。

| 時刻 | 動き |
| --- | --- |
| 0〜10.30 | 大通りを進み、2.65秒で左折開始。セダンが9.48秒に止まり、9.65秒に[短く1回鳴らす](out/horn.wav)。金森は10.30秒に停止 |
| 11.05〜18.46 | 12.16秒までに窓が開く。こわもての男が顔を出し、あごを動かして座席に戻る。腕を組む |
| 18.54〜27.20 | 後退に入れて白い後退灯、左右同時の点滅と警告音を開始。19.00秒から約9.1 m下がり、歩道の手前で停止 |
| 27.20〜39.10 | 車列を待つ。31.42秒から右手を上げてサングラスを下げる。34秒に黄、37秒に赤。第2稿では37.69秒に自転車が正面を横切る |
| 39.10〜48.54 | バックを再開し、47.90秒に元の車線に沿って停止。48.16秒に後退灯と警告音が消え、48.54秒から前進 |
| 45.60〜57.60 | セダンが進み、出口でいったん止まる。大通りの信号は50.35秒に青に戻る。セダンは51.90秒から左折 |

[バックの警告音](out/reverse.wav) は長さ0.18秒、間隔0.89秒です。停止中も後退に入っている間は鳴ります。`soundCues('constant', 長さ)` で待ち時間を延ばした場合も計算できます。2種類の効果音は48 kHz、16 bit、モノラルです。ハザードは左右同時に0.36秒ずつ点灯と消灯を繰り返します。

確認動画は57.6秒の動きから18カットを抜き出し、移動と待ち時間を短くした **25.375秒、1280×720、24 fps** の動画です。[カットごとの時刻](out/edit.json) と [確認動画用に鳴らし直した時刻](out/movie.json) を分けて保存しています。本編のせりふ、字幕、口パク、音楽は入れていません。

## 検査と書き出し時間

- [GLB の検査結果](out/stats.json) では道路と町が **346,855三角形**、追加の自転車と乗り手が **26,218三角形** です。glTF Validator のエラー・警告はどちらも0件です。
- [動きと車間の検査結果](out/checks.json) の `time` は表示対象のメッシュを全部足した数です。既定の `detail: 21` で0秒の時点では、主役2台と2人、一般車57台、接地影などを含めて **3,094,506三角形** です。カメラの外も数えます。静止画では入口から左右50 m、動画では25 m以内の一般車に近景モデルと運転手を使います。
- 2種類の流れを各57.6秒、毎秒60回、両端を含めて各3,457回調べました。ミラーを含む車体を上から囲む長方形を車の向きに合わせ、2台間、一般車同士、主役と一般車のすき間を計算しました。サンプルの間まで保証する連続判定ではありません。
- ミニバンと一般車のすき間の最小値は全体で **1.16 m**、大通りへバックする39.10〜47.90秒では **4.73 m** です。ミニバンと縁石の最小値は約18 cm、バックの最高速度は約5.86 km/hです。第2稿の自転車と車のすき間は最小約67 cm、店員の立ち位置を囲む一辺1.2 mの範囲と主役の車は最小約1.08 mです。
- 後退灯とモニター、ハザードの左右、窓ガラスの高さ、顔と両手の位置、サングラス、信号の発光、矢印の向きも調べました。最後のカットはセダンまでの視線を一般車がふさがないことを全36コマで確認しました。動画は書き出したMP4を読み直し、全609コマの明暗、カットの切れ目、映像の急な飛び、効果音15回を検査しています。
- 町と車は昼の空を映し、細い道と大通りで反射を切り替えます。人物は既存のアニメ調です。運転姿勢と芝居はこの撮影位置に合わせました。全方向からの布、指、座席、ハンドルの接触まで計算する物理シミュレーションは含みません。

### 1コマの書き出し時間

縦1080×1920の PNG を5場面で各1回予熱した後、各3回ずつ測りました。15回全体の中央値は **2.043秒** でした。4論理CPU、Chromium 158.0.8127.88、Mesa llvmpipe、影の解像度3072での値です。読み込みと反射用の初期撮影を除き、姿勢の計算、描画、PNG 変換、転送、ファイル保存を含みます。[15回の記録](out/benchmark.json)

| 場面 | 主カメラに渡した三角形 | 1コマの中央値 |
| --- | ---: | ---: |
| 大通りの上空 | 2,476,263 | 2.115秒 |
| 2台の対面 | 2,164,296 | 2.054秒 |
| セダンの窓 | 1,433,290 | 1.793秒 |
| 後ろのカメラの画面 | 1,643,227 | 2.870秒 |
| 大通りに戻る所 | 1,568,271 | 1.495秒 |

三角形の欄は主カメラの描画分です。モニターの行では後方用カメラの描画時間も計測に含みます。

## 作り直す

`shorts/drive_manner/oneway3d/` で実行します。確認画像と動画を見るだけならビルドは不要です。

| 操作 | 結果 |
| --- | --- |
| `make models` | 道路と自転車の GLB を作成。道路は32サンプルで細かい陰影を計算 |
| `make verify` | モデルの形式、向き、車間、信号、人物、音の時刻を検査して [stats.json](out/stats.json)、[checks.json](out/checks.json)、[cues.json](out/cues.json) を更新 |
| `make views` | [out/views/](out/views/) に44枚の JPEG を出力。縦1080×1920、横1680×1000 |
| `make motion` | 検査後、全コマと効果音を作り直して MP4 と検査結果を出力 |
| `make bench` | 縦の PNG で1コマの書き出し時間を計測 |
| `make album` | 確認ページと見本画像を作成。幅390と1410ピクセルで全画像の読み込みと操作を検査 |
| `make all` | 上の6項目を順番に実行 |

画像を選ぶ場合は `node render.cjs meet window monitor`、小さな試し撮りは `node render.cjs --quick meet window monitor` です。動画は `node render.cjs --quick --motion` で各カットの最初・中間・最後を `.tmp/stills/` に出せます。途中で止まった場合は、撮影条件が同じなら `node render.cjs --motion --resume` で `.tmp/frames/` に残ったコマを再利用できます。特定のカットだけを直すときは [edit.mjs](edit.mjs) の名前で `node render.cjs --motion exit` としてから `--motion --resume` でつなぎます。モデルや全体の時刻を変えたときは `make motion` を使います。

生成環境は Python 3.13、NumPy、OpenCV、Pillow、embreex、Node.js 22、Playwright 1.63、Chromium、three.js 0.180.0、three-vrm、glTF Validator、FFmpeg と ffprobe です。[町の元画像と計算ライブラリ](../town3d/) は `.cache/polyhaven/` と `.cache/packages/`、three.js などは [staff](../cpp_avatar/staff/) の `.cache/node_modules/` から読みます。撮影には [cars3d](../cars3d/)、[highway3d](../highway3d/)、[merge3d](../merge3d/)、[cpp_avatar](../cpp_avatar/) の既存の出力と、[slope3d](../slope3d/) の生成コードを使います。
