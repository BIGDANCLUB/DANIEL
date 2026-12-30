"""候補を3回ずつ聞かせて平均。 vote.py ファイル..."""
import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor as TP
sys.path.insert(0,'.')
import wave
from polish import load,tight,R
T={m['n']:m['text'] for m in json.load(open('lines.json'))}
Q='コメディのショートアニメのセリフ「%s」です。標準語の話者として、きびしく聞き、JSONだけ返す：{"acc":単語のアクセント・文のイントネーションの正しさ0-10,"nat":人の声として自然か0-10,"emo":感情が出ているか0-10}'
def g(f):
    o=subprocess.run(['python3','/tmp/claude-0/s/472038201879/scratchpad/judge9.py',f,Q%T[f.split('/')[-1][:2]]],capture_output=True,text=True).stdout
    try: d=json.loads(o[o.index('{'):o.rindex('}')+1]); return f,[float(d[k]) for k in('acc','nat','emo')]
    except Exception: return f,None
F=sys.argv[1:]; O={f:[] for f in F}
with TP(24) as e:
    for f,d in e.map(g,F*3):
        if d: O[f].append(d)
for f in F: a=O[f]; print(f.split('/')[-1][:-4],[round(sum(x[i] for x in a)/len(a),1) for i in range(3)] if a else '×',round(len(tight(load(f)))/R,2))
