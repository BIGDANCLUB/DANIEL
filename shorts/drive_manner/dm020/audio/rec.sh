cd /home/user/DANIEL/shorts/drive_manner/dm020/audio
P=gemini-2.5-pro-preview-tts; F=gemini-3.1-flash-tts-preview
for x in "k1 ea $P 7" "k2 ea $P 7" "t ea $P 6" "t eb $F 5" "o ea $P 6" "o eb $F 3"; do set -- $x; python3 one.py emo_$1.json $2 $3 $4 > takes/$1$2.log 2>&1 & done; wait; tail -qn1 takes/*.log; ls takes/*.wav | wc -l
