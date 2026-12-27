import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
S="/tmp/claude-0/s/472038201879/scratchpad/judge9.py"; Q="女子大生が、昼休みが終わりそうであせっているセリフ。①語尾の「よ」は質問のように上がるか、言い切って下がるか ②本気のあせりが伝わるか10点 ③標準語のアクセントとして自然か10点（お昼休み＝おひるや＼すみ、終わっちゃうよ＝平らに続いて最後が下がる）④聞き取りやすさ10点。「語尾|あせり|アクセント|聞き取り|ひとこと」だけ1行で。"
def f(a): return a[0].split('_')[-1][:-4],subprocess.run(["python3",S,a[0],Q],capture_output=True,text=True).stdout.strip().split("\n")[-1][:110]
with ThreadPoolExecutor(8) as ex:
    for r in sorted(ex.map(f,[(x,i) for x in sys.argv[1:] for i in range(3)])): print(*r)
