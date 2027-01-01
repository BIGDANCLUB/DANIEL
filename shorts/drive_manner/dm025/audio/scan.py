"""全部の録音のアクセントを測る。 scan.py [番号...] → scan.json（pc＝句ごとの一致、c＝文全体の一致）"""
import glob,json,sys,warnings; warnings.filterwarnings('ignore')
from concurrent.futures import ProcessPoolExecutor
from accfix import score,load,tight,reference
from accent import KANA
def one(f):
    n=f.split('/')[-1][:2]
    try: p,c,r,A=score(tight(load(f),.10),n); return f,round(p,2),round(c,2),round(r,1),''.join(('｜' if i and q['ph']!=A[i-1]['ph'] else '')+q['m']+('' if q['v']!=q['v'] else f"{q['v']-A[0]['v']:+.0f}") for i,q in enumerate(A))
    except Exception as e: return f,-9,-9,0,str(e)[:60]
def chk(n):
    try: reference(n)
    except Exception as e: print('見本×',n,KANA[n],str(e)[:80])
if __name__=='__main__':
    N=sys.argv[1:] or sorted(KANA); [chk(n) for n in N]; F=[f for n in N for f in sorted(glob.glob(f'lines/{n}_*.wav')+glob.glob(f'takes/{n}_*.wav'))]
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(one,F,chunksize=4))
    json.dump(R,open('scan.json','w'),ensure_ascii=False,indent=0)
    for n in N:
        Z=[r for r in R if r[0].split('/')[-1][:2]==n]; print(n,KANA[n]); [print('  いま' if r[0].startswith('lines') else '     ',r[0].split('_')[-1][:-4] if r[0][0]=='t' else '',r[1],r[2],r[3],r[4] if r[0].startswith('lines') else '') for r in sorted(Z,key=lambda r:(not r[0].startswith('lines'),-(r[1]+r[2])))[:4]]
