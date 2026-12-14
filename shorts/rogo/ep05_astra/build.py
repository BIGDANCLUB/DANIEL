"""Run with python -B build.py [--voices] before film.py. Only --voices calls Gemini."""
import json
import os
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'ep05'
WORK = HERE.parents[2] / '_work/ep05_astra'
sys.path.insert(0, str(HERE.parent))
import gemini_voice
import story

# Extra room after a reaction, before a reply or in the lull between two scenes.
# Values are extra seconds, indexed by scene and spoken line, both from zero.
BREATH = {
    (0, 1): .3, (2, 0): .35, (4, 1): .45, (5, 0): .28, (8, 5): .3,
    (10, 5): .25, (12, 4): .4, (19, 4): .32, (23, 3): .5,
    (25, 5): .5, (26, 1): .9, (26, 2): .55, (26, 4): .76, (26, 5): .35,
    (26, 6): .82, (29, 1): .22, (31, 4): .32, (35, 6): .42,
    (36, 2): .65, (39, 1): .7, (39, 2): .64, (43, 5): .4, (43, 8): .52,
    (43, 10): .6, (45, 4): .6, (45, 5): .52, (49, 4): .42, (50, 1): .32,
    (51, 5): .52, (52, 2): .45, (52, 5): .6, (54, 2): 1.0, (55, 1): .7,
    (58, 0): .45, (58, 1): .4, (59, 1): .32, (59, 3): .47,
    (60, 2): .35, (60, 3): .84, (62, 0): .67, (62, 1): .7,
    (67, 4): .38, (68, 2): .44, (68, 3): .9, (69, 1): .4,
}


def build(allow_tts):
    cache = WORK / 'voice_gemini'
    cache.mkdir(parents=True, exist_ok=True)
    for name in ['out', 'preview', 'seg']:
        (WORK / name).mkdir(exist_ok=True)
    for name in ['config.json', 'script.txt', 'slides.json']:
        shutil.copyfile(HERE / name, WORK / name)
    for f in (OLD / 'voice_gemini').glob('*.wav'):
        if not (cache / f.name).exists():
            (cache / f.name).symlink_to(f)
    cfg = json.loads((WORK / 'config.json').read_text())
    cuts = story.expand_slides(WORK, story.parse(WORK))
    keys = [gemini_voice.key(cfg['voices'][v['who']], v['say'], v.get('tone'))
            for c in cuts for v in c['items'] if 'say' in v]
    new = [k for k in keys if not (cache / (k + '.wav')).is_symlink()]
    missing = [k for k in new if not (cache / (k + '.wav')).exists()]
    print(f'既存 {len(keys)-len(new)} 行、新規 {len(new)} 行、未生成 {len(missing)} 行')
    if len(new) > 40 or (missing and not allow_tts):
        raise SystemExit('Check new lines. To synthesize missing lines only, use --voices.')
    os.environ['TTS_BATCH'] = '1'
    tl = story.build(str(WORK))
    extra = 0
    for i, c in enumerate(tl['cuts']):
        c['start'] += extra
        c['items'] = [v for v in c['items'] if 'wav' in v]
        for j, v in enumerate(c['items']):
            v['t'] = round(v['t'] + extra, 3)
            extra += BREATH.get((i, j), 0)
        c['end'] += extra
    tl['duration'] = round((tl['duration'] + extra) * 30) / 30
    ch = [(int(c['start']), c['chapter'] or c['data']['title'])
          for c in tl['cuts'] if c['chapter'] or 'slide' in c]
    (WORK / 'chapters.txt').write_text(''.join(f'{s//60}:{s%60:02} {name}\n' for s, name in ch))
    (WORK / 'edit.json').write_text(json.dumps(tl, indent=1, ensure_ascii=False))
    print(tl['duration'])


if __name__ == '__main__':
    build('--voices' in sys.argv)
