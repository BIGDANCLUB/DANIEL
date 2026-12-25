# 録音がまだない4本に、似た長さの声を仮に入れる（本物が録れたら消す）
cd takes; for p in 04b_kirara:04_kirara_b 11b_teacher:11_teacher_a 18b_police:16_police_a 22b_friend:05_friend_a 05b_friend:05_friend_a 07b_mama:07_mama_b 10b_teacher:21_teacher_b 19b_friend:05b_friend_tmp; do cp ${p#*:}.wav ${p%:*}_tmp.wav; done
