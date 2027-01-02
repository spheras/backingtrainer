"""A jig for everybody: the bows mark the long and the short of each step, and when the soloist goes off running, the harpsichord runs behind.

Who plays, and why. Harpsichord: the left hand as Bach wrote it. Violins, violas, cellos and basses: the concerto was for strings. They dance the tune that
returns (a long step and a short one, off the string), give way in the episodes to a cello that keeps the bass, as the bass of any concerto does, and come back
for the end."""

from bt.reband import joined

HALL = 1.9

# For each beat of three quavers: the bass, and the two voices over it
V = {
    "G": ("g3", "d4", "b4"), "G/B": ("b2", "d4", "g4"), "C": ("c3", "e4", "g4"), "D": ("d3", "f#4", "a4"), "D/F#": ("f#3", "d4", "a4"),
    "D7": ("f#3", "c4", "a4"), "Em": ("e3", "e4", "b4"), "Em/G": ("g3", "b3", "e4"), "F#m/A": ("a3", "c#4", "f#4"), "A": ("a2", "c#4", "e4"),
    "A/C#": ("c#3", "e4", "a4"), "Bm/D": ("d3", "f#4", "b4"), "B7": ("d#3", "b3", "f#4"), "B": ("b2", "b3", "f#4"), "D/C": ("c3", "d4", "f#4"),
    "D/A": ("a2", "d4", "f#4"), "A7": ("g3", "c#4", "e4"), "Am": ("a2", "c4", "e4"), "C/E": ("e3", "e4", "g4"), "D/Fl": ("f#2", "d4", "a4"),
    "Gl": ("g2", "d4", "b4"),
}  # fmt: skip


def write(s, p):
    play = s.play
    s.add("harpsichord", p.notes_of(), 0.5)

    def bass(k, chords, dyn="mp", deep=False):
        line = " ".join(f"{V[c][0]}:1. {V[c][0]}:.5." for c in chords.split())
        play("cellos", f"{dyn} {line}", k)
        if deep:
            play(
                "basses",
                f"{dyn} {line}",
                k,
                shift=-12 if "g2" not in line and "f#2" not in line else 0,
                level=0.5,
            )

    def dance(k, chords, dyn="mf"):
        """Everybody: the long and the short of each step"""
        bass(k, chords, dyn, True)
        for who, i in (("violas", 1), ("violins", 2)):
            play(who, f"{dyn} " + " ".join(f"{V[c][i]}:1. {V[c][i]}:.5." for c in chords.split()), k)

    def held(k, chords, dyn="p"):
        """In the episodes they only say the harmony"""
        bass(k, chords)
        play("violas", f"{dyn} " + " ".join(f"{V[c][1]}:1.4 r:.1" for c in chords.split()), k)

    for a in (0, 7):
        dance(a, "G G/B C G")
        dance(a + 1, "G/B C G/B G")
        held(a + 2, "D/F# Em/G F#m/A G")
        held(a + 3, "A/C# Bm/D Em/G A", "mp")
        play(
            "violins",
            "pp < a4:1.4 r:.1 b4:1.4 r:.1 c#5:1.4 r:.1 d5:1.4 r:.1 | p < e5:1.4 r:.1 d5:1.4 r:.1 e5:1.4 r:.1 c#5:1.4 r:.1",
            a + 2,
        )
        dance(a + 4, "D D/F# G D", "mp")
        dance(a + 5, "D/Fl Gl A D", "p")
        dance(a + 6, "D/F# Em/G A D")
    # Away from home
    held(14, "D D/C G/B C")
    held(15, "D/A B7 Em/G A7")
    held(16, "D/F# G D7 Em", "pp")
    held(17, "Am Em/G B Em", "mp")
    play("violins", "pp < g4:2.9 r:.1 f#4:1.4 r:.1 g4:1.4 r:.1", 17)
    dance(18, "Em C Am D7", "mp")
    dance(19, "G G/B C G")
    # Higher at each step
    held(20, "G/B C A/C# D", "p")
    held(21, "B7 Em C/E D7", "mp")
    play(
        "violins",
        "pp < d5:1.4 r:.1 e5:1.4 r:.1 e5:1.4 r:.1 f#5:1.4 r:.1 | p < f#5:1.4 r:.1 g5:1.4 r:.1 g5:1.4 r:.1 a5:1.4 r:.1",
        20,
    )
    dance(22, "D/F# G G/B C", "mf")
    dance(23, "C/E D D/F# Gl", "mp")
    dance(24, "C Am D/C G/B", "p")
    dance(25, "C/E D/F# D G", "mp")
    dance(26, "C Am D/C G/B", "mf")
    dance(27, "C/E D/F# D Gl", "mf")
    play("violins", "mf > b4:4 r:2", 28)
    play("violas", "mf > d4:4 r:2", 28)
    play("cellos", "mf > g2:4 r:2", 28)
    play("basses", "mp > g1:4 r:2", 28)

    joined(s)
    s.trim |= {"harpsichord": 0, "violins": -2, "violas": -1, "cellos": 0, "basses": -6}
