# 住みこみ還暦ものがたり 第1話（冬の酒蔵） 絵のプロンプト

## 作り方

1. まず下の「人物の基準の絵」を作ってください（1人1枚、全身・正面＋横向き）。
2. 各場面は、その基準の絵を参照画像として添えて、プロンプトを入れてください（同じ顔・服にそろえるため）。
3. 大きさは横長 16:9。文字や吹き出しは入れない（こちらで入れます）。
4. できた絵は、ファイル名を **場面ID.png** にして、Google ドライブの第1話用のフォルダに入れてください。
5. 右上は語りの縦書きの枠が入るので、ごちゃごちゃしない背景にしてもらえると助かります（プロンプトに入れてあります）。
6. 「はじめに」（A01〜A13）の絵は MiniMax H3 で動かす予定です。人物は、動き出す前の自然な姿勢で描いてください。

## 共通の画風（すべてのプロンプトの最後に入っています）

```
High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

## 人物の基準の絵（最初に作る）

### CHAR_SHIGERU：村井茂（65歳・主人公）

```
Character reference sheet, full body front view and side view on a plain white background. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### CHAR_MAI：早瀬舞（34歳・杜氏）

```
Character reference sheet, full body front view and side view on a plain white background. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### CHAR_OYAMA：大山（69歳・同じ季節の蔵人）

```
Character reference sheet, full body front view and side view on a plain white background. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### CHAR_KENTA：健太（24歳・若い蔵人）

```
Character reference sheet, full body front view and side view on a plain white background. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### CHAR_OKAMI：文子（63歳・蔵元のおかみさん）

```
Character reference sheet, full body front view and side view on a plain white background. OKAMI: Japanese woman aged 63, plump kind round face, gray hair in a bun, warm smile, white kappogi apron over a plain dark-red sweater. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### CHAR_SAEKI：佐伯（40代・蔵の事務）

```
Character reference sheet, full body front view and side view on a plain white background. SAEKI: Japanese woman in her mid-40s, shoulder-length brown hair, thin glasses, beige cardigan, friendly office worker. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### CHAR_GUIDE：案内役（終わり画面）

```
Character reference sheet, full body front view and side view on a plain white background. GUIDE: cheerful Japanese man around 70, round face, white hair, big friendly smile, red-and-navy checked flannel shirt. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

## 場面の絵（201枚。最後の2枚はサムネ用）

### 1. A01_kura_dawn_snow：夜明け前、雪の酒蔵の外観。窓から明かり

```
Wide shot before dawn: the old sake brewery buried in snow, warm yellow light from small windows, white steam rising from a roof vent into the dark blue sky, snow falling gently. KURA: a 150-year-old sake brewery in a snowy Japanese mountain town; black wooden board fences, white plaster walls, heavy tiled roofs under deep snow, a large ball of cedar leaves (sugidama) hanging under the eaves. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 2. A02_koshiki_steam：蔵の中、大きな甑から湯気が立つ

```
Inside the brewery before dawn: a huge wooden rice steamer (koshiki) on a cauldron, thick white steam billowing up toward the dark beams, a bare light bulb glowing. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 3. A03_steam_rice_close：蒸しあがった米のアップ（湯気）

```
Close-up of freshly steamed rice grains glistening in a wooden steamer, soft steam rising, warm light. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 4. A04_shigeru_in_steam：湯気の中で米を運ぶ茂

参照する人物：村井茂

```
SHIGERU in brewery clothes carries a large cloth bundle of steamed rice on his shoulder through clouds of white steam, focused face, dim brewery behind. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 5. A05_fune_room：しぼりの部屋。木の槽（ふね）が並ぶ

```
A quiet pressing room in the brewery: a long traditional wooden sake press box (fune) stacked with cloth bags, a small spout over a white ceramic tank, morning light through a window. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 6. A06_first_drop：細い口から流れ落ちる新酒（アップ）

```
Extreme close-up: crystal-clear new sake pouring in a thin stream from a small spout into a vessel, droplets sparkling in the light. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 7. A07_mai_offers_cup：舞が小さな杯を茂に差し出す

参照する人物：早瀬舞、村井茂

```
MAI (right) holds out a small white ceramic cup of new sake with both hands to SHIGERU (left), a slight shy smile; wooden press behind them. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 8. A08_shigeru_sip：杯を口に運ぶ茂（アップ）

参照する人物：村井茂

```
Close-up of SHIGERU about to sip from a small white cup of clear sake, eyes half closed, quiet emotion, soft light. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 9. A09_dorm_room_night：夜の寮の個室（暖かい明かり）

```
Night: a cozy 6-tatami dorm room with a laid-out futon, a small desk lamp on, warm air conditioner, snow falling outside the window. DORM: an old two-story wooden staff dormitory next to the brewery; a simple 6-tatami private room with a futon, a small low desk, an air conditioner and a window looking over snowy roofs to white mountains. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 10. A10_dinner_table：台所の大きな机に並ぶ夕飯

```
A big wooden kitchen table laden with home-cooked dishes: bowls of rice, simmered yellowtail and daikon, pickles, steaming bowls of white sake-lees soup; warm lamp light. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 11. A11_kasujiru_steam：湯気の立つ粕汁（アップ）

```
Close-up of a lacquered bowl of creamy white sake-lees soup (kasujiru) with salmon, daikon and carrot, steam rising, chopsticks beside it. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 12. A12_shigeru_window_snow：寮の窓から雪の夜を見る茂

参照する人物：村井茂

```
SHIGERU in a cardigan sits by the dorm window at night, looking out at falling snow, a faint content smile, side view. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DORM: an old two-story wooden staff dormitory next to the brewery; a simple 6-tatami private room with a futon, a small low desk, an air conditioner and a window looking over snowy roofs to white mountains. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 13. A13_kura_night_snow：雪の夜の酒蔵（杉玉）

```
Night: the brewery entrance under deep snow, the round cedar ball hanging from the eaves lit by a lantern, snow falling. KURA: a 150-year-old sake brewery in a snowy Japanese mountain town; black wooden board fences, white plaster walls, heavy tiled roofs under deep snow, a large ball of cedar leaves (sugidama) hanging under the eaves. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 14. B01_danchi_exterior：古い団地の外観（冬の夕方）

```
An old five-story concrete public apartment block on a gray winter evening, bare trees, a few lit windows. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 15. B02_shigeru_intro：団地の部屋に座る茂（自己紹介）

