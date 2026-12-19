"""Check all cuts and both indicators on the encoded H.264, independently of scene time."""

import json
import subprocess
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent / 'out'
movie = OUT / 'motion.mp4'
info = json.loads(
    subprocess.check_output(
        [
            'ffprobe',
            '-v',
            'error',
            '-show_entries',
            'stream=codec_name,width,height,nb_frames,avg_frame_rate,duration',
            '-of',
            'json',
            movie,
        ]
    )
)
(stream,) = info['streams']
assert (stream['width'], stream['height']) == (720, 1280)
assert stream['codec_name'] == 'h264' and stream['avg_frame_rate'] == '24/1'
data = subprocess.check_output(
    [
        'ffmpeg',
        '-v',
        'error',
        '-xerror',
        '-threads',
        '2',
        '-i',
        movie,
        '-vf',
        'scale=180:320',
        '-pix_fmt',
        'rgb24',
        '-f',
        'rawvideo',
        '-',
    ]
)
frames = np.frombuffer(data, dtype=np.uint8).reshape(-1, 320, 180, 3)
assert len(frames) == int(stream['nb_frames']) == 342
gray = frames.mean(3, dtype=np.float32)
assert gray.std((1, 2)).min() > 12, 'Empty frame'
step = np.abs(np.diff(gray, axis=0)).mean((1, 2))
cuts = [90, 114, 156, 282]
found = sorted((np.argsort(step)[-len(cuts) :] + 1).tolist())
assert found == cuts, found
other = np.delete(step, np.array(cuts) - 1)

# The last camera follows the kei. Limit the sample to the two top round
# amber lenses to exclude the white plate lamps and red brake lamps.
signals = {}
for side, x in [('left', 48), ('right', 133)]:
    roi = frames[cuts[-1] :, 160:169, x - 4 : x + 5].astype(float)
    rr, gg, bb = roi.transpose(3, 0, 1, 2)
    active = ((rr > 208) & (gg > 156) & (bb < 215)).sum((1, 2)) > 6
    transitions = np.flatnonzero(np.diff(np.r_[0, active.astype(int), 0])) + cuts[-1]
    signals[side] = transitions.tolist()
    assert len(transitions) == 4 and np.all(np.diff(transitions) >= 8), signals
assert signals['left'] == signals['right']
report = {
    'stream': stream,
    'decoded': len(frames),
    'cuts': cuts,
    'indicatorTransitions': signals,
    'maxOtherChange': float(other.max()),
    'minCutChange': float(step[np.array(cuts) - 1].min()),
}
(OUT / 'movie.json').write_text(json.dumps(report, indent=2) + '\n')
print(report)
