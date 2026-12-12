"""python3 preview.py [場面番号 ... | faces]"""

import os
import sys

sys.dont_write_bytecode = True
import film

out = os.path.join(film.HERE, "check")
for i in sys.argv[1:] or [*range(1, 18), "faces"]:
    if i == "faces":
        for kind in ("herbal", "chief"):
            for full in (False, True):
                film.portrait(kind, full)
                film.render(out, checks=True)
    else:
        film.build(list(film.TL.frames())[int(i) - 1])
        film.render(out, checks=True)
