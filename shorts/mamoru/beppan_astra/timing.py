"""voice.py と同じ方法で声を作り、巻き戻しも声の尺に合わせる。"""
import json
import sys
from pathlib import Path
import script

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[2] / '_work'
PAGE = HERE.parent / 'paper/ba'
sys.path.insert(0, str(HERE.parent))
import voice

if __name__ == '__main__':
    for line in script.LINES:
        if line.pop('rewind', None):
            line['text'] = script.REWIND_Q
    voice.build(str(WORK))
    path = WORK / 'voice/timing.json'
    data = json.loads(path.read_text())
    cuts = {l['scene']: round((l['start'] - .08)*30) for l in data['lines']}
    ends = [*list(cuts.values())[1:], round(data['total']*30)]
    timing = {'hook': dict(nf=65, caps=[])}
    for line, end in zip(data['lines'], ends):
        name = line['scene']
        start = cuts[name]
        caps = [[round(c['t'] - start/30, 3), c['text']] for c in line['caps']]
        timing[name] = dict(frame=start, nf=end-start, caps=[] if name == 'rewind' else caps)
    (PAGE / 'timing.json').write_text(json.dumps(timing, ensure_ascii=False, indent=1)+'\n')
