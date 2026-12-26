# 得田さん A案　外見の確認用

基準画は [plain/a.png](../plain/a.png)。前回の[作業記録](../fancy_old/PROMPTS.md)を参考に、内蔵の画像生成ツール image_gen で2Dの設定画を作った。角度は絵を並べるための目安。画面の右向きが90°、真後ろが180°、左向きが270°。

## 見方

| 一覧 | 静止画 | 動画 | 1方向の長さ |
| --- | --- | --- | --- |
| [全身](sheet.jpg) | `body/` 15°刻みで24枚 | [全身3周](tokuda_spin.mp4) 18秒 | 6コマ（0.25秒） |
| [顔](face_sheet.jpg) | `face/` 45°刻みで8枚 | [顔2周](tokuda_face_spin.mp4) 12秒 | 18コマ（0.75秒） |

全身・顔ともに静止画と動画は1080×1920 px。動画は24 fps、H.264、無音。1周144コマで6秒。輪郭が二重に見えないよう、隣同士の絵を重ねずに切り替えた。

- [表情](expressions.png)の上段は左から、ふだんの人のよさそうな顔、図々しい笑い、目が光る悪だくみ。下段は猛烈に入力、大笑いで勝ちほこる、がく然として青ざめる。
- [小物](props.png)は画面左に扇のように広げたレシート、右にスマホと無地の大きなエコバッグ。生成時の指示と左右が入れ替わった。前髪の向きを保つためそのまま採用した。

## 切り分けと調整

表の名前は作業中の組み画像。各方向の完成画は角度を3桁で表したPNGに保存した。番号は左から1〜4、顔は上段左、上段右、下段左、下段右の順。

| 元の絵 | 採用した場所と角度 |
| --- | --- |
| plain/a.png | 左の全身を切り出して0°に使用 |
| row015 | 1〜4を15、30、45、75° |
| row075 | 1〜3を60、90、120° |
| row135 | 2を150°、4を180° |
| rev120 | 2を135°、3を165° |
| row255 | 1〜3を255、270、300° |
| row300 | 1〜4を285、315、330、345° |
| 左右反転 | 255°から105°、165、150、135、120°から順に195、210、225、240° |
| headsA | 0、45、90、135° |
| headsB | 180、225、270、315° |

全身は頭頂と靴底に約90 pxずつ余白をとり、足首の間を中心に合わせた。頭から首元までの高さと体の幅を調整した。顔のアップは髪の上端を約360 pxにそろえた。全身のPNGはすべてRGB各8ビットに統一した。

- 120〜150°は最初の絵で背中や靴の向きに差が出にくかった。後ろ向きの組だけ再生成し、ほお、奥の手、かかとの見える量を比べて選び直した。
- 315°から330°では、奥の目と袖が広く見えるように選んだ。前髪の分け目を基準画に合わせて左向きを描いた。
- 髪のカールや横へのふくらみ、すその波、ズボンのしわ、靴先の見える長さに少し差が残る。15°と345°は顔が正面に近く、150°と165°では上半身の向きが近い。

## 生成時の参照画像

- `015.jpg`、`075.jpg`、`135.jpg` は `../../galmom3d/spin/body/` の該当角度から15°ずつ4枚を横に並べた向きの見本。
- `left.png` は row015 全体を左右反転。`left255.png` は row075 全体を左右反転した右3枚に、row300 の1枚目を加えたもの。
- `fix.jpg` は調整前の120、135、150、165°。順に row135 の1、row075 の4、row135 の2と3。
- `f0.jpg` と `f180.jpg` は全身の調整途中に0°と180°からそれぞれ45°刻みで4枚の胸から上を横に並べたもの。

## 使用したプロンプト

### row015

参照順　plain/a.png、015.jpg

