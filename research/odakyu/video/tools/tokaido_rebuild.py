"""対象11駅を一時領域で生成・検査した後に描画用ファイルを更新。"""
import tokaido_dem as dem, tokaido_city as city
import tokaido_styles as styles, tokaido_bldg_audit as audit
import os,shutil
def build():
    geo=city.GEO
    work=city.RAW/'built'/'v4'
    work.mkdir(exist_ok=True,parents=True)
    city.GEO=dem.GEO=audit.GEO=work
    paths=[]
    for name,st in city.stations.items():
        if name not in city.supplement:continue
        city.build_city(name)
        slug=st['slug']
        paths.extend(work/(slug+s) for s in ['.glb','.json','_ground.json']+(['.floor','.dem','_terrain.jpg'] if name in city.terrain else []))
    audit.main()
    for r in city.read(audit.DEST/'buildings.json').values():
        assert not r['overlaps'] and not r['unjoined']
    for path in paths:
        dest=geo/path.name
        if dest.read_bytes()==path.read_bytes():continue
        tmp=geo/(path.name+'.stage')
        shutil.copyfile(path,tmp)
        os.replace(tmp,dest)
    city.GEO=dem.GEO=audit.GEO=geo
    styles.main()
    print('11駅更新済み',flush=True)
if __name__=='__main__':build()
