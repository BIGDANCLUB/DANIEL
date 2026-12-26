# 得田さん（仮名）　外見の確認用

組み込みの画像生成ツール image_gen を使用。

## 見方

正面を0°として、画面の右向きが90°、背中が180°、左向きが270°。ほくろは正面から見て口の左下（本人の右側）。角度は作画の目安で、どの絵も2Dのイラスト。

- `body/` に15°刻みの全身24枚、`face/` に45°刻みの顔8枚を保存した。各画像は1080×1920 px。全身は頭頂と靴底に約90 pxずつ余白をとり、足首を基準に左右の位置をそろえた。
- 動画はどちらも24 fps、H.264、無音。全身は4コマ静止し、次の絵を25%、75%の順で重ねる。顔は14コマ静止し、12.5%、37.5%、62.5%、87.5%と重ねる。最後も正面へつなげて1周6秒。全身は3周、顔は2周。
- `expressions.png` の上段は左から、すまし顔、イヤミな笑い、悪だくみ。下段は猛烈に入力、勝ちほこる、がく然として青ざめる。バッグは `props.png` のみ。レシートの印刷は短い線で表した。

## 参照と切り分け

水無瀬、金森、キララの絵を見て絵柄を確認した。以下の row、angle、pick、heads、fa、fb は作業中に使ったシートの名前。完成した各方向の画像は角度を3桁で表したファイル名で保存した。

| 生成時の名前 | 採用した角度（左から順） | 角度の見本 |
| --- | --- | --- |
| design | 0° | 正面の基準画 |
| row015 | 15、30、45、60° | angle015 |
| row075 | 75、90、105、120° | angle075 |
| row135 | 135、150、165、180° | angle135 |
| row195 | 195、210、225、240° | angle195 |
| row255 | 255、270、300°（4枚目は不使用） | angle255 |
| row315 | 285、315、330、345° | pick |
| headsa | 0、45、90、135°（上段から順に） | fa |
| headsb | 180、225、270、315°（上段から順に） | fb |

angle は `../../galmom3d/spin/body/` の該当角度から15°ずつ4枚を横に並べたもの。pick は得田さんの75、45、30、15°をそれぞれ左右反転して並べたもの。fa と fb は上の表にある角度の得田さんの全身画から上半身を切り出した。

## 一覧を見て調整した点

- 右向きで薄くなったほくろを正面の絵から補い、330°と345°では反対側に出たほくろを直した。
- 195°の靴が真後ろを向いていたため、スカートの下に165°の脚と靴を左右反転して合わせた。
- 左向きから正面に戻る4枚で、首から上の高さを周囲に合わせた。
- 120〜150°と315〜330°は隣同士の向きが近い。髪のカールや前髪のふくらみ、めがねのチェーンの垂れ方、真珠の見える量には少し差が残る。

## design

> Use case: stylized-concept. Single portrait-format, full-height, straight-on orthographic FRONT character design key drawing. One ORIGINAL fictional Japanese housewife Tokuda, 45, an impeccably mannered, smug bargain hunter. Japanese TV anime production art, confident precise dark fine outlines with thicker silhouettes, tidy two-step cel shadows, delicate highlights. Like a well-drawn recurring comedic rival in a contemporary adult anime. Mature and attractive, slightly long oval face with natural laugh lines, thin high arched brows, narrow upswept knowing dark eyes peering through delicate upturned GOLD cat-eye prescription glasses with clear lenses. A fine visible gold eyeglass chain looping down both sides. Thin dusty rose lipstick, lips closed, just the corners raised in a condescending prim little smirk. One distinct tiny black beauty mark just below the corner of her mouth on the VIEWER'S LEFT. Voluminous tidy dark chocolate brown salon-set bob, big rounded waves curled inwards below chin, side swept fringe. Small round white pearl stud earrings, short single strand of pearls.
> Plain pale lavender V-neck knit cardigan, long sleeves, ribbed edges, only ONE round pearl button at waist fastening it, parting below, white blouse with neat small pointed collar tucked into a plain warm beige fitted straight pencil skirt ending just below the knees, bare lower legs and matching simple closed-toe beige low-heeled pumps. Realistic adult proportions about seven heads tall, average healthy build, standing straight symmetrical relaxed low A pose, empty hands a little apart from thighs, fingers naturally extended down, feet slightly apart, both feet and gaze straight forward. From complete crown to soles with narrow clear margins. Even studio light, solid PURE WHITE background, no floor or shadows. No other views, no props, no bag, no type, logos, prints, watermark, brand or likeness.

