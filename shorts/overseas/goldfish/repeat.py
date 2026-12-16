"""Compare selected re-rendered frames with the lossless archive and its metadata."""

from film import *
from PIL import ImageChops


def main():
    samples = []
    for n in [
        "plain",
        "home",
        "low",
        "rain",
        "temp",
        "orbit",
        "peck",
        "perfect",
        "sign",
        "rewind",
        "compare",
        "volume",
        "crew",
        "middle",
        "swish",
        "loop",
    ]:
        j = SCENES.index(n)
        i = (START[j] + START[j + 1]) // 2
        im, r = draw(i)
        original = Image.open(FRAMES / f"{i:06}.webp").convert("RGB")
        diff = ImageChops.difference(original, im).getbbox()
        report = json.loads((FRAMES / f"{i:06}.json").read_text())
        samples.append([n, i, diff, json.loads(json.dumps(r)) == report])
    (W / "repeat.json").write_text(json.dumps(samples, indent=2))
    assert all(b is None and same for _, _, b, same in samples), samples
    print(len(samples), "frames match")


if __name__ == "__main__":
    main()
