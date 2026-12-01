# 第1話 絵のプロンプト（Imagegen 用）

## 作り方

1. まず下の「人物の基準の絵」を5人ぶん作ってください（1人1枚、全身・正面＋横向き）。
2. 各場面は、その基準の絵を参照画像として添えて、プロンプトを入れてください（同じ顔・服にそろえるため）。
3. 大きさは横長 16:9（1920×1080 か、それより大きく）。文字や吹き出しは入れない（こちらで入れます）。
4. できた絵は、ファイル名を **場面ID.png**（例：`A02_kakeibo_freeze.png`）にして `shorts/rogo/ep01/images/` に入れるか、このチャットに添付してください。
5. 右上は字幕の枠が入るので、空や壁など、ごちゃごちゃしない背景にしてもらえると助かります（プロンプトに入れてあります）。

## 共通の画風（すべてのプロンプトの最後に入っています）

```
Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

## 人物の基準の絵（最初に作る）

### CHAR_MAKOTO：宮田誠（66）主人公

```
Character reference sheet, full body front view and side view on a plain white background. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### CHAR_NORIKO：宮田典子（63）妻

```
Character reference sheet, full body front view and side view on a plain white background. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### CHAR_GENZO：大塚源蔵（84）となりの農家

```
Character reference sheet, full body front view and side view on a plain white background. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### CHAR_TOME：大塚トメ（81）源蔵の妻

```
Character reference sheet, full body front view and side view on a plain white background. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### CHAR_KOBAYASHI：小林（28）役場の移住係

```
Character reference sheet, full body front view and side view on a plain white background. KOBAYASHI: young Japanese woman aged 28, short black bob, navy blazer with a town-hall name badge, holding a clipboard. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

## 場面の絵（76枚）

### 1. A01_village_winter：早春の山あいの集落（遠景）

```
Wide establishing shot of a small mountain village in early March, patches of melting snow on terraced rice paddies, a few old farmhouses, misty forested mountains, quiet morning. No people.  Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 2. A02_kakeibo_freeze：夜の台所で家計簿を両手に固まる誠

参照する人物：宮田誠

```
Night. MAKOTO stands in THE KITCHEN holding an open household account notebook with both hands, frozen, eyes wide in shock. NORIKO is not in the picture. Medium shot, MAKOTO center-left. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. THE KITCHEN: old farmhouse kitchen with thick dark wooden beams, an earthen doma floor area, a small wooden dining table with two chairs, a modern white refrigerator, a window over the sink looking out at the mountains, a hanging pendant lamp. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 3. A03_kakeibo_closeup：誠の顔のアップ（家計簿を持って呆然）

参照する人物：宮田誠

```
Close-up of MAKOTO's shocked face, glasses slightly askew, holding the notebook in the lower part of the frame, THE KITCHEN behind, night. Face center-left. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. THE KITCHEN: old farmhouse kitchen with thick dark wooden beams, an earthen doma floor area, a small wooden dining table with two chairs, a modern white refrigerator, a window over the sink looking out at the mountains, a hanging pendant lamp. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 4. A04_flyer：不動産の物件チラシのアップ（大きく「850万円」、ほかの文字は読めなくてよい）

```
Top-down close-up of a Japanese real-estate flyer on a wooden table: a large photo of an old farmhouse with a vegetable field, a big bold red price "850万円" in a yellow starburst (exactly these characters: 8, 5, 0, 万, 円 — no other digits), and tiny small print at the bottom as unreadable gray lines. A pencil and calculator beside it. The only readable text in the whole image is 850万円.  Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No other text, no speech bubbles, no captions, no watermark.
```

### 5. A05_wife_smiles：家計簿を見る誠と、となりで笑う典子（手に古い紙）

参照する人物：宮田誠、宮田典子

```
Night in THE KITCHEN. MAKOTO (left) stares at the notebook in shock; NORIKO (right) stands beside him smiling softly, holding a folded old sheet of paper with pencil writing. Medium shot of both. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. THE KITCHEN: old farmhouse kitchen with thick dark wooden beams, an earthen doma floor area, a small wooden dining table with two chairs, a modern white refrigerator, a window over the sink looking out at the mountains, a hanging pendant lamp. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 6. A06_wife_closeup：典子のアップ（やさしい笑顔、手に暦）

