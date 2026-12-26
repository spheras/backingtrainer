"""Recordings of somebody practising alone: they slow down and hurry, stop, go wrong, go back and skip. The truth says which note is played at each moment,
to measure how the score follows the player (app/src/audio/follow.ts).
python -m bt.followcases OUTDIR [--seed=N] [--content=DIR] [piece ...]      then, in app/:  node tests/follow_bench.mjs OUTDIR"""

import json
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

from . import voice

C = Path(__file__).resolve().parents[2] / "app/public/content"
FLUTE = Path(__file__).resolve().parents[1] / "samples/vsco/Woodwinds/Flute/susvib"
SR = 44100
OUT = 12000  # the rate the app works at
PIECES = ["flauta-para-hugo", "telemann-fantasia-5-1", "andersen-41-3", "hervir-coles", "la-manana"]
# The follower is tuned with the ones above, and its figures are given with these
ASIDE = [
    "telemann-fantasia-1-1",
    "telemann-fantasia-8-2",
    "telemann-fantasia-9-1",
    "andersen-41-1",
    "andersen-41-14",
    "trencito-suabo",
    "saludo-manana",
    "greensleeves",
    "largo-nuevo-mundo",
    "haendel-do-4",
]
# Times in seconds, tuning and vibrato in cents, levels in dB. The rest are chances: of the slips for each note, of the breaks for each second
USUAL = dict(
    wander=0.18, fermata=0.02, tuning=6, vibrato=12, levels=1, noise=-50, t60=0.35, wet=0.1,
    wrong=0, missed=0, extra=0, split=0, grace=0, trill=0, stop=0, back=0, ahead=0, talk=0, flute="app",
)  # fmt: skip
SLIPS = dict(wrong=0.04, missed=0.025, extra=0.02, split=0.02, grace=0.02, trill=0.12)
WAYS = {
    "free": {},  # with expression, and nothing goes wrong
    "slips": SLIPS,
    "stops": dict(stop=0.09, talk=0.5),
    "goes back": dict(back=0.08),
    "skips": dict(ahead=0.05, back=0.02),
    "rough": dict(tuning=-28, vibrato=35, levels=5, noise=-36, t60=0.7, wet=0.16, flute="vsco", wander=0.25),
    "everything": SLIPS
    | dict(
        stop=0.03, back=0.04, ahead=0.01, talk=0.3, tuning=18, vibrato=25, levels=3, flute="vsco", noise=-42
    ),
}


