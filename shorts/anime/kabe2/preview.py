"""python3 preview.py [場面番号 ...] で指定した場面を一つずつ確認する。"""

import os
import sys

sys.dont_write_bytecode = True
import film

names = list(film.TL.frames())
for i in map(int, sys.argv[1:] or range(1, len(names) + 1)):
    name = names[i - 1]
    print("checking", name, flush=True)
    film.build(name)
    film.render(os.path.join(film.HERE, "check"), checks=True)
