# DM-008 の舞台と人物（pickup3d）
- 舞台：`python3 streetset.py` → out/pickup.glb（Astra 作。塀の飾りはチューリップに変更）。空のワゴン：`python3 empty.py` → out/wagon_empty.glb。
- 子ども：`python3 child.py` → out/child.glb（約11秒。見本は art/child3d/spin/。**顔は作っていない**）。動き（しゃくり上げ・かかと・手）は child.mjs。
- 抱っこ：hug.mjs。HOLD に子の位置と左手首。毎コマ、胴に合わせて子と左腕を置き直す。右手は back（背中に添える）／take（指さす・わめく）。
- 演技：cast.mjs（キララ、警察官、水無瀬 v6、後ろの車の運転手）。カメラ：cameras.mjs。道の側から撮り、左がキララ、右が警察官。
- 部品だけ見る：`node probe.cjs lab.mjs sheet|hug '{...}'` → .tmp/*.jpg
- 本編：../dm008/film/make.sh preview|final（試し書きは約13分）
- 外部素材は CC0 の写真テクスチャ（Poly Haven、town3d と共通）だけ。
