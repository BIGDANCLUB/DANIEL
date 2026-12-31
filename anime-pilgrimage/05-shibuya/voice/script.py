"""Narration of the Shibuya guide (film 5). Marks as in film 4: "|" next subtitle, *...* highlighted, {spoken~written}.
  python3 script.py <model folder> [speed] [voice]   -> lines/*.wav + lines/lines.json (then run mix.py)"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../voice')
sp = importlib.util.spec_from_file_location('script4', HERE + '/../../04-slamdunk-long/voice/script.py'); s4 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s4); spoken, captions = s4.spoken, s4.captions
SAY = {'Shibuya': '[Shibuya](/ʃˈibujˌɑ/)', 'Shinjuku': '[Shinjuku](/ʃˈinʤukˌu/)', 'Jujutsu': '[Jujutsu](/ʤˈuʤˌutsu/)', 'Kaisen': '[Kaisen](/kˈIsˌɛn/)', 'Meiji': '[Meiji](/mˈAʤi/)'}
LINES = [
    ('o1', "This is *Shibuya.*| Not a set, not a drawing.| A *real place,* in the middle of Tokyo."),
    ('o2', "*Jujutsu Kaisen* carried its name| to fans *all over the world.*| Today, we fly the *actual streets.*"),
    ('o3', "Take the buildings away,| and you find its secret:| a *valley.*"),
    ('o4', "Every hill runs *down* to the station."),
    ('o5', "Put the city back,| and it climbs *{two hundred and thirty meters~230 meters}* into the sky."),
    ('o6', "Beyond it, a forest *planted by hand,*| and the towers of *Shinjuku.*"),
    ('o7', "*Eight real stops,*| and you can visit every one.| *Let's fly.*"),
]
if __name__ == '__main__':
    import voice
    voice.SAY = SAY; voice.LINES = [(k, spoken(s)) for k, s in LINES]; print(sum(len(t.split()) for _, t in voice.LINES), 'words')
    sys.argv = ['voice.py', sys.argv[1], 'lines', HERE + '/lines', sys.argv[3] if len(sys.argv) > 3 else 'am_fenrir', sys.argv[2] if len(sys.argv) > 2 else '1.12']; voice.main()
