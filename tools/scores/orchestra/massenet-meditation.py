"""Between two acts, with the curtain down, a courtesan changes her life. Nobody sees it: it is heard.

Who plays, and why: what Massenet wrote. Harp: the broken chords, note by note, that never stop. Violins, violas and cellos: the same chord, held so softly that
one only notices it if it is taken away. Basses: the first note of each bar. Horn and clarinet: in the middle, where she fights against it. The solo violin of the
opera is the flute."""

from bt.hands import gently, line, pad, within
from bt.reband import joined

HALL = 3.0
LOUDNESS = -21


def write(s, p):
    of = lambda a, b: p.notes_of(a=a, b=b)  # noqa: E731
    for a, b in ((0, 33), (35, 37), (38, 65), (67, 71)):
        s.add("harp", [n for n in of(a, b) if 33 <= n[2] <= 90], 0.42)
    # The chord, held: by bars, and where it changes sooner, by halves
    by2 = {8, 9, 16, 17, 25, 26, 27, 28, 31, 32, 33, 34, 45, 46, 53, 54, 64}
    for k in range(69):
        if k in (37, 38, 65, 66):
            continue
        here = of(k, k + 1)
        size = 2 if k in by2 else 4
        level = 0.42 if k < 21 or 39 <= k < 47 or k >= 57 else 0.52
        s.add("violas", line(pad(here, size, 54), 0, 1), level)
        if k >= 2:
            s.add("violins", line(pad(here, size, 59), -1), level * 0.9)
        root = [n for n in here if n[2] < 52 and n[0] % 4 < 0.01 or n[2] < 52 and size == 2 and n[0] % 2 < 0.01]
        s.add("cellos", [[n[0], float(size), n[2], ""] for n in within(line(root, 0), 36, 55)], level * 1.1)
        if k >= 10:
            s.add("basses", [[n[0], float(size), n[2], ""] for n in within([x for x in line(root, 0) if x[0] % 4 < 0.01], 28, 43)], level)
        if 29 <= k < 37 or 49 <= k < 53:
            s.add("horn", line(pad(here, size, 55), 1), 0.32)
        if 31 <= k < 37:
            s.add("clarinet", line(pad(here, size, 62), -1), 0.34)
    # The silence after the top, and the two chords of the farewell
    for who, low in ("violins", 64), ("violas", 54):
        s.add(who, [[n[0], 3.6, n[2], ""] for n in line(pad(of(37, 38), 4, low), 0, -1)], 0.3)
    for k in (65, 66):
        here = of(k, k + 1)
        s.add("violins", [[n[0], 3.9, n[2], ""] for n in within(line(here, -1), 57, 70)], 0.24)
        s.add("violas", [[n[0], 3.9, n[2], ""] for n in within(line(here, -2), 52, 66)], 0.26)
        s.add("cellos", [[n[0], 3.9, n[2], ""] for n in within(line(here, 1), 38, 50)], 0.3)
        s.add("basses", [[n[0], 3.9, n[2], ""] for n in within(line(here, 0), 28, 45)], 0.26)
    for who in "violins", "violas", "cellos", "basses":  # the last chord goes out by itself
        s.parts[who, "all"] = [n for n in s.parts[who, "all"] if n[0] < 69 * 4 - 1e-6]
    s.add("violins", [[276.0, 7.5, 66, ""]], 0.2)
    s.add("violas", [[276.0, 7.5, 57, ""]], 0.2)
    s.add("cellos", [[276.0, 7.5, 50, ""]], 0.22)
    joined(s, "violins", "violas", "cellos", "basses", "horn", "clarinet", most=8)
    gently(s, "violins", "violas", "cellos", "basses", "horn", "clarinet")
    s.dynamics([(0, 0.8), (20, 0.9), (29, 1.1), (35, 1.15), (37, 1), (39, 0.9), (48, 1.05), (57, 0.85), (64, 0.75), (71, 0.65)])
    s.trim |= {"harp": 0, "violins": -7, "violas": -5, "cellos": -5, "basses": -8, "horn": -7, "clarinet": -8}