> Use case: identity-preserve. One wide landscape anime turnaround sheet, exactly FOUR separate FULL LENGTH drawings equally spaced in a single horizontal row, same scale from complete hair to soles with slim white margin above and below. Orthographic. Copy the calm kindly closed-mouth smile from top right of image 1. Same relaxed low A stance in every view as image 1, arms down just beside hips, fingers naturally down, feet a little apart. Rotate gaze, head, shoulders, arms, hips AND both shoes together as one rigid unit, no walking. Last image guides ONLY the four angles, completely ignore its subject, proportions and style. Four DISTINCT directions turning progressively to screen RIGHT by even 15 degree increments. First 15° almost frontal slightly right. Second 30° both eyes showing. Third 45° diagonal right three-quarter, far eye narrower, increasing leg overlap. Fourth 60° almost in profile facing right, far arm almost entirely hidden. The ONLY character is Tokuda from image 1, the ordinary short, slightly plump Japanese housewife about 50. STRICTLY match her full figure at the left of reference 1, her head from crown to chin is 1/6 her height. Soft round cheeks and chin, fine smile lines and fine creases beside small brown eyes. Dark chocolate short wavy perm, side part over viewer RIGHT eye in frontal view, large soft S curl descending over viewer LEFT brow, rounded little curls over ears and all across back down to nape, same compact volume. Muted olive green plain round-neck loose tunic, dropped shoulders, long sleeves with narrow matching cuffs, hem fully covers bottom ending level with fingertips. Loose dark cocoa brown full-length pants drape down OVER insteps. Plain low gray slip-on walking shoes with pale beige rubber soles. No accessories, earrings, glasses, moles, decorations or added details. Beautiful clean Japanese TV anime linework and precise subtle cel shading exactly like reference. Neutral soft light, pure white, no ground shadow, no text, labels, borders or logo.

### row075

参照順　plain/a.png、row015.png、075.jpg

> Use case: identity-preserve. One wide landscape anime turnaround sheet, exactly FOUR separate FULL LENGTH drawings equally spaced in a single horizontal row, same scale from complete hair to soles with slim white margin above and below. Orthographic. Copy the calm kindly closed-mouth smile from top right of image 1. Same relaxed low A stance in every view as image 1, arms down just beside hips, fingers naturally down, feet a little apart. Rotate gaze, head, shoulders, arms, hips AND both shoes together as one rigid unit, no walking. Last image guides ONLY the four angles, completely ignore its subject, proportions and style. Image 2 is our previous four drawings for continuity. Start just AFTER its fourth pose. Four distinct angles all towards screen RIGHT. 1: 75° just before profile, a little chest, far toe and sliver of far arm visible. 2: precise 90° right profile, one leg visible, one arm visible, nose and shoes point due right. 3: 105° just past profile, right eye still visible in sliver of face, start to see her back, glimpse of far heel. 4: 120° toward rear, a sliver of cheek and ear visible on right but nose now hidden, near arm visibly to right of center, most of back visible, far heel to left, both shoes angled diagonally right and away. Keep hair SHORT rounded with lots of soft wavy curls covering back of head to nape. Plain seamless back of tunic. The ONLY character is Tokuda from image 1, the ordinary short, slightly plump Japanese housewife about 50. STRICTLY match her full figure at the left of reference 1, her head from crown to chin is 1/6 her height. Soft round cheeks and chin, fine smile lines and fine creases beside small brown eyes. Dark chocolate short wavy perm, side part over viewer RIGHT eye in frontal view, large soft S curl descending over viewer LEFT brow, rounded little curls over ears and all across back down to nape, same compact volume. Muted olive green plain round-neck loose tunic, dropped shoulders, long sleeves with narrow matching cuffs, hem fully covers bottom ending level with fingertips. Loose dark cocoa brown full-length pants drape down OVER insteps. Plain low gray slip-on walking shoes with pale beige rubber soles. No accessories, earrings, glasses, moles, decorations or added details. Beautiful clean Japanese TV anime linework and precise subtle cel shading exactly like reference. Neutral soft light, pure white, no ground shadow, no text, labels, borders or logo.

### row135

参照順　plain/a.png、row015.png、135.jpg

