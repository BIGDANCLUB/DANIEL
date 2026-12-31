"""The camera positions and targets are linearly interpolated in local scene units.
Spin is in turns per 114 s, accelerated in demonstration shots.
"""
from dataclasses import dataclass
import json
from itertools import combinations
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]/'out'
PERIOD = 114.0
@dataclass(frozen=True)
class Shot:
    id: str
    chapter: str
    start: float
    end: float
    scene: str
    eye: tuple
    to: tuple
    aim: tuple
    lens: float
    animation: str
    spin: float = 0
    roll: float = 0
    pan: tuple = (0,0,0)

    def frames(self, fps):
        # Round absolute boundaries once, avoiding accumulated duration error.
        return round(self.end*fps)-round(self.start*fps)

O = (0,0,0)
# First narration cue of each shot. Choose the gap around the nominal split
# at which the spoken topic actually changes. Adjacent chapter pads overlap.
CUES = {
    'A':[1,2,3,5], 'B':[1,2,3,5], 'C':[1,2,4,6], 'D':[1,3,6,7],
    'E':[1,2,5], 'F':[1,2,3,5], 'G':[1,2,3,4], 'H':[1,2,3],
    'I':[1,2,3,4,5], 'J':[1,2,3,4,5],
}
PLANS = {
'A1':('orbit',(45,-50,5),(34,-38,4),O,35,'approach',.55,.31),
'A2':('city',(-15.55,0,-1.85),(-14.28,.04,-1.91),(-6,0,-2.7),16,'enter'),
'A3':('city',(-9.55,-.30,-3.106),(-9.35,-.26,-3.11),(-5.1,2.32,-1.59),16,'lake'),
'A4':('orbit',(-49,-29,11),(-46,-32,8),O,36,'aft',1.35,-.23),
'B1':('orbit',(0,-68,0),(0,-64,0),O,51,'profile',.2),
'B2':('diagram', (17,-.1,61),(17,-.1,58),(17,0,0),31,'unroll'),
'B3':('section',(26,-2,1),(25,-1,.4),(13,0,0),25,'sectors',.35),
'B4':('orbit',(0,-71,4),(0,-67,3),O,48,'balance',1),
'C1':('cabin',(.2,-6.4,1.85),(-.32,-6.1,1.68),(0,0,1.7),41,'drift'),
'C2':('orbit',(26,-38,7),(22,-38,6),O,42,'spin',3,.22),
'C3':('city',(-9.5,-.0039,-3.104),(-9.5005,-.0035,-3.1042),(-9.5,0,-3.1041),30,'stand'),
'C4':('orbit',(22,-62,14),(19,-60,13),O,44,'radii',1.3),
'D1':('empty',(-15.3,0,-1.3),(-13.9,.1,-1.38),O,19,'vacuum'),
'D2':('orbit',(0,-40,1),(0,-38,1),O,41,'launch arcs'),
'D3':('moon',(12,-22,6),(10,-21,5),(0,1,2.9),38,'quarry'),
'D4':('moon',(-3,-18,3.1),(-2.6,-16,2.9),(0,12,3),31,'rail'),
'E1':('frame',(26,-40,12),(22,-39,12),O,42,'plates',.6,.13),
'E2':('section',(19,-4,2.4),(18,-5,2),O,44,'slice',.44),
'E3':('frame',(5,-9,4),(4,-9,4.5),(0,-2,1.5),42,'wind',.64),
'F1':('empty',(-14.8,0,-1),(-13.3,0,-1.2),O,18,'air'),
'F2':('moon',(11,-14,4.6),(9,-14,4.3),(0,0,3.6),34,'oxygen'),
'F3':('orbit',(35,-16,8),(34,-14,8),(17,0,0),30,'freight',.48,.13),
'F4':('city',(-11.3,-.38,-1.93),(-10.94,-.33,-1.95),(-9.25,.04,-3.01),24,'river'),
'G1':('city',(-14,0,-1.1),(-13.4,0,-1.1),(-4,0,-1.8),18,'dark'),
'G2':('orbit',(12,-62,7),(9,-60,6),O,43,'reflect',.28,.09),
'G3':('city',(-10.3,-.1,-2.71),(-10.12,-.11,-2.71),(-6,1,-2.1),19,'morning'),
'G4':('city',(-10.12,-.11,-2.71),(-9.88,-.12,-2.71),(-6,1,-2.1),19,'evening'),
'H1':('orbit',(29,-53,7),(27,-51,6),O,41,'radiation',.68,.22),
'H2':('orbit',(0,-34,1),(0,-32,2),O,41,'field'),
'H3':('diagram',(8,-12,8),(7,-12,7.3),O,45,'shield'),
'I1':('orbit',(38,-44,4),(36,-43,3),O,34,'complete',1.15,.27),
'I2':('city',(-8.71,.15,-3.14),(-8.68,.15,-3.14),(-2,2,1.9),17,'inverted'),
'I3':('city',(-10,-1.45,-.35),(-9.85,-1.39,-.33),(-9,0,-.15),22,'rain'),
'I4':('city',(-8,-.009,-.246),(-7.98,-.008,-.246),(-8,0,-.245),38,'fly',0,.12,(.02,0,0)),
'I5':('city',(-9.5,-.008,-3.103),(-9.5006,-.0076,-3.103),(-9.5,0,-3.103),34,'ball'),
'J1':('orbit',(0,-40,3),(0,-39,3),(0,0,1),39,'dawn',0,-.14),
'J2':('pad',(16,-32,6),(15,-31,7),(0,0,9),32,'liftoff',0,0,(0,0,16)),
'J3':('moon',(26,-42,17),(22,-41,16),(0,2,3),30,'factory'),
'J4':('city',(-9.51,-.028,-3.099),(-9.509,-.026,-3.099),(-9.5,0,-3.1),35,'recycle'),
'J5':('orbit',(26,-31,3),(54,-60,6),O,34,'farewell',.45,.31),
}

