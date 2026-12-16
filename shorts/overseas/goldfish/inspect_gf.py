"""Review short actions in the lossless render or a proof before replacing it."""

from film import *
import sys


def sample(shots, steps=5, render=False, name="motion"):
    sheet = Image.new("RGB", (216 * steps, len(shots) * 384))
    for j, n in enumerate(shots):
        k = SCENES.index(n)
        for a, u in enumerate(np.linspace(0.03, 0.965, steps)):
            i = round(START[k] + (START[k + 1] - START[k] - 1) * u)
            path = FRAMES / f"{i:06}.webp"
            im = draw(i)[0] if render or not path.is_file() else Image.open(path)
            sheet.paste(
                im.resize((216, 384), Image.Resampling.LANCZOS), (a * 216, j * 384)
            )
    sheet.save(W / (name + ".jpg"), quality=94)


if __name__ == "__main__":
    sample(sys.argv[2:], name=sys.argv[1])
