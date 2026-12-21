# 姫野キララ　外見確認用の回転動画

組み込みの画像生成ツール image_gen で基準画を作り、個別の向きを描いた。0° は正面、90° は画面の右向き、180° は背面、270° は画面の左向き。角度は作画の目安。全身と顔の絵をそれぞれ、番号の小さい順に並べた。

- 全身は `body/000.png` から `body/345.png` までの24枚。髪の上端と靴底に約90 pxずつ余白を取り、左右の足首の中心を基準に配置した。
- 顔は `face/` に45°刻みの8枚、`face/inbetweens/` に動画用の中間16枚。髪の上端は約78 px。
- どちらも1080×1920、24 fps、無音のH.264。15°ごとに6コマを使い、4コマは静止、残り2コマは次の絵を25%、75%の順で重ねた。345°から0°も同じ処理を行い、6秒を3周させた。

## 基準画

`../old_leopard/turnaround.png` を参照して `design.png` を生成した。水無瀬と金森の絵は絵柄の確認用。

> Use case: identity-preserve. Edit the supplied four-view Japanese animation character design sheet of original adult character 姫野キララ, 29. Preserve the four full-body figures, exact proportions, pose, face, makeup, eyes, high loose curled blonde bun, long curls, black sunglasses perched on her head, gold hoop earrings, gold heart necklace, decorated hot pink nails, white T-shirt, rolled blue denim shorts, bare legs, white platform sneakers with pink laces and heel panels. Change ONLY the hoodie across all four views. Absolutely eliminate every patterned or brown section of the clothing. Make the open oversized hoodie plain solid light pastel pink with pure WHITE ribbed cuffs on both wrists AND a clear white ribbed lower hem band around the waist, and smooth light lavender inside the hood. The edge of the open zipper is also pastel pink. No drawstrings. No animal print anywhere. NO embellishment, text or logos. Keep flat clean two-tone Japanese anime cel shading with precise thin dark contour lines, pure white shadowless background. Four separate views in the same order as input, straight front, three-quarter facing screen right, profile facing screen left, straight back. Have eyes looking in the same direction as the nose, relaxed slightly smug closed-mouth smile. Maintain enough margin so no hair or shoe gets cropped. Landscape wide high resolution.

## 全身の生成指示

通常の指示は次の冒頭、表の各行の英文、末尾の順に連結した。参照画像は入力順。表の角度は採用位置で、生成時に指定した角度と異なることがある。例えば15°を指定した最初の絵は30°に移し、15°は再生成した。試作は参照に使ったものだけ末尾に記載した。

**冒頭**

> Use case: identity-preserve. One clean FULL LENGTH vertical key drawing for an anime turntable, portrait 9:16. Image 1 is the definitive four-view color and character reference of Kirara, a 29 year old Japanese mother. Any further images are the adjacent animation key drawings of her. Draw EXACTLY ONE full-body figure.

**末尾**

> Rotate her as one rigid unit around a vertical axis, with gaze following nose, NO contrapposto, no turning to look at us. Copy the exact expression (confident slightly scornful closed berry pink smile, angular brows, amber eyes, thick winged lashes), tan complexion, voluminous loosely looped high honey blonde bun with two long curling temple strands to clavicles, black cat eye sunglasses on head, one large gold hoop in each ear, small gold heart pendant centered at front. Match the exact open pastel pink oversized hoodie (white ribbed cuffs and white ribbed waist hem, lavender hood lining, no cords), white tee tucked into cuffed blue denim shorts, decorated pink long nails, bare legs, chunky white platform sneakers with pink laces and pink heel panels. Match the reference proportions, natural low A stance, arms hanging slightly away from hips at 17 degrees, relaxed hands, straight legs and straight feet hip width apart, both on the ground. Keep the same crisp thin dark outlines, two-tone studio cel shading, flat colors, highlights, neutral soft even light, no ground shadow, pure white. Orthographic level camera, no perspective. Center the single figure with the very top of her hair and the bottoms of both soles inside the picture, 5% white space top and bottom. Absolutely NO text, extra figures, patterns, animal print, logos, sheet, or border.

