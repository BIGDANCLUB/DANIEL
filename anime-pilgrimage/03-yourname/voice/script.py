"""Narration of "Your Name in Real Life". Each line: key, spoken text, subtitles ("|" = next subtitle, in step with the speech).
  python3 script.py <model folder> [speed] [voice]   -> lines/*.wav + lines/lines.json (then run mix.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../voice')
SAY = {
    'Hida-Furukawa': '[Hida](/hˈidɑ/) [Furukawa](/fˌuɹukˈɑwɑ/)', 'Hida': '[Hida](/hˈidɑ/)', 'Yotsuya': '[Yotsuya](/jˈOtsujˌɑ/)', 'Suga': '[Suga](/sˈuɡɑ/)', 'Shinanomachi': '[Shinanomachi](/ʃˌinɑnOmˈɑʧi/)',
    'Taki': '[Taki](/tˈɑki/)', 'Mitsuha': '[Mitsuha](/mˈitsuhɑ/)', 'Itomori': '[Itomori](/ˌitOmˈOɹi/)', 'Makoto Shinkai': '[Makoto](/mɑkˈOtO/) [Shinkai](/ʃˈinkI/)', 'Matsubara': '[Matsubara](/mˌɑtsubˈɑɹɑ/)', 'Nagano': '[Nagano](/nˈɑɡɑnO/)',
}
LINES = [
    ('h1', 'The stairs in Your Name? Real.', 'The stairs in<br><b>Your Name?</b>|The stairs in<br><b>Your Name? Real.</b>'),
    ('h2', 'This train station? Real.', 'This train station?|This train station?<br><b>Real.</b>'),
    ('h3', "But one place in the film does not exist.", 'But one place in the film|But one place in the film<br><b>does not exist.</b>'),
    ('s1a', "Spot one: Suga Shrine, Tokyo. The stairs are on the film's key visual, and in its last scene.",
     "Spot one:<br><b>Suga Shrine,</b> Tokyo.|The stairs are on<br>the film's <b>key visual,</b>|and in its <b>last scene.</b>"),
    ('s1b', 'People live right here, and they have complained about noise, so please keep your voice down.',
     'People live right here,|and they have<br>complained about noise,|so please keep your<br><b>voice down.</b>'),
    ('s2a', 'Now fly south over the rooftops, just seven hundred meters, to spot two:', 'Now fly south<br>over the rooftops,|just <b>700 meters,</b><br>to spot two:'),
    ('s2b', 'the green footbridge at Shinanomachi Station, which also appears in the film.', 'the <b>green footbridge</b><br>at Shinanomachi Station,|which also appears<br>in the film.'),
    ('f1', 'Then we leave Tokyo behind. Like Taki, we head for the mountains of Hida, about two hundred and forty kilometers away.',
     'Then we leave<br>Tokyo behind.|Like Taki, we head for<br>the mountains of <b>Hida,</b>|about <b>240 kilometers</b> away.'),
    ('s3a', 'Spot three: Hida-Furukawa Station, the model for the station where Taki arrives to look for Mitsuha.',
     'Spot three:<br><b>Hida-Furukawa Station,</b>|the model for the station<br>where Taki arrives|to look for <b>Mitsuha.</b>'),
    ('s3b', "The city library is real too. It's the model for the one where he looks up her town. Ask at the counter before you take photos.",
     "The <b>city library</b><br>is real too.|It's the model for the one<br>where he looks up her town.|<b>Ask at the counter</b><br>before you take photos."),
    ('s4a', "But her town, Itomori? That's the one that does not exist.", "But her town, <b>Itomori?</b>|That's the one that<br><b>does not exist.</b>"),
    ('s4b', 'So, spot four: Lake Matsubara, in Nagano. Director Makoto Shinkai is from this town, and this lake was reportedly his first image for the one in the film.',
     'So, spot four:<br><b>Lake Matsubara,</b> in Nagano.|Director <b>Makoto Shinkai</b><br>is from this town,|and this lake was<br>reportedly his <b>first image</b>|for the one in the film.'),
    ('end', 'Which anime should we map next? Tell us in the comments!', 'Which anime should we<br><b>map next?</b>|Tell us in<br><b>the comments!</b>'),
]
if __name__ == '__main__':
    import json, shutil, voice
    voice.SAY = SAY; ALL = [l[:2] for l in LINES]; HOOK = 3               # the first three lines are spoken slower: they must be understood at once
    voice.LINES = ALL
    sys.argv = ['voice.py', sys.argv[1], 'lines', HERE + '/lines', sys.argv[3] if len(sys.argv) > 3 else 'am_fenrir', sys.argv[2] if len(sys.argv) > 2 else '1.15']; voice.main()
    voice.LINES = ALL[:HOOK]; sys.argv[3] = HERE + '/lines/hook'; sys.argv[5] = '1.02'; voice.main(); j = lambda d: json.load(open(d + '/lines.json')); full, hook = j(HERE + '/lines'), j(HERE + '/lines/hook')
    for i, l in enumerate(hook['lines']): shutil.copy(f"{HERE}/lines/hook/{l['file']}", f"{HERE}/lines/{l['file']}"); full['lines'][i] = l
    json.dump(full, open(HERE + '/lines/lines.json', 'w'), indent=1)
