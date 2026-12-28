"""The end of the rain of notes, as it sounds: a roll while the points are counted, a chord for each star, and the hall.
One file for each number of stars. `python -m bt.ending CLAPS`: CLAPS has `hall.mp3` and `near.wav`, both CC0:
https://commons.wikimedia.org/wiki/File:619016_mrrap4food_clapping-then-leaving.mp3
https://commons.wikimedia.org/wiki/File:277021_sandermotions_applause-2.wav
The moments are those of `TIMES` in app/src/ui/rain/Finale.vue."""

import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

from . import render
from .render import SR, V, hall, play

OUT = Path(__file__).resolve().parents[2] / "app/src/assets/rain"
COUNT, STAR, STEP = 2.4, 2.6, 0.55
render.INST.update(
    {
        f"end_{k}": (V + f, 0, 0, 0, 1, 1, k)
        for k, f in {
            "roll": "TimpaniRolls.sfz",
            "timp": "Timpani.sfz",
            "tpt": "TrumpetSus.sfz",
            "tpt!": "TrumpetStac.sfz",
            "tbn": "TromboneSus.sfz",
            "tbn!": "TromboneStac.sfz",
            "wah": "TromboneVib.sfz",
            "hn": "FHornSus.sfz",
            "hn!": "FHornStac.sfz",
            "tuba": "TubaSus.sfz",
            "tuba!": "TubaStac.sfz",
        }.items()
    }
)
LONG = 13


def fit(x, seconds=LONG):
    n = int(seconds * SR)
    return np.pad(x[:n], ((0, max(0, n - len(x))), (0, 0))).astype("f4")


def part(name, ev, db, pan=0.0):
    """`ev`: [from, to, note, velocity]. As loud as it is asked, whatever the samples are"""
    x = play(name if name in render.INST else f"end_{name}", ev, "end")
    # Some of the samples are not centred
    x = fit(sosfilt(butter(2, 32, "high", fs=SR, output="sos"), x, axis=0))
    e = render.envelope(x)
    assert e.max() > 1e-3, f"{name} is silent: are its samples there?"
    x = x * (10 ** (db / 20) / e.max())
    return x * np.array([min(1, 1 - pan), min(1, 1 + pan)], "f4")


def ramp(points):
    """[(second, gain)] -> a curve"""
    t = np.arange(LONG * SR) / SR
    return np.interp(t, *zip(*points)).astype("f4")[:, None]


def chord(at, to, notes, v, short):
    """Shared out among the brass, from the tuba to the trumpets"""
    k = "!" if short else ""
    seats = {f"tuba{k}": notes[:1], f"tbn{k}": notes[1:3], f"hn{k}": notes[2:5], f"tpt{k}": notes[-2:]}
    return [(s, (at, to, n, v)) for s, l in seats.items() for n in l]


def brass(notes, db):
    seats = {}
    for s, e in notes:
        seats.setdefault(s, []).append(e)
    pan = {"tuba": 0.15, "tbn": 0.3, "hn": -0.35, "tpt": 0.1}
    loud = {"tuba": -3, "tbn": -2, "hn": -3, "tpt": 0}
    out = np.zeros((LONG * SR, 2), "f4")
    for s, ev in seats.items():
        out += part(s, ev, db + loud[s.rstrip("!")], pan[s.rstrip("!")])
    return out


def roll():
    timp = part("roll", [(0.02, COUNT + 0.1, 41, 78)], -13)
    snare = part("perc", [(0.0, COUNT + 0.1, 39, 90)], -21)
    up = ramp([(0, 0), (0.1, 0.22), (COUNT - 0.1, 1), (COUNT + 0.12, 0.55), (COUNT + 0.5, 0)])
    return (timp + snare) * up


