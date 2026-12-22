"""本番と同じモデルで、左右と進入方向を変えたカメラ候補を比較。"""
from tokaido_cuts import *
with browser() as c:
    rows=[q for q in collect(c) if q.get('low')]
    base=c.eval("""(async()=>{
       window.modify=async(t,k)=>{
         const {cities,direct,ctx}=reviewFrame;
         const d=direct(t),a=cities.district(d.target),q=d.shot;
         const {landmarks}=await import('./src/landmarks.js');
         const {dir,height}=q.low;
         const side=[-109,109,-78,78,-114,114][k],lead=[18,18,123,123,-120,-120][k];
         q.low={dir,height,side,lead};a.labels.delete(q);landmarks(a,d.s,q);
         await renderAt(t);
         const canvas=document.createElement('canvas');canvas.width=320;canvas.height=224;
         canvas.getContext('2d').drawImage(document.querySelector('#screen'),0,110,1080,756,0,0,320,224);
         return canvas.toDataURL('image/jpeg',.92).split(',')[1];
       };
    })()""")
    import base64
    for n,q in enumerate(rows):
        pics=[]
        for k in range(6):
            t=(q['start']+q['end'])/2
            pic=cv2.imdecode(np.frombuffer(base64.b64decode(c.eval(f'modify({t},{k})')),'B'),1)
            cv2.putText(pic,str(round(t))+' / '+str(k),(8,210),cv2.FONT_HERSHEY_SIMPLEX,.5,(24,255,255),1,cv2.LINE_AA)
            pics.append(pic)
        if n%6==0:batch=[]
        batch.append(np.hstack(pics))
        cv2.imwrite(str(DEST/'work'/f'angles{n//6}.jpg'),np.vstack(batch),[cv2.IMWRITE_JPEG_QUALITY,91])
