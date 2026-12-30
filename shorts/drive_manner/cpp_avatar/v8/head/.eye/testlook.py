from eye_review import *
tag=sys.argv[1]
src=sys.argv[2] if len(sys.argv)>2 else 'head_b.glb'
views={}
for i,(state,key) in enumerate([('relaxed','lookUp'),('relaxed','lookDown'),('relaxed','lookLeft'),('relaxed','lookRight'),('surprised','lookDown'),('angry','lookLeft'),('sad','lookUp'),('smile','lookDown')]):
 for j,a in enumerate([0,35,90]):
  views[f'look{i}_{j}']=zoom(a,1,face={state:1,key:1})
render(tag,views,src,380)
sheet=Image.new('RGB',(6*320,4*223))
for n,(k,v) in enumerate(views.items()):
 im=frame(tag,k).crop((0,88,380,353)).resize((320,223),Image.Resampling.LANCZOS)
 if not n%3:ImageDraw.Draw(im).text((8,8),' / '.join(v['face']),font=ImageFont.truetype('DejaVuSans.ttf',15),fill='white',stroke_fill='#68585a',stroke_width=2)
 sheet.paste(im,(n%6*320,n//6*223))
sheet.save(WORK/(tag+'edge.jpg'),quality=93,subsampling=0)