参照する人物：宮田典子

```
Close-up of NORIKO smiling gently at her husband (off-screen left), holding the folded pencil-written sheet near her chest, warm lamp light, THE KITCHEN at night. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. THE KITCHEN: old farmhouse kitchen with thick dark wooden beams, an earthen doma floor area, a small wooden dining table with two chairs, a modern white refrigerator, a window over the sink looking out at the mountains, a hanging pendant lamp. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 7. B01_factory：工場の検査室でノギスを使う誠（作業着）

参照する人物：宮田誠

```
Flashback: MAKOTO (younger-looking, around 60, same glasses) in a light-blue factory uniform and cap, measuring a small metal auto part with a vernier caliper at an inspection bench, bright fluorescent light, other workers blurred in the back. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 8. B01b_farewell：退職の日、花束とノギスを渡される誠と後輩たち

参照する人物：宮田誠

```
MAKOTO's last day at the factory: he holds a bouquet of flowers and a new caliper in a box, three young coworkers in light-blue uniforms clapping around him in front of the factory gate at dusk. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 9. B02_balcony_tomato：団地のベランダでミニトマト1株を見つめる誠

参照する人物：宮田誠

```
MAKOTO in casual clothes on the narrow balcony of an old 4th-floor apartment block, crouching to look at a single cherry tomato plant in a small planter, laundry poles, other apartment blocks behind, evening. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 10. B03_kyushoku：給食センターで大鍋をかき回す典子

参照する人物：宮田典子

```
Flashback: NORIKO (around 58) in a white school-lunch-center uniform, cap and mask pulled down, stirring a huge steel pot of miso soup with a big paddle, steam rising, industrial kitchen. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 11. B04_danchi_tablet：団地の居間で物件写真を見せる誠と、みかんを持つ典子

参照する人物：宮田誠、宮田典子

```
Small apartment living room with a low table: MAKOTO (left) eagerly shows a tablet with a photo of an old farmhouse; NORIKO (right) sits holding a mandarin orange, unconvinced but amused. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 12. B05_viewing_spring：5月、桜と菜の花の中の古民家を見学する2人と小林さん

参照する人物：宮田誠、宮田典子、小林

```
Bright May day: THE HOUSE with cherry blossoms and yellow rapeseed flowers in the field. KOBAYASHI (left) guides MAKOTO and NORIKO (center) toward the house. Wide shot. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. KOBAYASHI: young Japanese woman aged 28, short black bob, navy blazer with a town-hall name badge, holding a clipboard. THE HOUSE: an old two-story Japanese farmhouse with a dark gray tiled roof, wooden walls, a long wooden engawa veranda facing a small vegetable field, forested mountains behind, a neighbor's farmhouse and field next door. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 13. B05b_doma_measure：土間でメジャーを伸ばす誠、あきれる典子

参照する人物：宮田誠、宮田典子

```
Inside the old farmhouse's earthen doma entrance with thick beams: MAKOTO (left) kneels pulling out a tape measure along the floor; NORIKO (right) stands with hands on hips, amused and exasperated. Sunlight from the door. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 14. B06_engawa_papers：縁側で資料を広げる小林さん、聞く2人

参照する人物：宮田誠、宮田典子、小林

