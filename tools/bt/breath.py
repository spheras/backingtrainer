"""The voice of the teachers whose instrument is not the flute, out of recordings of a real one:

  python -m bt.breath recorder|melodica [TEACHER]    makes voice.mp3 and line.mp3 in the folder of the teacher, and says in teacher.json where each note is

The recordings go in tools/samples/recorder and tools/samples/melodica:
- recorder: the sustained notes of the Baroque Soprano Recorder of the Versilian Community Sample Library (CC0), with the name of the note: `Fs4.wav`
- melodica: Hohner Melodica, by fese (https://freesound.org/people/fese/packs/1425/, CC BY 4.0), with the number of each sound: `23033.mp3`

They are prepared as `bt.voice` and `bt.line` do with the flute, with one difference. In a reed the fundamental is weak, and dividing by it would
spoil the rest: here the strongest harmonic leads, all of them say how loud the note is, and `first` says how strong the fundamental has to be."""

import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d
from scipy.signal import resample_poly

from . import render as R
from .line import BREATH, FADE, FROM, TONE, slow, wobble
from .sounds import repeat
from .voice import GAP, MARK, SR

NAMED = {n: i for i, n in enumerate("C Cs D Ds E F Fs G Gs A As B".split())}
MELODICA = {23033: 60, 23036: 64, 23038: 67, 23031: 70, 23034: 72, 23037: 76, 23039: 79, 23032: 82, 23035: 84}
SHAKY = 88, 96  # notes of the recorder whose breath trembles: their neighbours, a tone away, do for them
LONG = 2.9  # seconds of each recording that are enough
# how loud the fundamental and the harmonics of our flute are, at these heights: the others are made as loud to the ear
FLUTE = [62, 69, 74, 80, 86, 93], [(0, -10, -17, -17, -32), (0, -8, -17, -23), (0, -8, -13, -26), (0, -8, -18, -23), (0, -22, -26), (0, -15, -35)]  # fmt: skip
STRONG = {"recorder": 1, "melodica": 1.3}  # a melodica over a band is not a flute: it is heard
AIR = {"recorder": 1, "melodica": 0.25}  # what is heard of the air in a melodica is mostly its case


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def heard(f):
    """How much the ear makes of a frequency (the curve A)"""
    s = np.asarray(f, float) ** 2
    return (
        1.2589 * 12194**2 * s**2
        / ((s + 20.6**2) * np.sqrt((s + 107.7**2) * (s + 737.9**2)) * (s + 12194**2))
    )  # fmt: skip


def loud(strengths, midi):
    k = np.arange(1, len(strengths) + 1)
    return float(np.sqrt(((np.asarray(strengths) * heard(hz(midi) * k)) ** 2).sum()))


def wanted(midi):
    at, dbs = FLUTE
    return float(np.interp(midi, at, [loud(10 ** (np.array(d) / 20), m) for m, d in zip(at, dbs)]))


