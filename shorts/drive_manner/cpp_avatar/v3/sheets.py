"""Print contact sheets directly from the saved GLB renders and reference."""
from pathlib import Path
from functools import lru_cache
import json,sys
from PIL import Image,ImageDraw,ImageFont,ImageOps

tmp=Path('v3/.tmp')
out=Path('out/v3')
guide=json.loads((out/'cameras.json').read_text())
navy='#1b273c'
ink='#2b384b'
mid='#59687a'
dim='#748193'
mint='#96d6c5'
red='#b43543'
sky='#e0eee9'
milk='#fbfaf6'
tile='#f8fafc'
line='#dbdedc'
fontroot=Path('/usr/share/fonts/opentype/noto')
@lru_cache(None)
def sans(n,w='Medium'):
    return ImageFont.truetype(str(fontroot/('NotoSansCJK-'+w+'.ttc')),n,index=0)
def text(im,x,y,s,size=30,c=navy,w='Medium',anchor='lm'):
    ImageDraw.Draw(im).text((x,y),s,fill=c,font=sans(size,w),anchor=anchor)
def rect(im,x,y,w,h,c):
    ImageDraw.Draw(im).rectangle((x,y,x+w-1,y+h-1),fill=c)
def board(num,label,desc,W,H):
    im=Image.new('RGB',(W,H),milk)
    rect(im,0,0,W,174,navy)
    rect(im,48,42,7,92,mint)
    text(im,83,65,label,52,'white','Bold')
    text(im,84,126,desc,25,'#d7e0e5','Regular')
    text(im,W-57,62,'水無瀬   /   V3',33,mint,'Bold','rm')
    text(im,W-55,125,f'白線と、最後のひとつ     /     {num:02d}',23,'white','Regular','rm')
    return im
def heading(im,x,y,w,title,small=''):
    rect(im,x,y,7,34,red)
    text(im,x+24,y+15,title,31,navy,'Bold')
    if small:text(im,x+w,y+15,small,22,mid,'Regular','rm')
def section(im,x,y,w,title,detail=None):
    rect(im,x,y,w,54,sky)
    text(im,x+20,y+25,title,26,ink,'Bold')
    if detail:text(im,x+w-18,y+25,detail,22,mid,'Regular','rm')
def source(name):
    if isinstance(name,Image.Image):return name
    d=out if name.startswith('/') else tmp
    return Image.open(d/(name.lstrip('/')+'.png')).convert('RGB')
def insert(im,name,x,y,w,h,fill=False,align=(.5,.5),bg=None):
    a=source(name)
    if fill:
        a=ImageOps.fit(a,(w,h),Image.Resampling.LANCZOS,centering=align)
    else:
        # The corners in the technical views carry the renderer's plain background.
        col=bg or a.getpixel((0,0))
        rect(im,x,y,w,h,col)
        a=ImageOps.contain(a,(w,h),Image.Resampling.LANCZOS)
    im.paste(a,(round(x+(w-a.width)*align[0]),round(y+(h-a.height)*align[1])))
def save(im,name):
    im.save(out/(name+'.jpg'),quality=95,subsampling=0,optimize=True)
def thumbnail():
    source('thumb').resize((512,512),Image.Resampling.LANCZOS).save(tmp/'thumb.png')
def production():
    im=board(1,'ショートの画角','縦で見たときの表情と手元。左の運転席は、台本とは別のポーズ確認用です。',2464,1320)
    for j,(f,title,sub) in enumerate([('drive_vertical','窓の外から','運転席'),('notice','そこ、２台分ですよ！','0.0 – 2.1 秒'),
                            ('itadakimasu','いただきます。','43 – 45 秒'),('cafe','プリンにスプーンを添える','同じせりふ')]):
        x=48+j*596
        insert(im,'/'+f,x,209,580,1031,True)
        text(im,x+2,1273,title,29,ink,'Bold')
        text(im,x+579,1274,sub,22,mid,'Medium','rm')
    save(im,'scenes')
