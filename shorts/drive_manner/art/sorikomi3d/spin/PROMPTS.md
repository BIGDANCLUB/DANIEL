# あおる男（sorikomi）A案　外見の確認用

[丸い坊主頭のA案](../round/a.png)をもとに、内蔵の画像生成ツール image_gen で作った2Dの設定画。身長は約178 cmの想定。画面の右を向くと90°、真後ろで180°、左を向くと270°。角度は並べるための目安。

| 一覧 | 静止画 | 動画 | 1方向の長さ |
| --- | --- | --- | --- |
| [全身](sheet.jpg) | [body](body/) に15°刻みで24枚 | [全身3周](sorikomi_spin.mp4) 18秒 | 6コマ |
| [顔](face_sheet.jpg) | [face](face/) に45°刻みで8枚 | [顔2周](sorikomi_face_spin.mp4) 12秒 | 18コマ |

静止画と動画は1080×1920 px。動画は24 fps、H.264、無音。1周144コマで6秒。最後から正面に戻るところも含め、切り替わる直前の1コマだけ前後の絵を半分ずつ重ねた。

[表情](expressions.png)は上段左から①見下してにやり、②どなる、③ばかにして笑う、④「やべっ」とあせる。下段左から⑤汗をかいて口ごもる、⑥青ざめて小さい黒目でぼうぜん、⑦泣きそうに叫ぶ。

## そりこみと服の決め方

- 丸い黒の坊主頭。こめかみの生え際から、左右それぞれ地肌色の2本が耳の上を通って後ろへ下がる。どちらも耳の少し後ろで細く止める。上の線の先は耳の上端より少し上、下の線の先は耳の上端の高さ。真後ろの形は [face/180.png](face/180.png) を基準にする。左右の先の間は頭幅の約6割を空け、中央ではつながない。
- 背中の中央も胸と同じ白。肩から袖の外側は黒で、内側は白。ズボンの外側は白い帯が片脚に1本。黒いサンダルは甲に太い帯が1本、かかとは開ける。

## 切り分けと見直し

前回の[得田さんの作り方](../../tokuda3d/spin/PROMPTS.md)に合わせた。組み画像の名前は作業中のもの。全身は左から1〜4、顔は左上、右上、左下、右下の順。ImageMagickで切り分けて幅と位置を合わせ、全身の頭頂と靴底に約90 pxずつ余白を残した。顔は頭頂の位置を上から約360 pxにそろえた。動画はFFmpegで作成。

| 元の絵 | 採用した場所と角度 |
| --- | --- |
| round/a.png | 左側の全身を0°に使用 |
| row15 | 1を15°、3を60° |
| turn | 4を30°、2を150° |
| between | 2を45°、3を165° |
| row75 | 1を75°、2を90°、3を120°、4を135° |
| side | 3を105° |
| row135 | 4を180° |
| 全身の左右反転 | 165°から15°までを逆順に反転して195°から345° |
| headsA | 1を0°、2を左右反転して45°、3を90°、4を135° |
| headsB | 1を180° |
| 顔の左右反転 | 135°、90°、45°を反転して225°、270°、315° |

- 初稿では90°の次で急に背中が見え、真後ろが2枚続いた。横と背面を描き直し、耳と手、かかとの見え方で選び直した。150°は奥のサンダルがまっすぐ奥を向く絵に差し替えた。
- 正面に近い15°の描き直し（in15）は30°に近すぎたので初稿を採用。15°と345°は正面に近く、165°と195°も真後ろに近い。回転の幅は完全には均等ではない。
- 一覧で左右の2本線と丸い頭、ジャージの白黒の切りかえ、サンダルを確認した。そりこみの先の高さや太さ、刈り上げの濃さ、袖の白い部分の幅、ズボンのしわ、つま先の開きに少し差がある。顔は斜め前で笑みが強くなる。

## 作業用の参照画像

- 15.jpg、75.jpg、135.jpg は得田さんの `../../tokuda3d/spin/body/` から各角度を起点に15°刻みで4枚ずつ横に並べた向きの見本。
- heads.jpg は row15 の1と2、row75 の2と4、row135 の4の上部を横に並べたもの。
- adjust.jpg は row15 の1、turn の4、row135 の2と4。pair.jpg はその左2枚。

