"""台本 → 録音リスト（完成した話と同じ指示。余計な読点なし）。dmXXX/audio/script.txt（番号|声|録る文|演技|アクセント|字幕）から作る。 python3 record_setup.py dm021 dm022"""
import json,sys
J=lambda p:json.load(open(p)); C=J('dm016/audio/tts_n0.json')['common']; HOW=J('dm016/audio/tts_n0.json')['voices']['otoko']['style']; HOW=HOW[HOW.index('# 話し方'):]
V={'kanamori':J('dm019/audio/tts_a.json')['voices']['kanamori'],'minase':J('dm017/audio/tts_k0.json')['voices']['minase'],'otoko':J('dm016/audio/tts_n0.json')['voices']['otoko'],'onna':J('dm016/audio/tts_n0.json')['voices']['onna'],'clerk':J('dm016/audio/tts_n0.json')['voices']['clerk']}
def new(g,p): return dict(gemini=g,style='# AUDIO PROFILE\n'+p+'\n'+HOW)
V['police']=new('Schedar','40代後半の日本人男性。東京生まれの警察官。低く落ち着いた渋い声。ていねいだが、きっぱり。'); V['machine']=dict(gemini='Erinome',style='# AUDIO PROFILE\n駐車場の精算機の案内音声。標準語の女性の声。感情なし、はっきり、ていねいに。'); V['staff']=new('Iapetus','50代の日本人男性。東京生まれ。駐車場の係員。落ち着いた、やわらかい声。にこやかだが、にげ道をあたえない。'); V['farmer']=new('Enceladus','60代の日本人男性。東京近郊の農家。のんびりして、人がよく、いつもにこにこしている。少しかすれた、あたたかい声。'); V['kirara']=J('dm020/audio/nat_k1.json')['voices']['kirara']; V['priest']=new('Alnilam','50代後半の日本人男性。東京生まれの神主。ふだんは、とてもおだやかで品がある。落ち着いた低い声。怒ると、腹の底からひびく大声になる。'); V['mikoa']=new('Autonoe','20代前半の日本人女性。東京生まれの巫女。明るくまじめで、はきはき話す。'); V['mikob']=new('Laomedeia','20代後半の日本人女性。東京生まれの巫女の先輩。しっかり者で、言うべきことはきっぱり言う。'); V['taiko']=new('Puck','30代の日本人男性。東京生まれ。対向車の運転手。')
for d in sys.argv[1:]:
    R=[l.rstrip('\n').split('|') for l in open(f'{d}/audio/script.txt') if l.strip()]; a=f'{d}/audio/'
    json.dump({r[0]:r[4] for r in R},open(a+'accent_kana.json','w'),ensure_ascii=False,indent=0)
    json.dump([dict(n=r[0],who=r[1],text=r[5] if len(r)>5 and r[5] else r[2],file=f'lines/{r[0]}_{r[1]}.wav',sec=0) for r in R],open(a+'lines.json','w'),ensure_ascii=False,indent=1)
    for k,f in (('kana',lambda r:r[1]=='kanamori'),('mina',lambda r:r[1]=='minase'),('oth',lambda r:r[1] not in('kanamori','minase'))):
        json.dump(dict(common=C,voices=V,lines=[dict(who=r[1],say=r[2],tone=r[3],out=f'takes/{r[0]}_{r[1]}.wav') for r in R if f(r)]),open(a+f'nat_{k}.json','w'),ensure_ascii=False,indent=1)