## row015

参照順　design.png、angle015.jpg

> Use case: identity-preserve. Draw a LANDSCAPE Japanese anime model sheet of FOUR closely spaced but separate FULL BODY drawings of the brunette Tokuda in image 1, in one horizontal row, orthographic, no perspective. Last image is a guide ONLY to the four rotation angles, ignore that other person's design entirely. Rotate head, gaze, shoulders, arms, hips AND shoes as a unit by small even increments. No walking. Exactly these four distinct angles left to right: 15° almost front very slightly toward screen RIGHT, 30° facing partly right, 45° facing diagonally right, 60° approaching right profile. Tiny mole just below the mouth on her anatomical right cheek (visible near side).
> Keep EXACT proportions and scale of image 1 (head with voluminous dark brown inward curled bob one sixth of height), identical slightly smug mature face, side swept hair, thin gold cat-eye glasses with hanging gold chain, pearls, plain pastel lavender cardigan with one single pearl button at waist, white collared blouse, fitted warm beige pencil skirt covering the knees, low beige pumps. Same relaxed stance, arms hanging a little away from body, empty hands, feet slightly apart. Same crisp outlines, soft cel shading, colors and lighting. Clean pure white background, absolutely no ground shadow, no lines between figures, no lettering or markings. Large detailed figures, same height, top of hair to entire shoes fully visible with a sliver of white space above and below.

## row075

参照順　design.png、row015.png、angle075.jpg

> Use case: identity-preserve. Draw a LANDSCAPE Japanese anime model sheet of FOUR closely spaced but separate FULL BODY drawings of the brunette Tokuda in image 1, in one horizontal row, orthographic, no perspective. Last image is a guide ONLY to the four rotation angles, ignore that other person's design entirely. Middle image is the previous set of Tokuda drawings for strict continuity. Rotate head, gaze, shoulders, arms, hips AND shoes as a unit by small even increments. No walking. Exactly these four distinct angles left to right: All face screen RIGHT. 75° nearly in profile, a sliver of far shoulder and blouse visible. 90° exact right-facing profile, just one arm and one leg visible. Then 105° slightly past profile, glimpse of back. Then 120° oblique rear facing right, more of back visible. Keep tiny black mole below corner of lip on near cheek wherever visible. Plain back of cardigan and simple center back seam with short closed kick pleat in skirt.
> Keep EXACT proportions and scale of image 1 (head with voluminous dark brown inward curled bob one sixth of height), identical slightly smug mature face, side swept hair, thin gold cat-eye glasses with hanging gold chain, pearls, plain pastel lavender cardigan with one single pearl button at waist, white collared blouse, fitted warm beige pencil skirt covering the knees, low beige pumps. Same relaxed stance, arms hanging a little away from body, empty hands, feet slightly apart. Same crisp outlines, soft cel shading, colors and lighting. Clean pure white background, absolutely no ground shadow, no lines between figures, no lettering or markings. Large detailed figures, same height, top of hair to entire shoes fully visible with a sliver of white space above and below.

## row135

参照順　design.png、row075.png、angle135.jpg