```
On the sunny wooden engawa of THE HOUSE: KOBAYASHI (left) points at papers spread on the veranda; MAKOTO (center) nods confidently; NORIKO (right) looks at the field. Spring. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. KOBAYASHI: young Japanese woman aged 28, short black bob, navy blazer with a town-hall name badge, holding a clipboard. THE HOUSE: an old two-story Japanese farmhouse with a dark gray tiled roof, wooden walls, a long wooden engawa veranda facing a small vegetable field, forested mountains behind, a neighbor's farmhouse and field next door. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 15. B07_moving_day：6月、引っ越しトラックと荷物を運ぶ2人

参照する人物：宮田誠、宮田典子

```
June moving day in front of THE HOUSE: a small moving truck, cardboard boxes, MAKOTO (left) carrying a box precisely labeled, NORIKO (right) carrying a potted cherry tomato plant, green summer mountains. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. THE HOUSE: an old two-story Japanese farmhouse with a dark gray tiled roof, wooden walls, a long wooden engawa veranda facing a small vegetable field, forested mountains behind, a neighbor's farmhouse and field next door. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 16. B08_first_night：最初の夜、布団で目を開けている2人（窓の外に田んぼと月）

参照する人物：宮田誠、宮田典子

```
Night in a tatami bedroom of the old farmhouse: MAKOTO (left) and NORIKO (right) lying awake on futons side by side, eyes open, moonlit rice paddies through the window. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 17. B09_greeting：となりの家の玄関で、無口な源蔵にあいさつする2人

参照する人物：宮田誠、宮田典子、大塚源蔵

```
Morning at the entrance of the neighbor's old farmhouse: GENZO (right) stands in the doorway expressionless; MAKOTO (left) bows holding a wrapped towel gift, NORIKO beside him smiling politely. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 18. C01_measuring_rows：糸を張りメジャーで測って苗をまっすぐ植える誠

参照する人物：宮田誠

```
MAKOTO in farm work clothes kneels in his small field, a taut string line and a tape measure laid along perfectly straight rows of tomato seedlings, exactly spaced. Early summer morning. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. THE HOUSE: an old two-story Japanese farmhouse with a dark gray tiled roof, wooden walls, a long wooden engawa veranda facing a small vegetable field, forested mountains behind, a neighbor's farmhouse and field next door. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 19. C02_genzo_watching：となりの畑からじっと見る腰の曲がった源蔵

参照する人物：大塚源蔵、宮田誠

```
From the neighboring field, GENZO (right) leans on a hoe and silently watches MAKOTO (small, left background) working on his straight rows. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 20. C03_genzo_talk：畑の境で向き合う源蔵と誠

参照する人物：大塚源蔵、宮田誠

```
At the border between the two fields: GENZO (left) with straw hat, MAKOTO (right) holding a tape measure proudly. Medium shot. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 21. C03b_cucumbers：玄関前に新聞紙にくるまれたきゅうり5本

参照する人物：宮田誠、宮田典子

```
Morning: on the stone step at the entrance of THE HOUSE, five crooked cucumbers wrapped in newspaper. MAKOTO (left) and NORIKO (right) look down at them from the doorway. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 22. C04_jichikai：集落の道ぶしん（村人たちが草刈り・みぞ掃除）

```
July Sunday: villagers (mostly elderly) in work clothes cutting grass along a narrow village road and clearing a ditch with shovels. MAKOTO is NOT there. Wide shot.  Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 23. C05_defusokukin：玄関で小林さんから説明を受ける誠

参照する人物：小林、宮田誠

```
At the entrance of THE HOUSE: KOBAYASHI (left) apologetically explains holding a clipboard and an envelope; MAKOTO (right) listens stiffly. KOBAYASHI: young Japanese woman aged 28, short black bob, navy blazer with a town-hall name badge, holding a clipboard. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 24. D01_weeds：雨のあと草ぼうぼうの畑の前で立ち尽くす誠

参照する人物：宮田誠

```
After rain: MAKOTO stands with a sickle in front of his field completely overgrown with tall weeds, his straight rows invisible. Bright summer sun, humid. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 25. D02_back_pain：縁側で腰を押さえて横になる誠、湿布を持つ典子

参照する人物：宮田誠、宮田典子

```
On the engawa: MAKOTO lies face down holding his lower back in pain; NORIKO (right) kneels holding a medicated patch, half worried half amused. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 26. D03_mowers：業者2人が刈払機で草を刈り、請求書を見る誠

参照する人物：宮田誠

