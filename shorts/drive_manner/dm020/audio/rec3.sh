cd /home/user/DANIEL/shorts/drive_manner/dm020/audio
python3 one.py emo_w1.json eg gemini-2.5-pro-preview-tts 6 > takes/w1.log 2>&1 & FROM=6 python3 one.py emo_w1.json eg gemini-2.5-pro-preview-tts 12 > takes/w2.log 2>&1 & wait; tail -qn1 takes/w?.log; python3 hear_emo.py 14 16 18 19 21 > /tmp/claude-0/s/472038201879/scratchpad/h20c.txt 2>&1
