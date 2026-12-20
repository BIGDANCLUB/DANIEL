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
