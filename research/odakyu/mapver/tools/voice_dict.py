"""VOICEVOX の辞書に駅名などの読みとアクセントを入れる（tts_voicevox.py の前に 1 回）。"""
import json,urllib.parse,urllib.request
E="http://127.0.0.1:50021"
W=[("小田急","オダキュウ",0),("相鉄線","ソウテツセン",0),("本厚木","ホンアツギ",3),("向ヶ丘遊園","ムコウガオカユウエン",8),("開成町","カイセイマチ",5),("開成","カイセイ",0),("代々木上原","ヨヨギウエハラ",5),("はるひ野","ハルヒノ",0),("下北線路街","シモキタセンロガイ",7)]
have={v["surface"] for v in json.load(urllib.request.urlopen(E+"/user_dict")).values()}
for s,p,a in W:
    if s.translate(str.maketrans("","")) in have:continue
    urllib.request.urlopen(urllib.request.Request(E+"/user_dict_word?"+urllib.parse.urlencode(dict(surface=s,pronunciation=p,accent_type=a,word_type="PROPER_NOUN",priority=9)),method="POST")).read()
print(len(json.load(urllib.request.urlopen(E+"/user_dict"))),"語")
