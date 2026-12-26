"""Plays the parts with sampled instruments (sfizz), mixes them and measures that every note sounds when the map says."""

import json
import math
import os
import random
import subprocess
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, sosfilt

SR = 44100
ROOT = Path(__file__).resolve().parent.parent
SAMPLES, BUILD = ROOT / "samples", ROOT / "build"
EXE = next(iter((SAMPLES / "sfizz").rglob("sfizz_render*")), None)
V = "vsco/"
# sfz file, level dB, pan, reverb, sustained?, velocity share, name shown in the app
INST = {
    "flute": (V + "FluteSusVib.sfz", -21, 0, 0.22, 1, 1, "Flauta"),
    "piano": ("piano/Salamander Grand Piano V3.sfz", -23.5, -0.12, 0.13, 0, 0.8, "Piano"),
    "harp": (V + "Harp.sfz", -27, 0.35, 0.25, 0, 0.95, "Arpa"),
    "vln": (V + "ViolinEnsSusVib.sfz", -28, -0.4, 0.32, 1, 1, "Violines"),
    "vla": (V + "ViolaEnsSusVib.sfz", -29, 0.15, 0.32, 1, 1, "Violas"),
    "vc": (V + "CelloEnsSusVib.sfz", -27, 0.35, 0.28, 1, 1, "Violonchelos"),
    "cb": (V + "ContrabassSusVB.sfz", -29, 0.2, 0.2, 1, 1, "Contrabajos"),
    "svn": (V + "SViolinVib.sfz", -25, -0.3, 0.28, 1, 0.9, "Violín"),
    "pvln": (V + "ViolinEnsPizz.sfz", -29, -0.35, 0.25, 0, 0.9, "Violines"),
    "pvla": (V + "ViolaEnsPizz.sfz", -30, 0.2, 0.25, 0, 0.9, "Violas"),
    "pvc": (V + "CelloEnsPizz.sfz", -28, 0.3, 0.22, 0, 0.95, "Violonchelos"),
    "pcb": (V + "ContrabassPizz.sfz", -24, 0.1, 0.14, 0, 1, "Contrabajo"),
    "glock": (V + "Glockenspiel.sfz", -32, 0.3, 0.25, 0, 0.6, "Campanitas"),
    "marimba": (V + "Marimba.sfz", -27, -0.3, 0.18, 0, 0.85, "Marimba"),
    "perc": (V + "GM-StylePerc.sfz", -30, 0.1, 0.15, 0, 0.8, "Percusión"),
    "clar": (V + "ClarinetSus.sfz", -27, -0.25, 0.22, 1, 0.85, "Clarinete"),
    "horn": (V + "FHornSus.sfz", -30, -0.2, 0.32, 1, 0.8, "Trompa"),
    "ob": (V + "OboeSusVib.sfz", -30, 0.2, 0.25, 1, 0.8, "Oboe"),
    "fag": (V + "BassoonVib.sfz", -28, 0.15, 0.22, 1, 0.9, "Fagot"),
}
MISSING = 20  # dB under its peers at which a sustained note counts as not played
SKIP = 0.16  # seconds of the flute's sample that controller 20 can skip
LEVELS = [0.46, 0.52, 0.62, 0.74, 0.84]


def midi(ev, cc, path, bend=0):
    """ev: [on, off, midi, velocity] in seconds. 1000 ticks are one second."""
    m = mido.MidiFile(ticks_per_beat=1000)
    tr = mido.MidiTrack()
    m.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=1000000))
    if bend:
        tr.append(mido.Message("pitchwheel", pitch=bend))
    L = [(a, 1, mido.Message("note_on", note=n, velocity=v)) for a, b, n, v in ev] + [
        (b, 0, mido.Message("note_off", note=n)) for a, b, n, v in ev
    ]
    L += [(t, 2, mido.Message("control_change", control=c, value=v)) for t, c, v in cc]
    last = 0
    for t, _, x in sorted(L, key=lambda z: (round(z[0] * 1000), z[1])):
        k = max(0, round(t * 1000))
        tr.append(x.copy(time=k - last))
        last = k
    tr.append(mido.MetaMessage("end_of_track", time=4000))
    m.save(path)


