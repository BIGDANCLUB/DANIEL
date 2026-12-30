#!/bin/bash
# 弱いセリフだけ、明るい演技の指示で録り足す → 測る（1分ほど）
cd "$(dirname "$0")"; python3 - <<'P'
import json,glob
c=json.load(open('emo_y1.json')); V={}
for f in sorted(glob.glob('emo_y*.json')): V.update(json.load(open(f))['voices'])
A=[('01','kirara','見てこれ、ブランドの服なの！','ママ友にじまんしたくて、うれしくてたまらない。はずむ声で、きっぱり言い切る'),
('16','kirara','やだ！まだ、しゃべるの！','だだをこねて、強くどなる。語尾は下げて言い切る'),
('27','kirara','もう、放送しないで！','はずかしくて泣きそう。大声で、きっぱり言い切る')]
B=[('08','hoso','背中に、値札が、ついてます。','デパートの館内放送のように、明るく、大げさなよそ行きの声。心の中では仕返しが楽しくてたまらない'),
('11','hoso','ダイエット中の、ドーナツ、5個目です。','デパートの館内放送のように、明るく、大げさなよそ行きの声。5個目、を楽しそうに強める'),
('26','hoso','ただいま、反則金、1万8千円です。','タイムセールのお知らせのように、とびきり明るい、よそ行きの声。金額を楽しそうに強める'),
('17','police','居座ると、不退去罪になり得ますよ。','低く、ゆっくり、すごみをきかせる。不退去罪、をはっきり強める')]
for k,Z in (('a',A),('b',B)):
    json.dump(dict(common=c['common'],voices=V,lines=[dict(who=w,say=s,tone=t,out=f'takes/{n}_{w}.wav') for n,w,s,t in Z]),open(f'emo_z{k}.json','w'),ensure_ascii=False,indent=1)
P
P=gemini-2.5-pro-preview-tts; F=gemini-3.1-flash-tts-preview
python3 one.py emo_za.json p $P 12 > takes/za.log 2>&1 & python3 one.py emo_zb.json p $P 9 > takes/zb.log 2>&1 & python3 one.py emo_zb.json q $F 9 > takes/zc.log 2>&1 & wait
tail -qn1 takes/z?.log; python3 - <<'P'
import glob,json
from concurrent.futures import ProcessPoolExecutor
from scan import one
F=sorted(f for f in glob.glob('takes/*_[pq][0-9]*.wav'))
with ProcessPoolExecutor(3) as ex: R=list(ex.map(one,F))
json.dump(R,open('scan6.json','w'),ensure_ascii=False)
for r in sorted(R,key=lambda r:(r[0][:8],-r[1]-r[2])):
    if r[1]+r[2]>.9: print(r[0][6:-4],r[1],r[2])
P
