import json,sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,"/home/user/DANIEL/.claude/skills/gemini-tts-batch/scripts"); import gemini_tts_batch as G
c=json.load(open('v6_a.json')); st=c['voices']['kirara']['style']
def f(a):
    k,(s,t)=a
    try: p,r=G._tts(dict(model=c['model'],voice='Zephyr'),G.prompt_for(st,c['common'],[(s,t)])); G._write(f'v6/17_{k}.wav',G.trim(p,r),r); return k
    except BaseException as e: return str(e)[:100]
V=json.load(open('v6/17v.json'))
with ThreadPoolExecutor(3) as ex: print(list(ex.map(f,zip('def',V))))
