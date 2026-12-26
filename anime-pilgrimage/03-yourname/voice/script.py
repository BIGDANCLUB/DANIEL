"""Narration of "Your Name in Real Life". Each line: key, spoken text, subtitles ("|" = next subtitle, in step with the speech).
  python3 script.py <model folder> [speed] [voice]   -> lines/*.wav + lines/lines.json (then run mix.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../voice')
SAY = {
    'Hida-Furukawa': '[Hida](/hˈidɑ/) [Furukawa](/fˌuɹukˈɑwɑ/)', 'Hida': '[Hida](/hˈidɑ/)', 'Yotsuya': '[Yotsuya](/jˈOtsujˌɑ/)', 'Suga': '[Suga](/sˈuɡɑ/)', 'Shinanomachi': '[Shinanomachi](/ʃˌinɑnOmˈɑʧi/)',
    'Taki': '[Taki](/tˈɑki/)', 'Mitsuha': '[Mitsuha](/mˈitsuhɑ/)', 'Itomori': '[Itomori](/ˌitOmˈOɹi/)', 'Makoto Shinkai': '[Makoto](/mɑkˈOtO/) [Shinkai](/ʃˈinkI/)', 'Matsubara': '[Matsubara](/mˌɑtsubˈɑɹɑ/)', 'Nagano': '[Nagano](/nˈɑɡɑnO/)',
}
LINES = [
    ('i1', 'The stairs from the ending of Your Name are real.', 'The stairs from the ending<br>of <b>Your Name</b> are real.'),
    ('i2', "They're right here, in Yotsuya, Tokyo.", "They're right here,<br>in <b>Yotsuya, Tokyo.</b>"),
    ('s1a', "Spot one: Suga Shrine. This stairway is on the film's key visual, and it's where the last scene takes place.",
     "Spot one: <b>Suga Shrine.</b>|This stairway is on<br>the film's <b>key visual,</b>|and it's where the<br><b>last scene</b> takes place."),
    ('s1b', 'People live all around here, and neighbors have complained about noise, so please keep your voice down.',
     'People live all around here,|and neighbors have<br>complained about noise,|so please keep your<br><b>voice down.</b>'),
    ('s2a', 'Now fly south over the rooftops, just seven hundred meters, to spot two:', 'Now fly south<br>over the rooftops,|just <b>700 meters,</b><br>to spot two:'),
    ('s2b', 'the green footbridge at Shinanomachi Station, which also appears in the film.', 'the <b>green footbridge</b><br>at Shinanomachi Station,|which also appears<br>in the film.'),
    ('f1', 'Then we leave Tokyo behind. Like Taki, we head for the mountains of Hida, about two hundred and forty kilometers away.',
     'Then we leave<br>Tokyo behind.|Like Taki, we head for<br>the mountains of <b>Hida,</b>|about <b>240 kilometers</b> away.'),
    ('s3a', 'Spot three: Hida-Furukawa Station, the model for the station where Taki arrives to look for Mitsuha.',
     'Spot three:<br><b>Hida-Furukawa Station,</b>|the model for the station<br>where Taki arrives|to look for <b>Mitsuha.</b>'),
    ('s3b', "The city library is real too. It's the model for the one where he looks up her town. Ask at the counter before you take photos.",
     "The <b>city library</b><br>is real too.|It's the model for the one<br>where he looks up her town.|<b>Ask at the counter</b><br>before you take photos."),
    ('s4a', "But that town, Itomori, isn't on any map. It's fictional.", "But that town, <b>Itomori,</b><br>isn't on any map.|It's <b>fictional.</b>"),
    ('s4b', 'So, spot four: Lake Matsubara, in Nagano. Director Makoto Shinkai is from this town, and this lake was reportedly his first image for the one in the film.',
     'So, spot four:<br><b>Lake Matsubara,</b> in Nagano.|Director <b>Makoto Shinkai</b><br>is from this town,|and this lake was<br>reportedly his <b>first image</b>|for the one in the film.'),
    ('end', 'Which anime should we map next? Tell us in the comments!', 'Which anime should we<br><b>map next?</b>|Tell us in<br><b>the comments!</b>'),
]
if __name__ == '__main__':
    import voice
    voice.SAY = SAY; voice.LINES = [l[:2] for l in LINES]
    sys.argv = ['voice.py', sys.argv[1], 'lines', HERE + '/lines', sys.argv[3] if len(sys.argv) > 3 else 'am_fenrir', sys.argv[2] if len(sys.argv) > 2 else '1.15']; voice.main()
