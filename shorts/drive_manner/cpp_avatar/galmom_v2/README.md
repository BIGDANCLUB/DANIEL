# 姫野キララ v2

[ふだん着の VRM](out/galmom_v2.vrm) ・ [着物の VRM](out/kirara_kimono_v2.vrm) ・ [金森 v3 と並べた顔](out/review/kanamori.jpg)

## 読み込み先

| 衣装 | これまでのファイル | 新しいファイル |
| --- | --- | --- |
| ふだん着 | `galmom/out/galmom_v1.vrm` | `galmom_v2/out/galmom_v2.vrm` |
| 着物 | `kimono_kirara/out/kirara_kimono_v1.vrm` | `galmom_v2/out/kirara_kimono_v2.vrm` |

パスは `cpp_avatar/` から。元のファイルと本編は変更していない。

- ふだん着は VRMLoaderPlugin で読み、今までどおり [galmomPlayer](../galmom/player.mjs) に渡す。運転席では Car に追加する。位置や大きさの調整は不要。
- [kimonoKirara](../kimono_kirara/kimono.mjs) からの相対パスは `../galmom_v2/out/kirara_kimono_v2.vrm`。着物の姿勢、布合わせ、ベルトはそのまま使う。検査時はブラウザでこの URL の読み込みだけを差し替えた。

髪の細い筋や毛先、化粧、服の縫い目などは VRM に入っている。光源に合わせて髪、金属、レンズの反射を動かす場合は、最初の描画前に一度だけ [look.mjs](look.mjs) を呼ぶ。金森 v3 の処理にキララの肌と髪の色、ほおの位置を渡す。着物の生地と飾りの色は元のまま残す。

```js
import { applyLook } from './look.mjs'

// actor はふだん着の asset.scene または着物の actor。sun は平行光源。
applyLook(actor, { sun })
```

## 比較画像

左が v1、右が v2。金森との比較だけ左が金森 v3。同じ [daylight](../../highway3d/studio.mjs) とカメラで左右を順番に描画した。通常の比較は v1 の元の材質と、v2 に look を適用した状態。追加の光を使わない比較も用意した。

| 見るところ | 画像 |
| --- | --- |
| 髪と顔 | [正面](out/review/front.jpg) ・ [斜め](out/review/angle.jpg) ・ [真横](out/review/side.jpg) ・ [後ろ](out/review/back.jpg) ・ [目と口](out/review/detail.jpg) |
| 服と手 | [上半身](out/review/upper.jpg) ・ [ネイル](out/review/hand.jpg) ・ [ワゴンの運転席](out/review/drive.jpg) |
| 演技 | [怒り](out/review/angry.jpg) ・ [叫び](out/review/shout.jpg) ・ [びっくり](out/review/surprised.jpg) ・ [得意顔](out/review/smirk.jpg) ・ [まばたき](out/review/blink.jpg) |
| 着物 | [斜め](out/review/kimono_angle.jpg) ・ [上半身](out/review/kimono_upper.jpg) |
| VRM 単体 | [ふだん着](out/review/plain.jpg) ・ [着物](out/review/kimono_plain.jpg) |

## 手を入れたところ

[6回の見直し](REVIEW.md) に、画像を見て気づいたことと修正内容を記録した。

- [groom.h](groom.h) は v1 の巻き髪の中心線をたどる。巻きの内側と根元の色を濃くして、金色の細い筋と薄い光の帯を描いた。表面に浮く毛と先の細い毛は別々に形を作った。髪は元と同じく頭の骨に追従する。
- [portrait.h](portrait.h) では小麦色の肌に、目元、ほお骨、鼻すじ、下唇、あごの影を置いた。重なる部分は濃いほうの影だけを使う。上まぶたにだけ細いまつ毛を描き足し、まばたきに合わせた。
- [detail.h](detail.h) で琥珀のひとみにふちと放射状の筋、大小2つの光を描いた。アイシャドウ、二重の線、アイライン、グロス、ネイル、ピアス、ペンダント、サングラスにも色と反射を足した。
- [tailor.h](tailor.h) でひもと金色の留め具、ファスナー、リブ、シャツのえりと裾の厚みを作った。しわの位置に合わせて影の幅を変え、肩と前開きに縫い目を入れた。元の服の開きや丈を維持した。
- [pack.py](pack.py) は各 v1 の骨、表情、演技を含むファイルを土台にして、新しい部品のデータを入れる。着物は結い上げに v1 と同じ拡大と移動をかける。着物側の首の形、柄、布、かんざしは元のデータを使う。

## 再生成

このディレクトリで実行する。g++ と C++17、libpng、make、Python 3.10 以上と NumPy、Node.js 22、Playwright 1.63 と Chromium を使用。Three.js r180、three-vrm 3.4.2、glTF Validator 2.0.0-dev.3.10 は `../kanamori/.cache/v2/node_modules/` またはローカルの `node_modules/` から読む。元のソースと VRM、金森 v3、day.hdr、ワゴンも使用する。

```sh
make model   # 同梱のサムネイルで両方の VRM を作る
make thumb   # サムネイルを撮り直して入れ替える
make review  # 比較画像を描画
make test    # 構造の照合、glTF Validator、演技の比較
make time    # 衣装ごとに描画時間を測る
make all     # 上の工程を順番に実行
```

描画は一度に1つ。[studio.mjs](studio.mjs) で画角と表情を設定する。生成後に一部だけ撮るときは `TMPDIR="$PWD/.tmp" node render.cjs front angle kimono_upper`。中間ファイルは `.tmp/` にまとめている。

## 互換性と速度

[ふだん着の検査](out/review/checks.json) と [着物の検査](out/review/kimono_checks.json) で、各 v1 と骨52本の名前・親子関係・初期位置・逆バインド行列、表情と口の割り当て、材質、演技データが一致した。表情のある部品では元の頂点位置、骨の重み、三角形、97組の頂点移動量も一致。着物の柄の画像と衣装部品はバイナリで照合した。glTF Validator は両方ともエラー0件、警告0件。

[演技の検査](out/review/motion.json) では、元のプレイヤーでふだん着の7演技の全コマと、着物の9姿勢、腕組みや着座への移り変わり、歩行を再生。さらに母音5つを含む19操作を個別に試した。ふだん着693回、着物107回の比較で、骨の変換行列と表情の重みの最大差は0。着物の布や飾りなど19部品の頂点位置も最大差0。

| 顔のアップ | v1 の中央値 | v2 と look の中央値 | 比率 |
| --- | ---: | ---: | ---: |
| [ふだん着](out/review/timing.json) | 305.40 ms | 392.95 ms | 1.29 倍 |
| [着物](out/review/kimono_timing.json) | 486.95 ms | 569.75 ms | 1.17 倍 |

金森 v3 と同じ Chromium のソフトウェア描画（llvmpipe、3スレッド）で 1080 × 1920。各版の最初の5コマを除き、同じ30コマを交互に描いた。毎コマ先に描く版を入れ替えた。頭、視線、口の更新から JPEG 変換までを計測。読み込み、車、布の再計算、字幕、動画圧縮は含まない。ふだん着は上限に近く、端末や画角で比率が変わる。

## 残るところ

- 叫びで口を大きく開くと、舌と下唇の間に元の肌色のすき間が少し見える。口の動きと形は v1 を維持した。
- 真横ではあごと首の影が近い色になる。細い毛は遠くから見ると重なる。運転席では元と同じく後ろ髪の一部がヘッドレストに隠れる。
- 確認は比較画像と演技データで行った。本編全カットでの髪のちらつきは未確認。