def tongued():
    """The flute with a shorter tail, and with controller 20 choosing how much of its slow breath is skipped: fast notes would end before they were heard"""
    f = SAMPLES / INST["flute"][0]
    g = f.with_name("FluteTongue.sfz")
    s = f.read_text()
    assert "ampeg_release=0.7" in s and "ampeg_attack=0.001" in s
    s = s.replace("ampeg_release=0.7", "ampeg_release=0.22").replace(
        "ampeg_attack=0.001", f"ampeg_attack=0.012\noffset_cc20={int(SKIP * SR)}"
    )
    if not g.exists() or g.read_text() != s:
        g.write_text(s)


def play(inst, ev, tag, cc=()):
    """sfizz silently skips notes when the disk is late with a sample, different ones each time: a take is good when two in a row are identical"""
    x = take(inst, ev, tag, cc)
    for _ in range(6):
        y = take(inst, ev, tag, cc)
        if x.shape == y.shape and np.abs(x - y).max() < 1e-4:
            return y
        x = y
    raise RuntimeError(f"{inst}: no two takes are alike")


def take(inst, ev, tag, cc):
    d = BUILD / "stems"
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{tag}_{inst}"
    midi(ev, cc, f"{f}.mid", int(8191 * 12 / 200) if inst == "harp" else 0)
    r = subprocess.run(
        [
            str(EXE),
            "--sfz",
            str(
                (SAMPLES / INST[inst][0]).with_name("FluteTongue.sfz")
                if inst == "flute"
                else SAMPLES / INST[inst][0]
            ),
            "--midi",
            f"{f}.mid",
            "--wav",
            f"{f}.wav",
            "-s",
            str(SR),
            "-p",
            "256",
            "--use-eot",
        ],
        capture_output=True,
        text=True,
    )
    if r.returncode:
        raise RuntimeError(f"{inst}: {r.stdout}{r.stderr}")
    x = sf.read(f"{f}.wav", always_2d=True, dtype="float32")[0]
    os.remove(f"{f}.wav")
    os.remove(f"{f}.mid")
    return x


def envelope(x):
    return np.sqrt(uniform_filter1d((x**2).mean(1).astype("f8"), 441).clip(0))


RANGE = {
    "flute": (60, 96),
    "piano": (28, 84),
    "harp": (31, 90),
    "vln": (59, 84),
    "vla": (50, 72),
    "vc": (38, 60),
    "cb": (26, 45),
    "svn": (57, 90),
    "pvln": (60, 86),
    "pvla": (50, 80),
    "pvc": (38, 64),
    "pcb": (28, 52),
    "glock": (77, 96),
    "marimba": (53, 80),
    "clar": (55, 86),
    "horn": (48, 68),
    "ob": (65, 86),
    "fag": (36, 64),
}


def attacks(insts):
    """{instrument: {note: seconds}} each sample needs to reach half of its early peak. Measured once and remembered."""
    f = BUILD / "attacks.json"
    BUILD.mkdir(exist_ok=True)
    known = json.loads(f.read_text()) if f.exists() else {}

    def one(i):
        ns = (
            [36, 38, 53, 54, 76, 81, 82]
            if i == "perc"
            else list(range(RANGE[i][0], RANGE[i][1] + 1, 1 if INST[i][4] else 4))
        )
        r = {}
        a = play(i, [(1 + 1.6 * k, 2.2 + 1.6 * k, n, 80) for k, n in enumerate(ns)], "atk")
        for k, n in enumerate(ns):
            s = int((1 + 1.6 * k) * SR)
            e = envelope(a[s - 441 : s + int(0.6 * SR)])[441:]
            assert e.max() > 1e-4, f"{i} is silent at {n}"
            r[n] = round(min(0.16, float(np.argmax(e > 0.5 * e.max()) / SR)), 4)
        return r

    todo = [i for i in insts if i not in known]
    tongued()
    with ThreadPoolExecutor(3) as ex:
        known.update(zip(todo, ex.map(one, todo)))
    if todo:
        f.write_text(json.dumps(known, indent=0))
    return {i: {int(k): v for k, v in known[i].items()} for i in insts}


