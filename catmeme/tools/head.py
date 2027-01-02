"""最初の k コマだけを書き出す（確認用）。使い方：python3 tools/head.py news_07_kome 9 → out/<名前>_head.mp4"""
import importlib, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import kaisetsu as N
m = importlib.import_module(sys.argv[1]); k = int(sys.argv[2])
b, bgm = m.cuts()
N.run(b[:k], os.path.join(N.D.HERE, "out", sys.argv[1] + "_head.mp4"), [x for x in bgm if x[0] < k])
