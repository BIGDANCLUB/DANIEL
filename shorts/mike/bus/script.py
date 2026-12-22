from pathlib import Path
import sys, re
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
W=ROOT/'_work/mike/bus'
W.mkdir(exist_ok=True,parents=True)
LINES=[re.sub(r'^\d+\. |\*\*','',line) for line in (HERE/'ASTRA_FILM_BRIEF.md').read_text().split('## 台本')[1].split('## 画')[0].splitlines() if re.match(r'^\d+\. ',line)]
assert len(LINES)==13
def words(t):
    return re.findall("[a-z]+(?:'[a-z]+)?",t.lower().replace('’',"'").replace("911","nine one one").replace("77%","seventy seven percent").replace("seatbelt","seat belt"))
