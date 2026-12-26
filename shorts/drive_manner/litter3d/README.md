# DM-013 の舞台（litter3d）：9話の住宅街の道（standoff3d/out/street.glb）＋赤信号
- stage.mjs：金森のミニバン（1〜9は走行、10〜は赤信号で停車、29〜は夕方で車なし）、飛ぶごみ（s.toss）、落ちた缶（s.drop・s.lift）、車内にうまるごみ、ごみ袋、残クレの紙（letter）、ポイ捨てして通りすぎる車（s.pass）。
- cast.mjs：金森（運転席・夕方の立ち）、こわもての男（たすき・軍手・トング）。cameras.mjs・views.mjs・`python3 shots.py 出力.jpg 1:throw:.3 …`。
- メモリを多く使うので、ほかの書き出しと同時に shots.py を動かさない。
