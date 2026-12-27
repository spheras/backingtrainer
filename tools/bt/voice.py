"""The flute that guides is not recorded: the app plays it on the spot (app/src/audio/voice.ts) from six real notes and the loudness of each one in the performance.
  python -m bt.voice pack            makes the voice.mp3 of its teacher, and says in teacher.json where each note is, out of tools/samples/flute (`bt.sounds`)
The teacher lives in the library of the flute: BT_TEACHER says where its folder is, if it is not the usual one.
`loudness` measures what the app needs from a performance; `live` is the same player, to test with."""

import json
import os
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import oaconvolve

from . import render as R

SR = R.SR
HOME = next(  # beside the project, or beside a second copy of it
    (
        d
        for d in (
            Path(os.environ.get("BT_TEACHER", "?")),
            R.ROOT.parent / ".tools/tutti-flute/teacher",
            R.ROOT.parent.parent / "tutti-flute/teacher",
        )
        if d.is_dir()
    ),
    Path("teacher"),
)
MARK, GAP, OUT, LAST = (
    0.1,
    0.1,
    0.22,
    R.FADE["flute"],
)  # where the click is, silence between notes, how long a note takes to die, and the last one


def teacher():
    return json.loads((HOME / "teacher.json").read_text(encoding="utf-8"))


def pack():
    """One file: a click to know where it begins (every browser adds its own silence to an mp3) and the notes, equally loud and ready to be repeated from `loop[1]` to `loop[0]`"""
    mark = np.zeros(int(2 * MARK * SR), "f4")
    k = np.arange(-40, 41)
    mark[int(MARK * SR) + k] = 0.9 * np.exp(-((k / 6.0) ** 2))
    out, tones, at = [mark], [], len(mark)
    for n in json.loads((R.SAMPLES / "flute/tones.json").read_text(encoding="utf-8")):
        x = sf.read(R.SAMPLES / "flute" / n["file"], dtype="float32")[0]
        x = x / (8 * np.sqrt((x[int(0.3 * SR) : int(1.5 * SR)] ** 2).mean()))
        e = R.envelope(x[:, None])
        atk = float(np.argmax(e > 0.5 * e[: int(0.6 * SR)].max()) / SR)
        tones.append(
            dict(
                midi=n["midi"],
                at=round(at / SR, 5),
                loop=[round(k / SR, 5) for k in n["loop"]],
                atk=round(atk, 4),
            )
        )
        print(n["file"], f"sounds at {atk * 1000:.0f} ms")
        out += [x, np.zeros(int(GAP * SR), "f4")]
        at += len(x) + int(GAP * SR)
    x = np.concatenate(out)
    sf.write(HOME / "voice.mp3", x, SR, format="MP3", subtype="MPEG_LAYER_III", compression_level=0.45)
    says = teacher()
    says["instrument"]["tones"] = tones
    (HOME / "teacher.json").write_text(
        json.dumps(says, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"{len(x) / SR:.0f} s, {(HOME / 'voice.mp3').stat().st_size / 1e6:.2f} MB")


@lru_cache(1)
def tones():
    x = sf.read(HOME / "voice.mp3", dtype="float32")[0]
    off = int(np.argmax(np.abs(x[: int(0.4 * SR)]))) - int(MARK * SR)
    L = teacher()["instrument"]["tones"]
    return [
        {**t, "x": x[off + int(t["at"] * SR) : off + int((t["at"] + t["loop"][1] + 0.02) * SR)]} for t in L
    ]


def score(notes, sec):
    """[tone, speed, first moment of the sample, starts, ends, fades out in] for each note, in seconds"""
    out = []
    N = sorted(n for n in notes if n[1] > 0)
    last = max(sec(n[0] + n[1]) for n in N)
    for k, (q, d, m, *_) in enumerate(N):
        a, b = sec(q), sec(q + d)
        t = min(tones(), key=lambda t: abs(t["midi"] - m))
        rt = 2 ** ((m - t["midi"]) / 12)
        late = t["atk"] / rt
        skip = max(late - 0.16, max(0, late - 0.035) * min(1, max(0, (0.75 - (b - a)) / 0.4)))
        nx = N[k + 1] if k + 1 < len(N) else None
        end = b > last - 0.2
        if nx and nx[2] == m and nx[0] - q - d < 0.01:
            b = a + (b - a) * 0.8  # tongued
        a -= late - skip
        b = b if end else max(a + 0.07, b - late + 0.05)
        out.append((t, rt, skip * rt, max(0, a), b, LAST if end else OUT))
    return N, out


def wave(t, rt, pos, n):
    p = pos * SR + np.arange(n) * rt
    a, b = (v * SR for v in t["loop"])
    p = np.where(p >= b, a + (p - b) % (b - a), p)
    i = p.astype("i4")
    x = t["x"]
    return x[i] + (x[i + 1] - x[i]) * (p - i)


def fade(n, body, out):
    u = np.clip((np.arange(n) / SR - body) / out, 0, 1)
    return np.minimum(1, np.arange(n) / SR / 0.012) * (
        (1 - u) ** 2 if out == OUT else np.cos(u * np.pi / 2) ** 2
    )


def loudness(x, notes, sec):
    """How strongly the app has to play every note to sound like `x`"""
    N, S = score(notes, sec)
    v = []
    for (q, d, *_), (t, rt, pos, a, b, _out) in zip(N, S):
        i, j = sec(q), sec(q + d)
        L = min(b, j) - i
        lo, hi = i + min(0.09, 0.35 * L), i + max(0.5 * L, L - 0.05)
        hi = min(hi, lo + 2.5)
        n = int((hi - a) * SR) + 1
        y = wave(t, rt, pos, n)[int((lo - a) * SR) :]
        z = x[int(lo * SR) : int(hi * SR)]
        v.append(np.sqrt((z**2).mean() / (y**2).mean()) if len(z) and len(y) else np.nan)
    v = np.array(v)
    v[~np.isfinite(v)] = np.nanmedian(v)
    mid = np.array([np.median(v[max(0, k - 6) : k + 7]) for k in range(len(v))])
    v = np.clip(v, mid * 0.4, mid * 1.8)  # no note sticks out of its phrase
    return [[round(n[0], 4), round(n[1], 4), n[2], round(float(g), 3)] for n, g in zip(N, v)]


def measured(x, notes, sec):
    """[[quarter, length, midi, strength]]: as loud, note by note and as a whole, as `x`"""
    out = loudness(x, notes, sec)
    y = live(out, sec, len(x) / SR)
    assert len(out) == len(notes)
    k = 10 ** ((R.level(x[:, None]) - R.level(y[:, None])) / 20)
    return [[*n[:3], round(n[3] * k, 3)] for n in out]


def live(notes, sec, seconds, wet=R.INST["flute"][3]):
    """What the app will play"""
    out = np.zeros(int((seconds + 3) * SR))
    for n, (t, rt, pos, a, b, f) in zip(*score(notes, sec)):
        m = int((b - a + f) * SR)
        s = int(a * SR)
        if s >= len(out):
            break
        y = wave(t, rt, pos, m) * fade(m, b - a, f) * (n[3] if len(n) > 3 else 0.8)
        y = y[: len(out) - s]
        out[s : s + len(y)] += y
    return (out + wet * oaconvolve(out, R.hall(1.7).mean(1) * 2**0.5)[: len(out)])[
        : round(seconds * SR)
    ].astype("f4")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pack()