class Clock:
    """q -> seconds. The only source of truth for audio, cursor and metronome."""

    def __init__(s, q, t):
        s.q, s.t = np.asarray(q, float), np.asarray(t, float)

    def __call__(s, q):
        return float(np.interp(q, s.q, s.t)) + max(0.0, q - s.q[-1]) * 0.7

    def table(s, step=0.5):
        return [round(float(x), 4) for x in s.q], [round(float(x), 4) for x in s.t]


def clock(p, lead=0.6):
    starts = np.cumsum([0] + [s.bars for s in p.sections])

    def tempo(q):
        b = q / p.bar
        x = p.bpm
        i = min(len(p.sections) - 1, int(np.searchsorted(starts, b, "right")) - 1)
        r = p.rubato
        lv = p.sections[i].level
        x *= 1 + r * 0.03 * (lv - 2) / 2 * (1 if not p.accel else 0)
        if p.sections[i].bars >= 4 and r:  # phrases of four bars breathe at the end
            ph = (b - starts[i]) % 4
            if ph > 3:
                x *= 1 - r * 0.12 * (ph - 3)
        x *= 1 + p.accel * max(0.0, min(1.0, b / (p.bars - 1)))
        tail = p.bars - b
        if p.ritard and tail < p.ritard:
            x *= 1 - 0.4 * (1 - tail / p.ritard) ** 1.3
        return x

    st = 0.05
    grid = np.arange(0, p.end + st / 2, st)
    t = lead + np.concatenate([[0], np.cumsum([st * 60 / tempo(q) for q in grid[:-1]])])
    if p.swing:  # the off-beat eighth waits: 2/3 + 1/3

        def w(q):
            f = q % 1
            return q - f + (f * 4 / 3 if f < 0.5 else 2 / 3 + (f - 0.5) * 2 / 3)

        t = np.interp([w(round(q, 6)) for q in grid], grid, t)
    keep = np.isclose(grid % 0.25, 0, atol=1e-6) | np.isclose(grid % 0.25, 0.25, atol=1e-6)
    return Clock(np.round(grid[keep], 4), t[keep])


def dynamics(p):
    edges = np.cumsum([0] + [s.bars for s in p.sections]) * p.bar

    def dyn(q):
        i = min(len(p.sections) - 1, int(np.searchsorted(edges, q + 1e-6, "right")) - 1)
        v = LEVELS[p.sections[i].level]
        ph = ((q - edges[i]) / p.bar % 4) / 4
        return (
            v
            + 0.08 * math.sin(math.pi * ph)
            + (0.04 if q % p.bar < 0.01 else 0.02 if q % p.beat < 0.01 else 0)
        )

    return dyn


def events(inst, notes, sec, dyn, atk, rnd, cc=None):
    """cc: a list that receives the controllers the notes need"""
    sus, share = INST[inst][4], INST[inst][5]
    ev = []
    notes = sorted(notes)
    top = max(q for q, *_ in notes)
    for k, (q, d, n) in enumerate(notes):
        v = min(1, dyn(q)) * share
        j = rnd.gauss(0, 0.003 if inst in ("flute", "perc", "pcb") else 0.006)
        roll = (
            0.04 * sum(1 for x in notes if x[0] == q and x[2] < n)
            if inst in ("piano", "harp") and q == top
            else 0
        )
        late = atk.get(n) or atk[min(atk, key=lambda x: abs(x - n))]
        long = sec(q + d) - sec(q)
        if cc is not None and inst == "flute":  # fast notes are tongued: straight into the sound
            skip = max(0, late - 0.035) * min(1, max(0, (0.75 - long) / 0.4))
            late -= skip
            cc.append((max(0, sec(q) - late + j - 0.003), 20, round(127 * min(1, skip / SKIP))))
        a = sec(q) - late + j + roll
        b = sec(q + d) - late + (0.05 if sus else -0.01)
        nxt = notes[k + 1] if k + 1 < len(notes) else None
        if inst == "flute":
            v = 0.35 + 0.6 * v
            if nxt and nxt[2] == n and nxt[0] - q - d < 0.01:
                b = a + (b - a) * 0.8  # tongue repeated notes
            elif d >= 1 and nxt and abs(((q + d) % (4 * sec.bar)) - 0) < 0.01:
                b -= 0.12  # breath
        ev.append((max(0, a), max(a + 0.07, b), n, int(min(118, max(16, v * 127 + rnd.gauss(0, 3))))))
    return restrike(ev, 0.045 if inst == "flute" else 0.015)