参照する人物：村井茂

```
SHIGERU in a cardigan sits at a kotatsu in his small tidy room and looks toward the viewer with a modest expression. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 16. B03_print_factory：印刷工場で機械を動かす茂（50代）

参照する人物：村井茂

```
Flashback: SHIGERU in his 50s, darker hair, in gray work clothes operating a big offset printing press in a busy factory, sheets of paper flowing. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 17. B04_shigeru_young_machine：若いころの茂がひとりで弁当を食べる

```
Flashback: SHIGERU in his 30s with black hair eats a lunch box alone on a bench beside the factory, coworkers laughing in groups farther away. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 18. B05_retire_flowers：定年の日、花束を受け取る茂

参照する人物：村井茂

```
SHIGERU (64) in work clothes receives a small bouquet from younger coworkers in the factory, bowing slightly, a bit embarrassed. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 19. B06_pension_letter：年金の通知はがきを見る茂

参照する人物：村井茂

```
SHIGERU at the kotatsu holds a pension notice postcard and reads it with reading glasses, neutral face. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 20. B07_rent_receipt：家賃の領収書と財布（小物）

```
Still life on a kotatsu table: a rent receipt slip, a worn leather wallet, a few coins and a pair of reading glasses. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 21. B08_summer_danchi：夏の団地（窓を開けた部屋）

参照する人物：村井茂

```
The same small apartment room in summer: window open, a fan turning, green trees and blue sky outside, SHIGERU relaxing. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 22. B09_winter_danchi：冬の団地。寒そうな北向きの部屋

参照する人物：村井茂

```
The same small room in winter: frosted window, gray light, SHIGERU hunched in a thick cardigan and scarf, breath faintly white. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 23. B10_stove_fire：石油ストーブの炎（アップ）

```
Close-up of an old round kerosene stove with a glowing orange flame visible through the window, a kettle on top. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 24. B11_kerosene_stairs：灯油缶をさげて団地の階段をのぼる茂

参照する人物：村井茂

```
SHIGERU climbs the concrete stairwell of the apartment carrying a red 18-liter kerosene can in each hand, straining, winter coat. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 25. B12_electric_bill：電気代の請求書を見る手元

```
Close-up of an older man's hands holding an electricity bill slip over a kotatsu, a sigh implied. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 26. B13_bankbook_minus：通帳を見つめる茂（貯金が減る）

参照する人物：村井茂

```
SHIGERU at the kotatsu looks at an open bank passbook with a worried face, pen in hand, dim evening light. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 27. B14_shigeru_kotatsu_cold：こたつで背中を丸める茂

参照する人物：村井茂

```
SHIGERU curled up in the kotatsu wearing a scarf indoors, the stove turned off to save fuel, gloomy room. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 28. B15_calculator_night：夜中、電卓をたたく茂

参照する人物：村井茂

```
Night: SHIGERU under a single lamp at the kotatsu tapping a calculator, a notebook of figures, tired eyes. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 29. B16_pack_sake：スーパーで紙パックの日本酒を手に取る茂

参照する人物：村井茂

```
A supermarket aisle: SHIGERU picks up a cheap carton of sake from a shelf, a shopping basket on his arm. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 30. B17_sake_yunomi：湯のみに注いだ酒（小物）

```
A plain ceramic teacup filled with sake beside a paper carton on a kotatsu table at night. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 31. B18_tv_kura_news：テレビに映る雪国の酒蔵

```
An old TV screen in the dark room showing a snowy sake brewery with steam and workers in white, the glow lighting the room. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 32. B19_shigeru_tv_face：テレビを見ながら苦笑いする茂

参照する人物：村井茂

```
SHIGERU watching TV with a teacup in hand, a wry smile, lit by the screen's glow. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 33. C01_library_exterior：冬の朝の市立図書館の外観

```
A modest city library building on a cold sunny November morning, a few elderly people walking in. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 34. C02_library_inside：図書館で新聞を読む高齢者たち

参照する人物：村井茂

```
Inside a warm library reading corner: several elderly men read newspapers on racks; SHIGERU among them, relaxed in the warmth. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 35. C03_newspaper_read：新聞をめくる茂

参照する人物：村井茂

```
SHIGERU at a library table turning a large newspaper page, then pausing at a small corner of the page. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 36. C04_ad_closeup：小さな求人広告（文字は読めない）

```
Close-up of a small classified advertisement box in a newspaper with a simple drawing of a sake brewery and a cedar ball; the text is blurred and unreadable. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 37. C05_shigeru_reread：身を乗り出して読み返す茂

参照する人物：村井茂

```
SHIGERU leans closer to the newspaper, eyes wide, reading again intently. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 38. C06_shigeru_think：あごに手を当てて考える茂

参照する人物：村井茂

```
SHIGERU at the library window with hand on chin, thinking, winter sun outside. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 39. C07_shigeru_phone_hesitate：電話の前で迷う茂

参照する人物：村井茂

```
SHIGERU sits on the tatami in front of a landline telephone with the newspaper clipping, hand hovering, hesitant. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 40. C08_phone_call：受話器を耳にあてる茂

参照する人物：村井茂

```
SHIGERU holds the telephone receiver to his ear, nervous, sitting upright. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 41. C09_shigeru_phone_ask：おそるおそる話す茂（アップ）

参照する人物：村井茂

```
Close-up of SHIGERU on the phone, speaking timidly, slight sweat. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 42. C10_saeki_office：蔵の事務所で電話に出る佐伯

参照する人物：佐伯

```
A small cluttered brewery office with sake bottles on shelves: SAEKI answers the phone cheerfully with a notepad. SAEKI: Japanese woman in her mid-40s, shoulder-length brown hair, thin glasses, beige cardigan, friendly office worker. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 43. C11_shigeru_phone_serious：まじめな顔で聞く茂

参照する人物：村井茂