> Use case: identity-preserve. One wide landscape anime turnaround sheet, exactly FOUR separate FULL LENGTH drawings equally spaced in a single horizontal row, same scale from complete hair to soles with slim white margin above and below. Orthographic. Copy the calm kindly closed-mouth smile from top right of image 1. Same relaxed low A stance in every view as image 1, arms down just beside hips, fingers naturally down, feet a little apart. Rotate gaze, head, shoulders, arms, hips AND both shoes together as one rigid unit, no walking. Last image guides ONLY the four angles, completely ignore its subject, proportions and style. Image 2 shows the same woman for strict continuity of size and style. Draw the BACK views, no eyes visible. Make sure there is a very noticeable difference between adjacent poses. First 135° facing diagonally away toward screen RIGHT, rear three quarter, right ear and bit of jaw on viewer right, left arm mostly hidden, right arm crossing hip. Second 150°, rotated only 30 degrees to right from back, sliver of ear, both arms visible, feet less diagonal, toes still visible to right. Third 165° very nearly back but turning 15 degrees right, both hands clearly visible, slight asymmetry. Fourth 180° straight BACK perfectly symmetrical, heels toward viewer. Very important matching the rounded SHORT wavy curls ALL over back of head to nape. Plain seamless back of tunic. The ONLY character is Tokuda from image 1, the ordinary short, slightly plump Japanese housewife about 50. STRICTLY match her full figure at the left of reference 1, her head from crown to chin is 1/6 her height. Soft round cheeks and chin, fine smile lines and fine creases beside small brown eyes. Dark chocolate short wavy perm, side part over viewer RIGHT eye in frontal view, large soft S curl descending over viewer LEFT brow, rounded little curls over ears and all across back down to nape, same compact volume. Muted olive green plain round-neck loose tunic, dropped shoulders, long sleeves with narrow matching cuffs, hem fully covers bottom ending level with fingertips. Loose dark cocoa brown full-length pants drape down OVER insteps. Plain low gray slip-on walking shoes with pale beige rubber soles. No accessories, earrings, glasses, moles, decorations or added details. Beautiful clean Japanese TV anime linework and precise subtle cel shading exactly like reference. Neutral soft light, pure white, no ground shadow, no text, labels, borders or logo.

### row300

参照順　plain/a.png、left.png

> Use case: identity-preserve. Full length anime turnaround sheet. Image 1 exact identity. Image 2 is the sheet to correct. Retain pose, white margins, FULL length, colors, and arrangement of the 4 women in image 2 but FIX THE HAIR PART to match image 1 in all four. The curl falling over forehead goes to the LEFT side of the picture, the side part is at viewer RIGHT, above the near eye. All four facing screen LEFT. Correct head angles to show VERY distinct 15 degree steps. 1st near profile facing left 60° from front, mostly one eye. 2nd at 45° diagonal left show narrow far eye near edge of face, far arm nearly hidden. 3rd only 30° left, both eyes clear, more far arm. 4th nearly frontal but turn head and shoes a little to left, 15° from front. Relaxed gentle smile lips closed like top right reference 1. The ONLY character is Tokuda from image 1, the ordinary short, slightly plump Japanese housewife about 50. STRICTLY match her full figure at the left of reference 1, her head from crown to chin is 1/6 her height. Soft round cheeks and chin, fine smile lines and fine creases beside small brown eyes. Dark chocolate short wavy perm, side part over viewer RIGHT eye in frontal view, large soft S curl descending over viewer LEFT brow, rounded little curls over ears and all across back down to nape, same compact volume. Muted olive green plain round-neck loose tunic, dropped shoulders, long sleeves with narrow matching cuffs, hem fully covers bottom ending level with fingertips. Loose dark cocoa brown full-length pants drape down OVER insteps. Plain low gray slip-on walking shoes with pale beige rubber soles. No accessories, earrings, glasses, moles, decorations or added details. Beautiful clean Japanese TV anime linework and precise subtle cel shading exactly like reference. Neutral soft light, pure white, no ground shadow, no text, labels, borders or logo.

### row255

参照順　plain/a.png、row300.png、left255.png

> Use case: identity-preserve. Image 1 design, image 2 precise hair part and curl shapes for left-facing views. Correct the last image, full length anime character rotation sheet. Keep the size and placement of the FOUR figures and slim white margins. Fix the hair part on all views to match image 2. Fix the angles in the last image to show an even progression facing screen LEFT. First just before profile, 255°, back a little visible but already show outer edge of one smiling eye, and glimpse of nose. Second 270° perfect profile, one arm, one shoe visible. Third 285° very close to profile but turn chest and face 15° toward viewer, one full eye, both feet, far arm hidden. Fourth 300° turn 30 degrees toward viewer from profile, one full eye plus a glimpse of far eye, both shoes, far hand just visible on left edge of tunic. Rotate entire head and body and feet as one. Every face has same kind closed-lip smile. The ONLY character is Tokuda from image 1, the ordinary short, slightly plump Japanese housewife about 50. STRICTLY match her full figure at the left of reference 1, her head from crown to chin is 1/6 her height. Soft round cheeks and chin, fine smile lines and fine creases beside small brown eyes. Dark chocolate short wavy perm, side part over viewer RIGHT eye in frontal view, large soft S curl descending over viewer LEFT brow, rounded little curls over ears and all across back down to nape, same compact volume. Muted olive green plain round-neck loose tunic, dropped shoulders, long sleeves with narrow matching cuffs, hem fully covers bottom ending level with fingertips. Loose dark cocoa brown full-length pants drape down OVER insteps. Plain low gray slip-on walking shoes with pale beige rubber soles. No accessories, earrings, glasses, moles, decorations or added details. Beautiful clean Japanese TV anime linework and precise subtle cel shading exactly like reference. Neutral soft light, pure white, no ground shadow, no text, labels, borders or logo.