**左右反転を指定した行の全文**

> Use case: identity-preserve. Edit this single anime cel. FLIP the entire image HORIZONTALLY, a left-right mirror reflection, across the central vertical line. The woman must now face toward screen LEFT, all toes and nose point LEFT instead of right, precisely the mirror image. Preserve every single detail, colors, exact camera angle relative to her, stance, framing, scale, portrait format, white background, all clothing, hair and accessories unchanged. No additional content, no text. Only output the horizontally reversed single full-length drawing.

| 採用位置 | 参照画像 | 向きの指示 |
|---|---|---|
| 全身0° | 基準画 | Straight symmetric FRONT elevation, 0 degrees. Copy the FIRST figure exactly at high resolution. |
| 全身15° | 基準画、全身0°、全身30° | Draw the small in-between EXACTLY HALFWAY between image 2 (straight front) and 3 (slightly turned right). Almost straight front, only 12-15 degrees turned towards screen RIGHT. Nose only barely right of center, eyes equal, both curls in front, neckline and heart just a tiny bit off center, both arms full width, wide separation of legs, nearly front shoes with just a tiny bit of side showing on their left. |
| 全身30° | 基準画、全身0°、全身の試作A | 15 degrees to SCREEN RIGHT from straight front. Very very slight rotation: almost symmetrical frontal, nose just a little to right of chin center, both eyes almost same size, both ears, both arms fully visible, zipper just slightly offset to right. Feet far apart, toes aim just slightly to right. One third of the way from image 2 to image 3. |
| 全身45° | 基準画、全身の試作A、全身60° | Just past three-quarter front toward SCREEN RIGHT. Turn image 2 slightly more sideways by 12 degrees in the direction of image 3. Nose still inside face, far eye still visible but narrow, shirt and heart showing, far arm partly hidden, far hand fully visible near hip, feet a little closer together than image 2 and shoes almost touching each other. |
| 全身60° | 基準画、全身の試作A、全身90° | 60 degrees from straight front, facing SCREEN RIGHT. A precise intermediate between image 2 and image 3. A steep three-quarter view, nose very near silhouette but sliver of far eye still visible. Only a narrow strip of tee, necklace, far forearm, Far hand partly hidden behind hip. Foot centers separated by just half the front separation. Toes point mostly right. |
| 全身75° | 基準画、全身90°、全身の試作A | 75 degrees from front, very nearly in SIDE PROFILE facing SCREEN RIGHT. This is image 2 turned just 15 degrees toward viewer. One eye, a thin strip of white tee and front zipper edge. Far arm and hand fully occluded by torso. Legs almost overlapping but show a thin strip of farther leg to the right behind near leg. Both sneakers overlapping by two thirds, toes to right. |
| 全身90° | 基準画 | Exactly 90 degree strict SIDE PROFILE looking to SCREEN RIGHT (reverse direction of the third figure). Strict lateral projection, one eye, one arm visible in profile, legs overlap, shoes overlay perfectly and toes point to the right edge. |
| 全身105° | 基準画、全身90°、全身150° | 105 degrees. SIDE PROFILE facing SCREEN RIGHT rotated a very small amount AWAY from viewer toward rear. Image 2 turned ONLY 15 degrees more toward back. Mostly profile, still see tip of nose and edge of lashes, one big hoop, no tee visible. Near arm centrally covers most torso. Far arm entirely hidden. Legs ALMOST completely overlapping, with slim slice of farther leg visible on left. White sneakers overlap by two thirds and point right, showing a tiny bit of heel. |
| 全身120° | 基準画、全身90°、全身150° | 120 degrees. Strongly SIDE biased three quarter REAR toward SCREEN RIGHT. Exactly halfway from image 2 to 3. See just one cheek and ear in partial rear profile, no eyes. Most of figure is viewed from side, with part of back, hood and one back pocket. Near arm in front of hip, far arm almost fully hidden behind body. Feet separated by half the frontal distance and partially overlapping. Toes point mostly right, away. |
| 全身135° | 基準画、全身120°、全身150° | The in-between halfway from image 2 to image 3, rear three quarter facing away to SCREEN RIGHT. See one cheek and one hoop, no eyes, right contour of chest peeks out beyond near arm, no T shirt or necklace visible. Both back pockets, hood centerline offset to left. Far arm partly concealed but far hand visible. Sneakers viewed from behind diagonally pointing to the right, their edges almost touching. |
| 全身150° | 基準画 | Exactly 135 degrees, halfway from right-facing profile to straight BACK. Three quarter REAR facing away toward SCREEN RIGHT. See the back of her bun, one gold hoop and only a thin sliver of the cheek, no visible eyes or mouth, no necklace or tee visible. See the back of her hood, back pockets, nearer arm to right of the center of her back. Both heels visible, toes pointing diagonally away to the right. |
| 全身165° | 基準画、全身180°、全身150° | 165 degrees. Almost perfectly straight REAR view in image 2, rotated just 15 degrees toward screen RIGHT. Very subtle turn, retain nearly full symmetry, hood point only slightly offset to the LEFT, both ears, both arms clearly seen. Almost straight back of head, do NOT show face. Both heels, shoes barely turned to right. Much closer to image 2 than image 3. |
| 全身180° | 基準画 | Exactly 180 degrees, symmetric straight BACK elevation. Copy the FOURTH figure exactly at high resolution. No visible face, no necklace visible, both heels. |
| 全身195° | 基準画、全身165°、全身180° | Nearly symmetric straight BACK, turned only 15 degrees toward SCREEN LEFT, exactly the opposite rotation from image 2. Both arms fully visible, shoulders nearly symmetric, back of head, no face, heel view shoes slightly pointing to left. |
| 全身210° | 全身150° | 左右反転 |
| 全身225° | 基準画、全身150°、全身180° | 225 degrees, REAR THREE QUARTER facing away toward SCREEN LEFT. Make an exact opposite-side counterpart to image 2. Back of bun, a sliver of cheek and a hoop. No eyes or mouth. Show her back, hood and denim back pockets obliquely. Both shoe heels visible; toes aim diagonally away to LEFT. |
| 全身240° | 全身120° | 左右反転 |
| 全身255° | 全身105° | 左右反転 |
| 全身270° | 基準画、全身90° | Exactly 270 degrees, strict SIDE PROFILE facing SCREEN LEFT. Match image 2 seen from the opposite side. One eye, one arm, legs and shoes overlap completely, toes point left. |
| 全身285° | 全身75° | 左右反転 |
| 全身300° | 基準画、全身60°、全身の試作B、全身270° | Steep three-quarter FRONT toward SCREEN LEFT, 60 degrees from front. Mirror the degree of turn in image 2. One eye and edge of far lashes, a narrow strip of white tee showing, far hand peeks out at hip, near arm across hip. Legs slightly overlapping, partially overlapping shoes, toes mostly point left. |
| 全身315° | 全身45° | 左右反転 |
| 全身330° | 全身30° | 左右反転 |
| 全身345° | 基準画、全身0°、全身の試作B | Almost symmetric straight FRONT, just barely (12 to 15 degrees) turned to screen LEFT. Turn only one third of the way from image 2 to 3. Eyes equal, both ears, nose just slightly left of chin center, heart just slightly left of centerline. Arms, feet, legs very nearly symmetric with toes aiming just slightly to left. |