```
SHIGERU on the phone, serious and a little embarrassed, holding the receiver with both hands. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 44. C12_saeki_smile：やさしく答える佐伯

参照する人物：佐伯

```
SAEKI smiles kindly while speaking on the phone, leaning back in her office chair. SAEKI: Japanese woman in her mid-40s, shoulder-length brown hair, thin glasses, beige cardigan, friendly office worker. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 45. C13_shigeru_relief：ほっとして笑う茂

参照する人物：村井茂

```
SHIGERU puts down the receiver and lets out a relieved smile, shoulders relaxing. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 46. C14_conditions_note：条件を書いたメモ（文字は読めない）

```
Close-up of a handwritten memo on a notepad next to a pencil and the newspaper clipping; handwriting unreadable. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 47. C15_note_zero：メモに丸をつける手元

```
Close-up of an older man's hand circling items on a memo with a red pen, satisfied gesture. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 48. C16_calendar_mark：カレンダーに赤い丸をつける茂

参照する人物：村井茂

```
SHIGERU draws a red circle on a wall calendar in his small kitchen. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 49. C17_prep_fridge：空っぽに近い冷蔵庫をのぞく茂

参照する人物：村井茂

```
SHIGERU opens a small old refrigerator that is nearly empty, checking it. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 50. C18_post_office：郵便局の窓口で書類を出す茂

参照する人物：村井茂

```
SHIGERU at a post office counter handing a form to a clerk. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 51. C19_shopping_boots：ホームセンターで長靴を選ぶ茂

参照する人物：村井茂

```
SHIGERU in a home center aisle holding up black rubber boots, a basket with thick socks and heat packs. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 52. C20_new_year_mochi：正月、ストーブでもちを焼くひとりの茂

参照する人物：村井茂

```
New Year's Day: SHIGERU alone grills two rice cakes on a small net over the kerosene stove, a tiny kagami-mochi on the shelf. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 53. C21_shigeru_new_year_window：正月の窓辺で外を見る茂

参照する人物：村井茂

```
SHIGERU by the window on New Year's Day, looking at the quiet sky over the apartment blocks, thoughtful. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 54. D01_station_morning：早朝の駅のホーム（荷物を持つ茂）

参照する人物：村井茂

```
Early morning city train platform: SHIGERU with a big old travel bag and a paper bag, breath white, waiting for a train. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 55. D02_train_window_snow：電車の窓の外が雪景色に変わる

```
View from a train window: snowy fields and mountains passing, SHIGERU's reflection faintly in the glass. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 56. D03_snow_station：雪に埋もれた小さな無人駅

参照する人物：村井茂

```
A tiny rural station deep in snow, SHIGERU stepping off the train into knee-deep snow, mountains behind. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 57. D04_snow_road_walk：雪道をバッグを引いて歩く茂

参照する人物：村井茂

```
SHIGERU walks along a snowy village road with his bag, old wooden houses with snow-laden roofs, light snowfall. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 58. D05_kura_exterior：酒蔵の外観（昼・雪）

```
Daytime establishing shot of the old sake brewery: black board fences, white plaster walls, deep snow, a chimney, the big cedar ball under the eaves. KURA: a 150-year-old sake brewery in a snowy Japanese mountain town; black wooden board fences, white plaster walls, heavy tiled roofs under deep snow, a large ball of cedar leaves (sugidama) hanging under the eaves. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 59. D06_sugidama：軒先の杉玉（アップ）

```
Close-up of a large round ball of green cedar leaves (sugidama) hanging from dark wooden eaves, snow on the roof edge. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 60. D07_okami_welcome：玄関で出迎えるおかみさん

参照する人物：文子、村井茂

```
OKAMI (right) welcomes SHIGERU (left, holding his bag) at the brewery's house entrance with open arms, snow outside. OKAMI: Japanese woman aged 63, plump kind round face, gray hair in a bun, warm smile, white kappogi apron over a plain dark-red sweater. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA: a 150-year-old sake brewery in a snowy Japanese mountain town; black wooden board fences, white plaster walls, heavy tiled roofs under deep snow, a large ball of cedar leaves (sugidama) hanging under the eaves. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 61. D08_okami_close：おかみさんの笑顔（アップ）

参照する人物：文子

```
Close-up of OKAMI's warm smile, steam from a kitchen behind her. OKAMI: Japanese woman aged 63, plump kind round face, gray hair in a bun, warm smile, white kappogi apron over a plain dark-red sweater. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 62. D09_dorm_exterior：寮（古い木造2階建て）の外観

```
A small old two-story wooden dormitory next to the brewery, snow piled high, icicles on the eaves. DORM: an old two-story wooden staff dormitory next to the brewery; a simple 6-tatami private room with a futon, a small low desk, an air conditioner and a window looking over snowy roofs to white mountains. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 63. D10_dorm_room：6畳の個室（布団・机・エアコン）

```
Inside the 6-tatami dorm room in daytime: folded futon, a small desk, an air conditioner, a window with snowy view. DORM: an old two-story wooden staff dormitory next to the brewery; a simple 6-tatami private room with a futon, a small low desk, an air conditioner and a window looking over snowy roofs to white mountains. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 64. D11_room_window_mountain：窓の外の雪の屋根と白い山

```
View from the dorm window: snow-covered roofs of the brewery and white mountains under a pale blue sky. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 65. D12_shigeru_sit_room：個室に座って荷ほどきする茂

参照する人物：村井茂

```
SHIGERU sits on the tatami in the dorm room unpacking his bag, looking around with a small smile. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DORM: an old two-story wooden staff dormitory next to the brewery; a simple 6-tatami private room with a futon, a small low desk, an air conditioner and a window looking over snowy roofs to white mountains. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 66. D13_dining_dinner：台所の大きな机をみんなで囲む夕飯

参照する人物：文子、早瀬舞、健太、大山、村井茂

```
Evening: a big old kitchen with a long wooden table; OKAMI, MAI, KENTA, OYAMA and SHIGERU eat dinner together, warm light, steam from bowls. OKAMI: Japanese woman aged 63, plump kind round face, gray hair in a bun, warm smile, white kappogi apron over a plain dark-red sweater. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 67. D14_kasujiru_close：ぶりと大根の粕汁（アップ）