def restrike(ev, gap):
    """A note-off silences every voice of its pitch, also the one that has just begun: each note must be off before its pitch sounds again."""
    out, last = [], {}
    for a, b, n, v in sorted(ev):
        k = last.get(n)
        last[n] = len(out)
        if k is not None and out[k][1] > a - gap:
            a0, b0, _, v0 = out[k]
            b = max(b, b0)  # two voices on one key: it stays down until the last one leaves
            if a - a0 < 0.045:
                out[k] = [a0, b, n, max(v, v0)]
                last[n] = k
                continue
            out[k][1] = max(a0 + 0.03, a - gap)
        out.append([a, b, n, v])
    return out


def pedal(spans, sec):
    cc = []
    for q, d, *_ in spans:
        t = sec(q)
        cc += [(max(0, t - 0.04), 64, 0), (t + 0.05, 64, 110)]
    return cc + [(sec(spans[-1][0] + spans[-1][1]) + 0.5, 64, 0)]


RING = {
    "piano": 4.5,
    "harp": 4,
    "glock": 3,
    "marimba": 2,
    "pvln": 1.5,
    "pvla": 1.5,
    "pvc": 2,
    "pcb": 2.2,
}  # seconds the last chord is left to die by itself
FADE = {"flute": 1.5}  # and what bows and breath take to go; the rest, 1.9


def farewell(inst, ev, last):
    """The notes that close the piece are not cut with the bar: they go out into the silence. -> events, seconds where the sound starts to go or None"""
    if inst == "perc" or not any(b > last - 0.2 for _, b, *_ in ev):
        return ev, None
    more = RING.get(inst) or FADE.get(inst, 1.9)
    return [
        (a, b + more, n, v) if b > last - 0.2 else (a, b, n, v) for a, b, n, v in ev
    ], None if inst in RING else last - 0.05


def level(x):
    e = envelope(x)
    m = e[e > e.max() * 0.05]
    return 20 * np.log10(np.sqrt((m**2).mean()) + 1e-9)


def hall(seconds=1.7):
    g = np.random.default_rng(7)
    t = np.arange(int((seconds + 0.3) * SR)) / SR
    ir = g.standard_normal((len(t), 2)) * np.exp(-6.9 * t / seconds)[:, None]
    ir = sosfilt(butter(2, [180, 5200], "band", fs=SR, output="sos"), ir, axis=0)
    ir = np.vstack([np.zeros((int(0.022 * SR), 2)), ir])
    return (ir / np.sqrt((ir**2).sum(0))).astype("f4")


def perform(p, parts, sec, solo, tag, trim=None):
    """-> solo (mono), backing (stereo), dry solo"""
    rnd = random.Random(zlib.crc32(p.id.encode()))
    dyn = dynamics(p)
    atk = attacks(["flute", *parts])
    sec.bar = p.bar
    N = int((sec(p.end) + 6) * SR)
    ir = hall(1.7 if not p.kids else 1.0)
    todo = {"flute": solo, **parts}
    trim = trim or {}
    ped = (
        pedal(p.pedal, sec)
        if p.pedal
        else pedal(p.spans(), sec)
        if p.style in ("ballad", "waltz", "elise") and not p.kids
        else ()
    )

    last = max(sec(q + d) for v in todo.values() for q, d, _ in v)

    def one(i):
        cc = list(ped) if i == "piano" else []
        ev = events(i, todo[i], sec, dyn, atk[i], rnd, cc)
        ev, goes = farewell(i, ev, last)
        if goes:
            cc = [c for c in cc if c[1] != 64 or c[0] < goes]
        elif i in RING:
            cc = [c for c in cc if c[1] != 64 or c[0] < last - 0.3]
        x = play(i, ev, tag, cc)[:N].copy()
        if goes:
            a = int(goes * SR)
            k = np.arange(max(0, len(x) - a)) / SR / FADE.get(i, 1.9)
            x[a:] *= (np.cos(np.minimum(1, k) * math.pi / 2) ** 2).astype("f4")[:, None]
        if INST[i][4]:
            gone = missing(x, ev)
            assert not gone, f"{i}: {len(gone)} of {len(ev)} notes cannot be heard: {gone[:6]}"
        return np.pad(x, ((0, N - len(x)), (0, 0)))

    with ThreadPoolExecutor(3) as ex:
        raw = dict(zip(todo, ex.map(one, todo)))
    dry = raw["flute"].copy()
    fl = None
    acc = np.zeros((N, 2), "f4")
    for i, x in raw.items():
        _, g, pan, wet, *_ = INST[i]
        x = x * 10 ** ((g + trim.get(i, 0) - level(x)) / 20)
        if i == "flute":
            x = x.mean(1, keepdims=True) @ np.ones((1, 2), "f4")
        x = x * np.array([math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)], "f4") * 1.414
        y = x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
        if i == "flute":
            fl = y.mean(1)
        else:
            acc += y.astype("f4")
    fl, acc = master(fl.astype("f4"), acc)
    e = envelope(acc + fl[:, None])
    end = min(
        N, int(max(np.nonzero(e > e.max() * 10 ** (-52 / 20))[0][-1] + 0.15 * SR, (sec(p.end) + 1.2) * SR))
    )
    return fl[:end], acc[:end], dry


