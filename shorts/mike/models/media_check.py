"""Decode the entire delivery, verify dimensions and detect frozen frames."""
from body import OUT,TMP
import cv2,json,subprocess,sys
from PIL import Image
cv2.setNumThreads(1)
def test(n):
    src=OUT/f'{n}_turn3d.mp4'
    stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(src)]))['streams'][0]
    assert (stream['width'],stream['height'],stream['avg_frame_rate'],stream['nb_frames'])==(1080,1920,'30/1','240')
    assert abs(float(stream['duration'])-8)<1.e-4
    reader=cv2.VideoCapture(str(src))
    frames=[]
    proof=Image.new('RGB',(6*288,512))
    for i in range(240):
        ok,im=reader.read()
        assert ok and im.shape==(1920,1080,3),i
        small=cv2.resize(im,(288,512),interpolation=cv2.INTER_AREA)
        frames.append(small)
        for j,k in enumerate((7,48,87,125,162,227)):
            if i==k:proof.paste(Image.fromarray(small[:,:,::-1]),(j*288,0))
    assert not reader.read()[0]
    reader.release()
    proof.save(TMP/(n+'-sample.jpg'),quality=95)
    movement=[cv2.absdiff(f,frames[i-1]).mean() for i,f in enumerate(frames)]
    assert min(movement)>0
    print(n,stream['codec_name'],stream['pix_fmt'],len(frames),stream['duration'],stream['avg_frame_rate'],min(movement),max(movement),flush=True)
if __name__=='__main__':
    for name in sys.argv[1:] or ['mike','emily']:test(name)
