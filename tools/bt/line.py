"""The notes with which the guide phrases: slurs, tongue, accents and ends of phrases as the score asks (the player is app/src/audio/line.ts).

  python -m bt.line       makes the line.mp3 of its teacher, and says in teacher.json where each note is, out of tools/samples (`bt.sounds`)

What is in it: the same notes as in voice.mp3, each with its pitch and its strength made even, a whole number of samples a cycle, the phase of
every harmonic in the same place in all of them, and a whole number of cycles that repeats for ever. So two notes can be mixed without cancelling
each other, and any place can follow any other. The left channel holds the harmonics from the second on; the right one, the air. The fundamental is
not in it: it is a sine. So the brightness and the air can be moved apart from the strength, as the lips do."""

import json
import re
import sys

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d
from scipy.signal import oaconvolve

from . import render as R
from .voice import GAP, HOME, MARK, SR

FROM = 0.3  # where each note has already settled
FADE = 0.3  # of the loop over itself
TONE, BREATH = 0.5, 4  # how loud each channel is written: the air is faint, and the mp3 would lose it


def slow(x, f, w):
    """One harmonic as a complex envelope: strength and phase"""
    n = int(w * SR) | 1
    h = np.hanning(n)
    return 2 * oaconvolve(x * np.exp(-2j * np.pi * f * np.arange(len(x)) / SR), h / h.sum(), "same")


def even(x, midi):
    """-> harmonics from the second on, air, samples a cycle, cycles. Both as if the fundamental were 1, and ready to repeat"""
    f = 440 * 2 ** ((midi - 69) / 12)
    a = slow(x, f, 0.05)
    turns = f * np.arange(len(x)) / SR + np.unwrap(np.angle(a)) / (2 * np.pi)  # how many cycles have gone by
    P = round(SR / f)
    i0 = int(FROM * SR)
    first = np.ceil(turns[i0])
    cycles = int(turns[len(x) - int(0.06 * SR)] - first)
    at = np.interp(first + np.arange(cycles * P) / P, turns, np.arange(len(x)))
    j = at.astype(int)
    u = at - j
    # cubic, so that the highest harmonics are not dulled
    p0, p1, p2, p3 = (x[j + k] for k in (-1, 0, 1, 2))
    y = p1 + 0.5 * u * (p2 - p0 + u * (2 * p0 - 5 * p1 + 4 * p2 - p3 + u * (3 * (p1 - p2) + p3 - p0)))
    y = y / np.interp(at, np.arange(len(x)), gaussian_filter1d(np.abs(a), 0.02 * SR))
    ph = 2 * np.pi * np.arange(len(y)) / P
    tone, all_ = np.zeros(len(y)), np.zeros(len(y))
    for k in range(1, int(16000 / f) + 1):
        z = slow(y, k * SR / P, 0.045)
        all_ += (z * np.exp(1j * k * ph)).real
        if k > 1:
            tone += np.abs(z) * np.cos(
                k * ph + 0.9 * k
            )  # the same phase in every note, spread so that the wave is not a spike
    air = y - all_
    F = round(FADE * f) * P
    n = len(y) - F
    w = np.linspace(0, 1, F)
    for v, up, down in ((tone, w, 1 - w), (air, np.sqrt(w), np.sqrt(1 - w))):
        v[:F] = v[:F] * up + v[n:] * down
    return tone[:n], air[:n], P, n // P


def wobble():
    """The vibrato of a real flute, a curve that repeats: ups and downs of its pitch, with their irregularities"""
    x, _ = sf.read(R.SAMPLES / "vsco/Woodwinds/Flute/expvib/LDFlute_expvib_E4_v1_1.wav", always_2d=True)
    f = 440 * 2 ** ((76 - 69) / 12)
    p = np.unwrap(np.angle(slow(x.mean(1), f, 0.03)))[:: SR // 100]
    c = np.diff(p)
    c = c - gaussian_filter1d(c, 12)
    c = gaussian_filter1d(c, 1)
    up = [i for i in range(1, len(c)) if c[i - 1] < 0 <= c[i]]  # it repeats from one way up to another
    a = next(i for i in up if i > 380)
    b = next(i for i in up if i > a + 280)
    c = c[a:b]
    c = c - c.mean()
    return np.round(c / c.std(), 2).tolist()


def pack():
    mark = np.zeros(int(2 * MARK * SR))
    k = np.arange(-40, 41)
    mark[int(MARK * SR) + k] = 0.9 * np.exp(-((k / 6.0) ** 2))
    out, tones, at = [np.stack([mark, mark], 1)], [], len(mark)
    for n in json.loads((R.SAMPLES / "flute/tones.json").read_text(encoding="utf-8")):
        tone, air, P, cycles = even(sf.read(R.SAMPLES / "flute" / n["file"])[0], n["midi"])
        y = np.stack([tone * TONE, air * BREATH], 1)
        assert np.abs(y).max() < 1, np.abs(y).max()
        # what is before and after, for the mp3 and to read a little beyond
        y = np.r_[y[-P * 8 :], y, y[: P * 8]]
        tones.append({"midi": n["midi"], "at": round((at + P * 8) / SR, 6), "cycle": P, "cycles": cycles})
        print(n["file"], f"{cycles} cycles of {P}, {cycles * P / SR:.2f} s")
        out += [y, np.zeros((int(GAP * SR), 2))]
        at += len(y) + int(GAP * SR)
    x = np.concatenate(out)
    sf.write(HOME / "line.mp3", x, SR, format="MP3", subtype="MPEG_LAYER_III", compression_level=0.3)
    # In a single line, and nothing else of the file is touched: people write in it
    f, line = HOME / "teacher.json", json.dumps({"tones": tones, "vibrato": wobble()})
    says = re.sub(r'\n {4}"line": .*', "", f.read_text(encoding="utf-8"))
    says = re.sub(r'\n {4}"tones": \[', lambda m: f'\n    "line": {line},{m[0]}', says, count=1)
    assert json.loads(says)["instrument"]["line"]["tones"] == tones
    f.write_text(says, encoding="utf-8", newline="\n")
    print(f"{len(x) / SR:.1f} s, {(HOME / 'line.mp3').stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pack()
