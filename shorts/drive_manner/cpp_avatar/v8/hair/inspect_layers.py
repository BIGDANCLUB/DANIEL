import sys,json,subprocess
from sheets import make
col={}
for p in make().values():
    name=p.name
    c=None
    if name.startswith('Behind'):c='#127e87'
    if name.startswith('Split'):c=('#c6b406' if 'Left' in name else '#d58005') if '5' in name else '#997405'
    if 'Layer' in name:c='#1d9b98'
    if name.startswith('Drape'):c=['#e97530','#f3b337','#ecca2b','#ceae18','#ac8011','#8e6a22'][int(name[-1])]
    if name.startswith('Temple'):c=['#de3763','#ee6588','#bb2c87','#a21f68','#9a1f67','#880f56','#730647'][min(int(name[-1]),6)]
    if name.startswith('Fly'):c='#b922f0'
    if name.startswith('Trace'):c='#1633fc'
    if name.startswith('End'):c='#ab7325'
    if name.startswith('Silk'):c='#84d4fe'
    if name.startswith('Shoulder.'):c='#4e062c' if '.Fine.' in name else ['#316190','#326296','#4c82b2','#689ddf'][int(name[-1])]
    if name=='Nape':c='#443e65'
    if name=='Foundation':c='#27f246'
    if c:col[int(round(p.col[0,0,2]*255))]=c
subprocess.run(['node','probe.cjs','/cpp_avatar/v8/hair/diagnostic.mjs','diagnose',json.dumps(dict(ids=col))],check=True)