## 使用したプロンプト

### row15

参照順　round/a.png、15.jpg

> Use case: identity-preserve. Japanese anime character turnaround for animation. Create a wide landscape 3:2 white canvas with exactly FOUR separate FULL BODY drawings of the same MAN from reference 1, evenly spaced in ONE horizontal row. Complete crown to soles with slim white margins, fill height equally. Reference 2 is ONLY the four rotation angles left to right. Totally ignore its person, style, body type and costume. Rotate man's feet, hips, arms, shoulders, head and gaze together in 15 degree steps like rotating a single statue. Strict orthographic, no walking, no twisting. Copy the naturally low A stance from left full-length image 1, hands relaxed beside thighs, feet shoulder width apart, toes slightly out, chin raised looking down with smug contemptuous little toothy sneer.
> 1. 15 degrees, near frontal turned just slightly to screen RIGHT. 2. 30 degrees to right both eyes visible. 3. 45 degrees front three quarter to right, far eye narrower. 4. 60 degrees to right far eye barely visible far arm mostly hidden. Progressively narrower chest and more overlap of legs, zipper moves further right in each drawing. Match exactly the man on the LEFT of reference 1, same strong broad build 178cm, long legs, small head 1/8.4 height, thick neck, sharp square jaw, thin angular eyebrows and narrow eyes. Black 6mm buzz cut, smooth round dome with fine dark stubble, gradient fade to skin around ears and nape. EXACTLY TWO distinct clean parallel skin color shaved lines on EACH side, from corner of hairline temple sweeping diagonally down above ear ending in two fine points just BEHIND ear at ear-top height. Symmetrical. Leave entire center back of head unmarked. No spikes. Match the black and white tracksuit: solid white central panel across chest and back, black side panels, black shoulders continuous with BLACK OUTER SLEEVES from collar to cuffs, white inner sleeves, black cuffs and black waistband. Black standing collar with white lining slightly open in front. Single center front zipper, thin silver chain at throat. Loose black full length track pants with ONE continuous broad white stripe down outer side of each leg to ankle. Bare feet in plain black slides with ONE wide solid black forefoot strap each, exposed toes, completely open bare heels on black soles. Crisp delicate line art, precise cel shading and colors identical to image 1, neutral soft light. Pure white background. No ground shadows, lettering, dividers, tattoos, props, extra jewelry, logos or labels.

### row75

参照順　round/a.png、75.jpg

> Use case: identity-preserve. Japanese anime character turnaround for animation. Create a wide landscape 3:2 white canvas with exactly FOUR separate FULL BODY drawings of the same MAN from reference 1, evenly spaced in ONE horizontal row. Complete crown to soles with slim white margins, fill height equally. Reference 2 is ONLY the four rotation angles left to right. Totally ignore its person, style, body type and costume. Rotate man's feet, hips, arms, shoulders, head and gaze together in 15 degree steps like rotating a single statue. Strict orthographic, no walking, no twisting. Copy the naturally low A stance from left full-length image 1, hands relaxed beside thighs, feet shoulder width apart, toes slightly out, chin raised looking down with smug contemptuous little toothy sneer.
> Four distinct side angles facing screen RIGHT. 1. 75 degrees just before profile, narrow strip of chest and mouth visible to right, far toe extends right. 2. Exactly 90 degrees pure right side profile, legs superimposed, ONE visible sandal pointing right. 3. 105 degrees just AFTER profile, start to see back, just sliver of one eye, glimpse of far heel on left. 4. 120 degrees turned more AWAY from viewer, right cheek and ear but hide eye, clear white back panel, far leg and heel more visible to left. Match exactly the man on the LEFT of reference 1, same strong broad build 178cm, long legs, small head 1/8.4 height, thick neck, sharp square jaw, thin angular eyebrows and narrow eyes. Black 6mm buzz cut, smooth round dome with fine dark stubble, gradient fade to skin around ears and nape. EXACTLY TWO distinct clean parallel skin color shaved lines on EACH side, from corner of hairline temple sweeping diagonally down above ear ending in two fine points just BEHIND ear at ear-top height. Symmetrical. Leave entire center back of head unmarked. No spikes. Match the black and white tracksuit: solid white central panel across chest and back, black side panels, black shoulders continuous with BLACK OUTER SLEEVES from collar to cuffs, white inner sleeves, black cuffs and black waistband. Black standing collar with white lining slightly open in front. Single center front zipper, thin silver chain at throat. Loose black full length track pants with ONE continuous broad white stripe down outer side of each leg to ankle. Bare feet in plain black slides with ONE wide solid black forefoot strap each, exposed toes, completely open bare heels on black soles. Crisp delicate line art, precise cel shading and colors identical to image 1, neutral soft light. Pure white background. No ground shadows, lettering, dividers, tattoos, props, extra jewelry, logos or labels.

