"""How hard is it for a flute student? 1 (first months) .. 5 (advanced), with the reasons in plain words."""

from music21 import key as mkey

NAMES = ["C", "C♯", "D", "E♭", "E", "F", "F♯", "G", "G♯", "A", "B♭", "B"]


def name(m, key="C"):
    said = NAMES[m % 12]
    if mkey.Key(key).sharps > 0:
        said = {"E♭": "D♯", "B♭": "A♯"}.get(said, said)
    return f"{said}{m // 12 - 1}"


def grade(notes, sec, key):
    ms = sorted(m for _, _, m in notes)
    lo, hi = ms[len(ms) // 100], ms[-1 - len(ms) // 100]
    pts = 0
    why = []
    durs = sorted(sec(q + d) - sec(q) for q, d, _ in notes)
    span = sec(notes[-1][0] + notes[-1][1]) - sec(notes[0][0])
    dens = len(notes) / span
    r = (0 if hi <= 76 else 1 if hi <= 79 else 2 if hi <= 83 else 3 if hi <= 88 else 4) + (
        0 if lo >= 65 else 0.5 if lo >= 62 else 1
    )
    pts += r
    if hi > 79:
        why.append(f"goes up to {name(ms[-1], key)}")
    if lo < 65:
        why.append(f"goes down to {name(ms[0], key)}")

    def part(x):
        return sum(1 for d in durs if d < x) / len(durs)  # share of notes shorter than x seconds

    f = 1.5 * part(0.45) + 2.5 * part(0.27) + 3 * part(0.18)
    pts += f
    if f >= 2.4:
        why.append("has fast passages")
    elif f < 0.15:
        why.append("calm notes")
    pts += 0 if dens < 1.6 else 0.5 if dens < 2.4 else 1 if dens < 3.6 else 2
    k = mkey.Key(key)
    sh = abs(k.sharps)
    pts += [0, 0, 0.5, 1, 1.5, 2, 2.5, 3][sh]
    if sh >= 3:
        why.append(f"{sh} {'sharps' if k.sharps > 0 else 'flats'} in the key signature")
    scale = {x.pitchClass for x in k.pitches}
    chrom = sum(1 for m in ms if m % 12 not in scale) / len(ms)
    pts += min(1.5, chrom * 10)
    if chrom > 0.06:
        why.append("many accidentals")
    leaps = sum(1 for a, b in zip(notes, notes[1:]) if abs(a[2] - b[2]) > 7) / len(notes)
    pts += min(1.5, leaps * 7)
    if leaps > 0.1:
        why.append("wide leaps")
    lvl = 1 if pts < 2 else 2 if pts < 4 else 3 if pts < 6 else 4 if pts < 9 else 5
    return lvl, why[:3] or ["few notes, close together"], round(pts, 1), [ms[0], ms[-1]]
