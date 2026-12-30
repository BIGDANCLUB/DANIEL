# DM-020　園内放送

[three.js での確認画像（全14カット）](out/board.jpg)　／　[台本 v2](../dm020/script_v2.md)

単位は m、上は **+Y**。座標は各ファイルの `World` を基準に XYZ 順で記載。正面から撮るとカメラは **+Z** 側、画面右が +X。6点とも GLB 単体で読み込める。人物、カメラ、照明、動作クリップは含まない。

| GLB | 原点と向き | ノード | 容量（B） |
| --- | --- | --- | ---: |
| [room.glb](out/room.glb) | 放送室の床中央。手前と上が開いている。幅3.2 × 奥行2.6 × 高さ2.5。床板の下端は Y = −0.04 | `Interior`、`Desk`、`Console`、`Stand`、`Mic`、`MicTip`、`OnAir` | 7,150,524 |
| [speaker.glb](out/speaker.glb) | 外壁の取付面 Z = 0 とホーン中心軸の交点。開口は +Z、幅0.32 | `Bracket`、`Horn` | 505,008 |
| [donuts.glb](out/donuts.glb) | 箱底の中央。ふたのヒンジは −Z 側。手持ち用と落下用は箱の左右 | `Box`、`Bitten`、`Dropped` | 4,993,236 |
| [tag.glb](out/tag.glb) | ひもの上端。紙は下へ垂れ、印刷面は +Z。紙幅0.05 × 高さ0.08、紙の下端は Y = −0.114 | `Tag` | 294,676 |
| [houses.glb](out/houses.glb) | 2軒の中間、外壁の正面と地面の交点。道路側が +Z、軒を含め幅10。外観と窓奥の演技スペースを収録 | `West`、`East`、`Win1`〜`Win4`、`Sit1`〜`Sit4` | 7,194,244 |
| [ticket.glb](out/ticket.glb) | A5 縦の中央。幅0.148 × 高さ0.210。罫線が +Z、上端が +Y。裏は無地。わずかに反らせてある | `Ticket` | 340,576 |

## 放送室とマイク

先生の両足の中央を空ノード `Stand`（0, 0, −0.35）に合わせ、**+Z を向いて**話す。机の天板は Y = 0.76、先生側の縁は Z = 0.06。マイク先端中央の空ノード `MicTip` は（0, 1.28, −0.06）。先生側に0.12張り出す。曲げた首とヘッドは `Mic` にまとめ、支点を台座（0.091, 0.874, 0.283）に置いた。右の窓の外は明るい庭の絵。時計は9時40分。

`OnAir` は `Console` の子で、専用の発光材質を持つ。初期状態は点灯。屋外スピーカーの `Horn` は（0, 0, 0.18）を支点に小さく振動させられる。金具と後部は固定。

## ドーナツと値札

- `Box` は開いた6個用の箱、敷き紙、残り1個、くずをひとまとめにした。箱だけのカットでは `Bitten` と `Dropped` を非表示にする。
- `Bitten` と `Dropped` は直径約0.085の同じメッシュを共有。各原点は穴の中心、チョコ側は +Y、かじり口は −Z。初期位置は順に（−0.218, 0.01435, 0）、（0.218, 0.01435, 0）。手の子にした後はローカル位置を持ち方に合わせて設定する。水平に落ちた状態では原点の Y を路面高 + 0.01435 にする。
- `Tag` の原点を服に固定し、Z 軸で左右、X 軸で前後に振る。「SALE」「¥980」の面が服の外を向くよう親側で回す。

## 道向かいの窓

正面から左順に1〜4。各 `Win` は手前のガラスと枠、取っ手を含む。閉じた初期位置から **X に +0.79** で右の固定ガラスと重なる。左側の開口に人物を置く。腰の目印 `Sit` は各家の子なので、別の親に人物を置く場合は `getWorldPosition()` で変換する。顔は +Z へ。

| 窓 | 腰の目印 | X | Y | Z |
| --- | --- | ---: | ---: | ---: |
| Win1 | Sit1 | −3.985 | 3.693 | −0.268 |
| Win2 | Sit2 | −1.825 | 3.693 | −0.268 |
| Win3 | Sit3 | 1.015 | 3.819 | −0.268 |
| Win4 | Sit4 | 3.175 | 3.819 | −0.268 |

## three.js から使う

`hoso3d/` にあるモジュールから読む例。照明付きの `scene` を用意し、`three` と `three/` を import map などで解決する。ほかの舞台にも同名の `World` があるので、ノード検索は各 GLB の中で行う。

```js
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish } from '../highway3d/studio.mjs'

const loader = new GLTFLoader()
async function model(name) {
  const url = new URL('./out/' + name + '.glb', import.meta.url)
  return finish((await loader.loadAsync(url.href)).scene)
}

const room = await model('room')
scene.add(room)
const lamp = room.getObjectByName('OnAir')
lamp.material = lamp.material.clone()
function broadcast(on) {
  lamp.material.emissiveIntensity = on ? 1.15 : 0
  lamp.material.color.setScalar(on ? 1 : 0.14)
}

const houses = await model('houses')
const panes = [1, 2, 3, 4].map(i => {
  const pane = houses.getObjectByName('Win' + i)
  const closed = pane.position.x
  return fraction => { pane.position.x = closed + 0.79 * fraction }
})
// 屋外のカットで houses を scene に置いてから、0〜1 で個別に操作
panes[0](1)
```

## 再生成と検査

このディレクトリで順に実行する。`build.py` にファイル名の語幹を渡すと選んだ物だけを生成する。`node probe.cjs room speaker` のように対象を絞ると、確認画像は `.tmp/board.jpg` に出る。

```sh
mkdir -p .tmp
export JOBS=1 TMPDIR="$PWD/.tmp" TMP="$PWD/.tmp" TEMP="$PWD/.tmp"
nice -n 5 python3 -B build.py
nice -n 5 node check.cjs
nice -n 5 node probe.cjs
rm -r -- .tmp
```

- Blender Python（bpy 5.3.1）、NumPy、Pillow と、[town3d](../town3d/mesh.py) の形状生成・頂点陰影処理を使用。Blender でメッシュと階層を組み、glTF 書き出し後に材質と画像を埋め込む。圧縮用デコーダーは不要。
- [check.cjs](check.cjs) は glTF Validator、必須ノードと容量を検査。全6点でエラー0件、警告0件。埋め込み画像の合計は 3,609,852 B。
- [probe.cjs](probe.cjs) と [views.mjs](views.mjs) は Playwright の Chromium で実行。[pickup3d](../pickup3d/views.mjs) と同じ HDR、環境光、太陽の向き・強度で描画し、寄りには補助光を使用。寸法に加え、全窓で閉時にガラスに当たり、開時に腰上0.55から道路側へ視線が通ることを検査する。
- 木、床、外壁、コンクリート、屋根と確認用の空は [town3d の既存 CC0 素材](../town3d/LICENSES.md) を使用。掲示物、値札、箱の柄、青い紙などはスクリプトで作図。印刷文字には Noto Sans CJK JP の描画画像を使用。
