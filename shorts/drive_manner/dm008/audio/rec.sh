cd /home/user/DANIEL/shorts/drive_manner/dm008/audio; M=gemini-3.8-flash-tts
python3 one.py takes_minase.json f $M 1 > takes/m.log 2>&1 &
python3 one.py takes_child.json f $M 1 > takes/n.log 2>&1 &
python3 one.py takes_kirara.json f $M 1 > takes/k.log 2>&1; python3 one.py takes_police.json f $M 1 > takes/p.log 2>&1; wait; tail -qn1 takes/?.log
