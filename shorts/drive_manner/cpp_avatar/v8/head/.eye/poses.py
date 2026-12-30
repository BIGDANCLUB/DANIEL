from eye_review import *
tag=sys.argv[1]
poses={'blink':{'blink':1},'smile':{'smile':1},'delight':{'delight':1},'sweet':{'closedSmile':1},'blind':{'blink':1,'smile':1},'smiling':{'smilingEyes':1},'notice':{'notice':1},'surprise':{'surprised':1},'relaxed':{'relaxed':1},'scream':{'scream':1},'worried':{'worried':1},'angry':{'angry':1},'sad':{'sad':1},'half':{'blink':.5},'almost':{'blink':.9},'down':{'lookDown':1},'up':{'lookUp':1},'left':{'lookLeft':1},'right':{'lookRight':1},'profile':{'blink':1,'smile':1}}
views={k:zoom((90 if k=='profile' else 0),1,face=v) for k,v in poses.items()}
src=sys.argv[2] if len(sys.argv)>2 else 'out/.preview.glb'
render(tag,views,src,425)
sheet=Image.new('RGB',(425*4,265*5),'#ffffff')
for i,k in enumerate(poses):
 im=frame(tag,k).crop((0,90,425,355))
 ImageDraw.Draw(im).text((10,5),k,font=ImageFont.truetype('DejaVuSans.ttf',16),fill='#dddffd',stroke_fill='#201a28',stroke_width=2)
 sheet.paste(im,((i%4)*425,i//4*265))
sheet.save(WORK/(tag+'-poses.jpg'),quality=93,subsampling=0)
