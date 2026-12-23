"""Narration of "Evangelion in Real Life". Each line: key, spoken text, subtitles ("|" = next subtitle, in step with the speech).
  python3 script.py <model folder> [speed]   -> lines/*.wav + lines/lines.json (then run mix.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../voice')
SAY = {
    'Hakone-Yumoto': '[Hakone](/hˈɑkOnˌA/) [Yumoto](/jumˈOtO/)', 'Hakone': '[Hakone](/hˈɑkOnˌA/)', 'Evangelion': '[Evangelion](/ˌɛvænɡˈɛliən/)', 'Sengokuhara': '[Sengokuhara](/sˌɛnɡOkuhˈɑɹɑ/)',
    'Ashi': '[Ashi](/ˈɑʃi/)', 'Futago': '[Futago](/futˈɑɡO/)', 'Yashima': '[Yashima](/jˈɑʃimɑ/)', 'Owakudani': '[Owakudani](/ˌOwɑkudˈɑni/)', 'Shinji': '[Shinji](/ʃˈɪnʤi/)', 'Shinjuku': '[Shinjuku](/ʃˈɪnʤuku/)',
}
LINES = [
    ('i1', 'The real-life Tokyo-3 from Evangelion is right here:', 'The real-life <b>Tokyo-3</b><br>from Evangelion<br>is right here:'),
    ('i2', 'Hakone, in Kanagawa, Japan.', '<b>Hakone,</b><br>in Kanagawa, Japan.'),
    ('h1', "About eighty minutes from Shinjuku by train, it's famous for hot springs, Lake Ashi, and this view of Mount Fuji.",
     "About <b>80 minutes</b><br>from Shinjuku by train,|it's famous for<br>hot springs, <b>Lake Ashi,</b>|and this view<br>of <b>Mount Fuji.</b>"),
    ('intro', "It's all one volcano, with four Evangelion spots.", "It's all <b>one volcano,</b><br>with <b>four</b> Evangelion spots."),
    ('s1a', '''Spot one: Tokyo-3. In real life, it's quiet Sengokuhara.''', '''Spot one: <b>Tokyo-3.</b>|In real life, it's<br>quiet <b>Sengokuhara.</b>'''),
    ('s1b', 'But in the anime, a fortress city rises right here. And when an Angel attacks, its towers drop underground.',
     'But in the anime,|a <b>fortress city</b><br>rises right here.|And when an Angel attacks,<br>its towers <b>drop underground.</b>'),
    ('s2a', 'Now we cross the mountains to spot two: Mount Futago,', 'Now we cross the mountains<br>to spot two:|<b>Mount Futago,</b>'),
    ('s2b', 'the sniper position in Operation Yashima. One giant rifle, powered by all of Japan.',
     'the sniper position in<br><b>Operation Yashima.</b>|<b>One giant rifle,</b> powered<br>by all of Japan.'),
    ('s3a', 'Next, spot three: Owakudani, the steaming valley where Shinji is said to end up when he runs away.',
     'Next, spot three:<br><b>Owakudani,</b>|the steaming valley where<br>Shinji is said to end up|when he <b>runs away.</b>'),
    ('s3b', 'Today, a ropeway carries you right over it.', 'Today, a <b>ropeway</b><br>carries you right over it.'),
    ('s4a', 'Then we head down the mountain to spot four: Hakone-Yumoto Station.', 'Then we head down<br>the mountain to spot four:|<b>Hakone-Yumoto</b><br>Station.'),
    ('s4b', "Episode four ends at the old station building. It's been rebuilt since.", "Episode four ends at the<br><b>old station building.</b>|It's been <b>rebuilt</b> since."),
    ('m1', 'Mount Futago is closed to hikers, so enjoy it from a distance.', 'Mount Futago is<br><b>closed to hikers,</b>|so enjoy it<br><b>from a distance.</b>'),
    ('end', 'Which anime should we map next? Tell us in the comments!', 'Which anime should we<br><b>map next?</b>|Tell us in<br><b>the comments!</b>'),
]
if __name__ == '__main__':
    import voice
    voice.SAY = {**SAY, **{k: v for k, v in voice.SAY.items() if k in ('Kanagawa', 'Fuji')}}; voice.LINES = [l[:2] for l in LINES]
    sys.argv = ['voice.py', sys.argv[1], 'lines', HERE + '/lines', 'af_bella', sys.argv[2] if len(sys.argv) > 2 else '1.0']; voice.main()