> Use case: identity-preserve. Draw a LANDSCAPE Japanese anime model sheet of FOUR closely spaced but separate FULL BODY drawings of the brunette Tokuda in image 1, in one horizontal row, orthographic, no perspective. Last image is a guide ONLY to the four rotation angles, ignore that other person's design entirely. Middle image is the previous set of Tokuda drawings for strict continuity. Rotate head, gaze, shoulders, arms, hips AND shoes as a unit by small even increments. No walking. Exactly these four distinct angles left to right: All are BACK views, turning from right to straight back. 135° rear three-quarter facing away toward screen RIGHT, one ear just visible. 150° rear turned a little right. 165° almost directly back, slight turn to the right. 180° perfectly symmetrical straight BACK, heels toward us. No face. Preserve previous drawing 4 back hair curls, white collar above plain cardigan back, warm beige skirt with one center back seam and a small closed vent at hem.
> Keep EXACT proportions and scale of image 1 (head with voluminous dark brown inward curled bob one sixth of height), identical slightly smug mature face, side swept hair, thin gold cat-eye glasses with hanging gold chain, pearls, plain pastel lavender cardigan with one single pearl button at waist, white collared blouse, fitted warm beige pencil skirt covering the knees, low beige pumps. Same relaxed stance, arms hanging a little away from body, empty hands, feet slightly apart. Same crisp outlines, soft cel shading, colors and lighting. Clean pure white background, absolutely no ground shadow, no lines between figures, no lettering or markings. Large detailed figures, same height, top of hair to entire shoes fully visible with a sliver of white space above and below.

## row195

参照順　design.png、row135.png、angle195.jpg

> Use case: identity-preserve. Draw a LANDSCAPE Japanese anime model sheet of FOUR closely spaced but separate FULL BODY drawings of the brunette Tokuda in image 1, in one horizontal row, orthographic, no perspective. Last image is a guide ONLY to the four rotation angles, ignore that other person's design entirely. Middle image is the previous set of Tokuda drawings for strict continuity. Rotate head, gaze, shoulders, arms, hips AND shoes as a unit by small even increments. No walking. Exactly these four distinct angles left to right: NEW direction, back turning toward screen LEFT. 195° almost directly back but angled 15 degrees LEFT, 210° rear turned 30° to LEFT, 225° back three-quarter facing away to LEFT, 240° back oblique approaching left profile showing a little cheek, edge of gold glasses and chain on left. Anatomical LEFT cheek has NO mole. Match back hair curls, white collar above plain cardigan back, beige skirt with center rear seam and small vent, and heels.
> Keep EXACT proportions and scale of image 1 (head with voluminous dark brown inward curled bob one sixth of height), identical slightly smug mature face, side swept hair, thin gold cat-eye glasses with hanging gold chain, pearls, plain pastel lavender cardigan with one single pearl button at waist, white collared blouse, fitted warm beige pencil skirt covering the knees, low beige pumps. Same relaxed stance, arms hanging a little away from body, empty hands, feet slightly apart. Same crisp outlines, soft cel shading, colors and lighting. Clean pure white background, absolutely no ground shadow, no lines between figures, no lettering or markings. Large detailed figures, same height, top of hair to entire shoes fully visible with a sliver of white space above and below.

## row255

参照順　design.png、row195.png、angle255.jpg

> Use case: identity-preserve. Draw a LANDSCAPE Japanese anime model sheet of FOUR closely spaced but separate FULL BODY drawings of the brunette Tokuda in image 1, in one horizontal row, orthographic, no perspective. Last image is a guide ONLY to the four rotation angles, ignore that other person's design entirely. Middle image is the previous set of Tokuda drawings for strict continuity. Rotate head, gaze, shoulders, arms, hips AND shoes as a unit by small even increments. No walking. Exactly these four distinct angles left to right: All face screen LEFT. 255° back slightly visible, nearly left profile, 270° strict exact side profile nose and both shoes pointing LEFT one arm visible, 285° slightly toward front from left profile with one button peeking out, 300° three-quarter toward left, more chest and white blouse visible, both arms appearing, knees together in projection. NO mole on this side of face. Fringe sweeps away from us on far side. No extra buttons.
> Keep EXACT proportions and scale of image 1 (head with voluminous dark brown inward curled bob one sixth of height), identical slightly smug mature face, side swept hair, thin gold cat-eye glasses with hanging gold chain, pearls, plain pastel lavender cardigan with one single pearl button at waist, white collared blouse, fitted warm beige pencil skirt covering the knees, low beige pumps. Same relaxed stance, arms hanging a little away from body, empty hands, feet slightly apart. Same crisp outlines, soft cel shading, colors and lighting. Clean pure white background, absolutely no ground shadow, no lines between figures, no lettering or markings. Large detailed figures, same height, top of hair to entire shoes fully visible with a sliver of white space above and below.