def timeline():
    data = json.loads((OUT/'timeline.json').read_text())
    sections = data['sections']
    begin = 0.
    for i, sec in enumerate(sections):
        lines = sec['lines']
        chapter = lines[0]['id'][0]
        end = (round((sec['end']+sections[i+1]['start'])/2,4)
               if i+1<len(sections) else data['duration'])
        # Snap equally spaced targets to distinct pauses, in order. Charge
        # a penalty for each displaced cue so a change of subject (e.g.
        # quarry -> rail) takes priority over a perfectly even cadence.
        cues = CUES[chapter]
        step = (end-begin)/len(cues)
        gaps = {i:round((prev['start']+prev['dur']+line['start'])/2,4)
                for i,(prev,line) in enumerate(zip(lines,lines[1:]),2)}
        def error(indices):
            return sum(((gaps[k]-begin)/step-j)**2+2*(k-cues[j])**2
                       for j,k in enumerate(indices,1))
        selected = min(combinations(gaps,len(cues)-1),key=error)
        cuts = [begin,*(gaps[i] for i in selected),end]
        for j,(a,b) in enumerate(zip(cuts,cuts[1:]),1):
            key = chapter+str(j)
            assert b>a
            yield Shot(key,chapter,a,b,*PLANS[key])
        begin=end

SHOTS = list(timeline())
assert list(PLANS)==[s.id for s in SHOTS]

def contact():
    """Run python3 blender/shots.py after all preview parts finish."""
    from PIL import Image, ImageDraw, ImageFont
    import csv
    dest = OUT/'shot_previews'
    w,h = 352,198
    font = ImageFont.truetype('DejaVuSans-Bold.ttf',18)
    board = Image.new('RGB',(8*(w+4)+4,((len(SHOTS)+7)//8)*(h+4)+4),'#121b23')
    draw = ImageDraw.Draw(board)
    times = []
    for i,s in enumerate(SHOTS):
        x,y = 4+i%8*(w+4),4+i//8*(h+4)
        with Image.open(dest/(s.id+'.png')) as im:
            board.paste(im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y))
        draw.rectangle((x,y,x+44,y+26),fill='#0a1620')
        draw.text((x+8,y+2),s.id,font=font,fill='#ffffff')
        stats = json.loads((OUT/'timings'/(s.id+'.json')).read_text())
        times.append([s.id,s.start,s.end,s.frames(12),round(stats['seconds'],3),
                      round(s.frames(12)*stats['seconds'],3),stats['res'],stats['samples']])
    board.save(dest/'contact.jpg',quality=95,subsampling=0)
    with (OUT/'timings.csv').open('w') as f:
        out = csv.writer(f)
        out.writerow(['shot','start','end','frames12','seconds','estimate12','resolution','samples'])
        out.writerows(times)
    print(len(times),sum(row[3] for row in times),sum(row[5] for row in times)/3600)

if __name__=='__main__':
    contact()
