"""Reads the takes that people save from the stand (app/src/core/recording.ts): the microphone on the left, what the app was playing on the right,
and what was written and understood in a chunk of its own.
python -m bt.recording FILE.wav ...            says what is in them
python -m bt.recording FILE.wav ... -o DIR     and leaves them ready for  node tests/ear_bench.mjs DIR
Files come from anywhere: they are only read as numbers and JSON."""

import argparse
import json
import struct
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

SR = 12000  # the rate at which the ear works


def read(f):
    b = Path(f).read_bytes()
    if b[:4] != b"RIFF" or b[8:12] != b"WAVE":
        raise ValueError(f"{f}: it is not a WAV")
    at, facts, rate, sound = 12, None, None, None
    while at + 8 <= len(b):
        name, n = struct.unpack("<4sI", b[at : at + 8])
        body = b[at + 8 : at + 8 + n]
        if name == b"fmt ":
            kind, channels, rate, _, _, bits = struct.unpack("<HHIIHH", body[:16])
            if (kind, channels, bits) != (1, 2, 16):
                raise ValueError(f"{f}: it has been converted by some other program")
        elif name == b"tuti":
            facts = json.loads(body)
        elif name == b"data":
            sound = np.frombuffer(body[: len(body) // 4 * 4], "<i2").reshape(-1, 2) / 32768
        at += 8 + n + n % 2
    if facts is None:
        raise ValueError(f"{f}: it is only sound; whatever sent it took the rest away")
    mic, ref = sound[:, 0], sound[:, 1]
    if by := round(facts.get("aligned", 0) * rate):  # moved for whoever listens to it: back to its place
        ref = np.concatenate((ref[by:], np.zeros(min(by, len(ref)), ref.dtype)))
    return facts, rate, mic, ref


def level(x):
    return 20 * np.log10(np.sqrt(np.mean(x**2)) + 1e-9)


def tell(f):
    d, rate, mic, ref = read(f)
    r = d["report"] or {}
    s = {
        k: v
        for k, v in d["mic"]["settings"].items()
        if k in ("echoCancellation", "noiseSuppression", "autoGainControl", "sampleRate")
    }
    return f"""{Path(f).name}: {d["title"]}, {len(mic) / rate:.0f} s, {len(d["notes"])} notes at {d["rate"]:.0%}
   told: {d.get("told")} · {d.get("where")} · {d.get("words") or ""}
   microphone {level(mic):.0f} dB, the app {level(ref):.0f} dB · {d["mic"]["name"]} {s} · sounding {d["sounding"] or "nothing"}
   {f"followed: {len(d['steps'])} steps" if "steps" in d else "played with the app"}
   the ear: {"deaf" if r.get("deaf") else f"{r.get('accuracy', 0):.0%}"}, {r.get("ok")} right, {r.get("wrong")} wrong, {r.get("missing")} missing, {r.get("doubt")} in doubt, leak {r.get("leak")}, delay {r.get("delay")}"""


def bench(f, out):
    """What is known of the truth: if nobody played, nothing; if it was played as well as possible, all the notes"""
    d, rate, mic, ref = read(f)
    told = d.get("told")
    name = Path(f).stem
    notes = [n for n in d["notes"] if n["t0"] >= 0]  # the others sounded before the microphone was open
    g = np.gcd(SR, rate)
    for x, end in ((mic, "0"), (ref, "ref")):
        resample_poly(x, SR // g, rate // g).astype("<f4").tofile(out / f"{name}-{end}.f32")
    meta = dict(
        sr=SR,
        lead=notes[0]["t0"],
        late=0,
        notes=notes,
        truth=[0] * len(notes),
        mics=["nobody plays" if told == "nothing" else told or "other"],
    )
    (out / f"{name}.json").write_text(json.dumps(meta), encoding="utf8")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("files", nargs="+", type=Path)
    a.add_argument("-o", dest="out", type=Path)
    a = a.parse_args()
    if a.out:
        a.out.mkdir(parents=True, exist_ok=True)
    for f in a.files:
        print(tell(f))
        if a.out and "steps" not in read(f)[0]:
            bench(f, a.out)
