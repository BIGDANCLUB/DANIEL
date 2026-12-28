# DM-018「渋滞の作り方」の舞台（四つ角の町）
- **out/cross.glb**：町だけ（Astra 作。cross.py で作る。143万三角形・35MB）。道の寸法は cross.py とこの下。
- **fleet.mjs / fleet.py / fleet/**：細かい車を軽くして、色ちがいで100台ならべる仕組み。`createFleet(root)` → `cars[i]`（Object3D）→ 毎コマ `sync(camera)`。ほかの話の渋滞・車列にも使える。
- stage.mjs：車の流れ・信号・置く／消す動き、赤い丸・矢印・名前の札の場所（state.marks）。cast.mjs：得田・金森・後ろの男女・水無瀬。cameras.mjs：iso＝空から、ほかは車の高さと車内。marks.mjs：しるしを2Dで描く。
- 大通り：X方向。z 5.25・1.75 が西（−X）へ、−1.75・−5.25 が東へ。交差する道は x ∓1.75。わき道は x 46（＋Z側だけ、大通りへ出る）。停止線は x ±11。
- 確かめ：`node probe.cjs /jam3d/lab.mjs shots '{"list":[["1","drop",1.0]]}'` → .tmp/shots.jpg
