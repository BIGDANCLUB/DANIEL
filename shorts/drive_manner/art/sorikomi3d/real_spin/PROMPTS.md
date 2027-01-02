# あおる男　リアル版 B案

元絵は [real/b.png](../real/b.png)。内蔵の画像生成ツール（image_gen）で同じ人物を別の方向から描き、画像を切り出して位置合わせした。3Dモデル作成前の目安として使う。

## 画像の見方

- [全身一覧](sheet.jpg) と [顔一覧](face_sheet.jpg) は確認用。形を測るときや色を写すときは、文字のない `body/` と `face/` の PNG を使う。
- ファイル名は回転角。000 は正面、090 は本人の左側面（鼻が画面左）、180 は背面、270 は本人の右側面。180°を超える画像は、左右の形をそろえるため反対側の絵を左右反転した。左右独自の肌の模様や服のしわは含まない。
- [回転動画](real_spin.mp4) は 1080 × 1920、24 fps、無音。前半6秒は全身を45°ごとに18コマ、後半6秒は顔を30°ごとに12コマずつ表示。中間の絵は補間していない。

| 資料 | 配置と目安 |
| --- | --- |
| `body/000.png` 〜 `315.png` | 8枚、704 × 1080 px。中心 x ≈ 352、頭頂 y ≈ 40、サンダルの底 y ≈ 1040。身長設定は175 cm。靴底を含む約1000 px が全高。 |
| `face/000.png` 〜 `330.png` | 12枚、640 × 680 px。頭の中央 x ≈ 320、頭頂 y ≈ 23、目の高さ y ≈ 294。後ろ向きは頭頂と耳で合わせた。 |
| [頭頂](face/top.png)・[あごの下](face/bottom.png) | 鼻は頭頂図では下、あご下図では上。水平の絵とは別に、つむじやあごの裏を見るために使う。 |
| [表情](expressions.png) | 左が正面、右が斜め。上から、片方の口角を上げるうす笑い、どなる、ばかにして大笑い、あせる、汗をかいてだまる、血の気が引いてぼうぜんとする、泣きそうに叫ぶ。 |
| [手](hands.png) | 左から手のひら、手の甲、指さし。 |
| [ジャージ](cloth.png) | 上段は生成りの生地、黒の生地、前ファスナー。下段はそで口、えりと鎖、ひざのたるみ。 |

## 形と色の基準

座標は左上が原点。背景は明るい灰色（#DCDCDC）。元絵で見えない背中は、中央が生成り、肩とわきが黒とした。黒いそでの内側とズボンの外側に生成りの帯が各1本ある。

そりこみは両方の耳の上に平行な2本。投影用の基準は [090°](face/090.png) と [270°](face/270.png)。090°では上の線が約 (225, 218) から (405, 175)、下の線が約 (239, 251) から (415, 213)。長さ約180 px、後ろ上がり約13°、間隔約38 px を目安にする。生成指示の長さと傾きは絵と差があるため、真横の絵を優先する。

正面で抜けたそりこみは反対側の髪を左右反転して合わせた。背面に余分に出た線を取り、斜めの全身は奥の靴底を手前の高さに合わせた。目の高さと四角いあごは正面、腹の出方とあごの奥行きは側面を優先する。

**残るずれ**　角度は生成時の目標で、正確な正投影ではない。斜めでは耳と線の端の距離、えらの幅、ひげの濃さ、えりの開き、わきの切り替え幅、手の高さや靴の向きが少し変わる。頭頂とあご下にも傾きが残る。投影の境目は耳や縫い目を見て合わせ、あご下やしわの影は地の色と分ける。

## 生成指示

下の各指示の画像1はすべて元絵。画像2以降は各見出しの参照順。途中の画像は削除した。共通部分と個別部分を続けて使った。

### 共通

