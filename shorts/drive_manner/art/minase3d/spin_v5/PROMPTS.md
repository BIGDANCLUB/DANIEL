# 水無瀬 ｜ 回転と表情の作画資料 v5

3Dモデルを作る前に、顔・髪・服の見え方を確認するための2D作画です。OpenAI の内蔵画像生成ツールを使いました。下に入力画像の順番、採用したコマ、実際の生成指示を記録しています。

## 見方

- `body/` は全身、`face/` は顔のアップです。各24枚のPNGで、ファイル名は画面の右側へ向く順に `000.png` から `345.png` までです。90°で画面右、180°で背中、270°で画面左を向きます。角度は作画の目標値で、厳密な実測値ではありません。
- `sheet.jpg` は全身の24方向、`face_sheet.jpg` は顔の基本8方向です。顔の動画には中間の16枚も使いました。
- `expressions.png` の上段は微笑み、歯を見せた笑顔、目を閉じた笑顔、口を開けた笑顔です。下段はおどろき、困り顔、怒り顔、悲鳴です。口を開けた笑顔は m6 に合わせて加えました。
- `compare_ref.jpg` は各組の左に元の静止画、右に今回の作画を置いています。構図が異なるので、特に m1 の見上げた顔と m3 の首を傾けた顔では、目・口・あごの形を見比べてください。
- 全身と顔の動画はどちらも縦1080×1920、24 fps、音声なしです。1枚を6フレーム、1周を144フレームとし、同じ順で3回繰り返しました。1周6秒、全部で18秒です。個々の絵を確認できるよう、切り替え時に絵を混ぜていません。

## 参考にした絵

静止画の名前は `shorts/drive_manner/art/minase_ref/frames/` 内のファイル名です。衣装の参照は `shorts/mamoru/ref/anime/turnaround.webp` です。

| 元の動画 | 主に見たところ |
| --- | --- |
| m3 と m6 | 正面からななめの顔。灰紫から青の目、濃い上まつげ、赤みのあるほお、小さな口、青いひし形のピアス |
| m1 と m4 | 横顔の鼻先からあごまでの線、笑ったときの歯と目元、横髪 |
| m2 | 大人の女性の頭身、体つき、腰のあたりまで届く髪 |
| m5 | 後ろ髪の長さと先の軽さ。今回は立ち姿で、歩行中の揺れは付けていません |

## 仕上げと見比べた結果

横に複数の向きを並べて作画し、人物ごとに切り分けました。ImageMagick で白い縦長の画面に配置し、全身は頭頂・スカートの中心・靴底、顔は頭頂・目・あごを目印に位置と大きさを調整しました。動画の書き出しには FFmpeg を使いました。

- 後ろ向きの足幅、横向きでの腕とブーツの重なり、前髪や三つ編みの位置を見て、近すぎる向きは再生成しました。横に近い角度では向きの変化に大小があり、手の位置と足幅、髪のつや、ピアスの大きさにも小さな差が残っています。
- m6 の正面に近い目と微笑みを優先しました。m3 の伏し目に比べ、目が開き、白い背景で肌と髪のハイライトが明るく見えます。後頭部の編み込みは、向きを確認しやすい形にそろえたため、映像よりくっきり見えます。全身の絵は顔のアップに比べて前髪が厚めです。

## 採用した絵

下の英字は生成時の横長の絵の識別名です。かっこ内は左から何番目かを示します。各コマを選んだ後のPNGを保存しました。

| 角度 | 全身 | 顔 |
| ---: | --- | --- |
| 0° | slight (2) | portraits (1) |
| 15° | nearfront (3) | frontin (3) |
| 30° | a (2) | softturn (2) |
| 45° | a (3) | portraits (2) |
| 60° | b (1) | sidefix (3) |
| 75° | rightfix (2) | semiside (2) |
| 90° | b (3) | portraits (3) |
| 105° | d (1) | behindfix (1) |
| 120° | d (2) | behindfix (2) |
| 135° | c (1) | rearin (1) |
| 150° | c (2) | rear (1) |
| 165° | stance (1) | rearin (2) |
| 180° | key (3) | rear (2) |
| 195° | stance (3) | rearin (3) |
| 210° | rearfix (1) | rear (3) |
| 225° | rearfix (2) | rearin (4) |
| 240° | rearfix (3) | behindfix (3) |
| 255° | f (1) | behindfix (4) |
| 270° | f (2) | leftface (1) |
| 285° | f (3) | semiside (1) |
| 300° | leftfix (2) | sidefix (2) |
| 315° | leftfix (3) | leftface (2) |
| 330° | slight (1) | softturn (1) |
| 345° | nearfront (1) | facing (1) |

表情は左上から順に portraits (1)、smiles (1)、smiles (2)、smiles (3)、emotion (1)、emotion (2)、emotion (3)、emotion (4) を使いました。

## 画像生成の指示原文

入力欄の英字は別の生成結果を参照するための識別名です。採用前の試作と描き直しも含みます。

### key

入力順　`m6_24.jpg` → `m3_19.jpg` → `m2_04.jpg` → `m5_19.jpg` → `turnaround.webp`

