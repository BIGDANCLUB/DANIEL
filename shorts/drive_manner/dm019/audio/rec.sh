cd /home/user/DANIEL/shorts/drive_manner/dm019/audio
python3 one.py tts_a.json ra gemini-2.5-pro-preview-tts 8 > takes/a.log 2>&1 & python3 one.py tts_b.json ra gemini-2.5-pro-preview-tts 8 > takes/b.log 2>&1 & python3 one.py tts_k.json ra gemini-3.1-flash-tts-preview 8 > takes/k.log 2>&1 & wait
tail -qn1 takes/[abk].log; ls takes/*.wav | wc -l
