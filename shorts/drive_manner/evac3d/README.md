# DM-019「救急車の通し方・上級編」の舞台
- 大通りと交差点＝jam3d/out/cross.glb、一方通行＝oneway3d/out/oneway.glb（stage.mjs の widen で道幅を 3.4m → 5.3m に広げる）、救急車＝ambulance3d、水無瀬＝v8（cpp_avatar/minase8.mjs）。
- stage.mjs：4つのよけ方と、金森がふさぐ場面。XM＝その1とオチの水無瀬の場所、X2＝その2、RX・RZ＝道のわきの金森。signal＝どの車にも付けられるウインカー。
- cast.mjs：水無瀬はひとり言（前かミラーを見る。両手はハンドル）。隊員はヘルメットとマスク（mob1 の色ちがい）。
- jam3d/marks.mjs に type 'wave'（スピーカーの大きな声）を足した。
- 確かめ：`node probe.cjs /evac3d/lab.mjs shots '{"list":[["10","moses",0.9]]}'` → .tmp/shots.jpg。**書き出しは JOBS=2 まで**（3だとメモリが足りなくなる）。