```
Close-up of a bowl of white sake-lees soup with yellowtail, daikon and carrot, steam rising. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 68. D15_shigeru_eat：粕汁をすする茂

参照する人物：村井茂

```
SHIGERU sips the soup from the bowl with both hands, eyes closed in bliss. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 69. D16_okami_smile：おかわりをすすめるおかみさん

参照する人物：文子

```
OKAMI holds a ladle by a big pot on the stove and smiles, offering seconds. OKAMI: Japanese woman aged 63, plump kind round face, gray hair in a bun, warm smile, white kappogi apron over a plain dark-red sweater. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 70. D17_shigeru_eat_close：ごはんをほおばる茂（アップ）

参照する人物：村井茂

```
Close-up of SHIGERU eating rice happily with chopsticks, slight tears of contentment. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 71. E01_kura_dark_morning：暗い朝、蔵の前に並ぶ4人

参照する人物：村井茂、大山、健太

```
5 a.m. in darkness: SHIGERU, OYAMA and KENTA stand in a line in front of the brewery door under a single light, snow on the ground, breath white. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. KURA: a 150-year-old sake brewery in a snowy Japanese mountain town; black wooden board fences, white plaster walls, heavy tiled roofs under deep snow, a large ball of cedar leaves (sugidama) hanging under the eaves. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 72. E02_toji_title：蔵の入口に立つ杜氏の後ろ姿

参照する人物：早瀬舞

```
MAI seen from behind standing at the open brewery doorway, steam inside, light silhouette. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 73. E03_mai_intro：杜氏・早瀬舞（正面）

参照する人物：早瀬舞

```
MAI faces the viewer in front of the fermentation tanks, arms crossed, serious and confident. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 74. E04_mai_rules：指を1本立てて話す舞

参照する人物：早瀬舞

```
MAI speaks briskly to the new workers, holding up one finger, sharp expression. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 75. E05_wet_floor：ぬれた床と長靴（すべる注意）

参照する人物：早瀬舞

```
MAI points down at the wet shiny concrete floor of the brewery, rubber boots in the foreground. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 76. E06_natto：納豆のパックと「×」のしぐさの舞

参照する人物：早瀬舞

```
MAI makes an X with her arms, a pack of natto shown inset on a table beside her, very serious. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 77. E07_koji_closeup：白い麹の米（アップ）

```
Close-up of rice grains covered with fluffy white koji mold on a wooden tray, warm humid air. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 78. E08_mai_third：まっすぐ見て言う舞（アップ）

参照する人物：早瀬舞

```
Close-up of MAI looking straight ahead with a strict, earnest face. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 79. E09_shigeru_nod：まじめにうなずく茂

参照する人物：村井茂

```
SHIGERU in brewery clothes nods seriously, cap towel on head. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 80. E10_kenta_intro：あいさつする健太

参照する人物：健太

```
KENTA bows energetically with a big grin, holding a hose. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 81. E11_cleaning_tank：空のタンクの中を掃除する茂と健太

参照する人物：村井茂、健太

```
Inside a huge empty enamel tank seen from above: SHIGERU and KENTA scrub the inner walls with brushes, a ladder hanging in. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 82. E12_brush_close：たわしでタンクの壁をみがく手元

```
Close-up of gloved hands scrubbing a white tank wall with a brush and soapy water. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 83. E13_kenta_explains：笑いながら話す健太

参照する人物：健太

```
KENTA laughs while carrying buckets, explaining something cheerfully. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 84. E14_shigeru_scrub：黙々と床をみがく茂

参照する人物：村井茂

```
SHIGERU scrubs the brewery floor with a long deck brush, calm and focused. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 85. F01_oyama_arrive：高そうなコートで現れる大山

参照する人物：大山

```
OYAMA arrives at the brewery in a camel coat and scarf, pulling a fancy suitcase, looking around with a superior air, snow. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. KURA: a 150-year-old sake brewery in a snowy Japanese mountain town; black wooden board fences, white plaster walls, heavy tiled roofs under deep snow, a large ball of cedar leaves (sugidama) hanging under the eaves. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 86. F02_oyama_talk：得意げに話す大山

参照する人物：大山

```
OYAMA in the break room talks loudly with a proud grin, hand on his belly. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 87. F03_shigeru_listen：苦笑いで聞く茂

参照する人物：村井茂

```
SHIGERU listens with a polite strained smile, holding a teacup. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 88. F04_oyama_laugh：鼻で笑う大山

参照する人物：大山

```
OYAMA leans back in a chair laughing through his nose, arms crossed. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 89. F05_shigeru_polite：軽く会釈する茂

参照する人物：村井茂

```
SHIGERU gives a small polite nod with a neutral face. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 90. G01_well_water：井戸の水が蛇口から流れる

```
An old stone well pump and a metal faucet pouring icy clear water into a big tub, snow around, early morning. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 91. G02_rice_washing：冷たい水で米を洗う茂

参照する人物：村井茂

```
SHIGERU washes rice in a big tub of icy water with his hands, face grimacing from the cold. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 92. G03_stopwatch：米の網袋とストップウォッチ

```
Close-up of a mesh bag of white rice being lifted from water, a stopwatch held in a hand beside it. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 93. G04_mai_stopwatch：ストップウォッチを見つめる舞

参照する人物：早瀬舞、村井茂

```
MAI stares at a stopwatch intently while SHIGERU holds a dripping rice bag, tense moment. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 94. G05_rice_bags：30キロの米袋をかつぐ茂

参照する人物：村井茂

```
SHIGERU carries a 30-kg paper rice sack on his shoulder across the brewery, straining. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 95. G06_shigeru_back_pain：腰を押さえる茂

参照する人物：村井茂

```
SHIGERU puts a hand on his lower back and winces, standing by a stack of rice sacks. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 96. G07_koshiki_morning：甑のふたを開けると湯気

参照する人物：健太、村井茂

```
KENTA and SHIGERU lift the cloth over the koshiki steamer; a big burst of white steam is about to rise. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 97. G08_kura_steam_full：湯気でまっ白な蔵の中

