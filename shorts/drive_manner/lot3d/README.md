# DM-011 の舞台（lot3d）：8話の保育園の送迎用駐車場
- stage.mjs：pickup3d/out/pickup.glb に、駐車3台（キララの白いワゴン・ママ友のピンクと紫の軽）、道に並ぶ6台（先頭は別のママの朱色の車。s.come で到着、s.queue で台数）、「停車も禁止！」の看板を置く。
- look.mjs（**ユーザー決定・2026-12-26「この見た目でよい」**）：先生＝staff_v2（オレンジのエプロン）、ママ友A＝mob2（金髪・ピンク）、ママ友B＝mob2（黒髪・黄色・丸めがね）、別のママ＝mob2 のまま（車の中）。
- 見る：`node probe.cjs /lot3d/lab.mjs views '{"list":[[[目],[見る先],画角,上から?]]}'`
- 次：cast.mjs（演技）、cameras.mjs、views.mjs、dm011/film（dm010/film を元に）。
