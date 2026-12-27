"""Recordings of somebody playing at the stand, with mistakes planted on purpose, to measure the ear of the app (app/src/audio/judge.ts).
python -m bt.earcases OUTDIR [piece ...]      then, in app/:  node tests/ear_bench.mjs OUTDIR"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, istft, resample_poly, sosfilt, stft

from . import voice

C = Path(__file__).resolve().parents[2] / "app/public/content"
SR = 24000
PIECES = [
    "la-manana",
    "greensleeves",
    "amazing-grace",
    "rey-montana",
    "concierto-sol-3",  # fast
    "haendel-do-2",  # fast
    "hervir-coles",  # repeated notes
    "trencito-suabo",  # repeated notes
    "largo-nuevo-mundo",  # slow
]
# Exercises over the drone: the tonic of the drone, and the notes
SCALE = [0, 2, 4, 5, 7, 9, 11, 12, 11, 9, 7, 5, 4, 2, 0]
DRILLS = {
    "drone-c-scale": (60, [(1, 72 + x) for x in SCALE] * 2),
    "drone-g-scale": (55, [(0.5, 67 + x) for x in SCALE] * 4),
    "drone-f-arpeggio": (53, [(1, 65 + x) for x in (0, 4, 7, 12, 16, 12, 7, 4)] * 4),
    "drone-d-long": (62, [(4, 74 + x) for x in (0, 2, 4, 5, 7, 5, 4, 2, 0)]),
    "drone-c-first": (60, [(2, 72 + x) for x in (-1, -3, -5, -3, -1, -1, -3, -3, -5, -3, -1, -3, -5)]),
}
# How it is played and heard. Delays, habits and lengths in seconds, tuning and vibrato in cents, levels in dB
USUAL = dict(lag=0.21, habit=0.035, jitter=0.018, tuning=12, vibrato=0, levels=0, short=1, limit=70)
WAYS = {
    "usual": {},
    "close": dict(lag=0.02, habit=-0.03, tuning=-25, limit=45),
    "bluetooth": dict(lag=0.4, habit=0.05, tuning=30, limit=45),
    "vibrato": dict(lag=0.12, tuning=30, vibrato=35, limit=45),
    "uneven": dict(lag=0.15, jitter=0.035, levels=6, short=0.55, limit=45),
}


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


def drone(tonic, seconds):
    """The one of the app (app/src/audio/drone.ts)"""
    t = np.arange(int(seconds * SR)) / SR
    x = np.zeros(len(t))
    for v, (ratio, gain) in enumerate(((1, 1), (1.5, 0.62), (2, 0.4))):
        for k, p in enumerate((1, 0.55, 0.36, 0.2, 0.12, 0.07, 0.04)):
            f = round(440 * 2 ** ((tonic - 69) / 12) * ratio * (k + 1) * 10) / 10
            sway = np.sin(2 * np.pi * (1 + (k + v) % 3) / 10 * t + k * 2.4 + v)
            x += gain * p * np.sin(2 * np.pi * f * t) * (1 + 0.22 * sway)
    top = np.abs(x).max()
    air = np.random.default_rng(7).uniform(-1, 1, len(t))
    x += top * 0.03 * sosfilt(butter(1, 4000, fs=SR, output="sos"), air)
    return 0.17 * x / top * np.minimum(1, t / 0.5)


def phone(x, r):
    """A small loudspeaker near its limit, and a microphone that turns itself up and down although it was asked not to"""
    x = sosfilt(butter(3, [450, 7000], "band", fs=SR, output="sos"), x)
    x = np.tanh(2.5 * x / (np.abs(x).max() + 1e-9))
    level = np.sqrt(sosfilt(butter(1, 1.5, fs=SR, output="sos"), x**2).clip(1e-6))
    return x / (level + 0.05)


def cleaned(x):
    """What a phone does to clean a call: it takes away what does not change"""
    f, t, z = stft(x, SR, nperseg=512)
    m = np.abs(z)
    still = np.zeros(len(f))
    g = np.zeros_like(m)
    for i in range(m.shape[1]):
        still = np.where(m[:, i] < still, 0.9 * still + 0.1 * m[:, i], still * 1.01 + 0.004 * m[:, i])
        g[:, i] = np.clip(1 - 1.5 * still / (m[:, i] + 1e-9), 0.08, 1)
    return istft(z * g, SR, nperseg=512)[1][: len(x)]


def score(pid):
    if pid not in DRILLS:
        d = json.loads((C / pid / "piece.json").read_text(encoding="utf8"))
        return d, load(C / pid / "backing.mp3")
    tonic, l = DRILLS[pid]
    solo, q = [], 0
    for x, m in l:
        solo.append([q, x, m])
        q += x
    return dict(map=dict(q=[0, q + 8], t=[0, (q + 8) * 0.6]), solo=solo), drone(tonic, q * 0.6 + 2)


def case(pid, seed, way="usual"):
    how = USUAL | WAYS[way]
    r = np.random.default_rng(seed)
    d, band = score(pid)

    def at(x):
        return float(np.interp(x, d["map"]["q"], d["map"]["t"]))

    lead = 2.4
    notes = [(at(a), at(a + b), m) for a, b, m, *_ in d["solo"]][: how["limit"]]
    L = int((notes[-1][1] + 1.2) * SR)
    solo = resample_poly(voice.live(d["solo"][: how["limit"] + 1], at, L / SR + 1), 80, 147)
    band, solo = np.resize(band, max(L, len(band)))[:L], solo[:L]
    pre = int(lead * SR)
    ref = np.concatenate([np.zeros(pre), band * 0.9])
    clicks(ref, [0.2 + 0.55 * k for k in range(4)])
    mine = np.zeros(len(ref) + 2 * SR)
    truth = []
    lag = how["lag"]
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
        n = j - i
        if how["short"] < 1:
            n = int(n * r.uniform(how["short"], 1))
        tail = int(0.03 * SR)
        cents = how["tuning"] + how["vibrato"] * np.sin(2 * np.pi * 5.5 * np.arange(n + tail) / SR)
        x = np.cumsum(2 ** ((e + cents / 100) / 12))
        src = solo[i : min(L, i + int(x[-1]) + 2)]
        y = np.interp(x - x[0], np.arange(len(src)), src)
        q = min(200, n // 4)
        y[:q] *= np.linspace(0, 1, q)
        y[-tail:] *= np.linspace(1, 0, tail)
        if how["levels"]:
            y *= 10 ** (r.uniform(-how["levels"], how["levels"]) / 20)
        p = pre + i + int((lag + how["habit"] + r.normal(0, how["jitter"])) * SR)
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
    air = r.standard_normal(len(leak)) * 0.0008
    mics["nobody plays"] = leak * 0.1 / ll + air
    mics["nobody, far"] = leak * 0.006 / ll + air
    mics["nobody, very far"] = leak * 0.0015 / ll + air
    mics["nobody, phone"] = fftconvolve(phone(small, r), room(r))[: len(small)] * 0.05 + air[: len(small)]
    mics["nobody, cleaned"] = cleaned(leak * 0.05 / ll + air)
    mics["nobody, silence"] = air
    return (
        dict(
            sr=SR,
            lead=lead,
            late=lag + how["habit"],
            tuning=how["tuning"],
            notes=[dict(t0=a + lead, t1=b + lead, midi=m) for a, b, m in notes],
            truth=truth,
        ),
        np.pad(ref, (0, 2 * SR)),
        mics,
    )


def write(out, pid, seed, way):
    meta, ref, mics = case(pid, seed, way)
    meta["mics"] = list(mics)
    meta["sr"] = SR // 2
    name = pid if way == "usual" else f"{pid}@{way}"
    ref = resample_poly(ref, 1, 2)  # the rate the app works at
    (out / f"{name}.json").write_text(json.dumps(meta), encoding="utf8")
    ref.astype("<f4").tofile(out / f"{name}-ref.f32")
    for k, m in enumerate(mics.values()):
        resample_poly(m, 1, 2).astype("<f4").tofile(out / f"{name}-{k}.f32")
    return name, len(meta["notes"])


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(6) as pool:
        jobs = [
            pool.submit(write, out, pid, n + 5, way)
            for n, pid in enumerate(sys.argv[2:] or [*PIECES, *DRILLS])
            for way in WAYS
        ]
        for j in jobs:
            print(*j.result())