```
The whole brewery interior filled with white steam, figures in white moving like silhouettes, beams of light. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 98. G09_rice_spread：布の上に米を広げる

参照する人物：村井茂、健太

```
SHIGERU and KENTA spread steaming rice on a long white cloth on a wooden table, cooling it by hand. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 99. G10_hands_steam：湯気の中の赤い手（アップ）

```
Close-up of red cold-bitten hands spreading hot rice, steam rising around the fingers. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 100. G11_kojimuro：麹室（木の部屋）

```
A koji room: a warm wooden-paneled room lined with cedar, trays of rice on shelves, a thermometer on the wall, humid air. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 101. G12_kojimuro_shigeru：汗をかく茂（麹室）

参照する人物：村井茂

```
SHIGERU sweating in the hot koji room, sleeves rolled up, wiping his forehead, dizzy. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 102. G13_dorm_collapse：布団に倒れこむ茂

参照する人物：村井茂

```
SHIGERU collapses face-down on the futon in his dorm room still in work clothes, exhausted. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DORM: an old two-story wooden staff dormitory next to the brewery; a simple 6-tatami private room with a futon, a small low desk, an air conditioner and a window looking over snowy roofs to white mountains. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 103. G14_dorm_bath_door：寮の風呂の入口（湯気）

```
The door of a small old dorm bathroom with frosted glass, a towel hanging, light on inside. DORM: an old two-story wooden staff dormitory next to the brewery; a simple 6-tatami private room with a futon, a small low desk, an air conditioner and a window looking over snowy roofs to white mountains. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 104. G15_hands_cracked：ひび割れた手（アップ）

```
Close-up of an older man's chapped cracked hands with small red cuts, under a lamp. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 105. G16_boots_bag：長靴の上の小さな紙袋

```
Early morning: a small paper bag placed on top of a pair of black rubber boots at the washing area. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 106. G17_bag_inside：ゴム手袋と手のクリーム

```
Close-up: thin rubber gloves and a small round tin of hand cream laid out on the paper bag. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 107. G18_mai_back：背中を向けたまま話す舞

参照する人物：早瀬舞、村井茂

```
MAI stands with her back turned, working at a tank, speaking over her shoulder; SHIGERU holds the paper bag in the foreground. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 108. G19_mai_side_face：照れた横顔の舞

参照する人物：早瀬舞

```
MAI's side profile, slightly embarrassed, avoiding eye contact, cheeks a little red. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 109. G20_shigeru_bow：深く頭を下げる茂

参照する人物：村井茂

```
SHIGERU bows deeply holding the paper bag with both hands. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 110. G21_dorm_bath：寮の風呂につかる茂

参照する人物：村井茂

```
SHIGERU soaks in a small old tiled bathtub up to his shoulders, eyes closed, steam rising. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 111. G22_bath_window_snow：風呂の窓の外で降る雪

```
View from inside the steamy bathroom: snow falling silently outside a small frosted window at night. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 112. H01_kura_week2：活気のある朝の蔵

```
A busy morning in the brewery: workers moving tools and hoses, steam, light through windows. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 113. H02_oyama_no_bag：米袋の横で腕を組む大山

参照する人物：大山、村井茂

```
OYAMA stands with arms crossed next to a stack of rice sacks, not lifting any; SHIGERU carries one behind him. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 114. H03_oyama_point：指さして命令する大山

参照する人物：大山、村井茂

```
OYAMA points with one finger and orders SHIGERU around, hand on his back pretending pain. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 115. H04_oyama_stove：ストーブの前に座る大山

参照する人物：大山

```
OYAMA sits warming his hands at a kerosene stove in the corner, relaxed, while others work. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 116. H05_oyama_mai：舞に意見する大山

参照する人物：大山、早瀬舞

```
OYAMA lectures MAI with a smug face, gesturing; MAI listens expressionless. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 117. H06_mai_cold_face：冷たく言い返す舞（アップ）

参照する人物：早瀬舞

```
Close-up of MAI replying coolly, eyes narrowed. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 118. H07_kenta_avoid：大山を見て逃げる健太

参照する人物：健太、大山

```
KENTA quietly slips away with a bucket when OYAMA walks in, awkward glance. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 119. H08_oyama_invite：にやにやして誘う大山

参照する人物：大山

```
OYAMA grins and mimes drinking from a cup, inviting SHIGERU in a dorm hallway at night. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. DORM: an old two-story wooden staff dormitory next to the brewery; a simple 6-tatami private room with a futon, a small low desk, an air conditioner and a window looking over snowy roofs to white mountains. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 120. H09_shigeru_decline：やわらかく断る茂

参照する人物：村井茂

```
SHIGERU politely declines with a gentle smile and a small bow, hand raised slightly. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DORM: an old two-story wooden staff dormitory next to the brewery; a simple 6-tatami private room with a futon, a small low desk, an air conditioner and a window looking over snowy roofs to white mountains. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 121. H10_shigeru_thought：廊下を歩く茂の後ろ姿

参照する人物：村井茂

```
SHIGERU walks back to his room down the dim dorm hallway, seen from behind. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DORM: an old two-story wooden staff dormitory next to the brewery; a simple 6-tatami private room with a futon, a small low desk, an air conditioner and a window looking over snowy roofs to white mountains. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 122. H11_oyama_pension：なれなれしく聞く大山

参照する人物：大山

```
OYAMA leans close with a nosy smile during a break, elbow on the table. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 123. H12_shigeru_smile_dodge：笑ってごまかす茂

参照する人物：村井茂

```
SHIGERU laughs it off, sipping tea and looking away. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 124. H13_oyama_tasting：タンクの酒をこっそりなめる大山

参照する人物：大山、早瀬舞

```
On a tank walkway: OYAMA secretly sips from a ladle dipped into the fermenting tank; MAI appears behind him. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 125. H14_mai_angry：怒る舞

参照する人物：早瀬舞、大山

```
MAI scolds OYAMA sharply, fists clenched, controlled anger. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 126. H15_oyama_sulk：ふてくされる大山

参照する人物：大山

```
OYAMA turns away sulking, waving his hand dismissively. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 127. H16_shigeru_watch：離れて見ている茂