```text
Create a high resolution horizontal three-view full length animation turnaround model sheet of the SAME woman on one row, equally spaced and same scale.
The FIRST two images are the primary identity and anime art style, third is proportions, fourth hair length, last old drawing is strictly for outfit, pose and layout ONLY.
Replace its face, hairstyle and art style using the first two.
Adult Japanese woman Minase.
Match the exact original film stills: softly tapered chin, gentle slightly downturned large luminous grey violet-blue irises with dark upper rims and tiny reflected white lights, dark thick upper lashes and fine lower lashes, warm blush across cheeks, tiny nose shadow and a small gentle closed smile.
Long silky black hair with indigo sheen and subtle warm light glints, light separated bangs swept over eyebrows, two long fine face framing locks, sides tucked behind ears, very narrow side plaits meeting discreetly at the back of the head into a tiny half-up braided join with the rest down.
No ornaments.
One small dangling cobalt blue lozenge gemstone in a fine gold setting on each ear.
Exquisite Japanese feature anime frame, fine colored lines, delicate luminous soft cel shading and highlights.
Soft even neutral warm daylight from above front.
Pure white background, no text, no dividing lines, no extra objects.
Fitted true red fine rib knit sleeveless high halter turtleneck with thin dark navy trim on top and bottom of collar and arm openings.
Black waist belt with one simple rectangular gold frame buckle at center front, plain dark midnight navy flared long skirt to mid-calf, plain chestnut brown leather ankle boots with short block heels.
Natural adult curvy build and long legs as in dance still.
Long lightly curved tapered hair falling to upper hips just past waist belt, warm brown translucent wisp tips; no wind.
Symmetrical relaxed low A-pose, both arms straight slightly away from sides about 14 degrees, fingers naturally extended down, feet hip distance apart, weight evenly balanced.
Head, gaze, torso, knees, toes all point the same direction.
Full body from crown to soles with small clear margins, level orthographic camera, no floor or cast shadows.
Left third: exact front view.
Center third: exact profile facing RIGHT of page, nose points RIGHT.
Right third: straight back view, clearly show tiny braided join behind head.
Only these THREE views.
Match heights and horizontal landmarks precisely.
```

### portraits

入力順　`m6_24.jpg` → `m3_19.jpg` → `key` → `m1_07.jpg`

```text
Draw a high detail very faithful portrait turnaround strip of Minase's head.
Use images 1 and 2 for her facial identity, expressive eyes, hair shine and painted anime style.
Image 3 is the exact character design for hairstyle, narrow Y shaped braid, earrings and red ribbed high collar with navy edge, bare shoulders.
Image 4 for profile.
Adult Japanese woman Minase.
Match the exact original film stills: softly tapered chin, gentle slightly downturned large luminous grey violet-blue irises with dark upper rims and tiny reflected white lights, dark thick upper lashes and fine lower lashes, warm blush across cheeks, tiny nose shadow and a small gentle closed smile.
Long silky black hair with indigo sheen and subtle warm light glints, light separated bangs swept over eyebrows, two long fine face framing locks, sides tucked behind ears, very narrow side plaits meeting discreetly at the back of the head into a tiny half-up braided join with the rest down.
No ornaments.
One small dangling cobalt blue lozenge gemstone in a fine gold setting on each ear.
Exquisite Japanese feature anime frame, fine colored lines, delicate luminous soft cel shading and highlights.
Soft even neutral warm daylight from above front.
Pure white background, no text, no dividing lines, no extra objects.
All heads level without tilting; gaze, nose and chest facing together, never look sideways back at camera.
Only THREE equally sized close ups side by side horizontally in one wide 2:1 image.
Show entire hair crown, down to collarbones with a little white margin above, no cropping top or sides of heads.
Same height aligned at eyes.
From left to right: 1.
PERFECT FRONTAL portrait like image 1, ears and earrings visible. 2.
EXACT 45 degree three-quarter portrait looking toward the RIGHT side of the page. 3. perfect true side PROFILE nose pointing RIGHT, only one eye visible.
Match the soft warmth and rich iris shading of the film.
```

### rear

入力順　`portraits` → `key` → `m5_19.jpg`

```text
Create a high-resolution horizontal three panel anime turnaround like first reference but showing the BACK of the SAME head ONLY.
Close-ups from crown to collarbone.
Match image 1 same scale, lighting, portrait camera and white background.
Image 2 rightmost character shows exact braid on the back to match, two delicate thin plaits meeting in a Y shape with ONE thin narrow central braid down over the long straight loose hair, JOIN at EAR level.
Match hair sheen, shape and length, small diamond sapphire with thin gold frame dangling from ear.
Adult Japanese woman Minase.
Match the exact original film stills: softly tapered chin, gentle slightly downturned large luminous grey violet-blue irises with dark upper rims and tiny reflected white lights, dark thick upper lashes and fine lower lashes, warm blush across cheeks, tiny nose shadow and a small gentle closed smile.
Long silky black hair with indigo sheen and subtle warm light glints, light separated bangs swept over eyebrows, two long fine face framing locks, sides tucked behind ears, very narrow side plaits meeting discreetly at the back of the head into a tiny half-up braided join with the rest down.
No ornaments.
One small dangling cobalt blue lozenge gemstone in a fine gold setting on each ear.
Exquisite Japanese feature anime frame, fine colored lines, delicate luminous soft cel shading and highlights.
Soft even neutral warm daylight from above front.
Pure white background, no text, no dividing lines, no extra objects.
In this sheet we see no eyes or face, only ear and sliver of jaw at most.
In left third: rear 3/4 view at 135 degrees looking away toward RIGHT of page, see ear and earring on screen right, braid join off center toward left.
Center: perfect straight BACK, join in middle, both ears barely peeking.
Right third: opposite rear 3/4 view at 225 degrees looking away toward LEFT of page, ear and earring on screen left, braid join off center toward right.
No turned heads.
Preserve white space between heads, show complete crowns.
```