### row135

参照順　round/a.png、135.jpg

> Use case: identity-preserve. Japanese anime character turnaround for animation. Create a wide landscape 3:2 white canvas with exactly FOUR separate FULL BODY drawings of the same MAN from reference 1, evenly spaced in ONE horizontal row. Complete crown to soles with slim white margins, fill height equally. Reference 2 is ONLY the four rotation angles left to right. Totally ignore its person, style, body type and costume. Rotate man's feet, hips, arms, shoulders, head and gaze together in 15 degree steps like rotating a single statue. Strict orthographic, no walking, no twisting. Copy the naturally low A stance from left full-length image 1, hands relaxed beside thighs, feet shoulder width apart, toes slightly out, chin raised looking down with smug contemptuous little toothy sneer.
> ALL FOUR ARE REAR VIEWS. No eyes visible. First 135° facing diagonally away toward screen RIGHT, rear three quarter, right ear and bit of jaw on viewer right, far arm mostly hidden, near arm crossing hip. Second 150°, rotated only 30 degrees to right from back, sliver of ear, both arms visible, sandals less diagonal. Third 165° almost back but turning 15 degrees right, both hands clearly visible, slight asymmetry. Fourth 180° straight BACK perfectly symmetrical, heels toward viewer. Show tips of the double shaved lines only at outer left and right edges of back of head, leave big central gap between. NO zipper on back. Match exactly the man on the LEFT of reference 1, same strong broad build 178cm, long legs, small head 1/8.4 height, thick neck, sharp square jaw, thin angular eyebrows and narrow eyes. Black 6mm buzz cut, smooth round dome with fine dark stubble, gradient fade to skin around ears and nape. EXACTLY TWO distinct clean parallel skin color shaved lines on EACH side, from corner of hairline temple sweeping diagonally down above ear ending in two fine points just BEHIND ear at ear-top height. Symmetrical. Leave entire center back of head unmarked. No spikes. Match the black and white tracksuit: solid white central panel across chest and back, black side panels, black shoulders continuous with BLACK OUTER SLEEVES from collar to cuffs, white inner sleeves, black cuffs and black waistband. Black standing collar with white lining slightly open in front. Single center front zipper, thin silver chain at throat. Loose black full length track pants with ONE continuous broad white stripe down outer side of each leg to ankle. Bare feet in plain black slides with ONE wide solid black forefoot strap each, exposed toes, completely open bare heels on black soles. Crisp delicate line art, precise cel shading and colors identical to image 1, neutral soft light. Pure white background. No ground shadows, lettering, dividers, tattoos, props, extra jewelry, logos or labels.

### side

参照順　row75.png、round/a.png