## 顔の生成指示

通常は次の冒頭、各行の英文、末尾を順につないだ。45°刻みの8枚を先に作り、それ以外の角度では冒頭の `in front view` を `at an adjacent angle` に置き換えた。

**冒頭**

> Use case: identity-preserve. Make one high-resolution close-up anime animation reference drawing. Enlarge the head and upper chest from image 1, keep the EXACT angle, silhouette, pose and character design of image 1, increase detail and line quality only. If image 2 is present, it is the same woman in front view for exact consistency of rendering, identity and colors only. Portrait composition 9:16, axis centered on neck. Fit ALL of the high bun and flyaway curls and both sides of hair within frame with white margin above, include neck, shoulders and upper chest through to mid chest at bottom edge, shoulders extend beyond sides of frame. Plain white background.

**末尾**

> Match the same Japanese anime clean cel shading, 2 steps of shadow, smooth precise ink. No change in expression, proportions or styling. Adult Japanese woman, 29, high messy looped honey blonde bun, long spiral curls, black glossy cat-eye sunglasses resting on top of head, large single gold hoop each ear, wearing open plain pastel pink hoodie with pale lavender lining. Preserve exactly what is visible from the given angle, no new elements. No text, pattern, animal print, logos, jewelry additions, borders or other views.

| 採用位置 | 参照画像 | 向きの指示 |
|---|---|---|
| 顔0° | 全身0° | Straight FRONT with same sharply angled brows, long winged lashes, amber eyes, tan complexion, slightly smug closed berry-pink smile. Both gold hoops and centered delicate gold heart pendant over white T shirt neckline clearly visible. |
| 顔15° | 全身15°、顔0° | Very slight turn to screen RIGHT from front, 15 degrees, both eyes and both ears visible, same expression. Gold heart pendant just to right of center. |
| 顔30° | 全身30°、顔45° | 30 degrees to screen RIGHT, BOTH eyes clearly and fully visible, both brows. Less turned than image 2. Gold heart pendant. |
| 顔45° | 全身45°、顔0° | Three quarter front looking to SCREEN RIGHT, 45 degrees. See both eyes, farther one narrower, same expression, gaze follows nose toward right. Heart pendant visible. |
| 顔60° | 全身60°、顔45° | Strong three-quarter facing SCREEN RIGHT. More turned than image 2. Tip of nose just reaching contour, only small part of far eye visible. One hoop. Still a glimpse of the gold heart pendant. |
| 顔75° | 顔90°、顔60° | 個別の指示（下記） |
| 顔90° | 全身90°、顔0° | Pure right-facing profile. Single eye, nose toward right edge, one large gold hoop. Exact side view of head and shoulders. |
| 顔105° | 全身105°、顔90° | Profile to SCREEN RIGHT, turned 15 degrees farther away. Just see tip of nose and lashes, back of ear and hoop, back of hair and hood, no T shirt, no necklace. |
| 顔120° | 顔105°、顔の試作C | 個別の指示（下記） |
| 顔135° | 全身135°、顔0° | Three-quarter REAR looking away to SCREEN RIGHT. See back of head, back of shoulders, one gold hoop, right contour of cheek, NO visible eye, mouth, pendant or tee. |
| 顔150° | 全身150°、顔135° | Turned away to SCREEN RIGHT with more back showing than image 2. 30 degrees off straight rear, very small edge of cheek, both hoops, back of hood. No eyes, face or pendant. |
| 顔165° | 顔150°、顔180° | 個別の指示（下記） |
| 顔180° | 全身180°、顔0° | Strict rear center BACK. Back of head, both hoops, nape, plain lavender lining of pink hood. No face, no necklace visible. |
| 顔195° | 顔210°、顔180° | 個別の指示（下記） |
| 顔210° | 全身210°、顔225° | 30 degrees off straight REAR toward LEFT, less turned than image 2. No cheek or lash visible, show both hoops, just a sliver of sunglasses at left. |
| 顔225° | 全身225°、顔0° | Three-quarter REAR looking away to SCREEN LEFT. See back of head, back of shoulders, one gold hoop, left contour of cheek, NO visible eye, mouth, pendant or tee. |
| 顔240° | 全身240°、顔225° | Steep rear three quarter biased toward LEFT profile, turned 15 degrees more to the side than image 2. One gold hoop. Edge of nose and lashes on left edge, hint of left cheek, do not see far earring. |
| 顔255° | 全身255°、顔270° | Almost profile toward LEFT, turned 15 degrees more away toward rear. Just see the lashes, nose, a single hoop and edge of lips. Back of hood, do not see the white T shirt. |
| 顔270° | 全身270°、顔0° | Pure left-facing profile. Single eye, nose toward left edge, one large gold hoop. Exact side view of head and shoulders. |
| 顔285° | 顔270°、顔の試作D | 個別の指示（下記） |
| 顔300° | 全身300°、顔315° | Steep three quarter front looking to screen LEFT. More side-on than image 2. Single eye, sliver of far lashes. Still a glimpse of the gold heart pendant. |
| 顔315° | 全身315°、顔0° | Three quarter front looking to SCREEN LEFT, 45 degrees off front. See both eyes, farther one narrower, same expression, gaze follows nose toward left. Heart pendant visible. |
| 顔330° | 全身330°、顔315° | 30 degrees toward screen LEFT. BOTH eyes clearly and fully visible, both brows. Less turned than image 2. Gold heart pendant. |
| 顔345° | 全身345°、顔0° | Very slight 15 degree turn to screen LEFT from front, nose and pendant just to left of center, both eyes and both ears visible. |

