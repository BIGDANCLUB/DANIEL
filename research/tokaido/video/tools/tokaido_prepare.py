"""駅別 PLATEAU の展開。取得ツールの実行は不要。"""
from geo_build import *
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
def read(p):
    return json.loads(p.read_text(encoding="utf8"))
src=(ROOT/'graphics/stations.js').read_text('utf-8')
stations={s['name']:s for s in json.loads(src[src.index('['):src.rindex(']')+1])}
manifest=read(RAW/'manifest.json')
if __name__=='__main__':
    print("missing tiles", [t['file'] for t in manifest['tiles'] if not (RAW/t['file']).exists()])
    for n,items in manifest['stations'].items():
        st=stations[n]
        if items and (not sys.argv[1:] or n in sys.argv[1:]):
            build(n,st,dict(manifest,radius_m=1080 if n=='熱海' else 945))