### a

入力順　`key` → `m3_19.jpg` → `m6_24.jpg`

```text
Produce one high-resolution wide animation inbetween strip on plain white, just THREE FULL LENGTH drawings side by side, like image 1, same dimensions and generous spacing.
Use image 1 as a strict master model and redraw ONLY the viewing angles according to this brief.
Preserve exactly the same woman, outfit, hair length and thin Y braid, lighting, proportions, soft eyes, arm spread, hand positions, boots and standing pose.
Other images are identity references only.
All three views face the RIGHT side of the paper at slightly different angles.
We are making a precise incremental turntable, not standard front-side-back.
Change yaw of entire figure as a unit, head stays straight in line with chest and toes, never looking at camera over shoulder.
No stepping.
Level camera.
Same crown, belt, hem and sole heights across all three.
White margins, no text or lines.
LEFT figure is almost frontal but turned just 15° to screen right, both earrings, both shoulders and arms, gold buckle just slightly off center towards right, both boots nearly frontal.
MIDDLE figure turns a little further to the right at 30° from front, both eyes, far arm still visible, buckle a little to right.
RIGHT figure at 45° from front facing diagonally right; classic front three-quarter, both eyes still visible, far arm partly hidden.
All three clearly front-biased; never side view or rear.
```

### b

入力順　`key` → `a` → `portraits`

```text
Produce one high-resolution wide animation inbetween strip on plain white, just THREE FULL LENGTH drawings side by side, like image 1, same dimensions and generous spacing.
Use image 1 as a strict master model and redraw ONLY the viewing angles according to this brief.
Preserve exactly the same woman, outfit, hair length and thin Y braid, lighting, proportions, soft eyes, arm spread, hand positions, boots and standing pose.
Other images are identity references only.
All three views face the RIGHT side of the paper at slightly different angles.
We are making a precise incremental turntable, not standard front-side-back.
Change yaw of entire figure as a unit, head stays straight in line with chest and toes, never looking at camera over shoulder.
No stepping.
Level camera.
Same crown, belt, hem and sole heights across all three.
White margins, no text or lines.
Three consecutive views around RIGHT PROFILE.
All noses and boots point to screen RIGHT.
Image 2 shows the preceding poses; continue from there.
Left: 60° from front (turn farther than rightmost drawing in image 2), foreshortened far eye barely peeking, edge of buckle, far arm hidden, near arm crosses skirt well left of centerline.
Center: 75° almost a profile but still showing just a tiny part of the front chest and gold buckle at rightmost edge, near hand slightly left of middle of skirt, far boot partially visible.
Right: 90° TRUE SIDE view facing RIGHT, boots and arms exactly superimposed.
Do NOT mirror directions.
```

### c

入力順　`key` → `m5_19.jpg`

```text
Produce one high-resolution wide animation inbetween strip on plain white, just THREE FULL LENGTH drawings side by side, like image 1, same dimensions and generous spacing.
Use image 1 as a strict master model and redraw ONLY the viewing angles according to this brief.
Preserve exactly the same woman, outfit, hair length and thin Y braid, lighting, proportions, soft eyes, arm spread, hand positions, boots and standing pose.
Other images are identity references only.
All three views face the RIGHT side of the paper at slightly different angles.
We are making a precise incremental turntable, not standard front-side-back.
Change yaw of entire figure as a unit, head stays straight in line with chest and toes, never looking at camera over shoulder.
No stepping.
Level camera.
Same crown, belt, hem and sole heights across all three.
White margins, no text or lines.
THREE slightly different BACK views as she rotates towards straight back.
ALL facing away from the viewer, each shows long dark hair down her back as in the rightmost drawing of reference 1.
LEFT figure: rear three-quarter diagonal view, facing away and toward screen RIGHT in equal measure, 135 degrees from front, see right-facing sliver of cheek, one ear, one arm, no eyes, V of braid offset to screen left.
MIDDLE figure: 150° from front, only 30° away from the straight back, far arm emerges, boots facing away and a little to page RIGHT.
RIGHT figure almost straight from behind at 165°, only 15° away from back, see both arms, braid center very slightly to the left, both heels.
NO front, no profile, no face, no buckle visible in any.
```

### d

入力順　`key` → `c` → `portraits`

```text
Produce one high-resolution wide animation inbetween strip on plain white, just THREE FULL LENGTH drawings side by side, like image 1, same dimensions and generous spacing.
Use image 1 as a strict master model and redraw ONLY the viewing angles according to this brief.
Preserve exactly the same woman, outfit, hair length and thin Y braid, lighting, proportions, soft eyes, arm spread, hand positions, boots and standing pose.
Other images are identity references only.
All three views face the RIGHT side of the paper at slightly different angles.
We are making a precise incremental turntable, not standard front-side-back.
Change yaw of entire figure as a unit, head stays straight in line with chest and toes, never looking at camera over shoulder.
No stepping.
Level camera.
Same crown, belt, hem and sole heights across all three.
White margins, no text or lines.
Rear-side progression.
Image 2 shows LATER poses.
All boots point right.
Left: 105° from front, virtually a true RIGHT facing profile, seen from very slightly behind, sliver of eye, nose points to right, very narrow glimpse of back braid at far left, near arm slightly right of center of skirt, far arm invisible.
Middle: 120° from front, 30° beyond profile toward back, visible ear and cheek but no eye, thin center braid near left edge of hair, near hand further right, far arm hidden.
Right: 135°, match leftmost view of image 2.
Do not show straight back, each drawing must show right shoulder, ear, cheek and red fabric.
```