## 描き直した顔の個別の指示

### 顔75°

> Use case: identity-preserve. Draw ONE anime animation IN-BETWEEN frame exactly halfway between these two keyframes in an orthographic head turn. It must be a NEW angle. Almost right profile, a little toward viewer. Only one gold hoop. One eye visible, edge of far lashes, a little bit of tee, a hint of gold chain, one broad curl in front of ear, and the other alongside the nose. Keep the high bun fully within the frame with a small white margin above. Match scale, appearance, curls, sunglasses, hoodie, pose, framing, colors, crisp anime cel shading of input images exactly. Portrait format 9:16, single head close-up, no other figures or text, no patterns, flat white background.

### 顔120°

> Use case: identity-preserve. Draw ONE anime animation IN-BETWEEN frame exactly halfway between these two keyframes in an orthographic head turn. It must be a NEW angle. Facing toward screen RIGHT, an over-the-shoulder near profile from BEHIND. One gold hoop and the near cheek visible, with a small part of eye and eyelashes and tip of nose and lip. No far earring or tee. A single curl descending from the forehead near her nose. Keep the high bun fully within the frame with a small white margin above. Match scale, appearance, curls, sunglasses, hoodie, pose, framing, colors, crisp anime cel shading of input images exactly. Portrait format 9:16, single head close-up, no other figures or text, no patterns, flat white background.