### rev120

参照順　fix.jpg、plain/a.png

> Use case: identity-preserve. Please correct the poses of the four rear views in the first image, preserving this exact four full body character sheet on white, margin above and below. The first two views are too similar and the shoes are not turning. Make them clearly different with uniform progression as she turns away from camera. Keep the fourth near straight back. Image 2 is her face and clothing reference ONLY. 
> 1. Make the LEFTMOST figure turn MORE to screen RIGHT, nearly profile but from a little behind, 120°, far arm entirely hidden, near hand overlapping the tunic closer to the middle, more of her right cheek and the edge of eyelashes visible. Far leg half hidden behind near leg, only 1/3 of far heel visible. 
> 2. Second figure rear three-quarter 135°, facing diagonally away to the RIGHT. Sliver of ear and cheek showing, sliver of far hand peeking out. Both heels visible and both toes point away diagonally right.
> 3. Third figure 150°, 30 degrees right of full back, both hands visible. Tiny bit of ear, no face. Rotate BOTH shoes with her body so we see mainly the heels, a little more of the right edge of each shoe.
> 4. Last figure almost straight back, 165°, no face or ear, turn shoes away from us, ONLY heels visible.
> Keep height, lighting and colors, round short curly hair right down to nape, plump proportions, casual clothes, length of tunic level with fingertips and dark pants touching gray shoes unchanged. No lettering, accessories, lines between figures or shadows on ground.

### headsA

参照順　plain/a.png、f0.jpg

> Use case: identity-preserve. Japanese TV anime production turnaround sheet of Tokuda's FACE. Tall portrait canvas, 2 columns by 2 rows seamless grid of exactly FOUR equally sized rectangular portraits, centered in each panel. Entire hair to upper chest. PURE WHITE background. No borders, no labels, no lettering. First reference top right portrait is the exact face, hair, colors, linework and expression. Second reference shows the 4 desired angles, in order, rearrange into 2x2. Rotate whole head, gaze and shoulders together. Detailed crisp line art with smooth sophisticated cel shading and warm complexion, subtle laugh lines, thin smile creases by small brown eyes, mature round cheeks, pink lips closed in a friendly little smile. Japanese woman age 50 with soft round shoulders, slightly plump. Short chocolate brown soft curly perm all around to nape of neck. Hair part above viewer right eye from front with large S wave over viewer left brow as in reference 1. Plain muted olive green round crew neck tunic. No moles, glasses, accessories, jewelry or props. Keep each head same size, including complete hair with white margins, hair width 78 percent of panel width, shoulders extend all the way to bottom edge. Top left EXACT FRONT as in first reference upper right. Top right 45° three quarter towards screen RIGHT. Bottom left exactly profile 90° facing screen RIGHT. Bottom right rear 3/4 facing away to RIGHT at 135°, sliver of cheek and ear, no eye. Preserve hair curl across near temple.

### headsB

参照順　plain/a.png、f180.jpg

> Use case: identity-preserve. Japanese TV anime production turnaround sheet of Tokuda's FACE. Tall portrait canvas, 2 columns by 2 rows seamless grid of exactly FOUR equally sized rectangular portraits, centered in each panel. Entire hair to upper chest. PURE WHITE background. No borders, no labels, no lettering. First reference top right portrait is the exact face, hair, colors, linework and expression. Second reference shows the 4 desired angles, in order, rearrange into 2x2. Rotate whole head, gaze and shoulders together. Detailed crisp line art with smooth sophisticated cel shading and warm complexion, subtle laugh lines, thin smile creases by small brown eyes, mature round cheeks, pink lips closed in a friendly little smile. Japanese woman age 50 with soft round shoulders, slightly plump. Short chocolate brown soft curly perm all around to nape of neck. Hair part above viewer right eye from front with large S wave over viewer left brow as in reference 1. Plain muted olive green round crew neck tunic. No moles, glasses, accessories, jewelry or props. Keep each head same size, including complete hair with white margins, hair width 78 percent of panel width, shoulders extend all the way to bottom edge. Top left EXACT straight BACK, back of rounded soft curly hair and back of neck above high back neckline of tunic. Top right rear three quarter facing away toward screen LEFT 225° only sliver of cheek and ear visible, no eye. Bottom left perfect 270° profile facing screen LEFT. Bottom right front three quarter 315° nose points diagonally LEFT both eyes visible. Hair part above NEAR eye, large curl on FAR side of forehead.