@lru_cache(2)
def tones(kind):
    """Real notes of a flute: those of the app, or others of another player with vibrato -> [midi, sound, moment of the attack, loop]"""
    if kind == "app":
        return [(t["midi"], t["x"], t["atk"], t["loop"]) for t in voice.tones()]
    out = []
    for f in sorted(FLUTE.glob("*_1.wav")):
        x, sr = sf.read(f, dtype="float32")
        assert sr == SR
        x = x.mean(1) if x.ndim > 1 else x
        n = f.stem.split("_")[2]
        midi = {"C": 0, "E": 4, "A": 9}[n[0]] + 12 * (int(n[1]) + 2)
        e = np.sqrt(fftconvolve(x**2, np.ones(882) / 882, "same").clip(0))
        a = np.argmax(e > 0.5 * e[SR // 4 : 2 * SR].max()) / SR
        end = (len(e) - np.argmax(e[::-1] > 0.35 * e.max())) / SR - 0.3
        x = x / (8 * np.sqrt((x[int((a + 0.2) * SR) : int(end * SR)] ** 2).mean()))
        out.append((midi, x, float(a), [a + 0.4, end]))
    return out


def tone(midi, dur, slurred, kind):
    """One note as long as asked, plus the 40 ms it takes to go"""
    base, x, atk, (la, lb) = min(tones(kind), key=lambda t: abs(t[0] - midi))
    rt = 2 ** ((midi - base) / 12)
    n = int((dur + 0.04) * SR)
    p = (la if slurred else max(0, atk - 0.045 * rt)) * SR + np.arange(n) * rt
    p = np.where(p >= lb * SR, la * SR + (p - lb * SR) % ((lb - la) * SR), p)
    i = p.astype("i4")
    y = x[i] + (x[i + 1] - x[i]) * (p - i)
    a = int((0.02 if slurred else 0.012) * SR)
    y[:a] *= np.linspace(0, 1, a)[: len(y)]
    z = min(len(y), int(0.04 * SR))
    y[-z:] *= np.linspace(1, 0, z) ** 1.5
    return y


def bars_of(d, folder):
    """Quarters where each bar begins"""
    best = []
    try:
        root = ET.parse(folder / "score.musicxml").getroot()
        div, at = 1, 0.0
        for m in root.find("part").findall("measure"):
            pos = top = 0.0
            for e in m:
                if e.tag == "attributes" and e.find("divisions") is not None:
                    div = float(e.findtext("divisions"))
                if e.tag == "note" and e.find("grace") is None and e.find("chord") is None:
                    pos += float(e.findtext("duration")) / div
                if e.tag in ("backup", "forward"):
                    pos += (1 if e.tag == "forward" else -1) * float(e.findtext("duration")) / div
                top = max(top, pos)
            best.append(at)
            at += top
        if abs(at - d["end"]) < 0.01:
            return best
    except (ET.ParseError, OSError, AttributeError):
        pass
    return list(np.arange(0, d["end"], 4 * d["meter"][0] / d["meter"][1]))


def talk(r, seconds):
    """Something like a voice: a buzz that slides, shaped by syllables and two resonances"""
    n = int(seconds * SR)
    k = np.linspace(0, 1, max(2, int(seconds * 5)))
    low = r.uniform(95, 200)  # men and women
    f = np.interp(np.linspace(0, 1, n), k, low * r.uniform(1, 1.7, len(k)))
    ph = np.cumsum(f) / SR
    x = sum(np.sin(2 * np.pi * h * ph) / h for h in range(1, 14))
    syl = np.interp(np.linspace(0, 1, n), k, r.choice([0.05, 0.5, 1], len(k)))
    y = sum(
        sosfilt(butter(2, [c * 0.8, c * 1.25], "band", fs=SR, output="sos"), x)
        for c in (r.uniform(350, 700), r.uniform(1000, 2200))
    )
    return y * syl / (np.sqrt(np.mean(y**2)) + 1e-9) * 0.06


def perform(notes, bars, how, r, limit):
    """-> sounds [start, length, midi, strength, slurred], truth [moment, note, what], and the breaks [start, length]"""
    N = len(notes)
    first = [next((i for i, n in enumerate(notes) if n[0] >= b - 1e-6), N - 1) for b in bars]
    of = np.searchsorted(np.array(bars), [n[0] + 1e-6 for n in notes], "right") - 1
    sounds, truth, breaks = [], [], []
    t = r.uniform(1.2, 3.5)
    breaks.append((0.2, t - 0.6))
    base, w, tongued = r.uniform(0.95, 1.35), 0.0, True
    k = 0
    what = "start"
    calm = t + 6  # no two breaks at once
    while k < N and t < limit:
        a, b, midi, v = notes[k][2:6]
        nxt = notes[k + 1][2] if k + 1 < N else b + 0.5
        step = (nxt - a) * base * np.exp(w)
        # the tempo wanders: a memory of some seconds, stronger pulls at the ends of the phrases
        w += -w * min(1, step / 5) + r.normal(0, how["wander"] * np.sqrt(min(1, step / 2.5)))
        w = float(np.clip(w, -0.45, 0.6))
        if b - a > 0.45 and r.random() < how["fermata"] * 4:
            step *= r.uniform(1.8, 3.5)
        full = b - a if nxt - b < 0.02 else (b - a) * 1.0
        dur = step * full / max(1e-3, nxt - a)
        same = k + 1 < N and notes[k + 1][4] == midi
        if r.random() < 0.3:
            tongued = r.random() < 0.55
        gap = 0 if not (tongued or same) else min(r.uniform(0.025, 0.07), 0.3 * dur)
        if not tongued and nxt - b < 0.02 and not same:
            gap = -0.015
        slur = bool(sounds) and not tongued and abs(sounds[-1][0] + sounds[-1][1] - t) < 0.05
        x = r.random()
        p1 = how["missed"]
        p2 = p1 + how["wrong"]
        p3 = p2 + how["extra"]
        p4 = p3 + how["split"]
        p5 = p4 + how["grace"]
        if x < p1 and k:
            what = "missed"
            k += 1
            t += step * r.choice([0, 0, 1])  # they go straight on, or leave the hole
            continue
        truth.append((t, k, what))
        what = "ok"
        if p1 <= x < p2:
            truth[-1] = (t, k, "wrong")
            sounds.append((t, dur - gap, midi + r.choice([-2, -1, 1, 2, 2, 12]), v, slur))
            what = "after wrong"
        elif p2 <= x < p3:
            sounds.append((t, dur - gap, midi, v, slur))
            t += step
            step = max(0.12, min(0.5, step * 0.6))
            sounds.append((t, step - 0.03, midi + r.choice([-3, -2, -1, 1, 2, 3]), v, False))
            what = "after extra"
        elif p3 <= x < p4 and dur > 0.25:
            cutat = dur * r.uniform(0.35, 0.65)
            sounds.append((t, cutat - 0.04, midi, v, slur))
            sounds.append((t + cutat, dur - cutat - gap, midi, v, False))
        elif p4 <= x < p5 and dur > 0.2:
            g = r.uniform(0.05, 0.09)
            sounds.append((t, g, midi + r.choice([1, 2]), v, False))
            sounds.append((t + g, dur - g - gap, midi, v, True))
        elif dur > 0.55 and r.random() < how["trill"]:
            p, up, each = 0.0, 0, 1 / r.uniform(11, 15)
            while p < dur - 0.12:
                sounds.append((t + p, each, midi + (2 if up else 0), v, p > 0))
                p, up = p + each, not up
            sounds.append((t + p, dur - p - gap, midi, v, True))
        else:
            sounds.append((t, max(0.05, dur - gap), midi, v, slur))
        t += step
        k += 1
        if t < calm or k >= N - 1 or t > limit - 8:
            continue
        x = r.random() / max(step, 0.05)
        if x < how["stop"]:
            n = r.uniform(1.5, 6)
            breaks.append((t, n))
            t += n
            y = r.random()
            what = "after a stop"
            if y > 0.4:
                k = k - 1 if y < 0.6 else first[of[k - 1]]
                what = "stop, and back"
        elif x < how["stop"] + how["back"]:
            back = int(r.choice([0, 0, 1, 1, 2, 4, 8]))
            k = first[max(0, of[k - 1] - back)]
            t += r.choice([0, 0.25, 0.8])
            what = "back"
        elif x < how["stop"] + how["back"] + how["ahead"]:
            k = first[min(len(first) - 2, of[k - 1] + int(r.integers(2, 11)))]
            t += r.choice([0.25, 0.8, 1.5])
            what = "ahead"
        else:
            continue
        w = 0.15
        calm = t + 7
    return sounds, truth, breaks


def case(folder, seed, way, limit=70):
    how = USUAL | WAYS[way]
    r = np.random.default_rng([seed, sorted(WAYS).index(way), sum(map(ord, folder.name))])
    d = json.loads((folder / "piece.json").read_text(encoding="utf8"))

    def at(q):
        return float(np.interp(q, d["map"]["q"], d["map"]["t"]))

    notes = [(q, l, at(q), at(q + l), m, (s or [0.6])[0]) for q, l, m, *s in d["solo"]]
    bars = bars_of(d, folder)
    # Not always the beginning: one in two starts at another place, as somebody who touched a bar
    start = 0
    if seed % 2 and len(notes) > 150:
        b = bars[len(bars) // 3]
        start = next(i for i, n in enumerate(notes) if n[0] >= b - 1e-6)
    sounds, truth, breaks = perform(notes[start:], bars_from(bars, notes[start][0]), how, r, limit)
    truth = [(t, k + start, w) for t, k, w in truth]
    L = int((min(limit + 6, sounds[-1][0] + sounds[-1][1]) + 2.5) * SR)
    x = np.zeros(L)
    mid = np.median([s[2] for s in sounds])
    for t, n, m, v, slur in sounds:
        c = how["tuning"] + r.normal(0, 6) + (m - mid) * 0.8
        y = tone(m + c / 100, n, slur, how["flute"]) * min(1.6, max(0.25, v))
        y *= 10 ** (r.uniform(-how["levels"], how["levels"]) / 20)
        i = int(t * SR)
        y = y[: max(0, L - i)]
        x[i : i + len(y)] += y
    s = np.arange(L) / SR
    u = 2 * np.pi * np.cumsum(5.3 + 0.5 * np.sin(s * 0.7)) / SR
    x = np.interp(s + how["vibrato"] * 5.78e-4 / (2 * np.pi * 5.3) * np.sin(u), s, x)
    x *= 1 + how["vibrato"] / 160 * np.sin(u + 0.6)
    n = int(how["t60"] * SR)
    h = r.standard_normal(n) * np.exp(-6.9 * np.arange(n) / n) * how["wet"]
    h[0] = 1
    x = fftconvolve(x, h)[:L]
    loud = np.sqrt(np.mean(x[np.abs(x) > 0.05 * np.abs(x).max()] ** 2))
    x *= 0.08 / loud
    for t, n in breaks:
        if n > 1 and r.random() < how["talk"]:
            y = talk(r, min(n - 0.4, 2.5))
            i = int((t + 0.3) * SR)
            y = y[: max(0, L - i)]
            x[i : i + len(y)] += y
    hiss = r.standard_normal(L)
    hum = sosfilt(butter(1, 400, fs=SR, output="sos"), hiss) * 2 + 0.3 * hiss
    x += hum / np.std(hum) * 0.08 * 10 ** (how["noise"] / 20)
    x = sosfilt(butter(2, [150, 9000], "band", fs=SR, output="sos"), x)
    heads = {next((i for i, n in enumerate(notes) if n[0] >= b - 1e-6), 0) for b in bars}
    meta = dict(
        sr=OUT,
        start=start,
        notes=[
            dict(q=n[0], t0=round(n[2], 4), t1=round(n[3], 4), midi=n[4], bar=i in heads)
            for i, n in enumerate(notes)
        ],
        truth=[(round(t, 4), k, w) for t, k, w in truth],
        end=round(sounds[-1][0] + sounds[-1][1], 3),
    )
    return meta, resample_poly(x, 40, 147).astype("<f4")


def bars_from(bars, q):
    return [b for b in bars if b >= q - 1e-6] or [q]


def nobody(folder, seed, seconds=60):
    "Somebody who talks, knocks and breathes, and does not play"
    meta, _ = case(folder, seed, "free", 10)
    r = np.random.default_rng(seed)
    n = int(seconds * SR)
    x = r.standard_normal(n) * 0.0008
    t = 1.0
    while t < seconds - 4:
        i, k = int(t * SR), r.random()
        if k < 0.6:
            y = talk(r, r.uniform(0.8, 3))
        elif k < 0.8:
            y = 0.2 * np.sin(np.arange(9000) * r.uniform(0.01, 0.05)) * np.exp(-np.arange(9000) / 900)
        else:
            y = r.standard_normal(SR) * np.hanning(SR) * 0.03
        x[i : i + len(y)] += y
        t += len(y) / SR + r.uniform(0.2, 2)
    return meta | dict(truth=[(seconds, meta["start"], "start")], end=seconds), resample_poly(
        x, 40, 147
    ).astype("<f4")


def write(out, folder, seed, way):
    meta, x = nobody(folder, seed) if way == "nobody" else case(folder, seed, way)
    name = f"{folder.name}@{way.replace(' ', '-')}@{seed}"
    (out / f"{name}.json").write_text(json.dumps(meta), encoding="utf8")
    x.tofile(out / f"{name}.f32")
    return name, len(meta["truth"]), round(len(x) / OUT)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = dict(a[2:].split("=") for a in sys.argv[1:] if a.startswith("--"))
    out = Path(args[0])
    out.mkdir(parents=True, exist_ok=True)
    home = Path(opt.get("content", C))
    ids = args[1:] or PIECES
    ids = [y for x in ids for y in (ASIDE if x == "aside" else [x])]
    ways = [w for w in [*WAYS, "nobody"] if not opt.get("way") or w == opt["way"]]
    with ProcessPoolExecutor(3) as pool:
        jobs = [
            pool.submit(write, out, home / pid, int(opt.get("seed", 1)) + n, way)
            for n, pid in enumerate(ids)
            for way in ways
        ]
        for j in jobs:
            print(*j.result())