Image 1 is the definitive identity reference b.png. Make a photorealistic costume and likeness reference for the exact same Japanese man in his late thirties. Match his broad square jaw, heavy jowls and slight double chin, short thick neck, tiny hooded monolid eyes, low broad nose, plucked thin brows, patchy gray-black stubble on upper lip, chin and jaw, slightly dull tan skin with pores. Very short round black bristly buzzcut. At BOTH temples exactly TWO narrow parallel shaved tracks cut in the hair above the ear like image 1. From temple rising 23 degrees toward rear, about 4 cm long, 4 mm wide, 10 mm apart center-to-center, ending over ear. Absolutely flat light gray #dcdcdc seamless background without gradient or shadows. Neutral white, exceptionally even omnidirectional diffuse light from all sides, soft relief only. Orthographic ultra-long-lens distant camera, horizontal optical axis, zero tilt, zero perspective convergence. High resolution sharp color photograph. No text, no numbers, no dividers, no inset, no borders, no logos.

### 全身の共通指定

Full length from scalp to black rubber single band open toe slides, including all toes and soles. 175cm, bulky overweight with pronounced protruding potbelly, thick thighs. Worn dingy oatmeal-white and washed charcoal-black tracksuit as image 1. Off-white center torso panels both front AND back, solid black side panels, black raglan shoulders and sleeves with one cream stripe along inside of arm, black knit cuffs. Black stand collar with off-white piping. Front metal zipper open to chest showing white tee & thin silver chain. Baggy black track pants with one cream stripe down outer seam of each leg. Same fixed symmetrical relaxed A-pose throughout: legs straight feet shoulder width apart pointing ahead, BOTH straight arms extended diagonally outward 30 degrees from vertical, wrists straight, fingers loose pointing down, palms toward thighs, visible air between arms and body. Face neutral closed mouth gaze straight ahead relative to torso. Camera and posture fixed. All body parts rotate as a single unit. Same ground and crown level, center in equal cells, small breathing room on all four sides, no overlaps.

### 顔の共通指定

Neutral face, lips together, completely relaxed brow, gaze straight ahead aligned with nose, head level, no chin lift or lean. Near life-size portraits showing entire scalp to base of neck with small headroom, include both ears where visible. His open black standing track collar with cream piping, silver chain and white tee at very bottom. EXACT SAME scale, eye line and head height throughout. Shoulders rotate together with head. No cropped hair.

### 表情の共通指定（共通に追加、画像2は顔の正面と真横）

Image 2 is exact neutral face reference. Expression contact sheet, even rectangular grid, precisely TWO equal columns: LEFT always straight frontal passport angle (make sure there are two matching pairs of shaved lines, one pair on EACH temple), RIGHT always 40 degrees toward screen LEFT like image 1. Each ROW shows the same expression twice. No head tilt. Each cell a tight separate square portrait with complete buzzcut down to base of neck, same scale and centered. Consistent charcoal track collar with cream piping and silver chain. True-to-life acting. No text or margins.

### 全身の正面と背面

Wide landscape 3:2 double photo. Exactly TWO views in one horizontal row. Left half: strict straight front 0°. Right half: strict straight BACK view 180°, back of head and back of jacket, uninterrupted cream center back, no zipper on back.

### 全身の真横（全身の正背面、顔の正面と真横）

Image 2 defines EXACT outfit, body shape, and A pose, image 3 is his head reference.  Tall narrow composition. Only ONE single STRICT LEFT-FACING 90 degree lateral side view. See potbelly in profile. Camera sees his left ear and his left arm coming toward camera, so the far arm is completely hidden and the two feet overlap. The visible sleeve outer side is solid black. One cream stripe down side of pants.

### 全身の斜め前と斜め後ろ（全身の正背面、顔の正面と真横、全身の真横）

Image 2 defines EXACT outfit, body shape, and A pose, image 3 is his head reference.  Make a square 2-photo diptych, full-height. LEFT half: strongly turned 45° three-quarter view toward screen LEFT, also both FEET point diagonally LEFT in space, legs partially overlap in projection, arms project narrower due to foreshortening, see pronounced belly. RIGHT half: 135° three-quarter REAR view turned away to screen LEFT, see both heels and his left side, arms also foreshortened. Each is midway between profile in image 4 and corresponding front/back in image 2. No front-facing feet or front-facing hips in either picture, arms do not move independently.

