import sys

from face import Features
from hair import hair
from head import ponytail, priest_details
from model import Actor, actors
from robes import footwear, hakama, sash, sleeve, top


def build(name):
    actor = Actor(name)
    if not actor.priest:
        Features(actor).build()
        hair(actor)
    top(actor)
    for s in [1, -1]:
        sleeve(actor, s)
    hakama(actor)
    sash(actor)
    footwear(actor)
    (priest_details if actor.priest else ponytail)(actor)
    actor.save()


if __name__ == "__main__":
    from pathlib import Path

    Path("out").mkdir(exist_ok=True)
    for name in sys.argv[1:] or actors:
        build(name)