> Use case: identity-preserve. Edit this very same four man anime turnaround drawing. KEEP first two men EXACTLY unchanged. REDRAW the third and fourth because they have rotated too far. Change third to be almost exactly like second figure, still FACING SCREEN RIGHT PROFILE but from just a tiny bit behind (105°). Show tip of nose and lips and edge of one eye, one ear, most of jawline. See just narrow slice of white back to left, only ONE arm and ONE hand visible, show bare heel of far sandal sticking out a little bit to left of near heel. Slide must point RIGHT. For fourth copy the third of input but turn both sandals to point slightly more to screen RIGHT with BOTH toes pointing forward to the right and far leg half covered, narrow sliver of far arm visible. All EXACTLY same clothing and hair as original. Match exactly the man on the LEFT of reference 1, same strong broad build 178cm, long legs, small head 1/8.4 height, thick neck, sharp square jaw, thin angular eyebrows and narrow eyes. Black 6mm buzz cut, smooth round dome with fine dark stubble, gradient fade to skin around ears and nape. EXACTLY TWO distinct clean parallel skin color shaved lines on EACH side, from corner of hairline temple sweeping diagonally down above ear ending in two fine points just BEHIND ear at ear-top height. Symmetrical. Leave entire center back of head unmarked. No spikes. Match the black and white tracksuit: solid white central panel across chest and back, black side panels, black shoulders continuous with BLACK OUTER SLEEVES from collar to cuffs, white inner sleeves, black cuffs and black waistband. Black standing collar with white lining slightly open in front. Single center front zipper, thin silver chain at throat. Loose black full length track pants with ONE continuous broad white stripe down outer side of each leg to ankle. Bare feet in plain black slides with ONE wide solid black forefoot strap each, exposed toes, completely open bare heels on black soles. Crisp delicate line art, precise cel shading and colors identical to image 1, neutral soft light. Pure white background. No ground shadows, lettering, dividers, tattoos, props, extra jewelry, logos or labels.

### turn

参照順　row135.png、row15.png、round/a.png

> Use case: identity-preserve. Create 4 intermediate angles of this man's full-length anime turnaround. Landscape, four figures in one row evenly spaced with slim white margins. Reproduce image 1's second, third and fourth figures with corrections, and add a fourth front view from image 2. 1. rear 3/4 150°, just like second man of image 1. 2. IN BETWEEN 1 and 3. 165° just slightly turned toward screen right from behind, make sure right ear more visible, left ear hidden, right arm wider than left, his right leg visibly showing more white side stripe, left stripe hidden, more of RIGHT sandal visible pointing out to screen RIGHT. 3. perfectly symmetrical back like fourth man of image 1. 4. Front facing man like FIRST of image 2 but turn a little to screen RIGHT, 15 degrees, zipper slightly right of center, left side of picture shows slightly more of his arm and leg white stripe. Match exactly the man on the LEFT of reference 1, same strong broad build 178cm, long legs, small head 1/8.4 height, thick neck, sharp square jaw, thin angular eyebrows and narrow eyes. Black 6mm buzz cut, smooth round dome with fine dark stubble, gradient fade to skin around ears and nape. EXACTLY TWO distinct clean parallel skin color shaved lines on EACH side, from corner of hairline temple sweeping diagonally down above ear ending in two fine points just BEHIND ear at ear-top height. Symmetrical. Leave entire center back of head unmarked. No spikes. Match the black and white tracksuit: solid white central panel across chest and back, black side panels, black shoulders continuous with BLACK OUTER SLEEVES from collar to cuffs, white inner sleeves, black cuffs and black waistband. Black standing collar with white lining slightly open in front. Single center front zipper, thin silver chain at throat. Loose black full length track pants with ONE continuous broad white stripe down outer side of each leg to ankle. Bare feet in plain black slides with ONE wide solid black forefoot strap each, exposed toes, completely open bare heels on black soles. Crisp delicate line art, precise cel shading and colors identical to image 1, neutral soft light. Pure white background. No ground shadows, lettering, dividers, tattoos, props, extra jewelry, logos or labels.

### between

参照順　adjust.jpg