```
Two workers with brush cutters mowing the weedy field; MAKOTO (right foreground) looks at an invoice in his hand with a pained face. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 27. D03b_monkey：畑でトマトを抱えたサル3匹と、怒る誠

参照する人物：宮田誠

```
Comedic: three Japanese macaques sitting in the tomato rows each hugging a red tomato; MAKOTO (left) shouts and points, holding a basket. Morning. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 28. D03c_mukade：夜の風呂場の前、ムカデにおびえる典子と、メジャーを持つ誠

参照する人物：宮田誠、宮田典子

```
Night, old farmhouse hallway near the bathroom: NORIKO (right) in pajamas recoils from a big centipede on the floor; MAKOTO (left) crouches holding a tape measure next to it, serious. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 29. D04_busstop：山道のさびたバス停（時刻表がほぼ空白）で待つ典子

参照する人物：宮田典子

```
A rusty rural bus stop sign on a mountain road with an almost empty timetable board, a small wooden bench; NORIKO sits waiting with a shopping bag, looking at her watch. Summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 30. D05_kei_truck：中古の白い軽トラの前の2人

参照する人物：宮田誠、宮田典子

```
In front of THE HOUSE: a used white Japanese kei truck next to a small blue kei car. MAKOTO (left) pats the truck proudly; NORIKO (right) has arms crossed, smiling wryly. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. THE HOUSE: an old two-story Japanese farmhouse with a dark gray tiled roof, wooden walls, a long wooden engawa veranda facing a small vegetable field, forested mountains behind, a neighbor's farmhouse and field next door. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 31. D06_small_cabbage：ソフトボール大の虫食いキャベツを持って肩を落とす誠

参照する人物：宮田誠

```
October: MAKOTO crouches in his field holding a tiny cabbage the size of a softball with insect-eaten outer leaves, shoulders slumped. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 32. D07_genzo_field：源蔵の畑に並ぶ立派な白菜（遠くに源蔵）

参照する人物：大塚源蔵

```
GENZO's field next door: rows of huge healthy napa cabbages, slightly irregular natural rows, GENZO small in the distance with a basket. Autumn afternoon light. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 33. E01_tome_engawa：源蔵の家の縁側でお茶を飲むトメと典子

参照する人物：大塚トメ、宮田典子

```
On the engawa of GENZO's farmhouse: TOME (left) with a blanket over her knees and NORIKO (right) drinking tea with a plate of pickles, laughing together. Autumn. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 34. E02_tome_talk：内緒話をするように身をのりだすトメ（典子は驚き）

参照する人物：大塚トメ、宮田典子

```
Closer shot: TOME (left) leans toward NORIKO (right) speaking secretively with a mischievous smile; NORIKO looks surprised. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 35. E03_tsukemono：集落の女性たちの漬物の会（白菜を漬ける典子）

参照する人物：宮田典子

```
November: a community hall with elderly village women around big wooden barrels salting napa cabbage; NORIKO (center) in an apron demonstrating, everyone impressed. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 36. E03b_matsuri：秋祭り、神社の前で車を誘導する誠

参照する人物：宮田誠

```
Autumn village festival at a small shrine with paper lanterns: MAKOTO in a reflective vest directs cars into a perfectly aligned row in a gravel parking area, holding a flag; nobody watches him. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 37. E04_makoto_alone：夕暮れの畑で1人しゃがむ誠の後ろ姿

参照する人物：宮田誠

```
Dusk: MAKOTO alone, seen from behind, crouching in his small field, long shadow, the neighbor's lit window in the distance. Lonely mood. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 38. E05_kakeibo_monthly：夜、ちゃぶ台で家計簿をつける誠（電卓と領収書）

参照する人物：宮田誠

```
Night: MAKOTO sits at a low table under a lamp writing in the household account notebook, a calculator and a neat stack of receipts beside him. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 39. E06_danchi_return：家計簿をつける誠に話しかける典子（少しさびしそう）

参照する人物：宮田誠、宮田典子

```
Same night room: MAKOTO (left) keeps looking down at the notebook; NORIKO (right) sits across, quietly asking, a little lonely expression. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 40. F01_snow_house：雪に埋もれた古民家（12月）

