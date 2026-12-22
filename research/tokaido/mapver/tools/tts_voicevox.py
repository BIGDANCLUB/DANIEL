"""script.md のナレーションを VOICEVOX で 1 行ずつ合成する。

  python tools/tts_voicevox.py --kana          # 読み（カナ）だけを out/kana.txt に出して確認（音声は作らない）
  python tools/tts_voicevox.py                 # 音声を作る（作成済みで文が同じ行はスキップ）
  python tools/tts_voicevox.py --redo OS-3 AK-1  # 指定した行だけ作り直す

VOICEVOX エンジン（http://127.0.0.1:50021）が起動している必要がある。
読みの直しは readings.json（{"表記": "読ませたい書き方"}）。台本の表記は変えず、合成に渡す文字だけ置き換える。
出力: out/voice/<ID>.wav（48kHz mono）と out/voice/lines.json（ID・文・秒数）
"""
import argparse
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINE = "http://127.0.0.1:50021"
CFG = {"speaker": 13, "speedScale": 1.0, "intonationScale": 1.1, "pitchScale": 0.0, "volumeScale": 1.0,
       "prePhonemeLength": 0.05, "postPhonemeLength": 0.05, "pauseLengthScale": 0.9, "outputSamplingRate": 48000}
if (ROOT / "voice.json").exists():
    CFG.update(json.loads((ROOT / "voice.json").read_text(encoding="utf-8")))


def script_lines():
    out = []
    for m in re.finditer(r"^- `([^`]+)` (.+)$", (ROOT / "script.md").read_text(encoding="utf-8"), re.M):
        out.append({"id": m.group(1), "text": m.group(2).strip()})
    ids = [x["id"] for x in out]
    assert len(ids) == len(set(ids)), "ID が重複しています"
    return out


def spoken(text, readings):
    for k in sorted(readings, key=len, reverse=True):
        text = text.replace(k, readings[k])
    return text.replace("「", "").replace("」", "")


def post(path, params=None, body=None):
    url = ENGINE + path + ("?" + urllib.parse.urlencode(params) if params else "")
    data = json.dumps(body).encode("utf-8") if body is not None else b""
    req = urllib.request.Request(url, data=data, method="POST", headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kana", action="store_true")
    ap.add_argument("--redo", nargs="*", default=[])
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    readings = json.loads((ROOT / "readings.json").read_text(encoding="utf-8")) if (ROOT / "readings.json").exists() else {}
    vdir = ROOT / "out" / "voice"
    vdir.mkdir(parents=True, exist_ok=True)
    lines = script_lines()
    kana_out, meta = [], []
    for ln in lines:
        text = spoken(ln["text"], readings)
        key = hashlib.sha1((text + json.dumps(CFG, sort_keys=True)).encode()).hexdigest()[:12]
        wav = vdir / f"{ln['id']}.wav"
        keyf = vdir / f"{ln['id']}.key"
        if a.kana:
            q = json.loads(post("/audio_query", {"text": text, "speaker": CFG["speaker"]}))
            kana_out.append(f"{ln['id']}\t{ln['text']}\n\t{q['kana']}\n")
            continue
        if not (wav.exists() and keyf.exists() and keyf.read_text() == key and ln["id"] not in a.redo):
            q = json.loads(post("/audio_query", {"text": text, "speaker": CFG["speaker"]}))
            for k in ("speedScale", "intonationScale", "pitchScale", "volumeScale", "prePhonemeLength", "postPhonemeLength", "pauseLengthScale", "outputSamplingRate"):
                q[k] = CFG[k]
            q["outputStereo"] = False
            wav.write_bytes(post("/synthesis", {"speaker": CFG["speaker"]}, q))
            keyf.write_text(key)
            print("  合成", ln["id"])
        with wave.open(str(wav), "rb") as w:
            dur = w.getnframes() / w.getframerate()
        meta.append({**ln, "spoken": text, "dur": round(dur, 3)})
    if a.kana:
        (ROOT / "out" / "kana.txt").write_text("\n".join(kana_out), encoding="utf-8")
        print(f"{len(kana_out)} 行の読みを out/kana.txt に書きました")
        return
    (vdir / "lines.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(m["dur"] for m in meta)
    print(f"{len(meta)} 行 / 読み上げ合計 {total:.1f} 秒（{total / 60:.1f} 分）")


if __name__ == "__main__":
    main()
