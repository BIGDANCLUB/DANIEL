# DM-009 の舞台（standoff3d）
street.py（bpy）→ out/street.glb：**2台がピッタリ寄ればすれ違える道**（舗装5.1m）と、金森の真後ろの**十字路**、両側の家・塀・電柱。`python3 street.py` で約20秒。
stage.mjs：street.glb に、金森の黒いミニバン VAN（x 1.30＝左のふちまで寄っている、z 7.55、+Z 向き）と、キララの白いワゴン WAGON（x .12＝真ん中、z 12.55、−Z 向き。後ろの窓は真っ黒、前と運転席まわりは透明）を置く。「止まれ」・停止線・白線はキャンバスで描く。横切る車は 5話の oneway3d の流れを2車線に使う。Guide＝キララが寄る場所の黄色い点線と矢印（space・spaceTop の画だけ）。s.queue で並ぶ車5台を出す。
見る：`node probe.cjs /standoff3d/lab.mjs views '{"list":[[[目],[見る先],画角,上から?,{状態}]]}'` → .tmp/views.jpg
次：cast.mjs（金森：窓を開けて言い合う、敬語の笑顔→怒鳴る→絶叫→やけくそ。キララ：低く冷たく、腕組み・爪を見る・あご・指さし・窓を閉める）、カメラ、dm009/film（dm008/film を元に。かぶせの字幕2段）。