参照する人物：村井茂

```
SHIGERU watches the scene from a distance holding a hose, quiet resolve on his face. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 128. I01_snow_town：雪の温泉町の通り（昼）

```
A quiet snowy small-town main street at midday: old shops, snow piled on the sides, a few people with umbrellas. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 129. I02_shigeru_walk_snow：雪の町を歩く茂

参照する人物：村井茂

```
SHIGERU in a winter coat and knit hat walks slowly along the snowy street, relaxed. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 130. I03_footbath：駅前の無料の足湯（湯気）

```
A small free public footbath under a wooden roof in front of the station, steam rising from the hot water, snow around. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 131. I04_footbath_book：足湯で文庫本を読む茂

参照する人物：村井茂

```
SHIGERU sits at the footbath with trousers rolled up, feet in the hot water, reading a paperback, content. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 132. I05_canned_coffee：自販機の缶コーヒーを両手で持つ

```
Close-up of hands holding a warm can of coffee in the cold, a vending machine glowing behind, breath white. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 133. I06_soba_shop：町のそば屋の外観

```
A small old soba restaurant with a navy noren curtain, snow on the roof, steam from the window. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 134. I07_soba_bowl：かけそば（湯気）

```
Close-up of a simple bowl of hot kake soba with green onion, steam rising, on a wooden counter. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 135. I08_shigeru_soba_eat：そばをすする茂

参照する人物：村井茂

```
SHIGERU slurps soba at the counter, happy, steam fogging his glasses slightly. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 136. I09_kura_shop：蔵の売店で手のクリームを買う

参照する人物：村井茂、佐伯

```
The brewery's small shop with sake bottles: SHIGERU buys a tin of hand cream from SAEKI at the register. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. SAEKI: Japanese woman in her mid-40s, shoulder-length brown hair, thin glasses, beige cardigan, friendly office worker. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 137. I10_cream_hand：手のクリームを手にぬる

```
Close-up of SHIGERU rubbing hand cream into his cracked hands, the round tin beside him. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 138. I11_okami_amazake：甘酒をすすめるおかみさん

参照する人物：文子

```
OKAMI offers a steaming cup of amazake on a tray at the kitchen door, smiling. OKAMI: Japanese woman aged 63, plump kind round face, gray hair in a bun, warm smile, white kappogi apron over a plain dark-red sweater. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 139. I12_amazake_close：しょうがをのせた甘酒（アップ）

```
Close-up of a cup of white amazake topped with grated ginger, steam rising. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 140. I13_kura_week3：ストップウォッチを持つ茂

参照する人物：村井茂、健太

```
SHIGERU now holds the stopwatch himself at the rice-washing station, confident, KENTA lifting rice bags. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 141. I14_mai_praise：米を手に取ってほめる舞

参照する人物：早瀬舞

```
MAI examines soaked rice grains in her palm and says something approving. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 142. I15_shigeru_happy：うれしさをかみしめる茂

参照する人物：村井茂

```
SHIGERU suppresses a happy smile, looking down, a little moved. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 143. J01_kura_night_exterior：真冬の夜の蔵（雪・月）

```
Deep winter night: the brewery under heavy snow, a full moon, icicles, one window lit. KURA: a 150-year-old sake brewery in a snowy Japanese mountain town; black wooden board fences, white plaster walls, heavy tiled roofs under deep snow, a large ball of cedar leaves (sugidama) hanging under the eaves. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 144. J02_tank_room_night：懐中電灯で見回る茂

参照する人物：村井茂

```
Night in the dark tank room: SHIGERU in a thick jacket walks between giant tanks with a flashlight. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 145. J03_thermometer：もろみに温度計を入れる

```
Close-up from a tank walkway: a long thermometer dipped into bubbling white sake mash (moromi) by a flashlight. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 146. J04_notebook_numbers：温度を書きこむノート

```
Close-up of a notebook with columns of handwritten numbers (unreadable), a pencil and flashlight. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 147. J05_clock_2am：壁の時計（夜中の2時）

```
An old round wall clock in the dark brewery office pointing to 2 o'clock. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 148. J06_shigeru_notice：数字を見て眉をひそめる茂

参照する人物：村井茂

```
SHIGERU frowns at the notebook under the flashlight, then looks up at a tank, alarmed. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 149. J07_oyama_sleep：ストーブの前で眠そうな大山

参照する人物：大山

```
OYAMA dozes in a chair by the stove wrapped in a blanket, waving his hand lazily. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 150. J08_shigeru_remember：考えこむ茂（アップ）

参照する人物：村井茂

```
Close-up of SHIGERU's determined face in the flashlight's glow. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 151. J09_shigeru_phone_night：夜中に内線電話をかける茂

参照する人物：村井茂

```
SHIGERU calls on an old wall telephone in the dark brewery office, calm and clear. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 152. J10_mai_run：はんてん姿で駆けつける舞

参照する人物：早瀬舞

```
MAI hurries through the snowy courtyard at night in pajamas with a padded hanten jacket on top, hair down. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KURA: a 150-year-old sake brewery in a snowy Japanese mountain town; black wooden board fences, white plaster walls, heavy tiled roofs under deep snow, a large ball of cedar leaves (sugidama) hanging under the eaves. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 153. J11_mai_check：温度計を見て顔色を変える舞

参照する人物：早瀬舞

```
MAI checks the thermometer on the tank walkway, face tense. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 154. J12_cooling_pipe：タンクに冷却の管を巻く

参照する人物：早瀬舞、村井茂

```
MAI and SHIGERU wrap a cooling hose jacket around the huge tank, icy water flowing, frost on metal. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 155. J13_shigeru_valve：バルブを回す茂

参照する人物：村井茂、早瀬舞

```
SHIGERU turns a large valve wheel carefully with both hands; MAI shouts instructions in the background. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 156. J14_dawn_relief：夜明け、ほっとする二人

参照する人物：早瀬舞、村井茂

```
Dawn light through the windows: MAI and SHIGERU sit on a step by the tank, exhausted and relieved. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 157. J15_mai_bow：頭を下げる舞

参照する人物：早瀬舞、村井茂