def notes(which):
    """{midi: samples, from the moment it speaks and exactly in tune}"""
    out = {}
    for f in (R.SAMPLES / which).iterdir():
        if which == "melodica":
            midi = MELODICA.get(int(f.stem)) if f.stem.isdigit() else None
        else:  # a soprano sounds an octave higher than its notes are called
            n = re.fullmatch(r"([A-G]s?)(\d)", f.stem)
            midi = n and 24 + NAMED[n[1]] + 12 * int(n[2])
        if not midi or midi in SHAKY:
            continue
        x, sr = sf.read(f, always_2d=True)
        x = x.mean(1)
        if sr != SR:
            x = resample_poly(x, SR // 300, sr // 300)
        e = R.envelope(x[:, None])
        on = int(np.argmax(e > 0.1 * np.median(e[SR // 2 : 2 * SR])))
        x = x[max(0, on - int(0.005 * SR)) :][: int((LONG + 0.8) * SR)]
        z = slow(x, hz(midi), 0.1)[SR // 2 : 2 * SR]  # how far it is from its note
        off = np.polyfit(np.arange(len(z)) / SR, np.unwrap(np.angle(z)), 1)[0] / (2 * np.pi)
        if abs(off) > 0.05:
            rt = hz(midi) / (hz(midi) + off)
            x = np.interp(np.arange(0, len(x) - 1, rt), np.arange(len(x)), x)
        n = int(0.004 * SR)
        x[:n] *= np.linspace(0, 1, n)
        out[midi] = x[: int(LONG * SR)]
    return dict(sorted(out.items()))


def even(x, midi):
    """-> harmonics from the second on, air, samples a cycle, cycles, strength of the fundamental; as loud all along, and ready to repeat"""
    f = hz(midi)
    A = [slow(x, f * k, 0.05) for k in range(1, 6)]
    h = 1 + int(np.argmax([np.median(np.abs(a)) for a in A]))
    turns = f * np.arange(len(x)) / SR + np.unwrap(np.angle(A[h - 1])) / (2 * np.pi * h)
    whole = gaussian_filter1d(np.sqrt(sum(np.abs(a) ** 2 for a in A)), 0.03 * SR)
    whole = np.maximum(whole, 0.3 * np.median(whole))
    P = round(SR / f)
    first = np.ceil(turns[int(FROM * SR)])
    cycles = int(turns[len(x) - int(0.06 * SR)] - first)
    at = np.interp(first + np.arange(cycles * P) / P, turns, np.arange(len(x)))
    j = at.astype(int)
    u = at - j
    p0, p1, p2, p3 = (x[j + k] for k in (-1, 0, 1, 2))
    y = p1 + 0.5 * u * (p2 - p0 + u * (2 * p0 - 5 * p1 + 4 * p2 - p3 + u * (3 * (p1 - p2) + p3 - p0)))
    y = y / np.interp(at, np.arange(len(x)), whole)
    ph = 2 * np.pi * np.arange(len(y)) / P
    tone, all_, strengths = np.zeros(len(y)), np.zeros(len(y)), []
    for k in range(1, int(16000 / f) + 1):
        z = slow(y, k * SR / P, 0.045)
        all_ += (z * np.exp(1j * k * ph)).real
        strengths.append(float(np.median(np.abs(z))))
        if k > 1:
            tone += np.abs(z) * np.cos(
                k * ph + 0.9 * k + np.pi * k * k / 12
            )  # so spread that a reed has no spikes
    air = y - all_
    here = np.sqrt(gaussian_filter1d(air**2, 0.012 * SR))
    air *= np.minimum(1, np.median(here) / np.maximum(here, 1e-9))  # a key that clicks is not air
    F = round(FADE * f) * P
    n = len(y) - F
    w = np.linspace(0, 1, F)
    for v, up, down in ((tone, w, 1 - w), (air, np.sqrt(w), np.sqrt(1 - w))):
        v[:F] = v[:F] * up + v[n:] * down
    return tone[:n], air[:n], P, n // P, strengths


def click():
    mark = np.zeros(int(2 * MARK * SR))
    k = np.arange(-40, 41)
    mark[int(MARK * SR) + k] = 0.9 * np.exp(-((k / 6.0) ** 2))
    return mark


def pack(which, home):
    N = notes(which)
    single, line = [click()], [np.stack([click()] * 2, 1)]
    tones, lines = [], []
    a = b = len(single[0])
    for midi, x in N.items():
        tone, air, P, cycles, strengths = even(x, midi)
        g = STRONG[which] * wanted(midi) / loud(strengths, midi)
        first = g * strengths[0]
        y = np.stack([tone * g * TONE, air * g * AIR[which] * BREATH], 1)
        assert np.abs(y).max() < 1, (midi, np.abs(y).max())
        y = np.r_[y[-P * 8 :], y, y[: P * 8]]
        lines.append({"midi": midi, "at": round((b + P * 8) / SR, 6), "cycle": P, "cycles": cycles, "first": round(first, 3)})  # fmt: skip
        line += [y, np.zeros((int(GAP * SR), 2))]
        b += len(y) + int(GAP * SR)

        # The same loudness as in the line: the player of single notes has them at an eighth, and the fundamental of the other is 1 there
        z, lo, hi, like = repeat(x.astype("f4"))
        s = [
            np.median(np.abs(slow(z, hz(midi) * k, 0.05)[SR // 2 : hi]))
            for k in range(1, min(20, int(16000 / hz(midi))))
        ]
        z = z * (STRONG[which] * wanted(midi) / loud(s, midi)) * 2**0.5 / 8
        assert np.abs(z).max() < 1, (midi, np.abs(z).max())
        e = R.envelope(z[:, None])
        atk = float(np.argmax(e > 0.5 * e[: int(0.6 * SR)].max()) / SR)
        tones.append({"midi": midi, "at": round(a / SR, 5), "loop": [round(k / SR, 5) for k in (lo, hi)], "atk": round(atk, 4)})  # fmt: skip
        single += [z, np.zeros(int(GAP * SR))]
        a += len(z) + int(GAP * SR)
        print(midi, f"speaks at {atk * 1000:.0f} ms, repeats {lo / SR:.2f}-{hi / SR:.2f} (alike {like:.3f}); {cycles} cycles of {P}, fundamental {first:.2f}, peaks {np.abs(y).max():.2f} {np.abs(z).max():.2f}")  # fmt: skip
    f = home / "teacher.json"
    old = f.read_text(encoding="utf-8")
    said = {"tones": lines, "vibrato": [] if which == "melodica" else wobble()}
    text = re.sub(r'\n {4}"line": .*', "", old)
    # nothing else of the file is touched: people write in it
    text, times = re.subn(
        r'\n {4}"tones": \[.*?\n {4}\]',
        lambda m: f'\n    "line": {json.dumps(said)},\n    "tones": [\n' + ",\n".join(f"      {json.dumps(t)}" for t in tones) + "\n    ]",
        text, count=1, flags=re.S,
    )  # fmt: skip
    assert times == 1 and json.loads(text)["instrument"]["tones"] == tones
    for name, parts, small in (("voice.mp3", single, 0.45), ("line.mp3", line, 0.3)):
        x = np.concatenate(parts)
        sf.write(home / name, x, SR, format="MP3", subtype="MPEG_LAYER_III", compression_level=small)
        print(f"{name}: {len(x) / SR:.1f} s, {(home / name).stat().st_size / 1e6:.2f} MB")
    f.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    which = sys.argv[1]
    pack(which, Path(sys.argv[2]) if sys.argv[2:] else R.ROOT.parent.parent / f"tutti-{which}/teacher")