### expressions

参照順　plain/a.png

> Use case: identity-preserve. LANDSCAPE Japanese TV anime acting sheet on white with precisely SIX distinct head and chest views, in 3 columns by 2 rows of equal size. Center complete hair silhouette of each head with slim white margins. The ONLY character is Tokuda from image 1, the ordinary short, slightly plump Japanese housewife about 50. STRICTLY match her full figure at the left of reference 1, her head from crown to chin is 1/6 her height. Soft round cheeks and chin, fine smile lines and fine creases beside small brown eyes. Dark chocolate short wavy perm, side part over viewer RIGHT eye in frontal view, large soft S curl descending over viewer LEFT brow, rounded little curls over ears and all across back down to nape, same compact volume. Muted olive green plain round-neck loose tunic, dropped shoulders, long sleeves with narrow matching cuffs, hem fully covers bottom ending level with fingertips. Loose dark cocoa brown full-length pants drape down OVER insteps. Plain low gray slip-on walking shoes with pale beige rubber soles. No accessories, earrings, glasses, moles, decorations or added details. Beautiful clean Japanese TV anime linework and precise subtle cel shading exactly like reference. Neutral soft light, pure white, no ground shadow, no text, labels, borders or logo. Same hair, age, round features and neckline across all 6. Really funny, varied and highly legible acting.
> Top left exactly copy the friendly ordinary gentle closed smile at top right of reference. Top middle copy the brazen tilted head smug toothy grin with one arched eyebrow at bottom right of reference. Top right scheming, chin down, sly tight lopsided grin, upper face in shadow, brilliant sharp golden glint of light flashing from her eyes.
> Bottom left furiously TYPING on a plain dark charcoal smartphone with BOTH THUMBS, phone back with two tiny lenses toward viewer. Glaring DOWN at the screen with furrowed brows, clenched teeth, little speed strokes by thumbs. Bottom middle triumphant victory, head thrown back in huge open-mouthed joyous laughter, eyes shut, clenched fist raised. Bottom right aghast and devastated, blue pale face, vertical anime dread shading, tiny pupils in wide eyes, cold sweat and jaw dropped in silent horror. No writing.

### props

参照順　plain/a.png

> Use case: identity-preserve. Portrait Japanese anime character sheet, ONE single full body drawing of Tokuda from reference, entire head to both soles. The ONLY character is Tokuda from image 1, the ordinary short, slightly plump Japanese housewife about 50. STRICTLY match her full figure at the left of reference 1, her head from crown to chin is 1/6 her height. Soft round cheeks and chin, fine smile lines and fine creases beside small brown eyes. Dark chocolate short wavy perm, side part over viewer RIGHT eye in frontal view, large soft S curl descending over viewer LEFT brow, rounded little curls over ears and all across back down to nape, same compact volume. Muted olive green plain round-neck loose tunic, dropped shoulders, long sleeves with narrow matching cuffs, hem fully covers bottom ending level with fingertips. Loose dark cocoa brown full-length pants drape down OVER insteps. Plain low gray slip-on walking shoes with pale beige rubber soles. No accessories, earrings, glasses, moles, decorations or added details. Beautiful clean Japanese TV anime linework and precise subtle cel shading exactly like reference. Neutral soft light, pure white, no ground shadow, no text, labels, borders or logo. Keep same stout short proportions as reference. Change pose to show off her shopping equipment. Cheeky triumphant knowing grin like bottom right of reference, facing us. At shoulder height in the hand on viewer RIGHT she holds up five long white supermarket receipts splayed apart like a folding fan. Each slip has tiny light grey short horizontal rules in irregular blocks suggesting print, NO legible writing or digits. With other hand on viewer LEFT she holds one plain charcoal smartphone upright with back and two camera lenses toward us. A big soft plain unbleached canvas reusable shopping bag hangs by two long fabric handles from the crook of her bent phone arm. Large unprinted empty bag surface beside hip, fabric folds and stitched seams only. Clear separation of face, phone, receipts, and tote. Excellent hand anatomy.
