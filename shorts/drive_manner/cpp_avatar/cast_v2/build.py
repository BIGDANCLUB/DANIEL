import re
import sys
from pathlib import Path

from groom import groom
from model import Model, Part, names, rgb
from portrait import skin
from tailor import tailor


def build(name):
    if name not in names:
        raise ValueError(name)
    Path("out").mkdir(exist_ok=True)
    m = Model(name)
    m.painted = set()
    line = re.search(
        r"\b" + name + r"\s*:\s*\[([^\]]+)\]", Path("look.mjs").read_text()
    ).group(1)
    colors = [rgb(int(n, 16)) for n in re.findall(r"0x[0-9a-fA-F]+", line)]
    age = [0.81, 0.36, 0.13, 0.07, 0.89, 1, 0.22, 0.8, 0.91][names.index(name)]
    for k, i, q in m.parts():
        p = Part(m, k, i, q)
        skin(p, *colors[:2], age)
        groom(p)
        tailor(p)
        p.finish()
    m.write()


if __name__ == "__main__":
    for name in sys.argv[1:] or names:
        build(name)
