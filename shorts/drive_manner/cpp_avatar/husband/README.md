# DM-006　キララの夫 v1

[夫の VRM](out/husband_v1.vrm)　｜　[顔の確認](out/portrait.png)　｜　[着席姿勢](../../wagon3d/out/views/father.jpg)　｜　[夫とチャイルドシート](../../wagon3d/out/views/rearSeat.jpg)　｜　[警察官が来た後](../../aori3d/out/views/watch.jpg)

[店員 v2](../staff/README.md) の顔、髪、体格と骨格を使いました。エプロン、制服の襟、配膳用の小物と揺れ物を外し、グレーのパーカーに着替えています。フードの折り返し、ひも、前ポケット、袖口と裾のリブを作りました。

ワゴンの右後席で肩と首をすぼめ、目線を下げ、隣の子どもにときどき顔を向けます。キララが降りてもそのまま座り、警察官が来るとさらに小さくなります。発話はありません。

## 使い方

VRM 1.0 の初期姿勢は T ポーズです。ファイルの `extras.husbandPose` に座った時の局所回転と表情の値を入れました。座席に合わせた姿勢は [passenger.mjs](passenger.mjs) で適用します。ワゴンの車体に三点式ベルトも追加します。

```js
import {passenger} from './passenger.mjs'

const man = await passenger(wagonScene.getObjectByName('Car'))
man.pose(3.6, 0.45)
```

- `pose(t, shrink)` の引数は秒数と、体を小さくする強さ 0 〜 1 です。瞬き、首の向き、呼吸を更新します。回転角はラジアン、順序は ZXY です。
- 腰は [ワゴンの座席情報](../../wagon3d/out/seats.json) の 2 列目右に合わせます。車体の座標で X = −0.349、Y = 0.738、Z = −0.857 m です。シートベルトは座席に合わせた別のメッシュです。
- [舞台](../../aori3d/README.md) の `createSet()` はブレーキ時の車体の傾きに合わせ、夫とベルトを同じグループに入れています。舞台を使うときは `set.pose(t)` だけで更新できます。

## 再生成と検査

`shorts/drive_manner/cpp_avatar/husband/` から実行します。C++17、libpng、Python 3、NumPy、jsonschema、referencing、Node.js と FFmpeg を使います。[main.cpp](main.cpp) から店員の `src/` と `v2/` の部品を使い、[finish.py](finish.py) で [staff_v2.vrm](../staff/out/staff_v2.vrm) の顔の材質を取り込んで関節と表情の参照を整理します。

| コマンド | 処理 |
| --- | --- |
| `make model` | 手元のサムネイルを使って VRM を生成 |
| `make portrait` | ワゴンと [舞台の描画環境](../../aori3d/README.md#再生成) を使ってサムネイルを撮影し、VRM に埋め直す |
| `make schema` | VRM 拡張のスキーマ、関節参照、表情の割り当て、着席データを検査 |
| `make verify` | 上記と glTF Validator を実行 |

既存の `../staff/.cache/node_modules/` と `../staff/.cache/schemas/` を使います。初回に足りない場合は `make -C ../staff deps`、`make -C ../staff -f v2/Makefile model` で依存と店員 v2 を準備できます。検査スキーマは店員 v1 の `make -C ../staff verify` でキャッシュされます。夫の検査自体はネットワークを使いません。

[VRM の検査結果](out/schema.json) は VRM 1.0、人体ボーン 52、スキンの関節 52、表情 22、着席時の回転指定 43 です。[glTF Validator の結果](../../aori3d/out/validation.json) はエラー・警告とも 0 です。

[素材と利用条件](LICENSES.md)
