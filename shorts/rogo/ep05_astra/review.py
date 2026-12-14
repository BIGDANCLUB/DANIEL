"""Check the encoded movie end to end. Save small frames with their times."""
import json
import subprocess
import sys
import av
from PIL import Image, ImageDraw

from finish import MAIN, SMALL
from film import WORK, FPS, cuts, starts


def checks(path, sheets):
    stream_info = subprocess.check_output([
        'ffprobe', '-v','error','-show_entries',
        'stream=codec_name,width,height,nb_frames,r_frame_rate,avg_frame_rate,duration,bit_rate,sample_rate,channels:format=size,duration',
        '-of','json',str(path)])
    info = json.loads(stream_info)
    print(path, json.dumps(info), flush=True)
    v,a = info['streams']
    assert [v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],v['r_frame_rate']] == [
        'h264',1920,1080,'30/1','30/1']
    assert a['codec_name']=='aac' and a['channels']==2
    assert 1080 <= float(v['duration']) <= 1200
    assert abs(float(a['duration'])-float(v['duration'])) < 1/FPS
    assert int(v['nb_frames']) == starts[-1]
    if path == SMALL:
        assert path.stat().st_size <= 86_000_000

    if sheets:
        capture(path)

    run = subprocess.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-i',str(path),'-vn',
                          '-af','ebur128=peak=true','-f','null','-'], capture_output=True,
                         check=True, text=True)
    print(run.stderr.split('Summary:')[-1], flush=True)


def capture(path):
    # A frame every two seconds through 02:00, then every voice cue, including
    # every row of both slides. Include the outgoing silence as well.
    pick = set(range(FPS//2, 120*FPS, 2*FPS))
    for c in cuts:
        for it in c['items']:
            if it['t'] >= 120:
                pick.add(round((it['t']+it['d']*.55)*FPS))
    pick.add(starts[-1]-10)
    folder = WORK / 'preview' / path.stem
    folder.mkdir(exist_ok=True)
    index = 0
    with av.open(str(path)) as inp:
        video = inp.streams.video[0]
        video.thread_type = 'AUTO'
        for n, frame in enumerate(inp.decode(video)):
            assert frame.pts * frame.time_base * FPS == n, (frame.pts,n)
            if n not in pick:
                continue
            k = index % 30
            if k == 0:
                page = Image.new('RGB',(1600,1200))
                d = ImageDraw.Draw(page)
            x,y = k%5*320,k//5*200
            page.paste(frame.to_image(width=320,height=180), (x,y))
            d.text((x+5,y+181),f'{n//FPS//60:02}:{n//FPS%60:02}.{n%FPS//3}',font_size=14)
            if k==29 or index+1==len(pick):
                page.crop((0,0,1600,y+200)).save(folder/f'{index//30:02}.jpg',quality=94)
            index += 1
    assert index==len(pick) and n+1==starts[-1]
    print(f'{index} samples in {folder}', flush=True)


if __name__=='__main__':
    target = SMALL if '--release' in sys.argv else MAIN
    checks(target, '--sheets' in sys.argv)