### nearfront

入力順　`key` → `a` → `h` → `portraits` → `m6_24.jpg`

```text
Make a precise full-length turnaround strip of THREE nearly front views.
Same appearance, light, scale, alignment, red knit high neck, black belt, navy skirt, brown boots, exactly same pose and art as reference 1.
Image 2 and 3 are for larger angles; we need much smaller turns than these.
Reference 4 for exact face.
Left panel 345°: JUST 12° toward screen LEFT from front, belt buckle barely left of center and toes very slightly to left.
Center panel 0°: directly front identical to image 1 left, matching image 4 face.
Right panel 15°: JUST 12° toward screen RIGHT from front, buckle barely right of center.
IMPORTANT: Facial nose, buckle and toes on either side BARELY off center, BOTH eyes, BOTH blue earrings and arms fully visible in ALL three.
Feet apart.
No stepping, no head tilt, no three-quarter or side views.
Straight-ahead gaze, delicate blush and soft smile.
White background and NO text.
```

### nearback

入力順　`c` → `rear`

```text
Use image 1 as master.
Create a three-view full-body strip centered on the REAR view.
Same white background, woman, braid, clothes, colors, body, boots, exact pose, scale, and alignment.
Keep same three columns.
The only difference: turn through smaller angles around the back.
All three figures are nearly straight back showing both arms equally and both heels with wide spaces between feet.
Left drawing 165°: facing directly away but rotated just 15 degrees toward screen RIGHT, Y braid V join just left of center, only earring on screen right visible.
Hide cheek entirely.
Center drawing 180° straight back, both earrings.
Right drawing 195°: facing directly away but rotated just 15° toward screen LEFT, Y braid join just right of center, earring on screen left.
NO faces or cheeks visible, no bust, no front view, don't turn heads separately.
The left and right head and torso angles are the halfway angles between the middle and last views of reference 1.
No text, no lines.
```

### e

入力順　`key` → `c` → `d` → `rear`

```text
Produce one high-resolution wide animation inbetween strip on plain white, just THREE FULL LENGTH drawings side by side, like image 1, same dimensions and generous spacing.
Use image 1 as a strict master model and redraw ONLY the viewing angles according to this brief.
Preserve exactly the same woman, outfit, hair length and thin Y braid, lighting, proportions, soft eyes, arm spread, hand positions, boots and standing pose.
Other images are identity references only.
All three views face the LEFT side of the paper at slightly different angles.
We are making a precise incremental turntable, not standard front-side-back.
Change yaw of entire figure as a unit, head stays straight in line with chest and toes, never looking at camera over shoulder.
No stepping.
Level camera.
Same crown, belt, hem and sole heights across all three.
White margins, no text or lines.
Turn in opposite direction to refs 2 and 3! ALL are REAR VIEWS with face and boots pointing to LEFT of page.
LEFT drawing: 210°, back turned only 30 degrees to screen left, same as middle of image 2 seen from opposite side, both arms visible, earring on screen left, both boot heels pointing slightly left, center braid offset to right.
MIDDLE: 225°, halfway between rear and left side, exactly like LEFT drawing in image 2 from opposite side.
RIGHT: 240°, like middle of image 3 from opposite side, nearly profile but still seen slightly from back, far arm completely hidden, sliver of cheek at left, tiny Y braid near far right edge.
Preserve shoulder, hem and crown alignment throughout.
```

### f

入力順　`key` → `leftface` → `m3_19.jpg`

```text
Produce one high-resolution wide animation inbetween strip on plain white, just THREE FULL LENGTH drawings side by side, like image 1, same dimensions and generous spacing.
Use image 1 as a strict master model and redraw ONLY the viewing angles according to this brief.
Preserve exactly the same woman, outfit, hair length and thin Y braid, lighting, proportions, soft eyes, arm spread, hand positions, boots and standing pose.
Other images are identity references only.
All three views face the LEFT side of the paper at slightly different angles.
We are making a precise incremental turntable, not standard front-side-back.
Change yaw of entire figure as a unit, head stays straight in line with chest and toes, never looking at camera over shoulder.
No stepping.
Level camera.
Same crown, belt, hem and sole heights across all three.
White margins, no text or lines.
All noses and boots pointing LEFT.
Three poses either side of perfect LEFT profile, with the arms and ankles moving through their natural overlap.
LEFT drawing: 255°, just 15° before side profile, seen slightly from behind, see cheek but barely any eye, small braid join just visible on right edge of hair.
Near hand a little LEFT of skirt center and far boot partially visible.
Middle drawing: 270° perfect side, like middle of image 1, one eye, near hand exactly at center of skirt, one visible boot.
RIGHT drawing: 285° 15° beyond profile toward the front.
See slightly more of the chest, tiny gold buckle, one eye, near hand now distinctly to RIGHT of skirt center, far boot visible BEHIND the near boot shifted to LEFT by 30px.
```

### h

入力順　`key` → `a` → `b` → `leftface`

