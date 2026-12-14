"""Rebuild the complete set and the shot layout, confined to town3d/."""

from pathlib import Path
import os, time
from mesh import S, export
from finish import palette, atmosphere, shadow_texture
from lettering import lettering, decor
from lot import lot
from building import exterior
import beginner, flap, meter, parking_print
import dessert, interior, plants, street, neighborhood, layout


def build():
    Path("out").mkdir(exist_ok=True)
    S.reset()
    start = time.time()
    palette()
    lettering()
    decor()
    shadow_texture()
    atmosphere()
    lot()
    parking_print.lettering()
    flap.coatings()
    meter.fixtures()
    meter.rules()
    exterior()
    dessert.dessert()
    interior.interior()
    plants.garden()
    street.street()
    neighborhood.blocks()
    flap.locks()
    meter.install()
    beginner.build()
    layout.save()
    export(samples=int(os.environ.get("SAMPLES", 96)))
    print("Built in", round(time.time() - start, 1), "s")


if __name__ == "__main__":
    build()