def claps(folder, at, long, layers, near, db, away):
    """A room full of them, made of the same one heard from several seats"""
    x, sr = sf.read(folder / "hall.mp3", dtype="float32")
    x = resample_poly(x, SR // 100, sr // 100)[int(1.4 * SR) : int(10.4 * SR)]
    y, sr = sf.read(folder / "near.wav", dtype="float32", always_2d=True)
    y = resample_poly(y, 147, 160, axis=0)
    g = np.random.default_rng(3)
    n = int((long + away) * SR)
    out = np.zeros((n, 2))
    for _ in range(layers):
        # Each seat a little higher or lower, and somewhere else in the recording
        f = 1 + g.uniform(-0.09, 0.09)
        p = np.arange(n) * f + g.integers(0, len(x))
        seat = np.interp(p % (len(x) - 1), np.arange(len(x)), x)
        a = g.uniform(0.1, 0.9)
        out += seat[:, None] * [np.cos(a * np.pi / 2), np.sin(a * np.pi / 2)]
    out /= np.sqrt((out[SR // 2 : SR * 2] ** 2).mean())
    if near:
        m = min(n, len(y))
        out[:m] += near * y[:m] / np.sqrt((y[SR : SR * 3] ** 2).mean())
    t = np.arange(n) / SR
    out *= (np.minimum(1, t / 0.45) ** 1.5 * np.clip((long + away - t) / away, 0, 1) ** 1.6)[:, None]
    whole = np.zeros((LONG * SR, 2), "f4")
    a = int(at * SR)
    m = min(n, len(whole) - a)
    whole[a : a + m] = out[:m] * 10 ** (db / 20)
    return whole


def sad():
    """Four steps down, with a hand on the bell, and the last one gives way"""
    at = [2.75, 3.25, 3.75, 4.25, 6.1]
    x = part("wah", [(a, b - 0.05, n, 88) for a, b, n in zip(at, at[1:], (62, 61, 60, 59))], -8)
    t = np.arange(len(x)) / SR
    last = np.clip(t - at[3] - 0.25, 0, None)
    # What it bends, in semitones: a slow, wide shake that falls
    bend = np.where(
        last > 0, 0.4 * np.minimum(1, last * 2) * np.sin(2 * np.pi * 4.6 * last) - 0.9 * last**1.6, 0
    )
    where = np.cumsum(2 ** (np.clip(bend, -2.5, 1) / 12)) - 1
    x = np.stack([np.interp(where, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
    dull = sosfilt(butter(2, 520, fs=SR, output="sos"), x, axis=0)
    hand = np.zeros(len(x))
    for a, b in zip(at, at[1:]):
        k = (t >= a) & (t < b)
        hand[k] = np.sin(np.pi * np.clip((t[k] - a) / min(0.45, b - a), 0, 1)) ** 0.7
        if b - a > 1:
            hand[k] = np.where(t[k] - a < 0.2, hand[k], 0.62 + 0.3 * np.sin(2 * np.pi * 4.6 * (t[k] - a)))
    x = dull * 1.5 * (1 - hand)[:, None] + x * hand[:, None]
    return (x * ramp([(0, 1), (5.4, 1), (6.1, 0)])).astype("f4")


def ends(folder):
    s = [STAR + k * STEP for k in range(3)]
    one = chord(s[0], s[0] + 0.3, [46, 53, 58, 62, 65, 70], 96, True)
    two = chord(s[1], s[1] + 0.3, [46, 53, 58, 65, 70, 74], 104, True)
    three = chord(s[2], s[2] + 0.3, [41, 53, 57, 65, 72, 77], 112, True)

    def drum(*l):
        return part("timp", [(a, a + 1.5, n, v) for a, n, v in l], -9)

    def snare(*l):
        return part("perc", [(a, a + 0.3, 38, v) for a, v in l], -17)

    def bells(*l):
        return part("glock", [(a, a + 2, n, 90) for a, n in l], -17, 0.3)

    f = s[2] + 0.72
    yield 0, [roll(), sad(), claps(folder, 6.0, 1.4, 2, 0, -33, 1.6)], 9.2
    yield (
        1,
        [
            roll(),
            brass(one + chord(3.3, 3.75, [51, 55, 58, 63, 67, 70], 60, False), -11),
            brass(chord(3.8, 5.3, [46, 53, 58, 62, 65, 70], 62, False), -12),
            drum((s[0], 41, 90), (3.8, 46, 70)),
            bells((s[0], 82)),
            claps(folder, 4.0, 2.6, 3, 0, -22, 2),
        ],
        9.0,
    )
    yield (
        2,
        [
            roll(),
            brass(one + two, -9),
            brass(chord(s[1] + 0.66, s[1] + 0.9, [46, 53, 58, 65, 70, 77], 104, True), -9),
            brass(chord(s[1] + 0.62, s[1] + 2.4, [46, 53, 58, 65, 70, 77], 96, False), -8),
            drum((s[0], 41, 90), (s[1], 46, 100), (s[1] + 0.66, 46, 110)),
            snare((s[1] + 0.33, 70), (s[1] + 0.495, 80), (s[1] + 0.66, 110)),
            bells((s[0], 82), (s[1], 86), (s[1] + 0.66, 89)),
            claps(folder, s[1] + 0.8, 3.6, 6, 0.4, -16, 2.6),
        ],
        10.5,
    )
    yield (
        3,
        [
            roll(),
            brass(one + two + three, -8),
            brass(
                [
                    x
                    for a in (f - 0.32, f - 0.16)
                    for x in chord(a, a + 0.12, [41, 53, 57, 65, 72, 77], 100, True)
                ],
                -11,
            ),
            brass(chord(f, f + 0.25, [46, 53, 58, 65, 74, 82], 118, True), -7),
            brass(chord(f - 0.04, f + 2.4, [34, 46, 53, 58, 65, 74, 82], 118, False), -6),
            drum((s[0], 41, 90), (s[1], 46, 100), (s[2], 41, 110), (f, 46, 122)),
            part("roll", [(f + 0.1, f + 2.3, 46, 110)], -13) * ramp([(0, 1), (f + 1.9, 1), (f + 2.5, 0)]),
            snare((s[2], 90), (f - 0.32, 80), (f - 0.16, 90), (f, 120)),
            bells((s[0], 82), (s[1], 86), (s[2], 89), (f, 94), (f + 0.14, 89), (f + 0.28, 94)),
            claps(folder, f + 0.15, 5, 11, 0.55, -12.5, 3),
        ],
        12.6,
    )


def main(folder):
    room = hall(1.5)
    for k, l, long in ends(folder):
        # The hall is in the recording of the claps already
        dry, wet = sum(l[:-1]), l[-1]
        x = dry + wet + 0.28 * np.stack([fftconvolve(dry[:, c], room[:, c])[: len(dry)] for c in (0, 1)], 1)
        x = x[: int(long * SR)]
        x[-SR // 2 :] *= np.linspace(1, 0, SR // 2)[:, None]
        x = np.tanh(x * 1.5 / np.percentile(np.abs(x), 99.95)) * 0.8
        sf.write(OUT / f"end-{k}.mp3", x, SR, format="MP3", subtype="MPEG_LAYER_III", compression_level=0.55)
        r = [
            round(20 * np.log10(np.sqrt((x[i : i + SR // 2] ** 2).mean()) + 1e-6))
            for i in range(0, len(x), SR // 2)
        ]
        print(k, round((OUT / f"end-{k}.mp3").stat().st_size / 1024), "kB", r)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