```text
Produce one high-resolution wide animation inbetween strip on plain white, just THREE FULL LENGTH drawings side by side, like image 1, same dimensions and generous spacing.
Use image 1 as a strict master model and redraw ONLY the viewing angles according to this brief.
Preserve exactly the same woman, outfit, hair length and thin Y braid, lighting, proportions, soft eyes, arm spread, hand positions, boots and standing pose.
Other images are identity references only.
All three views face the LEFT side of the paper at slightly different angles.
We are making a precise incremental turntable, not standard front-side-back.
Change yaw of entire figure as a unit, head stays straight in line with chest and toes, never looking at camera over shoulder.
No stepping.
Level camera.
Same crown, belt, hem and sole heights across all three.
White margins, no text or lines.
Draw the corresponding reverse directions of image 2 and 3.
All poses are seen FROM FRONT turning toward the LEFT of page.
LEFT panel: 300° or 60° left from front (mirror first of image 3), near hand well right of center over skirt, belt buckle close to left edge, both feet partially overlapping.
Center panel: 315° standard three quarter facing diagonally LEFT at 45 degrees, both eyes visible, far arm peeking, boots separated.
Right panel: 330°, turned only 30° left of frontal, both arms fully visible, belt buckle just left of center.
No profiles or backs! Preserve same fringe, earrings, head alignment and pose.
```

### rightfix

入力順　`b` → `a` → `portraits`

```text
Correct first image, keep exact dimensions and design, white background.
Image 2 shows a preceding frame.
All figures facing screen RIGHT.
In the first image the three bodies are too similar; we need gradually rotating arms/feet.
LEFT: 60 degrees from front, BETWEEN image 2 right figure and image 1 left figure.
Front 3/4 with visible far eye, near hand distinctly left of center, 1/4 from left edge of skirt, fingertips straight down.
Two feet with about 60px between ankle centers, toes pointing diagonally right.
MIDDLE: 75 degrees, mostly profile with hint of far eye, hand still slightly to left of center of skirt, and 30 px between ankle centers, rear boot peeking behind and to right.
RIGHT: 90 degrees perfect side view exactly like rightmost figure in image 1.
Preserve exact scale, heights, colors, face and hairstyle.
No lettering.
```

### rearfix

入力順　`e` → `nearback` → `rear`

```text
Correct image 1, ONLY rotate the three full-body views 15 degrees further toward back, countering their excess profile.
Same standing pose, exact same height, hair, clothes, lighting and scale.
Use image 2 as guide to desired angles.
THREE rear views facing toward LEFT of page.
Left: intermediate angle BETWEEN image 2 center and image 1 left, only 30° from straight back.
We see both arms and heels, one ear at left edge of hair.
Middle: 45° from back facing left, almost same as left of image 1.
Right: 60° from back facing LEFT (far arm completely hidden, near hand well to left on skirt).
No visible eyes in any; no gold buckle.
All three show Y-shape braid and face away from us and to LEFT.
No words or lines.
```

### leftfix

入力順　`h` → `f` → `leftface`

```text
Draw animation poses precisely between reference 1 and 2.
Adjust rotations ONLY on reference 1.
Identical design, body and head alignment, standing pose, A arms, and outfits with same style, colors and sizes, white background, no words.
THREE FULL BODY VIEWS TOWARDS LEFT OF PAGE.
LEFT drawing 285° (15° past left profile toward camera) still almost side view, near hand a little to right of center, show 2 slightly overlapping boots with far boot peeking to left.
MIDDLE drawing 300° (60° toward left from front), in-between left and center figure of ref 1.
Front three quarter view almost side, tiny foreshortened second eye, near hand halfway between skirt center and right edge, narrow sliver of far arm at left.
Two partially overlapping boots, horizontal distance between ankles 60px.
RIGHT drawing 315°, 45° from front to left of screen, both eyes and arms, near hand near right edge of skirt.
Toes diagonally left.
```

### slight

入力順　`nearfront` → `h` → `portraits` → `m6_24.jpg`

```text
Animation turnaround strip.
Please REDRAW the three figures from image 1.
Same full height, identical proportions and design, studio lighting, very same pose, same boots, clothing, hair shine, bangs, earrings, A pose.
No lettering.
Change ONLY rotation.
Leftmost currently looks front, should be slightly but visibly angled toward LEFT of page at 15 degrees from frontal with nose and belt buckle 20 pixels LEFT of center, still see both earrings and arms, SHOW BOTH TOES angled a little LEFT.
Middle still straight ahead, matching reference 3 identity with delicate blush cheeks.
Rightmost 15 degrees from frontal, both earrings still visible, both boots slightly to RIGHT.
Reference 2 shows angle which is too extreme for the leftmost drawing; use halfway between rightmost of ref 2 and frontal.
Preserve same proportions across all drawings.
No text.
```

### stance

入力順　`nearback` → `key`

```text
Correct image 1 by bringing the feet closer together in all three drawings, matching the foot spacing in rear view of image 2 precisely.
In image 1 she is standing too wide.
In each drawing shift EACH leg and boot inward by 20px so heels are about 110 pixels center-to-center and the legs vertical and parallel (just like last drawing of image 2).
Keep all else including hands, skirt and height unchanged.
Same three rear full-length views, left angled 15 degrees toward screen right and both toes pointing a little right, center straight rear, right angled 15° toward screen left with both toes pointing slightly left.
White, no text.
```

### leftface

入力順　`portraits` → `m3_19.jpg` → `m6_24.jpg` → `m1_07.jpg`

