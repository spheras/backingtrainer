"""Prepares the sounds that need it, from what their authors give away, in tools/samples:
  python -m bt.sounds flute DIR     Cams Flute (Campbell Barton), the soundfont converted to sfz: DIR holds sf2_smpl.wav
  python -m bt.sounds old DIR       harpsichord, its lute stop and organ, out of the Versilian Community Sample Library (CC0): DIR is a copy of it
  python -m bt.sounds piano FILE    Piano in 162 (Ivy Audio), its Close sfz; the samples are copied next to the result
`python -m bt.voice pack` makes the flute of the app out of the first."""

import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve

from .render import SAMPLES, SKIP, SR, envelope

FLUTE, PIANO = SAMPLES / "flute", SAMPLES / "ivy"
# where each note is in the file, its real pitch (the soundfont plays them an octave higher) and dB that leave them all as loud
TONES = [
    (154430, 251504, 61.87, 0.5),
    (0, 154398, 68.94, -1),
    (515009, 693178, 74.05, 2.5),
    (693210, 847858, 80.27, -1),
    (251536, 405699, 86.35, -1.5),
    (405731, 514977, 93.48, 2),
]


def repeat(x):
    """A note that can last for ever: -> samples, where it goes back to, from where. It goes back where the wave and the strength are the same."""
    e = envelope(x[:, None])
    w = int(0.16 * SR)
    alive = np.nonzero(e > 0.75 * np.median(e[int(0.3 * SR) : int(1.5 * SR)]))[0][-1]
    best = (-9,)
    for b in range(int(1.55 * SR), int(alive - 0.02 * SR), int(0.01 * SR)):
        tail = x[b - w : b]
        seg = x[int(0.45 * SR) : b - int(0.8 * SR)]
        c = np.cumsum(np.r_[0, seg.astype("f8") ** 2])
        en, mine = c[w:] - c[:-w], (tail.astype("f8") ** 2).sum()
        like = fftconvolve(seg, tail[::-1], "valid") / np.sqrt(en * mine)
        like -= 0.25 * np.abs(np.log(en / mine))
        i = int(np.argmax(like))
        if like[i] > best[0]:
            best = (float(like[i]), int(0.45 * SR) + i + w, b)
    like, a, b = best
    assert like > 0.9, "the repetition would be heard"
    f = np.linspace(0, 1, w, dtype="f4")
    y = x[:b].copy()
    y[b - w :] = y[b - w :] * (1 - f) + x[a - w : a] * f
    return np.r_[y, x[a : a + int(0.03 * SR)]], a, b, like


