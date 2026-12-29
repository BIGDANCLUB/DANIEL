# 水無瀬 v8（2026-12-29）
ユーザー「この動画参考にポリゴン数、パーツ数に合わせて作り直して。画風もこの感じがいい。キャラの絵は変えないで」。設計は [SPEC.md](SPEC.md)。
- **数**：四角 55,594・三角 1,572・部品 466（参考動画 53,254・8,572・451）。骨84・表情27・動き11は v7 と同じ名前。
- **顔は2案**：A＝`head/head.glb`（元絵に忠実）、B＝`head/head_b.glb`（あご 2.5mm 短く丸い、目が縦に約6%大きい）。
- **髪**：[hair/](hair/README.md)。元絵の線を点の表（lines.py）に写して計算（ユーザーが送ってくれた説明図の方法）。直す時は表の数字を変える。
- **体・服・靴**：[body/](body/README.md)。**合体**：`cd merge && python3 assemble.py ../../out/minase_v8.vrm ../head/head_b.glb`（hair.glb があれば髪は自動で差しかわる）。out/ は git に入らないので、使う前にこれで作る。
- **質感**：[look/look.mjs](look/look.mjs)。`applyLook(root)`。青紫の影・細い筋の髪・ゆれ（uTime / uSway）・車内用の顔の光（uKeyC ほか）。v8 の材質は、これを通さないと正しく見えない。
- **動画で使う**：`import { minase } from '../cpp_avatar/minase8.mjs'`（使い方は minase.mjs と同じ。17話の運転席で確認ずみ）。
- **確認**：`cd look && node probe.cjs …/studio.mjs shots …`（静止画・網目）、`node show.cjs`（お披露目の動画）。
## ユーザーの指摘（守る）
あごがとがる・目が冷たい（下が平ら、暗い一色）は×。髪は「参考映像の通り、サラサラ感を突き詰めて」：同じ太さの管を並べた「かぶと」は×。ゆれと骨の重みは場所だけで決める。