```
December: THE HOUSE covered in deep snow, smoke-like steam from the chimney pipe, snowy mountains, gray sky. THE HOUSE: an old two-story Japanese farmhouse with a dark gray tiled roof, wooden walls, a long wooden engawa veranda facing a small vegetable field, forested mountains behind, a neighbor's farmhouse and field next door. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 41. F02_kotatsu_cold：こたつで震える2人（ストーブ2台、白い息）

参照する人物：宮田誠、宮田典子

```
THE LIVING ROOM in winter: MAKOTO (left) and NORIKO (right) huddled under the kotatsu in thick padded jackets and knit hats, two kerosene heaters glowing, their breath visible. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. THE LIVING ROOM: tatami room with a kotatsu table, two kerosene heaters, shoji sliding doors, old wooden pillars. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 42. F02b_window_wrap：窓にプチプチを貼る誠、外が見えなくなって苦笑する典子

参照する人物：宮田誠、宮田典子

```
MAKOTO (left) on a step stool precisely taping bubble wrap over an old window with a ruler and cutter; NORIKO (right) stands holding a teacup, looking at the now-blurry window with a wry smile. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 43. F03_frozen_pipe：凍って割れた水道管から水が噴き出す台所

参照する人物：宮田誠、宮田典子

```
January morning: water spraying from a cracked frozen pipe under the sink in THE KITCHEN; MAKOTO tries to hold it with a towel, NORIKO with a bucket. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. THE KITCHEN: old farmhouse kitchen with thick dark wooden beams, an earthen doma floor area, a small wooden dining table with two chairs, a modern white refrigerator, a window over the sink looking out at the mountains, a hanging pendant lamp. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 44. F04_carpenter：屋根の雨もりを見上げる誠と大工さん

参照する人物：宮田誠

```
Inside the old house: a middle-aged carpenter with a towel headband (right) holds a written estimate and points up at a water-stained ceiling; MAKOTO (left) looks up in dismay. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 45. F05_septic：浄化槽の点検に来たバキュームカーと業者

参照する人物：宮田誠

```
Outside THE HOUSE in winter: a small vacuum truck with a hose connected to a septic tank lid in the yard, a worker in uniform, MAKOTO watching with a receipt. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. THE HOUSE: an old two-story Japanese farmhouse with a dark gray tiled roof, wooden walls, a long wooden engawa veranda facing a small vegetable field, forested mountains behind, a neighbor's farmhouse and field next door. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 46. G01_genzo_door：雪の夜、玄関に立つ源蔵（困った顔）

参照する人物：大塚源蔵、宮田誠

```
Snowy night: GENZO in a brown padded jacket stands at the open entrance of THE HOUSE, snow on his shoulders, worried face lit by the house light; MAKOTO (left, partly visible) opens the door. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 47. G02_tome_ankle：源蔵の家で足首を押さえるトメ、そばの典子と誠

参照する人物：大塚トメ、宮田典子、宮田誠、大塚源蔵

```
GENZO's tatami room: TOME sits holding her swollen ankle with a pained smile; NORIKO kneels beside her with a cold compress; MAKOTO and GENZO stand behind. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 48. G03_snow_drive：雪道を走る青い軽自動車（運転は誠、助手席に源蔵）

参照する人物：宮田誠、大塚源蔵、大塚トメ

```
Early morning: inside a small blue kei car driving on a snowy mountain road; MAKOTO (left, driving carefully with both hands) and GENZO (right, passenger seat) seen from the front through the windshield, TOME in the back seat. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 49. G04_waiting_room：病院の待合室で並んで座る誠と源蔵（無言）

参照する人物：宮田誠、大塚源蔵

```
A rural hospital waiting room: MAKOTO (right) and GENZO (left) sit side by side on a bench, not looking at each other, a TV on the wall, other elderly patients. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 50. G05_genzo_hands：両手を広げて幅を示す源蔵（アップ）