```text
Redraw the same head portraits as reference 1 but rotated to the OTHER side.
Nose points toward LEFT of paper.
Same Minase, match design exactly, same lighting, plain white background and very same framing and scale: THREE closeups side by side, full crowns to collarbone.
Keep her fringe parting consistent with image 1.
Preserve all details, right down to the gold and cobalt-blue diamond earrings and thin plaits.
Image 2 and 3 are the facial identity, eye and lighting references.
Image 4 is the nose and mouth shape.
Adult Japanese woman Minase.
Match the exact original film stills: softly tapered chin, gentle slightly downturned large luminous grey violet-blue irises with dark upper rims and tiny reflected white lights, dark thick upper lashes and fine lower lashes, warm blush across cheeks, tiny nose shadow and a small gentle closed smile.
Long silky black hair with indigo sheen and subtle warm light glints, light separated bangs swept over eyebrows, two long fine face framing locks, sides tucked behind ears, very narrow side plaits meeting discreetly at the back of the head into a tiny half-up braided join with the rest down.
No ornaments.
One small dangling cobalt blue lozenge gemstone in a fine gold setting on each ear.
Exquisite Japanese feature anime frame, fine colored lines, delicate luminous soft cel shading and highlights.
Soft even neutral warm daylight from above front.
Pure white background, no text, no dividing lines, no extra objects.
From left to right: first drawing perfect profile looking LEFT, only one visible eye.
Middle drawing three-quarter view turned 45° to the LEFT, looking straight ahead in the same direction as nose and shoulders.
Last drawing directly frontal.
Match the portrait in image 1, head upright.
```

### smiles

入力順　`portraits` → `m4_24.jpg` → `m6_07.jpg` → `m6_22.jpg` → `m3_19.jpg`

```text
Make a facial expression strip of the woman in image 1, matching the first drawing of image 1 in exact detail, pose, lighting, style and framing.
Three identical sized large HEAD close-ups on white side by side, from full crown with thin white margin to collarbone.
All three facing PERFECTLY STRAIGHT ON, only expression changes! Adult Japanese woman Minase.
Match the exact original film stills: softly tapered chin, gentle slightly downturned large luminous grey violet-blue irises with dark upper rims and tiny reflected white lights, dark thick upper lashes and fine lower lashes, warm blush across cheeks, tiny nose shadow and a small gentle closed smile.
Long silky black hair with indigo sheen and subtle warm light glints, light separated bangs swept over eyebrows, two long fine face framing locks, sides tucked behind ears, very narrow side plaits meeting discreetly at the back of the head into a tiny half-up braided join with the rest down.
No ornaments.
One small dangling cobalt blue lozenge gemstone in a fine gold setting on each ear.
Exquisite Japanese feature anime frame, fine colored lines, delicate luminous soft cel shading and highlights.
Soft even neutral warm daylight from above front.
Pure white background, no text, no dividing lines, no extra objects.
Same red ribbed high collar top with navy edge.
Use other reference images only for expressions and eye detailing.
Left drawing: open eyes, beaming smile with clearly visible slim row of upper white teeth like second reference.
Middle: eyes completely closed in happy upward crescents and big happy smile as in third ref.
Right: eyes wide open and excited big open smile showing teeth and tongue like fourth reference.
No extra symbols, no hand, no words.
```

### emotion

入力順　`smiles` → `m3_19.jpg` → `m6_24.jpg`

```text
Make a wide landscape four-panel expression sheet of EXACTLY FOUR closeups of the same Minase as the first image.
The faces must be as close as physically possible to the first picture for animation.
Preserve her exact costume, collar and hair, earrings, head size, face shape, eyes, coloration and soft detailed anime rendering.
ALL frontal, same pose but change expressions only.
Use second and third for identity only.
Full crown down to neck.
Single row four equal widths on white, 2.6:1 aspect. (1) Surprise, round wide eyes, raised brows, small rounded o shaped mouth. (2) Worried and troubled, brows knitted higher at the center, uneasy small wavy frown. (3) Angry, brows furrowed low toward center, piercing eyes and firmly pursed lips. (4) Terrified scream, mouth gaping tall and wide with visible upper teeth, eyes wide in panic, smaller pupils, raised tense arched eyebrows, tiny tears at outer corners.
NO text, no symbols, no hands, no lines, distinct expressive acting.
```

### frontin

入力順　`portraits` → `leftface` → `m3_19.jpg` → `m6_24.jpg`

```text
Produce a high detail FOUR portrait horizontal strip, aspect ratio 2.6:1.
For animation draw new INTERMEDIATE directions in between the views of the provided portrait sheets.
Match the exact scale, lighting, art style, Minase's face, dark glossy hair with fine Y braid, fringe, gold and blue diamond earrings, red rib high neck with navy trim and bare shoulders.
Only the angle changes, no head tilt.
Pure white, NO text, no lines, keep every crown fully visible with very slim top margin.
FOUR equal width closeups from crown through collarbone on ONE horizontal row, align eye level exactly.
Gaze follows nose, gentle closed lip smile.
All four nearly frontal, ALL show BOTH eyes; four slightly different viewing angles between the middle portraits of refs 1 and 2.
Left to right: (1) turning 30 degrees to screen LEFT, one earring on right, (2) just 15 degrees to screen LEFT from front, both earrings, nose slightly to left. (3) just 15 degrees to screen RIGHT, both earrings, nose slightly to right. (4) 30 degrees to screen RIGHT from front, one earring on left.
References 3 and 4 for identity.
```

### sidein

入力順　`leftface` → `portraits` → `m3_19.jpg`

