from mesh import *
import face,hair,detail,atlas
from collections import Counter
face.sculpt([])
detail.ears()
hair.make_hair()
finish()
atlas.layout()
for m in PARTS:
 if m.name not in ('Face','Ear.L'):continue
 st=Counter()
 for i,(f,chart) in enumerate(zip(m.f,m.charts)):
    region='ear'
    if m.name=='Face':
        if len(chart)==3:region='cap_top' if m.p[f[0],1]<100 else 'cap_bottom'
        elif min(chart[:,1])>.737:region='rims'+str(int((min(chart[:,1])-.737)/.012))
        elif max(chart[:,0])>.66:region='rear'
        else:region='front'
    else:
        region='rear' if chart[:,0].mean()>.644 else 'front'
    for a,b,c in ([chart[:3],chart[[0,2,3]]] if len(chart)==4 else [chart]):
        sign=np.sign((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
        st[(region,int(sign))]+=1
        if ((region=='front' and sign>0) or (region=='rear' and sign<0 and m.name!='Face')) and st[(region,int(sign))]<=5:print(m.name,region,i,f,chart.round(4))
 print(st)