```
MAI bows deeply to SHIGERU in the morning light. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 158. J16_tank_big：見上げる大きなタンク

```
Low-angle shot of a giant fermentation tank towering up to the beams, morning light. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 159. J17_shigeru_shy：照れる茂

参照する人物：村井茂

```
SHIGERU scratches his head shyly, looking away. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 160. J18_okami_rice_bowl：山もりのごはんをよそうおかみさん

参照する人物：文子、村井茂、健太

```
OKAMI piles rice high in a bowl for SHIGERU at lunch, KENTA laughing beside them. OKAMI: Japanese woman aged 63, plump kind round face, gray hair in a bun, warm smile, white kappogi apron over a plain dark-red sweater. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 161. K01_kura_feb_morning：2月の朝の蔵（杉玉と青空）

```
A clear February morning: the brewery with snow on the roof and a bright blue sky, the cedar ball under the eaves. KURA: a 150-year-old sake brewery in a snowy Japanese mountain town; black wooden board fences, white plaster walls, heavy tiled roofs under deep snow, a large ball of cedar leaves (sugidama) hanging under the eaves. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 162. K02_moromi_bags：もろみを布袋に入れて並べる

参照する人物：早瀬舞、村井茂

```
MAI and SHIGERU fill cloth bags with white sake mash and lay them neatly in the wooden press box. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 163. K03_press：槽の上からしぼる

参照する人物：早瀬舞、健太

```
The wooden lid of the press being lowered onto the stacked bags by MAI and KENTA turning a big screw. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 164. K04_everyone_watch：みんなで新酒を見守る

参照する人物：文子、早瀬舞、健太、村井茂

```
OKAMI, MAI, KENTA and SHIGERU gather around the spout watching the first sake flow, quiet faces. OKAMI: Japanese woman aged 63, plump kind round face, gray hair in a bun, warm smile, white kappogi apron over a plain dark-red sweater. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 165. K05_shigeru_hesitate：遠慮する茂

参照する人物：村井茂

```
SHIGERU waves his hands, flustered and humble. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 166. K06_mai_smile：はじめて笑う舞

参照する人物：早瀬舞

```
MAI smiles warmly for the first time, holding the small cup. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 167. K07_cup_close：杯の中の新酒（アップ）

```
Close-up of a small white cup with clear new sake, light reflecting, a blue ring painted at the bottom. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 168. K08_kenta_cheer：笑ってはやす健太

参照する人物：健太

```
KENTA laughs and points at SHIGERU's red face. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 169. K09_oyama_dorm：寮でテレビを見ながら寝そべる大山

参照する人物：大山

```
OYAMA lies on the futon in his dorm room watching TV, snacks around him. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. DORM: an old two-story wooden staff dormitory next to the brewery; a simple 6-tatami private room with a futon, a small low desk, an air conditioner and a window looking over snowy roofs to white mountains. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 170. K10_bottling：瓶に酒をつめる

参照する人物：村井茂

```
A small bottling line: SHIGERU puts labels on 1.8-liter sake bottles; labels have no readable text. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 171. K11_bottles_box：箱に並んだ一升瓶

```
Close-up of new sake bottles lined up in wooden crates, plain white labels with no readable text. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 172. L01_last_morning：最後の朝（雪どけの蔵）

```
Early March morning: snow melting from the brewery roof, dripping icicles, soft sunlight. KURA: a 150-year-old sake brewery in a snowy Japanese mountain town; black wooden board fences, white plaster walls, heavy tiled roofs under deep snow, a large ball of cedar leaves (sugidama) hanging under the eaves. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 173. L02_last_washing：最後の洗い物をする茂

参照する人物：村井茂

```
SHIGERU washes wooden tools at the sink one last time, calm. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 174. L03_mai_offer：来年も来てほしいと頼む舞

参照する人物：早瀬舞、村井茂

```
MAI stands in front of SHIGERU, slightly nervous, asking earnestly. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 175. L04_mai_offer_close：舞の真剣な顔（アップ）

参照する人物：早瀬舞

```
Close-up of MAI's earnest hopeful face. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 176. L05_shigeru_moved：胸がいっぱいの茂

参照する人物：村井茂

```
SHIGERU holds back tears, nodding with a trembling smile. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA interior: dim old brewery with thick wooden beams, wet concrete floor, rows of huge white enamel fermentation tanks with wooden ladders and walkways, a large wooden rice steamer (koshiki), hoses, buckets and wooden tools, cold air, soft light from small windows. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 177. L06_oyama_bag：荷物をまとめる大山（だれも見ていない）

参照する人物：大山

```
OYAMA packs his suitcase alone at the dorm entrance; nobody around. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. DORM: an old two-story wooden staff dormitory next to the brewery; a simple 6-tatami private room with a futon, a small low desk, an air conditioner and a window looking over snowy roofs to white mountains. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 178. L07_oyama_bluff：強がる大山

参照する人物：大山

```
OYAMA in his camel coat speaks loudly with a forced smile, chin up. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. KURA: a 150-year-old sake brewery in a snowy Japanese mountain town; black wooden board fences, white plaster walls, heavy tiled roofs under deep snow, a large ball of cedar leaves (sugidama) hanging under the eaves. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 179. L08_oyama_bus：ひとりバスに乗る大山

参照する人物：大山

```
A rural bus pulling away on a snowy road with OYAMA alone at the window. OYAMA: Japanese man aged 69, heavyset with a round belly, slicked-back gray hair, gold-rimmed glasses, thick eyebrows, self-important expression. At the brewery: white work clothes with an expensive dark wool vest on top; off duty: camel coat and scarf. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 180. L09_okami_onigiri：おにぎりの包みを渡すおかみさん

参照する人物：文子、村井茂

```
OKAMI hands SHIGERU a wrapped bundle of rice balls at the gate, a bit teary. OKAMI: Japanese woman aged 63, plump kind round face, gray hair in a bun, warm smile, white kappogi apron over a plain dark-red sweater. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. KURA: a 150-year-old sake brewery in a snowy Japanese mountain town; black wooden board fences, white plaster walls, heavy tiled roofs under deep snow, a large ball of cedar leaves (sugidama) hanging under the eaves. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 181. L10_onigiri_close：おにぎり2つと酒粕の包み

