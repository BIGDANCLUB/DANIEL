# DM-026「大型車の場所に 停める男」の舞台と演技
yard3d（駐車場・トラック）を使う。stage.mjs＝車の動き・時計・カーテン、cast.mjs＝金森（運転席／立ち）・運転手（運転席／ベッド）・案内所の人・小さい車の男、cameras.mjs＝画、views.mjs＝光（#18 からは自作の夕焼け空）。
- 番号 '11b' は num() で 11.5 として扱う。
- 試し：`python3 shots.py .tmp/x.jpg 番号:カメラ:秒[:進み]`。突き抜け：`node probe.cjs /ogata3d/pierce.mjs check '{"ns":[1,2]}'`（ハンドルを握る指だけが残る）。動きの飛び：`smooth.mjs`。
- トラックの運転手は、座る位置を前へ5cm出す（腕の長さ）。
