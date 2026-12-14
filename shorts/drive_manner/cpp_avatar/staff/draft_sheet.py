from sheets import OUT, TMP, board, tile, label, save, green, muted
import json

proof = json.loads((OUT/'test_draft2.json').read_text())
width = 416
step = width + 14
page = board(6*step+70, 1030, '本編に重ねたときの見え方',
             '元のカメラ、字幕と発音の時刻を使いました。店員だけを確認用画面で入れ替えています。', 9)
for i,t in enumerate(proof['seconds']):
    x = 42+i*step
    tile(page,TMP/f'shot_{t}.jpg',x,195,width,740)
    label(page,x,975,'窓の外を示す' if i<3 else '首を横に振る',27,green,True)
    label(page,x+width,975,f'{t:.2f} 秒',24,muted,False,'rm')
save(page,'draft2')
