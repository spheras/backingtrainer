"""What the bands written by hand say again and again: the bass of each bar, the chord where the bass is not, the chord note after note, and the long notes
that breathe every four bars. A band takes them with `patterns(s, piece, V)`, and writes by hand all that is its own."""

from .band import legato


def patterns(s, piece, V):
    """`V`: for each chord, its bass, its other bass and the chord itself, as `"G": ("g2", "d3", "[g3 b3 d4]")`.

    Gives back `p, bars, song, low, feet, off, wave, hold`: `song` has the chord of each beat of each bar (of each quaver in six-eight)."""
    p = s.play
    bars = " | ".join
    length = piece.bar if piece.meter == (3, 8) else round(piece.bar)
    jig = piece.meter[0] == 6
    wide, tiny = piece.meter == (3, 2), piece.meter == (3, 8)
    size = 1 if tiny else 6 if jig else length
    song = []
    for x in piece.chords.split("|"):
        x = x.split()
        song.append([x[i * len(x) // size] for i in range(size)])

    def low(n):
        return {"d3": "d2", "e3": "e2", "eb3": "eb2", "f#3": "f#2", "f3": "f2"}.get(n, n)

    def feet(inst, a, b, level, dyn="p"):
        """The bass of each bar, and in a bar of four also the other one"""
        f = low if "basses" in inst or "tuba" in inst else str

        def bar(h):
            if tiny:
                return f"{f(V[h[0]][0])}:.5. r:1"
            if wide:
                return f"{f(V[h[0]][0])}:2. r {f(V[h[4]][0])}:1. r"
            if jig:
                return f"{f(V[h[0]][0])}:1. r:.5 {f(V[h[3]][0] if h[3] != h[0] else V[h[3]][1])}:1. r:.5"
            if size == 3:
                return f"{f(V[h[0]][0])}:1. r:2"
            if size == 2:
                return f"{f(V[h[0]][0])}:.5. r {f(V[h[1]][0] if h[1] != h[0] else V[h[1]][1])}. r"
            return f"{f(V[h[0]][0])}:1. r {f(V[h[2]][0] if h[2] != h[0] else V[h[2]][1])}:1. r"

        p(inst, f"{dyn} " + bars(bar(h) for h in song[a:b]), a, level=level)

    def off(inst, a, b, level, dyn="p"):
        """The chord, where the bass is not"""

        def c(k):
            x = V[k][2]
            return "[" + " ".join(x[1:-1].split()[1:]) + "]" if "violins" in inst else x

        def bar(h):
            if tiny:
                return f"r:.5 {c(h[0])}:.5. {c(h[0])}."
            if wide:
                return f"r:2 {c(h[2])}:1. r {c(h[4])}:1. r"
            if jig:
                return f"r:1 {c(h[1])}:.5. r:1 {c(h[4])}:.5."
            if size == 3:
                return f"r:1 {c(h[1])}:.5. r {c(h[2])}. r"
            if size == 2:
                return f"r:.5 {c(h[0])}:.5. r {c(h[1])}."
            return f"r:1 {c(h[1])}:.5. r r:1 {c(h[3])}:.5. r"

        p(inst, f"{dyn} " + bars(bar(h) for h in song[a:b]), a, level=level)

    def wave(inst, a, b, level, dyn="p"):
        """The chord, one note after another, up and down, in quavers"""

        def bar(h):
            x = [V[k][2][1:-1].split() for k in h]
            if tiny:
                return f"{V[h[0]][0]}:.5 {x[0][1]} {x[0][2]}"
            if wide:
                return f"{V[h[0]][0]}:1 {x[1][0]} {x[2][1]} {x[3][2]} {x[4][1]} {x[5][0]}"
            if size in (2, 4):
                half = h[:: max(1, size // 2)]
                return (
                    " ".join(f"{V[k][0]}:.5 " + " ".join(V[k][2][1:-1].split()) for k in half)
                    if size == 4
                    else (f"{V[h[0]][0]}:.5 {x[0][0]} {x[1][1]} {x[1][2]}")
                )
            if jig:
                x = [x[0], x[1], x[2], x[3], x[4]]
                return f"{V[h[0]][0]}:.5 {x[0][0]} {x[1][1]} {x[3][2]} {x[4][1]} {x[4][0]}"
            return f"{V[h[0]][0]}:.5 {x[0][0]} {x[1][1]} {x[1][2]} {x[2][1]} {x[2][0]}"

        p(inst, f"{dyn} " + bars(bar(h) for h in song[a:b]), a, level=level)

    def hold(inst, a, text, soft="ppp", loud="pp", level=None):
        """A long note for each bar; it grows and goes, and breathes every four"""
        notes = [x.strip() for x in text.split("|")]
        out = []
        for i, x in enumerate(notes):
            after = notes[i + 1] if i % 4 < 3 and i + 1 < len(notes) else ""
            last = i % 4 == 3 or i + 1 == len(notes)
            parts = [y.partition(":") for y in x.split()]
            parts = [[y[0], float(y[2] or length / len(x.split()))] for y in parts]
            if last:
                parts[-1][1] -= 0.4
            x = " ".join(f"{name}:{much:g}" for name, much in parts) + (
                "~" if x == after and len(parts) == 1 else ""
            )
            out.append([f"{soft} < ", "", f"{loud} ", "> "][i % 4] + x + (" r:.4" if last else ""))
        p(inst, legato(bars(out)), a, **({"level": level} if level else {}))

    return p, bars, song, low, feet, off, wave, hold