参照する人物：大塚源蔵、宮田誠

```
Close-up: GENZO on the hospital bench spreads his weathered hands wide apart to show a distance, serious face; MAKOTO watches from the right edge. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 51. G06_car_home：帰りの車内、後部座席で笑うトメ（足首に包帯）

参照する人物：大塚トメ、大塚源蔵、宮田誠

```
Inside the kei car on the way home: TOME in the back seat (center) with a bandaged ankle, laughing; GENZO in the front passenger seat (right) looking away; MAKOTO driving (left). TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 52. G06b_tome_story：窓の外の雪の田んぼを見つめる源蔵（車内）

参照する人物：大塚源蔵、大塚トメ

```
Inside the car: GENZO (right) gazes out the window at snowy rice paddies, a faint sad smile; TOME (left, back seat) talking warmly. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 53. G07_tuesday：病院の前でトメを車に乗せる誠

参照する人物：宮田誠、大塚トメ

```
In front of a small town hospital: MAKOTO helps TOME with her cane into the blue kei car, gentle and careful. Winter, clear sky. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 54. G08_snow_shovel：源蔵の家の前を定規で引いたように雪かきする誠

参照する人物：宮田誠、大塚トメ、大塚源蔵

```
Snowy morning: MAKOTO with a snow shovel has cleared a perfectly straight path exactly wide enough for a wheelchair to GENZO's door; TOME (right) at the door laughing, GENZO beside her. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 55. G09_lamp_writing：夜、ランプの下で紙に書く源蔵、見守るトメ

参照する人物：大塚源蔵、大塚トメ

```
Night in GENZO's house: GENZO hunched at a low table writing with a pencil on a large sheet of paper under a lamp; TOME (left) watches him from behind, smiling. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 56. H01_koyomi_paper：えんぴつ書きの畑の暦（アップ）

```
Top-down close-up of a large sheet of paper with a hand-drawn pencil farming calendar: a grid of twelve months, small sketches of vegetables, arrows and spacing marks (writing should be unreadable shapes), on a wooden table.  Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 57. H02_tome_secret：縁側でしんみり話すトメと典子

参照する人物：大塚トメ、宮田典子

```
GENZO's engawa in late winter: TOME (left) speaks quietly with a sad smile looking at the field; NORIKO (right) listens seriously. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 58. H03_night_talk：夜の寝室、布団の上で腕を組む誠と話す典子

参照する人物：宮田誠、宮田典子

```
Night bedroom: NORIKO (right) sitting on her futon talking; MAKOTO (left) sitting up on his futon with arms crossed, thinking hard. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 59. H04_bow：源蔵とトメの前で深く頭を下げる誠

参照する人物：宮田誠、大塚源蔵、大塚トメ、宮田典子

```
Morning in front of GENZO's house: MAKOTO (left) bows deeply; GENZO (center-right) stands with arms crossed; TOME (right) smiles; NORIKO behind MAKOTO. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 60. I01_spring_lesson：3月、畑で鍬の使い方を見せる源蔵と、真剣に見る誠

参照する人物：大塚源蔵、宮田誠

```
March, snow melting: GENZO (left) demonstrates scraping the soil with a hoe; MAKOTO (right) watches intently holding his own hoe. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 61. I01a_spacing：苗の間をメジャーで測る誠、横で見る源蔵

参照する人物：大塚源蔵、宮田誠

```
MAKOTO (right) kneels measuring 40 cm between seedlings with a tape measure; GENZO (left) stands looking down, slightly amused. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 62. I01b_notebook：細かい字でびっしり書いたノートと、のぞきこむ源蔵

参照する人物：大塚源蔵、宮田誠

```
MAKOTO (right) shows a notebook densely filled with tiny neat writing; GENZO (left) squints at it holding it far away. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 63. I02_wives_watch：縁側で2人の夫の背中を見て笑う典子とトメ

参照する人物：宮田典子、大塚トメ

```
From the engawa: NORIKO (left) and TOME (right) sit with tea, laughing, looking at the backs of MAKOTO and GENZO bent over in the field in the distance. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 64. I02b_tsukemono_genzo：昼ごはん、白菜漬けをおかわりする源蔵