def master(fl, acc, target=-19.0):
    """Same loudness for every piece; one gain curve for both stems so that they always add up without clipping"""
    mix = acc + fl[:, None]
    g = 10 ** ((target - level(mix)) / 20)
    peak = np.abs(mix).max(1) * g
    need = np.minimum(1, 0.89 / np.maximum(maximum_filter1d(peak, int(0.012 * SR)), 1e-9))
    need = uniform_filter1d(need, int(0.012 * SR))
    fade = np.ones(len(fl), "f4")
    n = int(1.2 * SR)
    fade[-n:] = np.linspace(1, 0, n) ** 2
    k = (g * need * fade).astype("f4")
    fl, acc = fl * k, acc * k[:, None]
    assert np.isfinite(acc).all() and np.abs(acc + fl[:, None]).max() < 1
    return fl, acc


def save(path, x):
    sf.write(str(path), x, SR, format="MP3", subtype="MPEG_LAYER_III", compression_level=0.4)


def missing(x, ev):
    """Notes that were asked for and cannot be heard: [seconds, pitch, dB under the same pitch elsewhere]"""
    m = x.mean(1)
    got = {}
    for a, b, n, v in ev:
        i, j = int((a + (b - a) * 0.4) * SR), int(min(b, a + 0.6) * SR)
        w = m[i : max(j, i + int(0.04 * SR))]
        if len(w) < 256:
            continue
        f = 440 * 2 ** ((n - 69) / 12)
        t = np.arange(len(w)) / SR
        h = np.hanning(len(w))
        e = sum(abs(np.dot(w * h, np.exp(-2j * np.pi * f * k * t))) for k in (1, 2, 3)) / h.sum()
        got.setdefault(n, []).append((a, 20 * math.log10(e + 1e-9) - 20 * math.log10(v / 127)))
    return [
        [round(a, 2), n, round(e - top)]
        for n, L in got.items()
        for top in [np.percentile([e for _, e in L], 75)]
        for a, e in L
        if e < top - MISSING
    ]


def onsets(x, notes, sec):
    """How late (ms) every note is heard with respect to the map"""
    hop, w = 64, 1024
    m = x if x.ndim == 1 else x.mean(1)
    fr = np.lib.stride_tricks.sliding_window_view(m, w)[::hop]
    win = np.hanning(w).astype("f4")
    df = SR / w
    err = []
    last = -9
    for q, d, n in notes:
        if d * (sec(q + 1) - sec(q)) < 0.22:
            continue
        c = int((sec(q) * SR - w / 2) / hop)
        a = max(0, c - 60)
        seg = np.abs(np.fft.rfft(fr[a : c + 140] * win, axis=1))
        f0 = 440 * 2 ** ((n - 69) / 12)
        e = seg[:, [int(round(f0 * h / df)) for h in (1, 2)]].sum(1)
        z = c - a
        dip = int(np.argmin(e[: z + 1]))
        lo = e[dip]
        pk = e[z:].max()  # a repeated note is heard after the silence before it
        if pk < 4 * lo:
            continue
        err.append((dip + np.argmax(e[dip:] > lo + 0.5 * (pk - lo)) - z) * hop / SR * 1000)
    return np.array(err)