> Use case: identity-preserve. Create in-between drawings for animation. Keep exact same composition of these FOUR full length anime illustrations, same person, proportions, white space, lighting, expression and details. Change ONLY rotation. First figure in the source did not turn to the right enough. Turn the FIRST man slightly more to screen RIGHT, exactly halfway between first and second man of source. Nose and chin a little to right, his nearer ear on viewer left fully visible, his far ear on right hidden. His zipper just right of center, thin white stripe on far leg. Second man turn further to screen right to full 45° three quarter front, narrow the far eye and partially hide far arm. Third man needs to face nearly DIRECTLY AWAY, with just a tiny hint of turn to screen RIGHT, just halfway between third and fourth man from source. BOTH ears visible one smaller on screen left, shift nape slightly to left, do show back of BOTH hands, make right sleeve more black than left, left sandal pointing straight away with only bare heel visible and right sandal a little to screen right, heel visible. Fourth man unchanged symmetrical back. Match exactly the man on the LEFT of reference 1, same strong broad build 178cm, long legs, small head 1/8.4 height, thick neck, sharp square jaw, thin angular eyebrows and narrow eyes. Black 6mm buzz cut, smooth round dome with fine dark stubble, gradient fade to skin around ears and nape. EXACTLY TWO distinct clean parallel skin color shaved lines on EACH side, from corner of hairline temple sweeping diagonally down above ear ending in two fine points just BEHIND ear at ear-top height. Symmetrical. Leave entire center back of head unmarked. No spikes. Match the black and white tracksuit: solid white central panel across chest and back, black side panels, black shoulders continuous with BLACK OUTER SLEEVES from collar to cuffs, white inner sleeves, black cuffs and black waistband. Black standing collar with white lining slightly open in front. Single center front zipper, thin silver chain at throat. Loose black full length track pants with ONE continuous broad white stripe down outer side of each leg to ankle. Bare feet in plain black slides with ONE wide solid black forefoot strap each, exposed toes, completely open bare heels on black soles. Crisp delicate line art, precise cel shading and colors identical to image 1, neutral soft light. Pure white background. No ground shadows, lettering, dividers, tattoos, props, extra jewelry, logos or labels.

### in15

参照順　pair.jpg

> Use case: identity-preserve. Draw only ONE complete full length cartoon man on a tall white portrait page. In-between animation frame. This image shows two keyframes of the exact same character. Deliver the missing drawing BETWEEN the two, same character same clothes same pose same expression same upright posture. Interpolate the rotation: exactly 15 degrees toward screen RIGHT. Should be very nearly frontal but with a distinct hint of turn. Nose tip offset to screen right aligned beneath INNER corner of eye, show ALL of both eyes. His near ear on screen LEFT fully visible with two curved shaved lines over it, far ear on screen right partly concealed, only tiny ends of two hair stripes on far temple. Chin raised looking down nose, thin sharp brows, arrogant sneer. Thick neck. Zipper slightly right of center, both shoulders and hands fully visible. White stripe on pant leg to picture left wider than on picture right, feet shoulder width, near sandal pointing almost straight towards camera but slightly left, far sandal pointing 45 degrees to right. Match original precisely. One drawing centered head to soles on white, no text or extras.

### headsA

参照順　round/a.png、heads.jpg

> Use case: identity-preserve. Japanese TV anime production turnaround sheet of the MAN'S FACE. Tall portrait canvas split into two columns by two rows of exactly FOUR equally sized rectangular closeup portraits centered in each panel. Complete round crown to upper chest and shoulders, hair width 73 percent of each panel, white space above hair, shoulders extend to bottom edge of panel. Pure white, no borders, no labels, no lettering. Image 1 is the identity and style reference. Copy his exact face from upper right, angular fine brows, contemptuous narrow eyes, sneering toothy small smirk, sharp square jaw, chin proudly raised looking down his nose. Image 2 shows this same character in FIVE angles as a guide. Turn his whole head neck gaze and shoulders as one unit including that upward tilt to his chin in each view. Strong neck and broad shoulders, black stand collar with narrow white lining open at throat, one thin silver chain and white zip front tracksuit with black shoulders, solid white central back panel. Black fine stubbly buzz cut, smooth round dome no spikes, gradient fade over ears to nape. Precisely TWO clean thin parallel skin-toned lines shaved into EACH side from temple sloping down towards the back passing over ear tapering to points shortly behind ear at ear-top level. Mirror symmetric. Leave central two thirds of rear of skull blank. No tattoos, earrings, decorations or logos. High quality fine line and precise cel shading as in image 1. Neutral light.
> Top left front view, symmetrical and both ears showing. Top right diagonal front three-quarter 45° to screen RIGHT, both eyes visible but far eye much smaller. Bottom left precise 90° profile to screen RIGHT. Bottom right rear three-quarter 135° toward screen RIGHT and away, ear and sliver of right cheek visible but no eye.

