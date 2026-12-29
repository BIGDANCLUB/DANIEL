cd /home/user/DANIEL/shorts/drive_manner/dm019/audio
python3 one.py tts_a2.json rb gemini-2.5-pro-preview-tts 9 & python3 one.py tts_a2.json rc gemini-3.1-flash-tts-preview 4 & python3 one.py tts_b2.json rb gemini-2.5-pro-preview-tts 9 & python3 one.py tts_k2.json rb gemini-3.1-flash-tts-preview 9 & wait; ls takes/*_r[bc]?.wav | wc -l
