"""English narration with Kokoro (Apache-2.0 weights, run locally).
  python3 voice.py <model folder> sample <out> af_heart am_michael ...   -> one short sample per voice
  python3 voice.py <model folder> lines  <out> af_heart [speed]           -> one wav per script line + lines.json (lengths)
The model folder holds kokoro.onnx and voices.bin (GitHub: thewh1teagle/kokoro-onnx, model-files-v1.0).
"""
import json, os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from misaki import en

# Japanese names: sounds written out, close to the Japanese reading
SAY = {
    'Kamakura-Koko-Mae': '[Kamakura](/kˌɑmɑkˈuɹɑ/) [Koko](/kˈOkO/) [Mae](/mˈɑA/)',
    'Shonan': '[Shonan](/ʃˈOnˌɑn/)',
    'Fuji': '[Fuji](/fˈuʤi/)',
    'Kanagawa': '[Kanagawa](/kˌɑnɑɡˈɑwɑ/)',
    'Kamakura': '[Kamakura](/kˌɑmɑkˈuɹɑ/)',
    'Enoden': '[Enoden](/ˈAnOdˌɛn/)',
    'Ryonan': '[Ryonan](/ɹjˈOnɑn/)',
    'Akibadai': '[Akibadai](/ˌɑkibɑdˈI/)',
    'Kugenuma': '[Kugenuma](/kˌuɡAnˈumɑ/)',
}
LINES = [
    ('i1', 'The real-life inspiration for Slam Dunk is right here:'),
    ('i2', 'Shonan, in Kanagawa, Japan.'),
    ('i3', 'Shonan is famous for surfing, beaches, and this view of Mount Fuji.'),
    ('intro', 'Four Slam Dunk spots, one coastline near Tokyo.'),
    ('s1a', 'Spot one: the crossing from the anime opening.'),
    ('s1b', 'Kamakura-Koko-Mae, on the Enoden line.'),
    ('s2a', 'Up the hill is Kamakura High School.'),
    ('s2b', "Fans say it's the model for Ryonan High."),
    ('s3a', 'Inland, Akibadai Gymnasium:'),
    ('s3b', 'said to be the model for a game venue.'),
    ('s4a', 'And Kugenuma Beach,'),
    ('s4b', "said to be the setting of the manga's final chapter."),
    ('m1', 'Please stay off the road.'),
    ('m2', 'Use the photo spot in the park next door.'),
    ('end', 'Which anime should we map next?'),
]
RATE = 24000


def mark(text):
    out, i = '', 0
    while i < len(text):
        k = next((k for k in SAY if text.startswith(k, i)), None)
        out, i = (out + SAY[k], i + len(k)) if k else (out + text[i], i + 1)
    return out


def trim(a, floor=0.004):
    k = np.flatnonzero(np.abs(a) > floor)
    a = a[max(k[0] - 480, 0):k[-1] + 1200].copy()
    a[:240] *= np.linspace(0, 1, 240); a[-720:] *= np.linspace(1, 0, 720)
    return a


def main():
    folder, mode, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    tts = Kokoro(os.path.join(folder, 'kokoro.onnx'), os.path.join(folder, 'voices.bin'))
    g2p = {b: en.G2P(trf=False, british=b, fallback=None) for b in (False, True)}

    def say(text, voice, speed=1.0):
        ph = g2p[voice[0] == 'b'](mark(text))[0]
        assert '❓' not in ph, (text, ph)
        a, sr = tts.create(ph, voice=voice, speed=speed, is_phonemes=True, trim=False)
        assert sr == RATE
        return trim(np.asarray(a, 'f4')), ph

    if mode == 'sample':
        for v in sys.argv[4:]:
            parts = []
            for key, gap in (('hook1', .25), ('hook2', .45), ('intro', .5), ('s1b', .5), ('s2b', .0)):
                a, ph = say(dict(LINES)[key], v)
                if v == sys.argv[4]: print(key, ph)
                parts += [a, np.zeros(int(gap * RATE), 'f4')]
            a = np.concatenate(parts); sf.write(os.path.join(out, v + '.wav'), a / np.abs(a).max() * .8, RATE); print(v, round(len(a) / RATE, 2), 's')
    else:
        voice, speed, info = sys.argv[4], float(sys.argv[5]) if len(sys.argv) > 5 else 1.0, []
        for i, (key, text) in enumerate(LINES):
            a, ph = say(text, voice, speed); f = f'{i:02d}_{key}.wav'
            sf.write(os.path.join(out, f), a, RATE); info.append(dict(key=key, text=text, file=f, dur=round(len(a) / RATE, 3), phonemes=ph)); print(key, info[-1]['dur'], ph)
        json.dump(dict(voice=voice, speed=speed, lines=info), open(os.path.join(out, 'lines.json'), 'w'), ensure_ascii=False, indent=1)
        print('speech total', round(sum(l['dur'] for l in info), 1), 's')


if __name__ == '__main__':
    main()
