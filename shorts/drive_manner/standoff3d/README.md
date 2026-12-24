# DM-009 の舞台（standoff3d）
stage.mjs：5話の oneway3d を借り、標識（NoEntry303・OneWay326A）と路面の矢印を隠す。West1 を x −3.5 へ下げ、POCKET（幅3.45m・長さ約10.5m）の空きを作る。金森の黒いミニバン VAN（z 22.5、+Z 向き。後ろは大通り）、キララの白いワゴン WAGON（z 27.86、−Z 向き。後ろの窓は真っ黒、前と運転席まわりは透明）。s.queue で後ろの車4台を出す。
見る：`node probe.cjs /standoff3d/lab.mjs views '{"list":[[[目],[見る先],画角,上から?,{状態}]]}'` → .tmp/views.jpg
次：cast.mjs（金森：窓を開けて言い合う、敬語の笑顔→怒鳴る→絶叫→やけくそ。キララ：低く冷たく、腕組み・爪を見る・あご・指さし・窓を閉める）、カメラ、dm009/film（dm008/film を元に。かぶせの字幕2段）。
