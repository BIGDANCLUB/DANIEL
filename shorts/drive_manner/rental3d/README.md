# DM-028「レンタカーを あおる男」の舞台
- 大通り＝jam3d/out/cross.glb（西へ進む。左車線 z 5.25＝水無瀬、右車線 z 1.75＝男）、駐車場＝market3d（LOT x=500）、書類とメーター＝BOARD x=900 の板。
- レンタカー＝cars_v2 の kei_mint を白に（札「レンタカー」・「わ」ナンバー・前後のドラレコ・電話の台）。黒い車＝sedan。scratch()＝車の側面に沿う傷（どの車にも使える）。
- 男＝cpp_avatar/sorikomi（man.mjs で読み込み先を決める）。水無瀬＝minase8。警察官＝police_v3。店員は声だけ。
- 見る：`python3 shots.py .tmp/a.jpg 8:yell:.8 …`（番号:カメラ:声が始まってからの秒:画の進み。マイナス＝声の前の画）。