### 顔の正面と真横

Wide 2:1 horizontal diptych. Exactly TWO photos side by side. Left half: strict frontal symmetrical passport portrait 0°. Right half: EXACT side profile 90° nose pointing screen LEFT, just one eye and one ear visible; show his left temple with two tracks precisely like image 1.

### 顔の30°（顔の正面と真横）

Image 2 is the exact man and the haircut geometry to follow, interpolate camera angles from it. Preserve the two lines at precisely the same height and angle as the profile in image 2.  Two closeups in one horizontal 2:1 diptych, of the intermediate angles between the photos in image 2. LEFT image: slight turn 30 degrees from frontal toward screen LEFT, both eyes clearly visible, both nostrils visible. RIGHT image: turned much further, 60 degrees toward screen LEFT, only a sliver of his far eye visible, nose overlaps far cheek.

### 顔の60°の下絵（顔の正面と真横、30°と横向きの組）

Image 2 is the exact man and the haircut geometry to follow, interpolate camera angles from it. Preserve the two lines at precisely the same height and angle as the profile in image 2.  Make ONE square portrait, a strong three quarter view with nose to screen LEFT. Exactly halfway between the two views of image 3. You must see a tiny sliver of his far eye at the left silhouette with the nose tip protruding past the cheek. We see both mouth corners. We see one whole ear. Not a full profile.

### 顔の60°の修正（下絵、顔の正面と真横）

Image 2 is the edit target. Image 1 is original identity only. Image 3 right side is his full profile. Rotate image 2's entire man just 22 degrees farther to his right (nose toward LEFT edge) to create a NEAR-PROFILE single portrait, between image 2 and the profile from image 3. The nose tip MUST BREAK the silhouette, the bridge of nose hides ALMOST ALL of far eye, near eye visible. Keep image 2's closeup framing, neutral gaze ahead, exact same ear, buzzcut with double shaved lines, exact same nose, eyes, square jowls, stubble, chin, lighting, gray background and clothes. Square single photo.

### 顔の120°と180°（顔の正面と真横）

Image 2 is the exact man and the haircut geometry to follow, interpolate camera angles from it. Preserve the two lines at precisely the same height and angle as the profile in image 2.  Wide panoramic 3:1 row of THREE rear views, each in equal square cell. Rotate starting from left facing profile in image 2, continuing AWAY from the viewer. LEFT cell: 120° i.e. 30 degrees past profile, facing away to screen LEFT, see cheek & ear, NO eyes. MIDDLE cell: 150° almost rear facing, facing away slightly left, most of back of head with left ear in full view. RIGHT cell: 180° straight BACK of head, ears both visible symmetrically, NO shaved lines across the back, they end just above ear on each side!

### 顔の150°（顔の正面と真横、後ろ向き3枚組）

Image 2 is the exact man and the haircut geometry to follow, interpolate camera angles from it. Preserve the two lines at precisely the same height and angle as the profile in image 2.  Make ONE square almost full BACK view, between the middle and right views of image 3. Turn from exact back 27 degrees to viewer's LEFT. His left ear prominent from behind, only a narrow wedge of left cheek visible, back of skull centered, far ear hidden, barely visible two short ends of tracks just at upper left silhouette above ear.

### 上下の下絵（顔の正面と真横、後ろ向き3枚組）

Image 2 defines precise identity, hair, temples and collar. Image 3 defines the crown swirl. Make a landscape horizontal diptych of exactly TWO equal sized vertical-axis head studies side by side. Left: direct overhead looking straight down on the crown, ears symmetric, tip of his nose points to bottom edge. Right: direct worm's-eye from UNDER his chin looking vertically UP the underside of double chin, stubbled jaw, nostrils and ears symmetric, nose toward top of frame. Eyes relaxed mouth closed. Both centered on axis, full skull and neck, a small part of open charcoal collar and silver chain. No other views.

