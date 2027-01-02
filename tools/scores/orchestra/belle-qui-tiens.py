"""A pavane comes down the hall: the drum first, then a lute, then the viols, and at last the sackbuts from the gallery.

The voices are the ones that Arbeau printed, and nothing is added to them but who plays each one.

Who plays, and why. Drum: Arbeau prints its rhythm, one long and two short, and says that it goes on until the last step. Guitar: it stands for the lute, that
played all the voices when there was nobody else. Violas and cellos: for the viols of a house where people danced. Trombones and bassoon: sackbuts and the bass
of the shawms, that is who played a pavane in a great hall. An oboe, for the shawm, in the second voice, when everybody is there."""

HALL = 2.3
ROUND = (68, 4)
WHY = "A pavane is danced until the couples have gone round the hall: the drum never stops, and the tune begins again over it. The two bars after the last note are for the last time only."
CODA = "ours"


def write(s, p):
    play = s.play

    def voice(first, who, a, b, level, shift=0):
        s.add(who, [[q, d, n + shift, m] for q, d, n, m in p.notes_of(first, a=a, b=b, tied=True)], level)

    def lute(a, b, level):
        """The chord of each step, rolled, and its upper notes again when it holds"""
        at = {}
        for who in ("vla", "vc", "fag"):
            for q, d, n, _ in p.notes_of(who, a=a, b=b):
                at.setdefault(q, []).append((n, d))
        for q, x in sorted(at.items()):
            d = min(y for _, y in x)
            keys = sorted({n for n, _ in x})
            s.add("guitar", [[q, d, n, "!"] for n in keys], level)
            if d >= 4:
                s.add("guitar", [[q + 2, 2, n, "!"] for n in keys[1:]], level * 0.8)

    def drum(a, b, level, big=False):
        s.beat("frame_drum", "X.x.", a, b - a, level=level)
        s.beat("frame_drum_small", "...o", a, b - a, level=level)
        if big:
            s.beat("tambourine", "x.oo", a, b - a, level=level * 0.7)

    drum(0, 20, 0.3)
    drum(20, 36, 0.24)
    drum(36, 68, 0.42, True)
    # The first time: a lute, and the viols that join it
    lute(4, 20, 0.5)
    voice("fag", "cellos", 12, 20, 0.36)
    voice("vla", "violas", 12, 20, 0.36)
    # The second part: the viols alone, and when it comes again, plucked
    voice("vla", "violas", 20, 28, 0.52)
    voice("vc", "cellos", 20, 28, 0.5)
    voice("fag", "bassoon", 20, 28, 0.42)
    lute(28, 36, 0.48)
    voice("fag", "cellos_pizz", 28, 36, 0.5)
    # The sackbuts
    voice("vla", "violas", 36, 44, 0.66)
    voice("vc", "trombone", 36, 44, 0.5)
    voice("fag", "bassoon", 36, 44, 0.55)
    # Softer, as an answer
    lute(44, 52, 0.5)
    voice("vla", "violas", 44, 52, 0.38)
    voice("fag", "cellos", 44, 52, 0.4)
    # And everybody to the end
    voice("vla", "violas", 52, 68, 0.68)
    voice("vc", "cellos", 52, 68, 0.66)
    voice("vc", "trombone", 52, 60, 0.5)
    voice("fag", "bassoon", 52, 68, 0.56)
    voice("fag", "trombone", 60, 68, 0.52)
    lute(52, 68, 0.5)
    # It comes to rest: the drum says its three strokes once more
    s.beat("frame_drum", "X.xx", 68, 1, level=0.3)
    s.beat("frame_drum", "x...", 69, 1, level=0.26)
    play("violas", "p > [b3 d4]:4 | pp [b3 d4]:3 r:1", 68)
    play("cellos", "p > g2:4 | pp g2:3 r:1", 68)
    play("guitar", "p [g2 d3 g3 b3 d4]!:4 | r:4", 68, level=0.45)

    s.trim |= {
        "guitar": -6,
        "violas": 0,
        "cellos": -2,
        "bassoon": -3,
        "trombone": -5,
        "cellos_pizz": -3,
        "frame_drum": -2,
        "frame_drum_small": -4,
        "tambourine": -6,
    }