```text
Produce a high detail FOUR portrait horizontal strip, aspect ratio 2.6:1.
For animation draw new INTERMEDIATE directions in between the views of the provided portrait sheets.
Match the exact scale, lighting, art style, Minase's face, dark glossy hair with fine Y braid, fringe, gold and blue diamond earrings, red rib high neck with navy trim and bare shoulders.
Only the angle changes, no head tilt.
Pure white, NO text, no lines, keep every crown fully visible with very slim top margin.
FOUR equal width closeups from crown through collarbone on ONE horizontal row, align eye level exactly.
Gaze follows nose, gentle closed lip smile.
FOUR slightly different side angles, NO full front, back or pure profile.
LEFT TO RIGHT: 1.
Almost profile facing screen LEFT, at 75° from front, ear at right of center, only one eye, clear cheek. 2.
At 60° towards LEFT, show a tiny glimpse of far eye (between first and second in ref 1), near ear further to right, small nose breaking far cheek silhouette. 3.
Opposite turn 60° toward screen RIGHT (halfway between second and third in ref 2), glimpse of far eye, near ear to left, nose tip breaks silhouette. 4.
Almost side 75 degrees to screen RIGHT, only one eye, ear slightly to left of center.
SMALL changes in turns of head; match image 3 identity.
```

### backin

入力順　`rear` → `nearback`

```text
Produce a high detail FOUR portrait horizontal strip, aspect ratio 2.6:1.
For animation draw new INTERMEDIATE directions in between the views of the provided portrait sheets.
Match the exact scale, lighting, art style, Minase's face, dark glossy hair with fine Y braid, fringe, gold and blue diamond earrings, red rib high neck with navy trim and bare shoulders.
Only the angle changes, no head tilt.
Pure white, NO text, no lines, keep every crown fully visible with very slim top margin.
FOUR equal width closeups from crown through collarbone on ONE horizontal row, align eye level exactly.
Gaze follows nose, gentle closed lip smile.
All four seen from BEHIND showing only the long hair with thin Y braid, earrings, tiny glimpse of one cheek at most.
Image 1 is master, these are intermediate steps between the views in that image.
Four nearly straight back views.
First: 30° from back facing away toward screen RIGHT, join of braid offset to left, right edge earring.
Second: 15° from back toward screen RIGHT, join just off-center left, right earring.
Third: 15° from back toward screen LEFT, join just off-center right, left earring.
Fourth: 30° from back toward screen LEFT, join offset right, left earring.
Reference 2 for precise rotation of middle two.
```

### sidefix

入力順　`sidein` → `b` → `m3_19.jpg`

```text
Produce a high detail FOUR portrait horizontal strip, aspect ratio 2.6:1.
For animation draw new INTERMEDIATE directions in between the views of the provided portrait sheets.
Match the exact scale, lighting, art style, Minase's face, dark glossy hair with fine Y braid, fringe, gold and blue diamond earrings, red rib high neck with navy trim and bare shoulders.
Only the angle changes, no head tilt.
Pure white, NO text, no lines, keep every crown fully visible with very slim top margin.
FOUR equal width closeups from crown through collarbone on ONE horizontal row, align eye level exactly.
Gaze follows nose, gentle closed lip smile.
Correct reference 1.
We specifically need angles intermediate between classic 3/4 and pure profile.
Do NOT repeat the exact poses.
FOUR heads.
First pair noses to LEFT of page.
First: 75° seen MOSTLY from side but rotate 15° toward camera to show some far cheek.
Second: 60° toward LEFT, turned further to side than ref 1 second portrait; just a tiny sliver of second eye should be visible; NOSE breaks silhouette and obscures most of far eye.
Third: symmetrical counterpart 60° toward RIGHT, same tiny sliver of far eye just barely peeking beyond nose.
Fourth: mostly profile 75° toward RIGHT.
For middle two follow same angle as first figure in image 2.
```

### rearin

入力順　`backin` → `rear`

```text
Only correct viewing angles.
Match first sheet exactly in style, lighting, design, scale and framing, white background, four full crown to shoulder closeups of same woman.
All are REAR views from slightly different angles.
All show one tiny diamond earring at edge, NO cheeks, no nose or eyes.
All show the same Y-shaped braid as center in second sheet.
The leftmost image of ref 1 is too far turned and second too close to center.
FIRST portrait is BETWEEN portraits 1 and 2 of image 1: 30° to RIGHT from back.
Braid join 33% across hair width with small earring at right, no cheek.
SECOND just 15° to right from back with braid join 42% across almost centered and both shoulders.
THIRD opposite of second, braid join 58% across and earring at left.
FOURTH opposite of first, join at 67% across.
Keep same head size, same scale, no text.
```

### behindin

入力順　`portraits` → `rear` → `leftface` → `d`

```text
Produce a high detail FOUR portrait horizontal strip, aspect ratio 2.6:1.
For animation draw new INTERMEDIATE directions in between the views of the provided portrait sheets.
Match the exact scale, lighting, art style, Minase's face, dark glossy hair with fine Y braid, fringe, gold and blue diamond earrings, red rib high neck with navy trim and bare shoulders.
Only the angle changes, no head tilt.
Pure white, NO text, no lines, keep every crown fully visible with very slim top margin.
FOUR equal width closeups from crown through collarbone on ONE horizontal row, align eye level exactly.
Gaze follows nose, gentle closed lip smile.
Four angles BEHIND the profile.
All are between the profile and rear three quarter in refs 1, 2 and 3.
Left to right: 1. 105° from front facing screen RIGHT just beyond profile, still see tip of nose, side of chin and eyelashes. 2. 120° from front toward screen RIGHT, visible ear and cheek but nose barely hidden, Y-braid on far left. 3. 240° from front, opposite of second, screen LEFT facing, see ear, cheek and Y braid on far right. 4. 255° from front almost profile facing LEFT, glimpse of nose, chin and eyelashes.
Use views in ref 4 as guide.
No straight back view; rotation of head AND shoulder as one piece.
```

