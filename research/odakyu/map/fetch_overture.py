import sys,json,pyarrow.parquet as pq,pyarrow.fs as fs,pyarrow.compute as pc,shapely
from concurrent.futures import ThreadPoolExecutor
theme,t=sys.argv[1].split('/');B=(139.12,35.22,139.72,35.71);pat=sys.argv[2];out=sys.argv[3]
s=fs.S3FileSystem(anonymous=True,region='us-west-2',request_timeout=20)
rel=open('rel.txt').read().strip()
fl=[f.path for f in s.get_file_info(fs.FileSelector(f'overturemaps-us-west-2/{rel}/theme={theme}/type={t}'))]
def scan(p):
    m=pq.ParquetFile(p,filesystem=s).metadata;ix={m.schema.column(i).path:i for i in range(m.num_columns)};o=[]
    for g in range(m.num_row_groups):
        r=m.row_group(g);st=lambda n:r.column(ix['bbox.'+n]).statistics
        if st('xmin').min<=B[2] and st('xmax').max>=B[0] and st('ymin').min<=B[3] and st('ymax').max>=B[1]:o.append(g)
    return p,o
feats=[]
with ThreadPoolExecutor(24) as ex: hits=[h for h in ex.map(scan,fl) if h[1]]
def load(h):
    f=pq.ParquetFile(h[0],filesystem=s);cols=[c for c in ['geometry','bbox','names','class','subtype'] if c in f.schema_arrow.names]
    tb=f.read_row_groups(h[1],columns=cols);b=tb['bbox'];g=lambda n:pc.struct_field(b,n)
    k=pc.and_(pc.and_(pc.less_equal(g('xmin'),B[2]),pc.greater_equal(g('xmax'),B[0])),pc.and_(pc.less_equal(g('ymin'),B[3]),pc.greater_equal(g('ymax'),B[1])))
    tb=tb.filter(k);c=tb['class'];return tb.filter(pc.fill_null(pc.match_substring_regex(c,pat),False)).to_pylist()
with ThreadPoolExecutor(6) as ex:
    for rows in ex.map(load,hits):
        for r in rows:
            geo=shapely.from_wkb(r.pop('geometry'));r.pop('bbox');r['name']=(r.pop('names',None) or {}).get('primary')
            feats.append(dict(type='Feature',properties=r,geometry=shapely.geometry.mapping(geo)))
json.dump(dict(type='FeatureCollection',features=feats),open(out,'w'),ensure_ascii=False)
print(t,len(fl),'files',len(hits),'hit',len(feats),'features',[f['properties']['name'] for f in feats if f['properties']['name']][:12])