```
Close-up: two rice balls wrapped in nori and a paper-wrapped block of sake lees on a cloth. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 182. L11_wave_snow：雪の中で手をふる健太と舞

参照する人物：健太、早瀬舞

```
KENTA and MAI wave goodbye in the snow in front of the brewery, seen from SHIGERU's viewpoint walking away. KENTA: Japanese young man aged 24, tall, short black hair, friendly open smile, white work clothes, white towel on his head, rubber boots. MAI: Japanese woman aged 34, slim, serious sharp eyes, black hair tied in a tight low bun under a white cotton headscarf, no makeup, indigo-blue brewery work jacket over white work clothes, rubber apron and white rubber boots. Brisk, focused posture. KURA: a 150-year-old sake brewery in a snowy Japanese mountain town; black wooden board fences, white plaster walls, heavy tiled roofs under deep snow, a large ball of cedar leaves (sugidama) hanging under the eaves. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 183. L12_train_back：電車の窓から遠ざかる町

```
View from a train window: the snowy town and the brewery's roof growing small, SHIGERU's hand on the glass. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 184. M01_danchi_return：2か月ぶりの団地の部屋

参照する人物：村井茂

```
SHIGERU opens the door to his cold quiet apartment room, bag in hand, dust motes in the light. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 185. M02_room_spring：春の光が入る部屋（ストーブは片づけ）

```
The small room in early spring sunlight, window open slightly, the kerosene stove put away in a corner. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 186. M03_shigeru_onigiri_home：台所でおにぎりを食べる茂

参照する人物：村井茂

```
SHIGERU eats a rice ball at the small kitchen table, smiling softly. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 187. N01_payslip_envelope：郵便受けの給料明細の封筒

参照する人物：村井茂

```
SHIGERU takes an envelope from the apartment mailbox, a small cedar-ball mark on the envelope, no readable text. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 188. N02_payslip_open：明細を開いて見る茂

参照する人物：村井茂

```
SHIGERU at the kotatsu opens the pay slip with reading glasses, eyes widening. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 189. N03_shigeru_fingers：指を折って数える茂

参照する人物：村井茂

```
SHIGERU counts on his fingers at the kotatsu, looking up thoughtfully. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 190. N04_rent_phone：家賃の領収書と携帯電話（小物）

```
Still life: a rent receipt, an old flip phone and an electricity bill on a kotatsu table, no readable text. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 191. N05_small_items：缶コーヒー・そば屋の箸袋・手のクリーム

```
Still life on a table: an empty coffee can, a soba shop chopstick wrapper, and the round tin of hand cream, warm light. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 192. N06_shigeru_total：電卓を見てうなずく茂

参照する人物：村井茂

```
SHIGERU looks at a calculator and nods slowly, a smile spreading. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 193. N07_bankbook_plus：通帳と電卓（明るい光）

```
An open bank passbook and a calculator on the kotatsu in bright morning light, no readable numbers. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 194. N08_shigeru_bankbook_smile：通帳を見て笑う茂

参照する人物：村井茂

```
SHIGERU holds the passbook and smiles broadly, morning light. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 195. N09_kerosene_empty：玄関に置かれた空の灯油缶

```
An empty red kerosene can sitting in the small apartment entrance, spring light. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 196. N10_sake_bottle_shelf：棚の上の一升瓶

```
A bottle of new sake with a plain label on a wooden shelf next to a small cedar-leaf charm. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 197. N11_calendar_november：11月に赤い丸をつける茂

参照する人物：村井茂

```
SHIGERU circles a date in November on the wall calendar with a red pen, smiling. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 198. N12_shigeru_window_spring：春の窓辺で笑う茂

参照する人物：村井茂

```
SHIGERU at the open window in spring, cherry blossoms in the distance, peaceful smile. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. DANCHI: an old 5-story concrete public apartment building in a Japanese provincial city; inside, a small cold north-facing tatami room with a kotatsu, an old kerosene stove, a small TV and a tiny kitchen, modest and tidy. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 199. O01_endcard：終わり画面：明るい居間で手をふる案内役（右半分は空ける）

参照する人物：案内役

```
End screen: a bright cozy living room; GUIDE on the left third, waist up, waving his right hand with a big smile. Keep the right half of the image calm and empty (plain wall) for end-screen buttons. GUIDE: cheerful Japanese man around 70, round face, white hair, big friendly smile, red-and-navy checked flannel shirt. High-quality warm Japanese anime-style digital illustration for a story video aimed at older viewers, contemporary Japan, clean outlines, soft cel shading, rich detailed realistic background, gentle cinematic lighting, 16:9 wide composition. Keep the upper-right area of the image simple (sky, wall, steam or plain background) because a vertical caption box will be placed there. No text, no letters, no numbers, no speech bubbles, no captions, no logos, no watermark.
```

### 200. THUMB_before：サムネ左：寒い団地でこごえる茂

参照する人物：村井茂

```
YouTube thumbnail illustration, bold outlines, vivid colors: SHIGERU wrapped in a thick olive down jacket and scarf, shivering with eyes closed in a cold apartment, an old kerosene stove beside him, apartment blocks outside the window. Leave the top 20% and bottom 22% less busy. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. No text, no letters, no speech bubbles, no watermark.
```

### 201. THUMB_after：サムネ右：湯気の蔵で新酒の杯を持って笑う茂

参照する人物：村井茂

```
YouTube thumbnail illustration, bold outlines, vivid colors: SHIGERU in white brewery clothes and head towel, beaming with closed eyes, holding a small cup of clear sake, white steam and snowy brewery windows behind. Leave the top 20% and bottom 22% less busy. SHIGERU: Japanese man aged 65, slim, slightly stooped, short neatly cut gray hair thinning at the temples, kind tired eyes, faint wrinkles, clean-shaven. At home: beige shirt, worn brown cardigan, gray slacks. At the brewery: white long-sleeve work clothes, white cotton towel tied on his head, dark blue rubber apron, black rubber boots. No text, no letters, no speech bubbles, no watermark.
```
