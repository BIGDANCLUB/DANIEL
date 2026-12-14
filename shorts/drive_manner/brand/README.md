# 自業自得ドライブ（仮）

おすすめは **アイコンAとバナーA** です。運転席でにやりと笑った金森が、2枠をまたいで停めた車の前で肩を落としています。2枚を合わせると、得意げな顔から結末までがつながります。

## アイコン

![丸いアイコンと98px・48pxの比較](icons/compare.png)

下段は画像を等倍で開くと、左が98px、右が48pxです。アップロードには各案の正方形のPNG（800×800）を使います。

| 案 | 見どころ |
| --- | --- |
| [A](icons/a.png) | 暗い運転席で、眼鏡の上からこちらを見てにやり。小さくしても眉と歯が目立ちます。 |
| [B](icons/b.png) | 駐車場で横目を使い、片方の口角だけを上げています。 |
| [C](icons/c.png) | 駐車場を背に、あごを上げて笑っています。 |
| [D](icons/d.png) | 運転席で目を細めて、正面から挑発しています。 |

## バナー

![全体とスマホ表示の比較](banners.png)

| 案 | アップロード用 | タイトルなし | 確認用 |
| --- | --- | --- | --- |
| A　青緑の道路標識と3番・4番のロック板 | [完成版](banner_a/banner.png) | [背景](banner_a/background.png) | [枠付き](banner_a/safe.png) ・ [スマホ](banner_a/mobile.png) |
| B　街路を背景に、得意げな金森と笑顔の水無瀬 | [完成版](banner_b/banner.png) | [背景](banner_b/background.png) | [枠付き](banner_b/safe.png) ・ [スマホ](banner_b/mobile.png) |
| C　低い視点で見せる黒いミニバンと、うなだれる金森 | [完成版](banner_c/banner.png) | [背景](banner_c/background.png) | [枠付き](banner_c/safe.png) ・ [スマホ](banner_c/mobile.png) |

完成版と背景は2560×1440のPNGです。安全エリアは左から507px、上から509pxの位置で、幅1546px、高さ423pxです。上下の余白に1pxの差が出るので、上を509px、下を508pxにしました。枠付き画像は確認しやすいように外側を暗くしています。

## 名前を変える

このフォルダで次のコマンドを実行します。3案の完成版、枠付き、スマホ用、比較画像を上書きします。背景とアイコンはそのまま残ります。

```sh
node title.cjs "新しいチャンネル名"
```

Bは4文字までなら1行、5文字以上なら中央で2行に分けます。1行目の文字数を指定することもできます。次の例は「マナー違反」の後で改行します。

```sh
node title.cjs "マナー違反の末路" 5
```

名前を省くと「自業自得ドライブ」に戻ります。副題は `title.js` の先頭にあります。文字が多い場合は自動で横幅を縮めるので、変更後は `banners.png` で読みやすさを確認してください。

## 画像を作り直す

Node.js、PlaywrightのChromium、ImageMagickの `convert`、Noto Sans CJK JP、Noto Serif CJK JPを使います。必要なライブラリがない環境では、このフォルダで `npm install` と `npx playwright install chromium` を実行します。

```sh
node render.cjs
node prepare.cjs
node title.cjs
node verify.cjs
```

- `render.cjs` と `scene.js` は、指定のVRM、車と町のGLB、昼のHDRを使って `.work/` に描画します。金森の表情とポーズ、3・4番のロック板にはモデル付属の操作を使いました。店の看板などは描画時だけ無地にしています。
- `prepare.cjs` は、アイコンと比較画像、各案の背景を作ります。
- `title.cjs` は背景に文字を重ねます。文字と装飾、影を含めて安全エリアに収まるか調べます。
- `verify.cjs` は、PNGの寸法と容量、スマホの切り出し、安全エリア外が背景と一致するかを検査します。

モデルの設定については [金森の説明](../cpp_avatar/kanamori/README.md)、町の素材については [使用素材の一覧](../town3d/LICENSES.md) を参照してください。


## 決定（2026-12-14）
- アイコン：**案D**（眉を寄せて挑発）。アップロード用は `icon_final.png`（800×800）。
- バナー：**案B**（金森と水無瀬を左右に。題字は「ざまぁ／ドライブ」の2行、`node title.cjs "ざまぁドライブ" 3`）。アップロード用は `banner_final.png`（2560×1440）。