def driving():
    im=board(2,'運転席での姿勢','膝から下の布の落ち方、ハンドルを握る両手、運転席の窓から見える表情を確認。',2280,2152)
    for j,(f,t) in enumerate([('drive_side','真横'),('drive_three_quarter','斜め前')]):
        x=48+1100*j
        heading(im,x,215,1084,t,'Drive')
        insert(im,'/'+f,x,275,1084,998)
    heading(im,48,1314,1075,'運転席の窓の外から','右ハンドル')
    insert(im,'/drive_window',48,1378,1063,728,True)
    heading(im,1148,1314,1084,'手元','右手・左手')
    insert(im,'/grip',1148,1378,532,377,True)
    insert(im,'gripL',1699,1378,533,377,True)
    insert(im,'/knees',1148,1770,526,336,True)
    insert(im,'gripR',1699,1770,533,336,True)
    save(im,'driving')
    im=board(3,'膝と指の形','同じ姿勢を内側と外側から確認。上段右は、膝を見るためスカートの表示を一時的に切ったものです。',2292,1836)
    for j,(f,title) in enumerate([('knee_side','布の張りと腰のしわ'),('knee_inside','布の下の膝とすね'),('/grip','ハンドルの外側から'),('gripR','運転席側から')]):
        x=48+(j%2)*1108;y=216+j//2*809
        section(im,x,y,1088,title)
        if j<2:
            # Identical knee crop in pixels for the two projections.
            a=source(f).crop((413,93,1309,707))
            insert(im,a,x,y+55,1088,722,True)
        else:insert(im,f,x,y+55,1088,709,True)
    save(im,'knee_and_grip')
def faces():
    im=board(4,'表情と「あいうえお」','話すときは、眉や目の表情に母音の形を重ねます。下段は、口を同じ倍率で拡大したものです。',2360,1642)
    for i,(n,t) in enumerate([('calm','ふだん'),('stern','少しむっとする'),('talking','注意する'),('bright','うれしい'),('happy','目を閉じて笑う')]):
        x=48+456*i
        insert(im,n,x,218,440,464,True)
        text(im,x+220,717,t,31,navy,'Bold','mm')
    rect(im,48,770,2264,2,line)
    for i,(n,a) in enumerate(zip(guide['vowels'],'あいうえお')):
        x=48+456*i
        section(im,x,806,440,a,n)
        insert(im,n,x,861,440,457,True)
        insert(im,n+'_lip',x,1333,440,269,True)
    save(im,'expressions')
    im=board(5,'せりふの途中の口と目','案１の秒数に合わせた仮の口の動きです。小さな数字は各せりふの冒頭からの秒数です。',2618,2010)
    for j,(name,label,st) in enumerate([
        ('Notice','そこ、２台分ですよ！','0 – 2.1 秒'),('Waiting','もう一台、待ってますよ。','6.4 – 8.4 秒'),
        ('CallStaff','お店の人、呼びますね。','13 – 15 秒'),('Itadakimasu','いただきます。','43 – 45 秒')]):
        y=218+j*449
        heading(im,48,y,2522,label,name+'     /     '+st)
        for i,t in enumerate(guide['lines'][name]):
            x=48+i*282
            insert(im,name+str(i),x,y+53,266,297,True)
            text(im,x+133,y+380,f'{t:.2f} 秒',23,mid,'Medium','mm')
        if j!=3:rect(im,48,y+417,2522,2,line)
    save(im,'dialogue')