def flute(folder):
    x, r = sf.read(Path(folder) / "sf2_smpl.wav", dtype="float32", always_2d=True)
    assert r == SR
    x = x[:, 0]
    FLUTE.mkdir(exist_ok=True)
    lines, tones = [], []
    head = (
        f"<global> loop_mode=loop_continuous ampeg_attack=0.012 ampeg_release=0.22 offset_cc20={int(SKIP * SR)} "
        "amp_veltrack=70 fil_type=lpf_1p cutoff=5000 fil_veltrack=2400"  # softer is also darker
    )
    for k, (i, j, pitch, gain) in enumerate(TONES):
        y = x[i:j].copy()
        e = envelope(y[:, None])
        n = int(0.01 * SR)
        y = y[max(0, int(np.argmax(e > 0.02 * np.median(e[SR // 2 : SR]))) - n) :]
        y[:n] *= np.linspace(0, 1, n, dtype="f4")
        y, a, b, like = repeat(y)
        key = round(pitch)
        name = f"n{key}.wav"
        sf.write(FLUTE / name, y, SR, subtype="PCM_24")
        lo = 49 if k == 0 else int((TONES[k - 1][2] + pitch) / 2) + 1
        hi = 99 if k + 1 == len(TONES) else int((TONES[k + 1][2] + pitch) / 2)
        lines.append(
            f"<region> sample={name} lokey={lo} hikey={hi} pitch_keycenter={key} tune={round(100 * (key - pitch))} "
            f"volume={gain} loop_start={a} loop_end={b - 1}"
        )
        tones.append({"file": name, "midi": pitch, "loop": [a, b]})
        print(name, f"{lo}-{hi}, repeats {a / SR:.2f}-{b / SR:.2f}, alike {like:.3f}")
    (FLUTE / "flute.sfz").write_text("\n".join([head, *lines, ""]), encoding="utf-8")
    (FLUTE / "tones.json").write_text(json.dumps(tones), encoding="utf-8")


def piano(file):
    """The original picks one of two takes at random; here they take turns, so that two recordings of a piece are identical (`render.play`)"""
    file = Path(file)
    text = file.read_text(encoding="utf-8").replace("\\", "/").replace("Piano in 162 Samples/", "")
    text = re.sub(r"hirand=\S+", "seq_length=2\nseq_position=1", text)
    text = re.sub(r"lorand=\S+", "seq_length=2\nseq_position=2", text)
    if not (PIANO / "Close").exists():
        shutil.copytree(file.parent / "Piano in 162 Samples/Close", PIANO / "Close")
    (PIANO / "close.sfz").write_text(text, encoding="utf-8")
    names = re.findall(r"sample=(.+)", text)
    gone = [n for n in names if not (PIANO / n.strip()).exists()]
    assert not gone, f"missing samples: {gone[:3]}"
    print(len(names), "samples")


# name: folder of the notes, of the sound of letting go, a file with the wrong name; and how it answers.
# Neither a harpsichord nor an organ is louder when struck harder: the little they give here is what a player gets with the touch.
OLD = {
    "harpsichord": (
        "Chordophones/Zithers/Harpsichord, French/Sustains",
        "Chordophones/Zithers/Harpsichord, French/Releases",
        "",
        "ampeg_attack=0.001 ampeg_release=0.12 amp_veltrack=35",
    ),
    "lute": (
        "Chordophones/Zithers/Harpsichord, English/Sustains/Lute",
        "Chordophones/Zithers/Harpsichord, English/Releases/Lute",
        "C5",
        "ampeg_attack=0.001 ampeg_release=0.15 amp_veltrack=60",
    ),
    "organ": (
        "Aerophones/Edge-blown Aerophones/Renaissance Organ/8'",
        "",
        "",
        "ampeg_attack=0.012 ampeg_release=0.28 amp_veltrack=30",
    ),
}
SEMITONES = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}


def old(folder):
    """Each note begins at once and all of them are as loud as their neighbours: the originals differ by up to ten decibels"""
    for name, (keys, offs, wrong, answer) in OLD.items():
        out = SAMPLES / "old" / name
        out.mkdir(parents=True, exist_ok=True)

        def read(where, wrong=wrong):
            r = {}
            for f in sorted((Path(folder) / where).glob("*_rr1*.wav")) if where else []:
                n = re.search(r"_([A-G]#?)(\d)_", f.name)
                if n[1] + n[2] != wrong:
                    r[24 + SEMITONES[n[1]] + 12 * int(n[2])] = sf.read(f, always_2d=True, dtype="float32")
            return r

        lines, notes, gone = [f"<global> loop_mode=no_loop {answer}"], read(keys), read(offs)
        assert notes, f"no samples in {keys}"
        at = sorted(notes)
        for k, key in enumerate(at):
            x, sr = notes[key]
            e = envelope(x)
            on = int(np.argmax(e > 0.1 * e[: 2 * sr].max()))
            x = x[max(0, on - int(0.004 * sr)) :].copy()
            n = int(0.003 * sr)
            x[:n] *= np.linspace(0, 1, n, dtype="f4")[:, None]
            gain = 0.08 / np.sqrt((x[: int(0.9 * sr)] ** 2).mean())
            # Its last instants are noise: they are not brought up with the rest
            sf.write(out / f"n{key}.flac", np.clip(x * gain, -1, 1), sr, subtype="PCM_24")
            lo = 0 if k == 0 else (at[k - 1] + key) // 2 + 1
            hi = 127 if k + 1 == len(at) else (key + at[k + 1]) // 2
            lines.append(f"<region> sample=n{key}.flac lokey={lo} hikey={hi} pitch_keycenter={key}")
            if key in gone:
                y, sr = gone[key]
                sf.write(out / f"r{key}.flac", np.clip(y * gain, -1, 1), sr, subtype="PCM_24")
                lines.append(
                    f"<region> trigger=release sample=r{key}.flac lokey={lo} hikey={hi} pitch_keycenter={key} volume=-9"
                )
        (out / f"{name}.sfz").write_text("\n".join([*lines, ""]), encoding="utf-8")
        print(name, len(notes), "notes,", len(gone), "endings")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"old": old, "flute": flute, "piano": piano}[sys.argv[1]](sys.argv[2])