### headsB

参照順　round/a.png、heads.jpg

> Use case: identity-preserve. Japanese TV anime production turnaround sheet of the MAN'S FACE. Tall portrait canvas split into two columns by two rows of exactly FOUR equally sized rectangular closeup portraits centered in each panel. Complete round crown to upper chest and shoulders, hair width 73 percent of each panel, white space above hair, shoulders extend to bottom edge of panel. Pure white, no borders, no labels, no lettering. Image 1 is the identity and style reference. Copy his exact face from upper right, angular fine brows, contemptuous narrow eyes, sneering toothy small smirk, sharp square jaw, chin proudly raised looking down his nose. Image 2 shows this same character in FIVE angles as a guide. Turn his whole head neck gaze and shoulders as one unit including that upward tilt to his chin in each view. Strong neck and broad shoulders, black stand collar with narrow white lining open at throat, one thin silver chain and white zip front tracksuit with black shoulders, solid white central back panel. Black fine stubbly buzz cut, smooth round dome no spikes, gradient fade over ears to nape. Precisely TWO clean thin parallel skin-toned lines shaved into EACH side from temple sloping down towards the back passing over ear tapering to points shortly behind ear at ear-top level. Mirror symmetric. Leave central two thirds of rear of skull blank. No tattoos, earrings, decorations or logos. High quality fine line and precise cel shading as in image 1. Neutral light.
> Top left PRECISELY DIRECTLY FROM BEHIND, show both ears and symmetrical tips of both pairs of hair lines near edges like last view of image 2, nape above black stand collar. Top right rear three-quarter toward screen LEFT and away, ear and sliver of left cheek visible but no eye. Bottom left precise 270° profile to screen LEFT. Bottom right diagonal front three-quarter 315° to screen LEFT both eyes visible but far eye much smaller.

### expressions

参照順　round/a.png

> Use case: identity-preserve. Create a polished Japanese TV animation character acting sheet, landscape canvas with exactly SEVEN separate large head and neck portraits on pure white. TWO orderly rows. FOUR portraits across the top half. THREE portraits evenly spaced and centered across the bottom half. Keep every crown and chin fully visible with slim white margins, white gap between rows, all heads equally large and separated. No dividers, no text or symbols. Draw just the same man from reference, range of acting from arrogant bully to terrified coward. Sharp jaw, thin angled brows, thick neck, warm peach skin. Keep identical black very short buzz cut, round dome with fine stubble and soft gradient skin fade above ears, exactly TWO clean parallel diagonal shaved lines on each side from temple passing above ear to just behind ear. Same slightly open upright black collar with white lining, white jacket black shoulders, silver chain. No tattoos, earrings, logos, writing, props, hands or decorations. Beautiful crisp anime lineart and subtle cel shading same as reference. Give each portrait a clearly unique dramatic expression and vary angle subtly.
> TOP FOUR in this order left to right:
> 1. Chin raised in haughty contempt, looking down nose at us, sly asymmetric toothy smirk as in reference upper right.
> 2. Furious shouting at someone, eyes glaring, brows sharply down, yelling mouth wide open, teeth bared.
> 3. Laughing in mockery, head thrown back, closed crescent eyes, broad wide open laughing smile.
> 4. "Oh crap!" Startled realization caught red-handed, eyes abruptly wide off to side, cocked eyebrows, mouth half open in small gasp.
> BOTTOM THREE in this order:
> 5. Sweating a lot, trying to speak but stammering with trembling puckered uneven lips and shifting nervous gaze, several droplets running down cheeks.
> 6. Speechless and stunned, deeply BLUE PALE forehead and under eyes, staring straight into space, enormous vacant white eyes with TINY black pinprick pupils, jaw slack, small open mouth.
> 7. About to cry while screaming desperately for mercy, both eyes glistening with tears welling up, eyebrows curved high at inner corners, big downturned wide open wailing mouth.
> No letters or punctuation.