moves={
 'Turn':('横を向く','頭を先に動かし、髪の先とイヤリングを少し遅れて揺らします。',['顔と肩','背中と毛先','右耳のイヤリング']),
 'RaiseHand':('手を上げる','右手を上げ、小さく振って戻します。髪と裾がどちらへ動くかを見比べられます。',['正面','後ろの斜めから','ベルトから裾まで']),
 'Walk':('歩く','1.2 秒で左右の足が一巡します。横からは、足を前に出すときの裾の動きが見えます。',['斜め前から','真横','後ろから見た毛先と布']),
 'StepBack':('一歩引く','', ['真横'])
}
def motion():
    W=2784
    def row(im,name,j,y,h,cap,subtitle):
        group=guide['movement'][name]
        heading(im,48,y,W-96,cap,subtitle)
        for i,f in enumerate(group['frames']):
            x=48+338*i
            insert(im,f'{name}_{j}_{i}',x,y+55,322,h)
            text(im,x+161,y+h+88,f'{f / 30:.2f} 秒',22,mid,'Medium','mm')
    for k,(name,heights,fn) in enumerate([('Turn',[421,421,300],'motion_turn'),('RaiseHand',[435,435,271],'motion_raise'),('Walk',[570,570,315],'motion_walk')]):
        cap,sub,rows=moves[name]
        im=board(6+k,cap,sub,W,219+sum(h+137 for h in heights))
        y=217
        for j,h in enumerate(heights):
            row(im,name,j,y,h,rows[j],name+'     /     30 fps')
            y+=h+137
        save(im,fn)
    im=board(9,'動きの流れ','各動作から８コマずつ抜き出しました。左から右へ、動き始めからの秒数を示しています。',W,219+421+435+570*2+137*4)
    y=217
    for name,h,j in [('Turn',421,1),('RaiseHand',435,0),('Walk',570,0),('StepBack',570,0)]:
        row(im,name,j,y,h,moves[name][0],name)
        y+=h+137
    save(im,'motion')
def compare():
    im=board(10,'同じ角度で見る v2 と v3','v2 の VRM にも同じ姿勢を指定し、従来の揺れと近い表情を使いました。各組の左が v2、右が v3 です。',2392,2642)
    for k,(name,cap,sub) in enumerate([
        ('neutral','正面','ふだんの顔'),('drive','運転席の姿勢','同じ腕と脚の角度'),
        ('notice','そこ、２台分ですよ！','注意する眉と、開いた口'),('smile','いただきます。','目尻と口角'),
        ('profile','横顔','瞳の先細り'),('tips','後ろ髪','束の分かれ方')]):
        x0=48+1160*(k%2)
        y=223+806*(k//2)
        heading(im,x0,y,1136,cap,sub)
        for j,v in enumerate(['vrm2','v3']):
            x=x0+574*j
            rect(im,x,y+61,562,48,sky if j else '#e6e8e8')
            text(im,x+281,y+84,'v3' if j else 'v2',26,ink,'Bold','mm')
            f='compare_'+v+'_'+name
            insert(im,f,x,y+110,562,632,bg='white')
    save(im,'compare_v2_v3')
    original=Image.open('ref_turnaround.webp').convert('RGB')
    im=board(11,'原画の形に合わせる','原画は三面図の一部を拡大。横顔と目の輪郭、後ろ髪の先を同じ高さに合わせています。',2358,2560)
    for j,label in enumerate(['原画','v2','v3']):
        x=48+760*j
        section(im,x,214,742,label)
        # Camera frusta for the comparison renders give exact paper coordinates.
        for name,y,h,bounds in [('profile',283,830,(-82,3,82,189)),('profile',1130,444,(-68,84,-8,120)),('tips',1596,914,(-85,215,85,425))]:
            l,t,r,b=bounds
            if j==0:
                c=760 if name=='profile' else 1253
                a=original.crop((c+l,t,c+r,b))
            else:
                a=source('compare_'+['','vrm2','v3'][j]+'_'+name)
                sc=a.height/(186 if name=='profile' else 212)
                yc=96 if name=='profile' else 320
                # The close eye centres on the bridge of the nose.
                a=a.crop(tuple(round(x) for x in [a.width/2+sc*l,a.height/2+sc*(t-yc),a.width/2+sc*r,a.height/2+sc*(b-yc)]))
            insert(im,a,x,y,742,h,fill=True)
    save(im,'reference')
if __name__=='__main__':
    thumbnail()
    production()
    driving()
    faces()
    motion()
    compare()
