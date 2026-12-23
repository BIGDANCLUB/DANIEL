"""Check the delivered 24 fps clips, then copy them to the current run with --apply.
Without arguments, report the checks and the new run ID only. Use --apply
after approval, before starting the renderer. Original media and receipts are
never removed or edited.
"""

from production import TIMELINE, inputs, digest, validate, atomic
from script import W
import hashlib, json, fcntl
from script import INSERT, DATA, SHOTS
import argparse, subprocess, shutil

OLD = W / "production/69d1a8c09ebeea2b"


def audit():
    validate()
    order = (OLD / "order.ffconcat").read_text().splitlines()[1:]
    original = {
        f.split("'")[1][:-4]: round(24 * float(d.split()[1]))
        for f, d in zip(order[::2], order[1::2], strict=True)
    }
    keys = list(original)
    assert keys[24:28] == ["escape", "window", "support", "case"] and len(keys) == 36
    keep = keys[:25] + keys[27:]
    assert len(keep) == 34 and list(SHOTS) == keys[:25] + list(INSERT) + keys[27:]
    first = 0
    records = {}
    for name, count in original.items():
        if name in keep:
            shift = 0 if name in keys[:25] else DATA["insert_frames"]
            assert list(TIMELINE[name]) == list(range(first + shift, first + shift + count)), name
            clip = OLD / (name + ".mp4")
            expect = (OLD / (name + ".sha256")).read_text().strip()
            assert digest(clip) == expect, name
            meta = json.loads(
                subprocess.check_output(
                    [
                        "ffprobe",
                        "-v",
                        "error",
                        "-threads",
                        "1",
                        "-count_frames",
                        "-select_streams",
                        "v:0",
                        "-show_streams",
                        "-of",
                        "json",
                        str(clip),
                    ]
                )
            )["streams"][0]
            assert (
                int(meta["nb_read_frames"]) == count
                and meta["avg_frame_rate"] == "24/1"
                and (meta["width"], meta["height"]) == (1080, 1920)
            ), name
            records[name] = expect
        first += count
    assert len(records) == 34
    return records


def reuse(apply=False):
    records = audit()
    manifest = json.dumps(inputs(), indent=1, sort_keys=True)
    target = W / "production" / hashlib.sha256(manifest.encode()).hexdigest()[:16]
    assert target != OLD
    if apply:
        with (W / "production.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            target.mkdir(exist_ok=True)
            file = target / "inputs.json"
            if file.exists():
                assert file.read_text() == manifest
            else:
                atomic(file, manifest)
            for n, sha in records.items():
                movie = target / (n + ".mp4")
                if not movie.exists():
                    tmp = movie.with_suffix(".copy")
                    shutil.copyfile(OLD / movie.name, tmp)
                    assert digest(tmp) == sha
                    tmp.replace(movie)
                assert digest(movie) == sha, n
                atomic(target / (n + ".sha256"), sha + "\n")
    print(
        "Copied" if apply else "Checked",
        len(records),
        "clips,",
        sum(len(TIMELINE[n]) for n in records),
        "frames. Destination",
        target.name,
    )
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    reuse(parser.parse_args().apply)
