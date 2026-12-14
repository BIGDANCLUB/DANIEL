"""Join the 30 fps scenes without re-encoding, then make the size-limited copy."""
import argparse
import hashlib
import subprocess
from film import FPS, WORK, cuts, starts, segment_path

OUT = WORK / 'out'
MAIN = OUT / 'ROGO-005_astra.mp4'
SMALL = OUT / 'ROGO-005_astra_release.mp4'
STATS = WORK / 'x264'
LEVEL = 'volume=7.4dB,alimiter=limit=0.74:level=0:latency=1:attack=6:release=70'


def ff(*args):
    subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-loglevel', 'error', '-y',
                    *map(str,args)], cwd=WORK, check=True)


def master():
    # Explicit durations avoid accumulation of MP4 millisecond rounding.
    segments = WORK / 'segments.txt'
    rows = []
    for i in range(len(cuts)):
        path = segment_path(i)
        if not path.is_file():
            raise FileNotFoundError(path)
        rows.append(f"file '{path}'\nduration {(starts[i+1]-starts[i])/FPS:.9f}\n")
    segments.write_text(''.join(rows))
    tmp = WORK / 'master.part.mp4'
    ff('-f','concat','-safe',0,'-i',segments,'-i','mix.wav',
       '-map','0:v:0','-map','1:a:0','-c:v','copy','-af',LEVEL,
       '-c:a','aac','-b:a','192k','-movflags','+faststart',tmp)
    tmp.replace(MAIN)
    print(MAIN, MAIN.stat().st_size, flush=True)


def release(kbps):
    # Restart at a scene boundary after an interrupted encode. Allocate a
    # larger budget to detailed, moving shots than to the two static tables.
    bounds = [0, 6, 9, 12, 17, 20, 25, 27, 30, 34, 37, 42, 44,
              48, 51, 53, 59, 63, 64, 65, 68, len(cuts)]
    groups = list(zip(bounds, bounds[1:]))
    spans = [starts[b]-starts[a] for a,b in groups]
    sources = [segment_path(i) for i in range(len(cuts))]
    weights = [(sum(p.stat().st_size for p in sources[a:b])/span)**.5
               for (a,b),span in zip(groups, spans)]
    mean = sum(x*n for x,n in zip(weights, spans))/sum(spans)
    parts = WORK / 'compressed'
    parts.mkdir(exist_ok=True)
    rows = []
    for (a,b), span, weight in zip(groups, spans, weights):
        # The candlelit meeting reuses a close-up for most of the scene.
        # Save room here for the AAC track and MP4 sample tables.
        rate = round(kbps*weight/mean*(.85 if a == 42 else 1))
        options = ['-ss',f'{starts[a]/FPS:.9f}','-i',MAIN,'-map','0:v:0',
                   '-frames:v',span,'-c:v','libx264','-preset','veryfast',
                   '-pix_fmt','yuv420p','-b:v',f'{rate}k','-g',600,
                   '-x264-params','qcomp=0.72:aq-mode=3','-passlogfile',STATS]
        signature = hashlib.sha256(str((sources[a:b],options)).encode()).hexdigest()[:12]
        path = parts / f'{a:02}_{signature}.mp4'
        rows.append(f"file '{path}'\nduration {span/FPS:.9f}\n")
        if path.is_file():
            continue
        print(f'{a:02}-{b-1:02}  libx264 2-pass, {rate} kb/s', flush=True)
        ff(*options,'-pass','1','-progress','pass1.log','-f','null','-')
        tmp = parts / 'encoding.part.mp4'
        ff(*options,'-pass','2','-progress','pass2.log',tmp)
        tmp.replace(path)
    listing = parts / 'list.txt'
    listing.write_text(''.join(rows))
    tmp = WORK / 'release.part.mp4'
    # Encode the entire soundtrack only once, from the original PCM.
    ff('-f','concat','-safe',0,'-i',listing,'-i','mix.wav',
       '-map','0:v:0','-map','1:a:0','-c:v','copy','-af',LEVEL,
       '-c:a','aac','-b:a','128k','-movflags','+faststart',tmp)
    size = tmp.stat().st_size
    if size > 86_000_000:
        raise ValueError(f'{size} bytes. Retry both passes with a lower --kbps')
    tmp.replace(SMALL)
    print(SMALL, size, flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('stage', choices=['master','release','both'], default='both', nargs='?')
    p.add_argument('--kbps', type=int, default=451)
    args = p.parse_args()
    if args.stage != 'release':
        master()
    if args.stage != 'master':
        release(args.kbps)
