"""Fetch only the CC0 environment and pavement used by the preview."""
from pathlib import Path
import hashlib, json, subprocess, sys
out=Path('.cache/light')
out.mkdir(parents=True,exist_ok=True)
def fetch(asset, entries):
    meta=out/(asset+'.json')
    if not meta.exists():
        subprocess.run(['curl','--retry','2','-fsSL','https://api.polyhaven.com/files/'+asset,'-o',str(meta)],check=True)
    files=json.loads(meta.read_text())
    for kind,scale,ext in entries:
        entry=files[kind][scale][ext]
        url=entry['url']
        assert url.startswith('https://dl.polyhaven.org/file/ph-assets/')
        dest=out/url.split('/')[-1]
        if not dest.exists() or dest.stat().st_size!=entry['size']:
            subprocess.run(['curl','--retry','2','-fsSL',url,'-o',str(dest)],check=True)
        assert hashlib.md5(dest.read_bytes()).hexdigest()==entry['md5'],dest
        print(dest,entry['md5'],flush=True)
if __name__=='__main__':
    fetch('asphalt_02',[(n,'2k','jpg') for n in ['Diffuse','nor_gl']])
    for name in (sys.argv[1:] or ['studio_garden','symmetrical_garden']):
        fetch(name,[('hdri',k,'hdr') for k in ('2k','4k')])
