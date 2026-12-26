"""Recordings of somebody playing at the stand, with mistakes planted on purpose, to measure the ear of the app (app/src/audio/judge.ts).
python -m bt.earcases OUTDIR [piece ...]      then, in app/:  node tests/ear_bench.mjs OUTDIR"""

import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

from . import voice

C = Path(__file__).resolve().parents[2] / "app/public/content"
SR = 24000


def load(f):
    x, s = sf.read(f)
    x = x.mean(1) if x.ndim > 1 else x
    g = np.gcd(SR, s)
    return resample_poly(x, SR // g, s // g)


def room(r, t60=0.45):
    n = int(t60 * SR)
    h = r.standard_normal(n) * np.exp(-6.9 * np.arange(n) / n) * 0.1
    h[0] = 1
    return h


def clicks(ref, at, amp=0.5):
    for k, t in enumerate(at):
        i = int(t * SR)
        n = int(0.08 * SR)
        f = 1760 if k % 4 == 0 else 1175
        ref[i : i + n] += (
            amp * np.sin(2 * np.pi * f * np.arange(n) / SR) * np.exp(-np.arange(n) / (0.012 * SR))
        )


def case(pid, seed, limit=70):
    r = np.random.default_rng(seed)
    d = json.loads((C / pid / "piece.json").read_text(encoding="utf8"))

    def at(x):
        return float(np.interp(x, d["map"]["q"], d["map"]["t"]))

    band = load(C / pid / "backing.mp3")
    solo = resample_poly(voice.live(d["solo"], at, len(band) / SR), 80, 147)
    lead = 2.4
    notes = [(at(a), at(a + b), m) for a, b, m, *_ in d["solo"]][:limit]
    L = int((notes[-1][1] + 1.2) * SR)
    band, solo = np.resize(band, max(L, len(band)))[:L], solo[:L]
    pre = int(lead * SR)
    ref = np.concatenate([np.zeros(pre), band * 0.9])
    clicks(ref, [0.2 + 0.55 * k for k in range(4)])
    mine = np.zeros(len(ref) + 2 * SR)
    truth = []
    lag = 0.21
    habit = 0.035
    for a, b, _ in notes:
        i, j = int(a * SR), min(L, int(b * SR))
        k = r.random()
        e = 0
        if k < 0.08:
            truth.append("-")
            continue
        if k < 0.20:
            e = int(r.choice([-2, -1, 1, 2]))
        elif k < 0.23:
            e = 12
        f = 2 ** ((e + 0.12) / 12)
        n = j - i
        tail = int(0.03 * SR)
        src = solo[i : min(L, i + int((n + tail) * f) + 2)]
        y = np.interp(np.arange(n + tail) * f, np.arange(len(src)), src)
        q = min(200, n // 4)
        y[:q] *= np.linspace(0, 1, q)
        y[-tail:] *= np.linspace(1, 0, tail)
        p = pre + i + int((lag + habit + r.normal(0, 0.018)) * SR)
        y = y[: max(0, len(mine) - p)]
        mine[p : p + len(y)] += y
        truth.append(e)
    mine = fftconvolve(mine, room(r, 0.35))[: len(mine)]
    small = sosfilt(butter(2, [180, 7500], "band", fs=SR, output="sos"), np.pad(ref, (int(lag * SR), 0)))[
        : len(ref)
    ]
    leak = np.zeros(len(mine))
    x = fftconvolve(small, room(r))[: len(mine)]
    leak[: len(x)] = x
    loud = np.sqrt(np.mean(mine[np.abs(mine) > 0.02 * np.abs(mine).max()] ** 2))
    ll = np.sqrt(np.mean(leak[pre : pre + L] ** 2))
    mics = {}
    for name, db in (("headphones", None), ("flute +10 dB", 10), ("even", 0), ("speaker +8 dB", -8)):
        m = mine + (0 if db is None else leak * loud / ll * 10 ** (-db / 20))
        mics[name] = m * 0.1 / loud + r.standard_normal(len(m)) * 0.0008
    mics["nadie toca"] = leak * 0.1 / ll + r.standard_normal(len(leak)) * 0.0008
    return (
        dict(sr=SR, notes=[dict(t0=a + lead, t1=b + lead, midi=m) for a, b, m in notes], truth=truth),
        np.pad(ref, (0, 2 * SR)),
        mics,
    )


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for n, pid in enumerate(sys.argv[2:] or ["la-manana", "greensleeves", "amazing-grace", "rey-montana"]):
        meta, ref, mics = case(pid, n + 5)
        meta["mics"] = list(mics)
        meta["sr"] = SR // 2
        ref = resample_poly(ref, 1, 2)  # the rate the app works at
        (out / f"{pid}.json").write_text(json.dumps(meta), encoding="utf8")
        ref.astype("<f4").tofile(out / f"{pid}-ref.f32")
        for k, m in enumerate(mics.values()):
            resample_poly(m, 1, 2).astype("<f4").tofile(out / f"{pid}-{k}.f32")
        print(pid, len(meta["notes"]))