### 顔165°

> Use case: identity-preserve. Draw ONE anime animation IN-BETWEEN frame exactly halfway between these two keyframes in an orthographic head turn. It must be a NEW angle. The head is facing AWAY, almost entirely BACK but subtly turned toward screen RIGHT. Both gold hoops, right hoop larger, right ear, only RIGHT sunglass temple visible, NO left sunglass temple, NO cheek visible. Hood V-point a little LEFT of center. Keep the high bun fully within the frame with a small white margin above. Match scale, appearance, curls, sunglasses, hoodie, pose, framing, colors, crisp anime cel shading of input images exactly. Portrait format 9:16, single head close-up, no other figures or text, no patterns, flat white background.

### 顔195°

> Use case: identity-preserve. Draw ONE anime animation IN-BETWEEN frame exactly halfway between these two keyframes in an orthographic head turn. It must be a NEW angle. The head is facing AWAY, almost entirely BACK but subtly turned toward screen LEFT. Both gold hoops, left hoop larger, left ear, only LEFT sunglass temple visible, NO right sunglass temple, NO cheek visible. Hood V-point a little RIGHT of center. Keep the high bun fully within the frame with a small white margin above. Match scale, appearance, curls, sunglasses, hoodie, pose, framing, colors, crisp anime cel shading of input images exactly. Portrait format 9:16, single head close-up, no other figures or text, no patterns, flat white background.

