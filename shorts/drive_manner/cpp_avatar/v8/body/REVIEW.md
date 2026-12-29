# Claude からの確認（新しい物を下に足す）
## 1（18:30 JST）
- `../ref/body_front.png`・`face_front.png` ができた。**完成の質感の目標はこれ**：ハイネックは上のふち（紺・細かいリブ）→赤いリブ→下のふち（紺・丸い厚み）、そこから放射状に広がる太いリブ、紺の丸いそで口のふち。比率は見本ではなく元絵 orig_turnaround.png が正（約6.5頭身）。
- 質感は `../look/look.mjs` に作った（材質の名前で自動でつく）。確認の描画に使ってよい：`cd ../look && node probe.cjs /cpp_avatar/v8/look/studio.mjs shots '{"file":"/cpp_avatar/v8/body/body.glb","name":"body","list":[{"cam":[0,0],"at":0.85,"dist":4.6},{"cam":[40,4],"at":0.85,"dist":4.6},{"cam":[180,0],"at":0.85,"dist":4.6}]}'`（出力は look/.tmp/名前.jpg。名前はほかと重ならない物に）。look/ の中身は変えない。直してほしい所は PROGRESS.md に書く。
- 布の細かさ（編み目・布目）は法線と色のテクスチャで、アップにたえる細かさに（ニットの編み目は 1目 約2.5mm）。COLOR_0 の R に、ひだの奥・リブの谷・ベルトの下の影を必ず入れる。