### 上下の修正（上下の下絵）

Image 2 is the edit target. Image 1 defines his likeness. Keep two panels and exact man with his two shaved stripes on both temples. Change camera angles MUCH more extreme to achieve vertical orthographic inspection of the head. LEFT camera directly ABOVE his head, pointing vertically down at top of skull, face pointing toward bottom edge of picture, just the tip of his nose visible beyond forehead, cannot see mouth or eyes. RIGHT camera directly BELOW his head looking vertically up from throat under chin, completely dominated by stubbly underside of the chin and jaw and nostrils, NO visible eyes, no visible forehead. Keep lighting, gray background, scale, crop, closed mouth and same black collar & chain.

### 表情1〜3

Portrait 2:3 layout, EXACTLY THREE ROWS, six heads. TOP pair: very subtle asymmetric closed-lip smirk, raises only his own left mouth corner like first insert of image 1. MIDDLE pair: aggressively yelling, furious deeply furrowed brows, mouth wide open showing teeth like middle insert of image 1. BOTTOM pair: loud mocking belly laugh, squinting shut delighted eyes, cheeks pushed up, big wide laughing mouth showing teeth.

### 表情4〜7

Vertical tall 1:2 layout, EXACTLY FOUR ROWS, eight heads. TOP pair: sudden nervous caught-in-the-act panic, brows up, looking sideways, mouth slightly open, just like last insert of image 1. SECOND pair: anxiously trying to stay silent, lips pressed tight and beads of real sweat trickling down temples, forehead and cheeks. THIRD pair: blank stunned disbelief, suddenly bloodless sickly pale desaturated complexion and pale lips, both eyes wide staring straight ahead and mouth hanging half open. Absolutely no blue shadows or cartoon effects. BOTTOM pair: screaming on verge of tears, brows raised together in middle, glistening tearful eyes with wet lashes and a real tear down cheek, open anguished downturned mouth.

### 手（全身の斜め前と斜め後ろ）

Image 1 defines a man's skin and tracksuit, image 2 shows his hand size. A horizontal photographic anatomy reference triptych, three large close-up color photographs side by side of this same stocky Japanese man's RIGHT HAND in three poses against smooth plain light gray background. LEFT third: open palm facing camera, all five digits pointing up slightly spread, thumb on viewer left. CENTER third: back of open hand, all five slightly spread fingers pointing up showing short fingernails, thumb on viewer right. RIGHT third: side view hand pointing up with index finger fully extended, other three fingers folded into palm and thumb resting over folded fingers. Short stubby fingers, very thick broad meaty palm, slightly sallow tan skin, small creases, natural nails, no rings. Each hand centered in its third, fully visible including fingertips down to short wrist and worn charcoal black rib-knit tracksuit cuff entering from bottom. Equal size and lighting, shadowless soft neutral all-around fill, long lens flat orthographic, high detail for texture projection, no text, no borders or graphics.

### 服（全身の斜め前と斜め後ろ）

Image 1 defines the original costume, image 2 the exact outfit. Photographic textile reference atlas of this man's worn black and oatmeal-white tracksuit. Exactly six macro textile photographs in a clean edge-to-edge contact sheet, 3 columns, 2 rows of equal square photos. Top row left: flat swatch of warm dirty ivory polyester jersey with slight wear and subtle pilling, fills cell. Top middle: same flat swatch of washed charcoal black sports knit filling cell. Top right: close-up of the actual silver jacket zipper slider, teeth, off-white zipper tape and stitching at point where open jacket joins. Bottom left: close-up rib-knit black elastic cuff on wrist and end of off-white sleeve stripe. Bottom middle: open black collar edge with cream piping, silver neck chain and white undershirt. Bottom right: loose black track pants fabric folds sagging at knee beside vertical cream side stripe, slight bend. Match photo exactly. Flat shadowless diffuse studio lighting from all sides. Crisp detailed natural weave. No logos, labels, borders, no text.