## row315

参照順　design.png、row255.png、pick.jpg

> Use case: identity-preserve. Four full body character rotations in ONE horizontal row on white. First image design is the precise identity, second is the previous frames, third is the four desired angles in order. Draw her matching poses in third image but FIX her hair part and beauty mark to match first image. All face towards screen LEFT. First is very nearly a profile facing LEFT, just 15° from profile (285°), far arm mostly hidden. Second 45° to left from front (315°), third 30° left from front (330°), fourth almost frontal facing slightly to left (345°). Hair part above viewer RIGHT eye, voluminous fringe sweeps across forehead to viewer LEFT. A tiny black beauty mark just below mouth on the viewer LEFT only, hidden in profile. Keep EXACT proportions, same subtle closed smug smile, gold cat eye glasses with fine hanging gold chain, pearls, plain pastel lavender cardigan one single pearl button at waist, white collared blouse, fitted warm beige pencil skirt covering the knees, low beige pumps. Same relaxed stance, arms hanging a little away from body, empty hands, feet slightly apart. Clean anime cel art, same lighting. Entire figures with slim margins above hair and below shoes. Absolutely no shadows on white ground, no lettering or symbols.

## headsa

参照順　design.png、fa.jpg

> Use case: identity-preserve. Turnaround sheet of Tokuda's FACE. PORTRAIT 2:3 canvas as a seamless 2 columns by 2 rows grid of four equal rectangular close-ups on pure white, NO text, NO borders. Exactly four anime head and chest portraits zoomed in on the same 45-year-old brunette woman from image 1. Last image shows desired angles in order, rearrange into 2 by 2. Top left straight FRONT, top right 45° three-quarter facing screen RIGHT, bottom left 90° perfect profile facing screen RIGHT, bottom right 135° back three-quarter facing away to the right with edge of glasses showing. Include a clear tiny black beauty mark below corner of mouth on anatomical right cheek (viewer LEFT for front view, near cheek in right-facing views) on first 3 portraits.
> Each head including all hair centered in its panel, full hair silhouette takes up about 80 percent of each panel WIDTH. Same size heads aligned at hairline. Slim white margin above hair, neckline and shoulders extend to bottom edge of each panel. Rotate whole head gaze and shoulders together. Preserve side swept glossy dark brown curled bob, perky fine gold cat eye glasses with fine dangling linked gold chain, pearl studs, short pearl necklace, white pointed blouse collar, pale lavender cardigan. Thin arched brows, narrow haughty eyes, faint laugh lines, prim closed rose-lip smirk. Exquisite sharp precise line art, smooth cel shading with same color palette, studio lighting. No props or decorations.

## headsb

参照順　design.png、headsa.png、fb.jpg

> Use case: identity-preserve. Turnaround sheet of Tokuda's FACE. PORTRAIT 2:3 canvas as a seamless 2 columns by 2 rows grid of four equal rectangular close-ups on pure white, NO text, NO borders. Exactly four anime head and chest portraits zoomed in on the same 45-year-old brunette woman from image 1. Last image shows desired angles in order, rearrange into 2 by 2. Middle image shows first four views to match in style, identity and scale. Draw NEW angles exactly as shown in final image: Top left straight BACK of head, top right 225° rear three quarter facing away toward screen LEFT with edge of glasses visible, bottom left 270° perfect profile facing screen LEFT, bottom right 315° three-quarter front facing screen LEFT. NO dots or moles on near cheek, the beauty mark is on far side.
> Each head including all hair centered in its panel, full hair silhouette takes up about 80 percent of each panel WIDTH. Same size heads aligned at hairline. Slim white margin above hair, neckline and shoulders extend to bottom edge of each panel. Rotate whole head gaze and shoulders together. Preserve side swept glossy dark brown curled bob, perky fine gold cat eye glasses with fine dangling linked gold chain, pearl studs, short pearl necklace, white pointed blouse collar, pale lavender cardigan. Thin arched brows, narrow haughty eyes, faint laugh lines, prim closed rose-lip smirk. Exquisite sharp precise line art, smooth cel shading with same color palette, studio lighting. No props or decorations.

