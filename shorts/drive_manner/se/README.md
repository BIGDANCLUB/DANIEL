# 効果音（猫ミーム動画と同じ音。ユーザー指定・2026-12-25）
元の場所：ブランチ `claude/cat-meme-longform` の `catmeme/se/`（約290個。一覧と注意は `catmeme/se/README.md`）。足りない音は `git show origin/claude/cat-meme-longform:catmeme/se/<名前>` で取り出す。
- **ショートでは、ゲーム・テレビ・アニメ・店から取った音は使わない**（⚠✕の音と、名前が game_ anime_ tv_ meme_ news_ store_ app_ で始まる音）。収益化動画で申し立てを受けるため（猫ミーム側の決まり。同じにする）。
- 配布元が分かっている音：魔王魂（名前に maou）。その話で maou の音を使った時だけ、概要欄に「効果音：魔王魂」と書く。
- 使い方：各話の film/mix.py の `se(名前, 時刻, 強さ, 長さ)`。1話で15回くらいまで。話の節目だけに、画が切りかわる瞬間に鳴らす。セリフの間は自動で4割下げる。
- よく使う場面：「は！？」＝explosion_chudoon、だれもいない・しらける＝chiin_01、気づき・看板＝pikon、ふしぎ＝question_hatena_maou、待ち時間＝thinking_time、時間がたつ＝cuckoo_*、指さし＝shakiin_01、のんき＝sparkle_kirakira_01・xylophone_transition、終わり＝chin_bell_failure_sad_ending
