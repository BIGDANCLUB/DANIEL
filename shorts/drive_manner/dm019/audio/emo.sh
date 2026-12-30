cd /home/user/DANIEL/shorts/drive_manner/dm019/audio
P=gemini-2.5-pro-preview-tts; F=gemini-3.1-flash-tts-preview
python3 one.py emo_m1.json ea $P 6 > takes/e1.log 2>&1 & python3 one.py emo_m2.json ea $P 6 > takes/e2.log 2>&1 & python3 one.py emo_o.json ea $P 6 > takes/e3.log 2>&1 & python3 one.py emo_k.json ea $F 8 > takes/e4.log 2>&1 &
python3 one.py emo_m1.json eb $F 4 > takes/e5.log 2>&1 & python3 one.py emo_m2.json eb $F 4 > takes/e6.log 2>&1 & wait
tail -qn1 takes/e?.log; ls takes/*_e[ab]?.wav | wc -l