### behindfix

入力順　`behindin` → `d` → `rear`

```text
Four anime head turnaround poses.
ONLY correct the angles of image 1.
Match it exactly in all other respects.
Produce a high detail FOUR portrait horizontal strip, aspect ratio 2.6:1.
For animation draw new INTERMEDIATE directions in between the views of the provided portrait sheets.
Match the exact scale, lighting, art style, Minase's face, dark glossy hair with fine Y braid, fringe, gold and blue diamond earrings, red rib high neck with navy trim and bare shoulders.
Only the angle changes, no head tilt.
Pure white, NO text, no lines, keep every crown fully visible with very slim top margin.
FOUR equal width closeups from crown through collarbone on ONE horizontal row, align eye level exactly.
Gaze follows nose, gentle closed lip smile.
Re-draw ALL rotated 12° further towards back than image 1.
First portrait head turned away toward RIGHT, can still see eyelashes, sliver of eye, cheek but nose almost hidden.
Second head further away toward RIGHT, ear near screen right, see edge of cheek, but no eye and no nose! Y braid join near left edge.
Third head turned away toward LEFT with ear near screen left, see sliver of cheek, no eye and no nose, braid near right edge.
Fourth away toward LEFT, still see lashes, sliver of eye and cheek.
Use image 2 for exact angles of first and second portraits.
```

### facing

入力順　`portraits` → `m6_24.jpg` → `m3_19.jpg`

```text
Make an animation turnaround strip like first reference, with three NEW head rotations.
Front-facing with the slightest turn toward the left and right of the paper.
Produce a high detail THREE portrait horizontal strip, aspect ratio 2:1.
For animation draw new INTERMEDIATE directions in between the views of the provided portrait sheets.
Match the exact scale, lighting, art style, Minase's face, dark glossy hair with fine Y braid, fringe, gold and blue diamond earrings, red rib high neck with navy trim and bare shoulders.
Only the angle changes, no head tilt.
Pure white, NO text, no lines, keep every crown fully visible with very slim top margin.
THREE equal width closeups from crown through collarbone on ONE horizontal row, align eye level exactly.
Gaze follows nose, gentle closed lip smile.
Main reference IMAGE 1 first portrait.
Left: 15 degrees toward screen LEFT, nose distinctly shifted slightly left, both earrings.
Center: precisely frontal.
Right: 30 degrees toward screen RIGHT, both eyes clearly visible, more face visible than middle portrait in image 1, with far cheek still wide.
Image 2 for character, expression and eyes.
```

### softturn

入力順　`facing` → `m6_24.jpg` → `leftface` → `portraits`

```text
Use image 1 as a master.
Redraw first two panels only as a two-panel horizontal closeup animation sheet.
Two, and only two drawings of the same anime woman as image 1.
Same style, scale, framing, full crowns to collarbones, white backdrop.
Only change the angle.
Aim for a mild turn of about 25° from frontal view, halfway between straight ahead and three-quarter view.
BOTH LARGE EYES clear in both, but only near ear visible and cheek on far side is still wide.
On the LEFT panel, nose slightly to LEFT (eye pair center about 38% across head width), see ear toward right.
On RIGHT panel, nose slightly toward RIGHT, eye pair center 62% across head width, ear toward left.
All looking calmly ahead, gentle closed smile.
Keep the same bangs, tiny braids, sapphire earring and red ribbed turtleneck.
No text.
Image 2 is face identity.
Image 3 and 4 are views with a larger turn; do not turn as much.
```

### semiside

入力順　`sidefix` → `portraits` → `m3_19.jpg`

```text
Use reference 1 and 2.
Draw ONLY TWO portraits, closeups, cropped exactly like image 1, same animation model and lighting.
White background, no words.
Both are EXACTLY halfway between a three quarter view and profile.
First faces LEFT of page; second faces RIGHT of page.
The LEFT drawing is an in-between frame between portrait one and portrait two of image 1, the RIGHT drawing is between portrait three and four.
Her nose sticks out past the far cheek, her far eye entirely hidden leaving only the tips of far eyelashes and a tiny bit of cheek past the bridge of the nose; the one fully seen eye is still quite wide, iris clearly visible.
Her near earring is two thirds across the head on first portrait, one third across on second.
Keep gentle closed smile, forehead fringe, plaits, earrings, red collar.
Show full crowns to collarbones, gaze aligned with nose.
```

### sixty

入力順　`b` → `a` → `leftfix`

```text
Correct image 1 left panel.
Reproduce same strip and all three views, same woman, height and colors.
ONLY change the leftmost character: rotate her entire body and face 10 degrees toward the camera from current and slightly spread her arms in the same relaxed low A pose as in reference 2.
Her leftmost drawing should be an exact angle in between the last pose of ref 2 and first pose of ref 1.
Her hand needs to be well LEFT of skirt centerline.
Her feet must be slightly farther apart at the ankles, boots partly overlapping at toes and ankles separated by about 55 pixels.
Her boots point diagonally RIGHT.
Match image 3 middle pose, facing RIGHT instead, not left.
No text, full length.
```
