"""scenes.json と out/voice/lines.json から、全体のタイムラインとナレーション音声を作る。

  python tools/build_timeline.py
出力: graphics/timeline.js（window.TIMELINE）、out/timeline.json、out/narration.wav（48kHz mono。行の間は無音）
"""
import json
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RATE = 48000


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = json.loads((ROOT / "scenes.json").read_text(encoding="utf-8"))
    lines = {x["id"]: x for x in json.loads((ROOT / "out" / "voice" / "lines.json").read_text(encoding="utf-8"))}
    used, t, scenes, pcm = set(), 0.0, [], bytearray()

    def pad_to(sec):
        need = int(round(sec * RATE)) * 2 - len(pcm)
        assert need >= 0, "音声が重なっています"
        pcm.extend(b"\x00" * need)

    for sc in cfg["scenes"]:
        start = t
        t += sc["lead"]
        out_lines = []
        for i, lid in enumerate(sc["lines"]):
            ln = lines[lid]
            if i > 0:  # 行ごとの間（gap_before があればその値、なければ全体の line_gap）
                t += sc.get("gap_before", {}).get(lid, cfg["line_gap"])
            assert lid not in used, f"{lid} が2回使われています"
            used.add(lid)
            pad_to(t)
            with wave.open(str(ROOT / "out" / "voice" / f"{lid}.wav"), "rb") as w:
                assert (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, RATE), lid
                pcm.extend(w.readframes(w.getnframes()))
            out_lines.append({"id": lid, "text": ln["text"], "start": round(t, 3), "end": round(t + ln["dur"], 3)})
            t += ln["dur"]
        t += sc["tail"]
        scenes.append({**{k: v for k, v in sc.items() if k not in ("lines", "lead", "tail", "gap_before")},
                       "start": round(start, 3), "end": round(t, 3), "lines": out_lines})
    missing = set(lines) - used
    assert not missing, f"scenes.json に入っていない行: {sorted(missing)}"
    pad_to(t)
    tl = {"fps": cfg["fps"], "width": cfg["width"], "height": cfg["height"], "duration": round(t, 3), "scenes": scenes}
    (ROOT / "out" / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "graphics").mkdir(exist_ok=True)
    (ROOT / "graphics" / "timeline.js").write_text("window.TIMELINE = " + json.dumps(tl, ensure_ascii=False) + ";\n", encoding="utf-8")
    with wave.open(str(ROOT / "out" / "narration.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(bytes(pcm))
    for s in scenes:
        print(f"{int(s['start'] // 60):2d}:{s['start'] % 60:04.1f}  {s['end'] - s['start']:5.1f}秒  {s['id']:18} {s['title']}")
    print(f"全体 {t:.1f} 秒（{int(t // 60)}分{t % 60:.0f}秒）")


if __name__ == "__main__":
    main()
