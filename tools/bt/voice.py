"""The flute that guides is not recorded: the app plays it on the spot (app/src/audio/voice.ts) from nine real notes and the loudness of each one in the performance.
  python -m bt.voice pack            makes app/src/assets/flute.mp3 and flute.json out of the VSCO samples
`loudness` measures what the app needs from a performance; `live` is the same player, to test with."""

import json
import sys
from functools import lru_cache

import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve, oaconvolve

from . import render as R

SR = R.SR
HOME = R.ROOT.parent / "app/src/assets"
NOTES = [
    ("C3_v1_1", 60, "R"),
    ("E3_v1_1", 64, "L"),
    ("A3_v1_1", 69, "LR"),
    ("C4_v1_2", 72, "L"),
    ("E4_v1_2", 76, "LR"),
    ("A4_v1_1", 81, "LR"),
    ("C5_v1_1", 84, "R"),
    ("E5_v1_1", 88, "L"),
    ("C6_v1_1", 96, "L"),
]  # and the microphone that hears it steadiest
MARK, GAP, OUT, LAST = (
    0.1,
    0.1,
    0.22,
    R.FADE["flute"],
)  # where the click is, silence between notes, how long a note takes to die, and the last one


def pack():
    """One file: a click to know where it begins (every browser adds its own silence to an mp3) and the notes, equally loud and ready to be repeated from `loop[1]` to `loop[0]`"""
    mark = np.zeros(int(2 * MARK * SR), "f4")
    k = np.arange(-40, 41)
    mark[int(MARK * SR) + k] = 0.9 * np.exp(-((k / 6.0) ** 2))
    out, tones, at = [mark], [], len(mark)
    for name, midi, mic in NOTES:
        x, r = sf.read(
            R.SAMPLES / "vsco/Woodwinds/Flute/susvib" / f"LDFlute_susvib_{name}.wav",
            dtype="float32",
            always_2d=True,
        )
        assert r == SR
        x = x[:, ["LR".index(c) for c in mic]].mean(1)
        x = x / (8 * np.sqrt((x[int(0.3 * SR) : 2 * SR] ** 2).mean()))
        e = R.envelope(x[:, None])
        atk = float(np.argmax(e > 0.5 * e[: int(0.6 * SR)].max()) / SR)
        w = int(0.16 * SR)
        best = (-9,)
        alive = np.nonzero(e > 0.55 * np.median(e[SR // 2 : 2 * SR]))[0][-1]
        stop = min(alive - w, int(5 * SR))
        for b in range(
            int(2.6 * SR), stop, int(0.02 * SR)
        ):  # where it can go back without being noticed: the same wave and the same strength
            tail = x[b - w : b]
            lo, hi = int(0.7 * SR), b - int(1.4 * SR)
            seg = x[lo:hi]
            dot = fftconvolve(seg, tail[::-1], "valid")
            c = np.cumsum(np.r_[0, (seg.astype("f8") ** 2)])
            en = c[w:] - c[:-w]
            r_ = dot / np.sqrt(en * (tail**2).sum()) - 0.5 * np.abs(0.5 * np.log(en / (tail**2).sum()))
            i = int(np.argmax(r_))
            if r_[i] > best[0]:
                best = (float(r_[i]), lo + i + w, b)
        like, a, b = best
        f = np.linspace(0, 1, w, dtype="f4")
        y = x[:b].copy()
        y[b - w :] = y[b - w :] * (1 - f) + x[a - w : a] * f
        y = np.r_[y, x[a : a + int(0.03 * SR)]]
        tones.append(
            dict(
                midi=midi, at=round(at / SR, 5), loop=[round(a / SR, 5), round(b / SR, 5)], atk=round(atk, 4)
            )
        )
        print(
            name, midi, f"sounds at {atk * 1000:.0f} ms, repeats {a / SR:.2f}-{b / SR:.2f}, alike {like:.3f}"
        )
        assert like > 0.9, "the repetition would be heard"
        out += [y, np.zeros(int(GAP * SR), "f4")]
        at += len(y) + int(GAP * SR)
    x = np.concatenate(out)
    sf.write(HOME / "flute.mp3", x, SR, format="MP3", subtype="MPEG_LAYER_III", compression_level=0.45)
    (HOME / "flute.json").write_text(json.dumps(tones), encoding="utf-8")
    print(f"{len(x) / SR:.0f} s, {(HOME / 'flute.mp3').stat().st_size / 1e6:.2f} MB")


@lru_cache(1)
def tones():
    x = sf.read(HOME / "flute.mp3", dtype="float32")[0]
    off = int(np.argmax(np.abs(x[: int(0.4 * SR)]))) - int(MARK * SR)
    L = json.loads((HOME / "flute.json").read_text(encoding="utf-8"))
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
        : int(seconds * SR)
    ].astype("f4")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pack()
