"""第4版のレビュー。全編の動画は出力せず、制作データの同一版で検査する。"""
from review_tokaido import *
from tokaido_cuts import collect,trial,stills3
from tokaido_sync import voice,routes
import tokaido_roofs,tokaido_check3,tokaido_seams,dump_events

def audit():
    with browser() as c:
        shots=collect(c)
        dump_events.dump(c)
        print('カット',len(shots),flush=True)
    voice()
    text()
    positions()
    assert not read('positions.json')['hits'] and not read('text.json')['layout']
    routes()
    assert not read('sync.json')['errors']
    tokaido_roofs.run()
    tokaido_check3.check()

def lighting():
    with browser() as c:
        shots=collect(c)
        trial(c,shots,True)
    assert not read('surface.json')['bad']

def verify():
    # 最終版の出力先だけを対象にする。例外時は後続の独立した検査を実行できるよう記録する。
    tests={'audit':audit,'light':lighting,'seams':tokaido_seams.run,'seek':seek,'cuts':cuts,
           'stills':lambda:stills3(read('shots.json'),'all'),
           'streets':lambda:tokaido_check3.sequence(True),'sweep':sweep}
    log={}
    for arg in sys.argv[1:] or tests:
        log[arg]=dict(start=time.time())
        save('checks.json',log)
        try:
            print(arg,'開始',flush=True)
            tests[arg]()
            log[arg]['ok']=True
        except Exception as exc:
            import traceback
            traceback.print_exc()
            log[arg].update(ok=False,error=str(exc))
        log[arg]['seconds']=round(time.time()-log[arg]['start'],1)
        save('checks.json',log)
    assert all(a['ok'] for a in log.values())
if __name__=='__main__':verify()