参照する人物：大塚源蔵、宮田典子

```
Lunch on the engawa: GENZO (left) silently holds out his rice bowl for more, a plate of napa pickles; NORIKO (right) serves with a smile; MAKOTO and TOME in the back. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 65. I03_four_working：2つの畑で働く4人（誠が耕し、トメはいすから声をかける）

参照する人物：宮田誠、大塚源蔵、大塚トメ、宮田典子

```
Spring wide shot of the two fields: MAKOTO tilling, GENZO watching beside him, TOME sitting on a folding chair calling out, NORIKO carrying a kettle. Green mountains. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 66. J01_makoto_standing：家の前に立つ誠の全身（まっすぐ前を向く）

参照する人物：宮田誠

```
Full-body shot of MAKOTO standing straight in front of THE HOUSE, facing the viewer, calm slightly embarrassed face, spring. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. THE HOUSE: an old two-story Japanese farmhouse with a dark gray tiled roof, wooden walls, a long wooden engawa veranda facing a small vegetable field, forested mountains behind, a neighbor's farmhouse and field next door. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 67. K01_engawa_end：縁側に座って畑を見る誠と典子（夕方）

参照する人物：宮田誠、宮田典子

```
Evening on the engawa: MAKOTO (left) and NORIKO (right) sit side by side looking at the field, NORIKO holding the pencil farming calendar. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 68. K02_seedlings：4月、垣根の向こうで苗を持って立つ源蔵とトメ

参照する人物：大塚源蔵、大塚トメ

```
April: across a low hedge, GENZO (left) holds a tray of seedlings and TOME (right) with her cane, both smiling at the viewer (MAKOTO's side). GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 69. K02b_son_visit：お盆、草ひとつない畑の前に立つスーツの息子

参照する人物：大塚源蔵

```
August Obon: GENZO's son (about 55, gray suit, resembles GENZO) stands with a suitcase at the edge of a perfectly weeded green field, stunned; MAKOTO working in the background. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 70. K02c_son_bow：頭を下げる息子と、照れる誠、横を向く源蔵

参照する人物：宮田誠、大塚源蔵

```
The son (left) bows to MAKOTO (center); GENZO (right) looks away pretending not to care. Summer field. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 71. K02d_four_watermelon：夜の縁側でスイカを食べる5人（誠が切ったスイカは同じ大きさ）

参照する人物：宮田誠、宮田典子、大塚トメ、大塚源蔵

```
Summer night on the engawa with a mosquito coil: MAKOTO (left), NORIKO, TOME (center), GENZO and his son eating watermelon slices that are all exactly the same size, laughing. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. TOME: small old Japanese woman aged 81, white hair in a bun, cheerful wrinkled smile, lavender knit cardigan, gray monpe trousers, walks with a wooden cane. GENZO: very old Japanese farmer aged 84, bent back, deeply tanned and wrinkled face, very short white hair, thick white eyebrows, stern mouth. Faded indigo work clothes, white towel around the neck, straw hat, black rubber boots. In winter a brown padded jacket. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 72. K03_summer_dinner：7月の夕方、台所の食卓で向かい合う2人（トマト・きゅうり）

参照する人物：宮田誠、宮田典子

```
July evening: THE KITCHEN, MAKOTO (left) and NORIKO (right) sit facing each other at the dining table with sliced red tomatoes, cucumbers, miso soup and rice; warm sunset through the window. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. THE KITCHEN: old farmhouse kitchen with thick dark wooden beams, an earthen doma floor area, a small wooden dining table with two chairs, a modern white refrigerator, a window over the sink looking out at the mountains, a hanging pendant lamp. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 73. K04_tomato_closeup：いちばん赤いトマトを典子の皿にのせる誠（寄り）

参照する人物：宮田誠、宮田典子

```
Closer shot: MAKOTO (left) gently places the reddest tomato on NORIKO's plate with chopsticks; NORIKO (right) smiling. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. THE KITCHEN: old farmhouse kitchen with thick dark wooden beams, an earthen doma floor area, a small wooden dining table with two chairs, a modern white refrigerator, a window over the sink looking out at the mountains, a hanging pendant lamp. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 74. K05_fridge：冷蔵庫に貼られた源蔵の畑の暦（アップ）

