"""Local tests. No network, TTS request, restore or mutation of input takes."""

from script import *
import tempfile, math


def verify():
    from overlay import CAPS
    import voice as v

    assert len(SHOTS) == 35 and len(ROWS) == 13
    assert all(a <= b for a, b in zip([s for s, _, _, _ in CAPS], [e for _, e, _, _ in CAPS]))
    assert len(words(" ".join(LINES))) == sum(map(len, ROWS))
    for source in ["shots.py", "sound.py", "overlay.py"]:
        for match in re.finditer(r"""when\((\d+),\s*["']([^"']+)["']\)""", (HERE / source).read_text()):
            when(int(match[1]), match[2])
    # Check that the cut boundaries and peaks follow the current reading.
    assert 6 <= END - SHOTS["porch"][0] <= 8
    assert SHOTS["escape"][1] == when(11, "if")
    assert SHOTS["roll"][0] < when(4, "slams") < SHOTS["roll"][1]
    assert SHOTS["engine"][0] < when(4, "flames") < SHOTS["engine"][1]
    assert min(b - a for a, b in SHOTS.values()) > 0.125
    assert all(shot(a) == name for name, (a, b) in SHOTS.items())
    assert SHOTS["chase"][0] < when(13, "another day") < SHOTS["catch"][0]
    original = v.read(v.D / "Charon.wav")
    assert len(v.align(v.samples(original), words(LINES[5]))) == 15
    with tempfile.TemporaryDirectory(dir=W) as d:
        p = Path(d) / "batch.wav"
        with wave.open(str(p), "wb") as f:
            f.setparams((1, 2, v.R, 0, "NONE", ""))
            f.writeframes((b"\x00" * 48000).join([original] * 13))
        parts = v.split(p, [LINES[5]] * 13)
        assert (
            len(parts) == 13
            and sum(map(len, parts)) == len(original) * 13 + 48000 * 12
            and min(map(len, parts)) >= len(original) - 1200
        )
    print(
        len(CAPS),
        "groups;",
        sum(map(len, ROWS)),
        "aligned words;",
        END,
        "seconds;",
        math.ceil(END * 8),
        "frames",
    )


if __name__ == "__main__":
    verify()
