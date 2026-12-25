# DM-010 の舞台（sa3d）：高速道路のサービスエリア
- `python3 sa.py` → out/sa.glb（駐車場・壁・木・店・丘。約20秒）。
- stage.mjs：青い充電区画、充電器（画面・ケーブル）、看板、EV（exit3d の mob2_compact を青みの白に）、まわりの車、充電待ちの列（s.queue）、店の中（x=300 のソフトクリーム・おみやげ、x=330 の電池メーター）。s.arrive（金森のバック駐車 0→1）、s.ev（EVが来る 0→1）、s.plugged・left・done（充電）。
- cast.mjs：金森（運転席＝base.kanamori、立ち＝kanamori_v2.vrm）、EVの男（husband_v1 の髪・服の色を変えて丸めがね。look.mjs の EVMAN）、通行人（mob2・mob3）。
- 見る：`node probe.cjs /sa3d/lab.mjs shots '{"list":[["7","sStop"],…]}'` → .tmp/shots.jpg
