# DM-027「フェリーの列に 停める男」の舞台と演技
ferry3d（港・船・島）を使う。場所は stage.mjs の placeOf(番号, 画) で切り替わる：port 港／diner 食堂／hold 車両甲板／shut ランプが閉まる外の画／deck 客の甲板／sail 海の上の船／isle 島。
- 配役：係員＝staff_v3（青い作業服・黄色い帽子）、現場のおじさん＝kowamote_v2＋作業ジャンパー・タオル・ヘルメット（ojisan.mjs。サングラスなし）、船員＝husband_v2（紺・白い帽子）、後ろの車の男＝mob1_v2、客＝mob2_v2・tokuda_v2、島の人＝mob3_v2。
- 食堂は港の建物の場所へ動かして、窓の外の車を一緒に撮る（ROOM）。箸と伝票は手に付け替える。
- 試し：`python3 shots.py .tmp/x.jpg 番号:カメラ:秒[:進み]`。突き抜け：pierce.mjs（番号を分けて流す。全部いっぺんは時間切れになる）。動きの飛び：smooth.mjs。