## expressions

参照順　headsa.png、design.png

> Use case: identity-preserve. A LANDSCAPE Japanese TV anime expression sheet. EXACTLY six distinct expressive bust drawings of the SAME 45-year-old Japanese woman Tokuda as the reference, arranged precisely 3 columns x 2 rows, on pure white. No letters, borders, labels, logos or symbols. Keep her exact identity, age, sharp narrow eyes, high thin brows, mature laugh lines and rose lipstick, single tiny black mole just under the VIEWER'S LEFT corner of her lips in ALL six drawings. Same swept curled dark brown bob, gold cat eye glasses with visible thin hanging chains, pearls, white collared blouse, pale lavender cardigan. Same crisp beautiful linework, sharp cel shading. Show entire hair in each panel. Make the acting hilarious, strong readable silhouettes and very DIFFERENT expressions.
> Top left: her standard prim, composed, slightly smug CLOSED lip smile looking straight ahead. Top center: sarcastic fake sugary laugh, head tilted a little to the right, mocking half-lidded eyes and one brow raised, mouth open in an insincere smile with fingertips politely covering part of it. Top right: a devious plot just struck her, chin lowered, sly tight asymmetric grin, upper face in deep shadow, brilliant gold glint flashes out of her eyes across the glasses.
> Bottom left: furiously TYPING with both thumbs on one plain dark smartphone at chest height, glaring DOWN at it, clenched teeth, brows furrowed, speed lines by thumbs, back of the phone to us. Bottom center: triumphant victory, throws head back with eyes shut, huge proud open laughing mouth and a clenched fist raised. Bottom right: instantly devastated by terrible news, AGHAST, blue pale face with vertical anime dread shading, eyes wide with tiny pupils, beads of cold sweat, jaw dropped in silent horror. No writing.

## props

参照順　design.png、expressions.png

> Use case: identity-preserve. Portrait anime full body character art on pure white. One drawing of the exact same 45-year-old Japanese woman Tokuda from reference 1, head to toe. Change ONLY her pose to show off her shopping equipment with a very self-satisfied, politely condescending smirk. Nose pointing just slightly toward screen RIGHT, looking over her gold glasses at the viewer, chin up. She holds up a neat fan of five separate long, narrow, white supermarket receipts splayed out like a folding fan in the hand on viewer RIGHT at shoulder height. Each slip has a tiny serrated cut top and only faint GREY SHORT horizontal rules in irregular blocks suggesting print. NO letters or numbers, no legible writing. In her other hand on viewer LEFT, she holds a single dark charcoal smartphone vertically, back with two tiny lenses toward us like in the expression sheet. A big soft plain natural unbleached ecru canvas shopping tote hangs from the crook of this bent phone arm by its two long fabric handles, bag beside her hip, large empty unprinted canvas surface, stitched seams and folds. Keep the elegant bob and hair part, delicate gold glasses chains, pearls, small dark mole below the lip on viewer LEFT like image 1, exactly one pearl button at waist fastening pale lavender cardigan over white blouse, knee covering beige pencil skirt and low nude pumps. Same clean Japanese anime line work and studio cel shading. Excellent hand anatomy. Keep the three props and face very readable with clear separation. Pure white background, no ground shadows, no text, graphics, patterns, brands, or watermark.
