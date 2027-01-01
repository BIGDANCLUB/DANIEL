import sys
sys.path.insert(0,'../shrine')
from model import *
d,b=read('../out/minase_v8.vrm')
a=lambda i:array(d,b,i)
print(d.keys(),len(json.dumps(d['extras'])),len(d['skins']),d['scenes'])
for i,n in enumerate(d['nodes']):
 if i<84:
  print(i,n['name'],(-a(d['skins'][0]['inverseBindMatrices'])[i,12:15]*1000).round(1));continue
 m=d['meshes'][n['mesh']]
 for p in m['primitives']:
  P=a(p['attributes']['POSITION'])*1000
  acc=list(p['attributes'].values())+[p['indices']]+[v for t in p.get('targets',[]) for v in t.values()]
  print(i,n['name'],n.get('skin'),d['materials'][p['material']]['name'],len(P),P.min(0).round(),P.max(0).round(),len(p.get('targets',[])),round(sum(d['bufferViews'][d['accessors'][k]['bufferView']]['byteLength'] for k in acc if 'bufferView' in d['accessors'][k])/1e6,3))
for im in d['images']:print(im.get('name'),d['bufferViews'][im['bufferView']]['byteLength'])
print(d['extensions']['VRMC_vrm']['expressions']['custom'].get('seatDrape'))
