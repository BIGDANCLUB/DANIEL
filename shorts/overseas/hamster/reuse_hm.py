"""Relink only the approved 30 fps frames whose picture and timing did not change."""

from finish_hm import *

OPEN = WORK.parent / "hamster_opening"


def reuse():
    old = OPEN / "v1"
    rows = json.loads((old / "timing.json").read_text())["lines"]
    assert rows[7:50] == ROWS[7:50]
    before = [w for l in rows for w in l["words"]]
    old_count = sum(len(l["words"]) for l in rows[:7])
    delta = sum(len(l["words"]) for l in ROWS[:7]) - old_count
    slots = schedule(FPS)
    indices = []
    for i in range(COUNT):
        t = i / FPS
        k = cue(t)[0]
        if not st("scratch") <= t < stamp("free", 7) or k in ("friend", "alone", "solo"):
            continue
        src = old / "frames" / f"{i:05d}.png"
        dest = FRAMES / src.name
        previous, faces, labels = json.loads(src.with_suffix(".json").read_text())
        index = bisect.bisect_right(slots, i) - 1
        assert previous + delta == index and before[previous] == compose.WORDS[index]
        assert labels[-1]["text"] == before[previous]["word"]
        assert not any(l["risks"] for l in labels)
        if i == slots[index]:
            assert (
                json.loads((src.parent / f"{i-1:05d}.json").read_text())[0]
                == previous - 1
            )
        if not dest.exists():
            dest.hardlink_to(src)
        assert dest.samefile(src)
        temp = dest.with_suffix(".part.json")
        temp.write_text(json.dumps([index, faces, labels]))
        temp.replace(dest.with_suffix(".json"))
        indices.append(i)
    (OPEN / "reuse.json").write_text(json.dumps(indices))
    print(len(indices), "unchanged frames,", COUNT - len(indices), "to render")


if __name__ == "__main__":
    reuse()
