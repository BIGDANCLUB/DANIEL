"""Overture Maps（OpenStreetMap などを元にした公開地図）から、小田急線の範囲の地物をまとめて取る。
  python ov_raw.py <テーマ/種類> <near|region|wide>  → geo_raw/ov/<種類>_<範囲>.pkl
出典: © OpenStreetMap contributors, Overture Maps Foundation"""
import sys,json,pickle,math,pyarrow.parquet as pq,pyarrow.fs as fs,pyarrow.compute as pc
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;REL='release/2026-12-16.0'
theme,t=sys.argv[1].split('/');scope=sys.argv[2]
ST=json.load(open(ROOT/'geo_raw/plan_stations.json',encoding='utf-8'))
if scope=='near':
    r=2300 if t=='infrastructure' else 1450
    BB=[(s['lon']-r/90600,s['lat']-r/110946,s['lon']+r/90600,s['lat']+r/110946) for s in ST if s.get('scene')]
elif scope=='region':BB=[(138.98,35.03,139.88,35.80)]
else:BB=[(138.40,34.55,140.90,36.10)]
s3=fs.S3FileSystem(anonymous=True,region='us-west-2',request_timeout=30,connect_timeout=15)
fl=[f.path for f in s3.get_file_info(fs.FileSelector(f'overturemaps-us-west-2/{REL}/theme={theme}/type={t}'))]
hit=lambda x0,y0,x1,y1:any(x0<=b[2] and x1>=b[0] and y0<=b[3] and y1>=b[1] for b in BB)
def scan(p):
    m=pq.ParquetFile(p,filesystem=s3).metadata;ix={m.schema.column(i).path:i for i in range(m.num_columns)};o=[]
    for g in range(m.num_row_groups):
        r=m.row_group(g);st=lambda n:r.column(ix['bbox.'+n]).statistics
        if hit(st('xmin').min,st('ymin').min,st('xmax').max,st('ymax').max):o.append((p,g))
    return o
with ThreadPoolExecutor(12) as ex:hits=[h for o in ex.map(scan,fl) for h in o]
KEEP=dict(segment=['id','geometry','bbox','names','class','subtype','subclass','level_rules','road_flags','rail_flags','width_rules','routes'],
  building=['id','geometry','bbox','names','class','subtype','height','num_floors','is_underground','sources'])
def load(h):
    f=pq.ParquetFile(h[0],filesystem=s3);cols=KEEP.get(t) or [c for c in f.schema_arrow.names if c in('id','geometry','bbox','names','class','subtype','level','source_tags','sources','height','categories')]
    tb=f.read_row_group(h[1],columns=[c for c in cols if c in f.schema_arrow.names]);b=tb['bbox'];g=lambda n:pc.struct_field(b,n);k=None
    for q in BB:
        m=pc.and_(pc.and_(pc.less_equal(g('xmin'),q[2]),pc.greater_equal(g('xmax'),q[0])),pc.and_(pc.less_equal(g('ymin'),q[3]),pc.greater_equal(g('ymax'),q[1])))
        k=m if k is None else pc.or_(k,m)
    tb=tb.filter(k)
    if t=='segment' and scope!='near':
        pat='^(motorway|trunk|primary)$' if scope=='region' else '^(motorway|trunk)$'
        tb=tb.filter(pc.or_(pc.equal(tb['subtype'],'rail'),pc.fill_null(pc.match_substring_regex(tb['class'],pat),False)))
    return tb.drop_columns(['bbox']).to_pylist()
rows=[]
with ThreadPoolExecutor(5) as ex:
    for r in ex.map(load,hits):rows+=r
out=ROOT/'geo_raw/ov';out.mkdir(parents=True,exist_ok=True)
pickle.dump(rows,open(out/f'{t}_{scope}.pkl','wb'))
print(t,scope,len(hits),'区画',len(rows),'件',flush=True)