### 顔285°

> Use case: identity-preserve. Draw ONE anime animation IN-BETWEEN frame exactly halfway between these two keyframes in an orthographic head turn. It must be a NEW angle. Looking to the LEFT in almost exact profile. See a single eye and hint of the bridge of the nose. One earring, one lens edge-on. Small tendril of blonde hair descends in front of the ear, white T shirt neckline and a small sliver of gold chain seen. Keep height of chin at 58%. Keep the high bun fully within the frame with a small white margin above. Match scale, appearance, curls, sunglasses, hoodie, pose, framing, colors, crisp anime cel shading of input images exactly. Portrait format 9:16, single head close-up, no other figures or text, no patterns, flat white background.

## 参照に使った試作

次の試作は動画のコマには含めていない。AとBには上記の全身の共通文を使用した。

| 採用位置 | 参照画像 | 向きの指示 |
|---|---|---|
| 全身の試作A | 基準画 | Exactly 45 degrees, halfway from front to right-facing profile, three-quarter front facing SCREEN RIGHT like the SECOND figure. Both feet point diagonally towards screen right. Both eyes visible, near eye larger. |
| 全身の試作B | 基準画、全身の試作A、全身0° | 315 degrees, three quarter FRONT facing SCREEN LEFT, viewed from the opposite side as image 2. Same confident smile, gaze toward left, both eyes visible. Toes diagonal toward LEFT. Keep exactly this pose. |
| 顔の試作C | 顔105°、顔135° | 個別の指示（下記） |
| 顔の試作D | 顔270°、顔300° | 個別の指示（下記） |

### 顔の試作C

> Use case: identity-preserve. Draw ONE anime animation IN-BETWEEN frame exactly halfway between these two keyframes in an orthographic head turn. It must be a NEW angle. Right profile turned away slightly toward back. Face visible only as edge of cheek, outline of nose and tips of long lashes. One ear with one hoop, no part of other ear visible. Back of hood. No shirt or necklace visible. Keep the high bun fully within the frame with a small white margin above. Match scale, appearance, curls, sunglasses, hoodie, pose, framing, colors, crisp anime cel shading of input images exactly. Portrait format 9:16, single head close-up, no other figures or text, no patterns, flat white background.

### 顔の試作D

> Use case: identity-preserve. Draw ONE anime animation IN-BETWEEN frame exactly halfway between these two keyframes in an orthographic head turn. It must be a NEW angle. Almost left profile, a little toward viewer. Only one gold hoop. One eye visible, edge of far lashes, a little bit of tee, a hint of gold chain, one broad curl in front of ear, and the other alongside the nose. Keep the high bun fully within the frame with a small white margin above. Match scale, appearance, curls, sunglasses, hoodie, pose, framing, colors, crisp anime cel shading of input images exactly. Portrait format 9:16, single head close-up, no other figures or text, no patterns, flat white background.

## 見比べるときの注意点

- 横から斜め後ろでは、耳の前の巻き髪、後頭部の髪の房、フープの見える幅が少し変わる。正面から斜めではハートの見える位置にも差がある。
- 靴のひもや厚底の溝、袖のしわ、指先のネイルの石は絵ごとに細部が異なる。横向きの前後で足の重なりが変わる幅は均一ではない。
- 切り替え中の2コマは輪郭が重なる。静止して見比べる場合は `sheet.jpg` と `face_sheet.jpg`、または個別のPNGを使う。

