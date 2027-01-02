import json, re, sys, numpy as np, collections
S='/tmp/claude-0/s/052084791415/scratchpad/'
V=[("元寇",S+'ref/lines.json'),("コンビニ",S+'ref2/lines.json'),("鉄道ダイヤ",S+'ref3/lines.json')]+([("4本目",S+'ref4/lines.json')] if len(sys.argv)>1 else [])
isq=lambda t: t.endswith(('？','?','！？','!?','?!','？！'))
isx=lambda t: t.endswith(('！','!')) and not isq(t)
isd=lambda t: re.search(r'(です|ます|でした|ました|ません|ですね|ますね|ですよ|ますよ|んです)[。！!♪]*$',t) is not None
for nm,f in V:
    L=json.load(open(f)); T=L[-1]['b']; tx=[x for x in L if x['text'] and x['style'] in('normal','shout','sfx')]
    d=lambda x: x['b']-x['a']
    print("=====",nm,"%.0f秒"%T,len(tx),"行")
    kinds={"説明（です・ます）":[x for x in tx if isd(x['text']) and not isq(x['text'])],"ツッコミ・おどろき（？・！？）":[x for x in tx if isq(x['text'])],"さけび（！）":[x for x in tx if isx(x['text'])],"大きな筆文字":[x for x in L if x['style']=='shout'],"効果音の字":[x for x in L if x['style']=='sfx'],"黒い画面の題":[x for x in L if x['style']=='title']}
    for k,xs in kinds.items():
        if xs: print("  %-16s %3d行 (%2d%%) 1行 %.2f秒・%.1f字"%(k,len(xs),100*len(xs)/len(tx),np.mean([d(x) for x in xs]),np.mean([len(x['text']) for x in xs])))
    # ツッコミ（？！）の間かく＝笑いの間かく
    r=[x['a'] for x in tx if isq(x['text']) or x['style']=='shout']; g=np.diff(r)
    print("  リアクション（？・！？・筆文字）の間かく：中央 %.1f秒 平均 %.1f秒 最長 %.0f秒 ／ 10秒以上あくのは %d回"%(np.median(g),g.mean(),g.max(),(g>=10).sum()))
    # 説明が続く長さ（リアクションなしの連続行）
    run=0; runs=[]
    for x in tx:
        if isq(x['text']) or isx(x['text']) or x['style'] in('shout','sfx'): 
            if run: runs.append(run); run=0
        else: run+=1
    if run: runs.append(run)
    print("  リアクションなしで続く行数：中央 %.0f 平均 %.1f 最大 %d"%(np.median(runs),np.mean(runs),max(runs)))
    # 同じ側が続けて話す行数
    s=[x['side'] for x in tx if x['side'] in('L','R')]; rr=[]; c=1
    for a,b in zip(s,s[1:]):
        if a==b: c+=1
        else: rr.append(c); c=1
    rr.append(c); print("  同じ側が続けて話す行数：1行 %d回 2行 %d回 3行 %d回 4行以上 %d回"%(rr.count(1),rr.count(2),rr.count(3),sum(1 for v in rr if v>=4)))
    # 1分ごとの速さ
    print("  1分ごとの「1行の秒」：", " ".join("%.1f"%np.mean([d(x) for x in tx if m*60<=x['a']<(m+1)*60]) for m in range(int(T//60)+1) if any(m*60<=x['a']<(m+1)*60 for x in tx)))
    print("  1分ごとの「リアクションの数」：", " ".join("%d"%sum(1 for x in tx if m*60<=x['a']<(m+1)*60 and (isq(x['text']) or x['style']=='shout')) for m in range(int(T//60)+1)))
    # 絵を入れた行：続く長さ
    ins=[x for x in L if x['insert'] in('map','portrait','picture')]; print("  絵・写真を入れた行 %d（%.0f秒＝全体の%d%%）1回 %.1f秒"%(len(ins),sum(d(x) for x in ins),100*sum(d(x) for x in ins)/T,np.mean([d(x) for x in ins]) if ins else 0))
    ti=[x for x in L if x['style']=='title']; tt=[x['a'] for x in ti]; print("  黒い画面の題：",len(ti),"回・合計 %.0f秒・間かく"%sum(d(x) for x in ti),[round(v) for v in np.diff([0]+tt+[T])])
    num=[x for x in tx if re.search(r'[0-9０-９]',x['text'])]; print("  数字の入る行 %d（%.1f行/分）"%(len(num),len(num)/(T/60)))
    # 章（題で区切る）
    b=[0]+[x['a'] for x in ti]+[T]
    for a,c in zip(b[:-1],b[1:]):
        xs=[x for x in tx if a<=x['a']<c]
        if xs: print("    %4.0f〜%4.0f (%3.0f秒) %3d行 1行 %.2f秒 ｜リアクション %d ｜最初：%s"%(a,c,c-a,len(xs),np.mean([d(x) for x in xs]),sum(1 for x in xs if isq(x['text']) or x['style']=='shout'),next((x['text'] for x in L if x['a']>=a and x['text']),"")[:22]))