```
Close-up of the white refrigerator door in THE KITCHEN with the pencil farming calendar held by magnets, warm evening light; the table edge visible. THE KITCHEN: old farmhouse kitchen with thick dark wooden beams, an earthen doma floor area, a small wooden dining table with two chairs, a modern white refrigerator, a window over the sink looking out at the mountains, a hanging pendant lamp. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 75. K06_laugh：頭をかいて笑う誠と、笑う典子（食卓）

参照する人物：宮田誠、宮田典子

```
At the dinner table: MAKOTO (left) scratches his head with an embarrassed grin; NORIKO (right) laughs out loud. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. THE KITCHEN: old farmhouse kitchen with thick dark wooden beams, an earthen doma floor area, a small wooden dining table with two chairs, a modern white refrigerator, a window over the sink looking out at the mountains, a hanging pendant lamp. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

### 76. K07_final_wide：引きの食卓（2人が向かい合って食べる、窓の外に畑）

参照する人物：宮田誠、宮田典子

```
Wide calm shot of THE KITCHEN at dusk: MAKOTO and NORIKO eating facing each other at the small table, the field and mountains through the window, warm lamp light. MAKOTO: Japanese man aged 66, slim, short neatly combed gray hair, thin square metal-rimmed glasses, serious straight-lipped face with fine wrinkles. Indoors: dark green knit sweater over a white collared shirt, gray slacks. Farm work: beige work jacket, navy work pants, white towel around the neck, straw hat in summer. NORIKO: Japanese woman aged 63, shoulder-length dark brown hair with gray streaks loosely tied at the nape, soft round face, gentle eyes, warm smile. Mustard-yellow cardigan over a cream blouse, long brown skirt; a white apron when cooking. THE KITCHEN: old farmhouse kitchen with thick dark wooden beams, an earthen doma floor area, a small wooden dining table with two chairs, a modern white refrigerator, a window over the sink looking out at the mountains, a hanging pendant lamp. Japanese seinen manga style digital illustration, clean confident black ink outlines, warm muted colors with soft cel shading, detailed realistic background, cinematic 16:9 wide composition, natural lighting. Keep the upper-right area of the image simple (sky, wall or plain background) because vertical captions will be placed there. No text, no letters, no speech bubbles, no captions, no watermark.
```

## サムネ用の絵

### THUMB_main：青ざめた誠と、困った顔の典子（畑つきの古民家の前）

参照する人物：誠、典子

```
Japanese manga style YouTube thumbnail illustration, bold clean black ink outlines, vivid saturated colors, 16:9. Foreground, shown from the chest up and large in the frame: MAKOTO (Japanese man aged 66, short neatly combed gray hair, thin square metal-rimmed glasses, dark green knit sweater over white collared shirt) on the left-center, in total shock: eyes wide, mouth open, face drained pale, the upper half of his face covered with a strong manga-style blue shadow with dark blue vertical lines across the forehead (classic "turning pale" effect), a few cold sweat drops, holding an open household account notebook in both hands. NORIKO (Japanese woman aged 63, shoulder-length dark brown hair with gray streaks tied at the nape, mustard-yellow cardigan over cream blouse) on the right, troubled worried face: eyebrows drawn together and slanted down, uneasy forced smile, one hand on her cheek, a small sweat drop. Background: an old two-story Japanese farmhouse with a dark gray tiled roof and a vegetable field in front, forested mountains, bright daytime sky. Leave the top 18% and bottom 25% of the image less busy (text will be placed there), and leave empty space beside MAKOTO's head for a speech bubble. No text, no letters, no speech bubbles, no watermark.
```
