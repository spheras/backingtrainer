"""Jesu, Joy of Man's Desiring, whole: a stream that never stops, and a hymn that somebody sings on its bank. Nothing here is ours but the
dynamics and who sings: every note of the band is that of the score of Bach (two free transcriptions of it, compared).

Who plays, and why: violins, violas, cellos and basses: they are his orchestra, with his second violin, his viola and his continuo; the first violin is
the flute. There is no choir among these sounds, and a hymn needs breath: his four voices are given to four winds. Trumpet for the soprano, because Bach
wrote one there, doubling it; oboe for the alto, that he also had; horn for the tenor and bassoon for the bass, that are as low as those voices."""

import re

HALL = 2.8

SECOND = """r:1.5 (g4:1 f#4:.5) (g4:1 a4:.5) | (b4:1 a4:.5) (b4:1 g4:.5) (e4:1 d4:.5) | (e4:1 f#4:.5) (g4:1 d4:.5) (e4:1 b3:.5) | (a3:1 d4:.5) (a4:1 g4:.5) (a4:1 f#4:.5)
 | (d4:1 f#4:.5) (g4:1 f#4:.5) (g4:1 a4:.5) | (b4:1 a4:.5) (b4:1 g4:.5) (e4:1 g4:.5) | (a4:1 f#4:.5) (g4:1 e4:.5) (a3:1 c4:.5) | (b3:1 g4:.5) (b4:1 d5:.5) (g5:1 d5:.5)
 | b4:1.5 r:3 | r:4.5 | r | r:1.5 (d4:1 e4:.5) (f#4:1 g4:.5)
 | (a4:1 c5:.5) (a4:1 f#4:.5) (d4:1 f#4:.5) | (g4:1 d4:.5) (g4:1 f#4:.5) (g4:1 a4:.5) | (b4:1 a4:.5) (g4:1 f#4:.5) (e4:1 g4:.5) | (a4:1 g4:.5) (f#4:1 g4:.5) (a4:1 c4:.5)
 | (b3:1 d4:.5) (g4:1 f#4:.5) (g4:1 a4:.5) | (b4:1 a4:.5) (b4:1 g4:.5) (e4:1 d4:.5) | (e4:1 f#4:.5) (g4:1 d4:.5) (e4:1 b3:.5) | (a3:1 d4:.5) (a4:1 g4:.5) (a4:1 f#4:.5)
 | (d4:1 f#4:.5) (g4:1 f#4:.5) (g4:1 a4:.5) | (b4:1 a4:.5) (b4:1 g4:.5) (e4:1 g4:.5) | (a4:1 f#4:.5) (g4:1 e4:.5) (a3:1 c4:.5) | b3:1.5 r:3
 | r:4.5 | r | r:1.5 (d4:1 e4:.5) (f#4:1 g4:.5) | (a4:1 c5:.5) (a4:1 f#4:.5) (d4:1 f#4:.5)
 | (g4:1 d4:.5) (g4:1 f#4:.5) (g4:1 a4:.5) | (b4:1 a4:.5) (g4:1 f#4:.5) (e4:1 g4:.5) | a4:1 a4:.5 (f#4:1 g4:.5) (a4:1 c4:.5) | (b3:1 d4:.5) (g4:1 f#4:.5) (g4:1 a4:.5)
 | (b4:1 a4:.5) (b4:1 g4:.5) (e4:1 d4:.5) | (e4:1 f#4:.5) (g4:1 d4:.5) (e4:1 b3:.5) | (a3:1 d4:.5) (a4:1 g4:.5) (a4:1 f#4:.5) | (d4:1 f#4:.5) (g4:1 f#4:.5) (g4:1 a4:.5)
 | (b4:1 a4:.5) (b4:1 g4:.5) (e4:1 g4:.5) | (a4:1 f#4:.5) (g4:1 e4:.5) (a3:1 c4:.5) | (b3:1 g4:.5) (b4:1 d5:.5) (g5:1 g4:.5) | (a4:1 g#4:.5) (a4:1 d5:.5) (d4:1 c4:.5)
 | (c4:1 d4:.5) (e4:1 c4:.5) (a3:1 c4:.5) | (d4:1 e4:.5) (f4:1 d4:.5) (b3:1 d4:.5) | (c4:1 e4:.5) (a4:1 g#4:.5) (a4:1 b4:.5) | (c5:1 b4:.5) (c5:1 a4:.5) (f4:1 a4:.5)
 | (a4:1 g#4:.5) (a4:1 f#4:.5) (b3:1 d4:.5) | c4:1.5 r:3 | r:1.5 (c5:1 d5:.5) (e5:1 c5:.5) | (f4:1 g4:.5) (a4:1 d5:.5) (b4:1 d5:.5)
 | (c5:1 g4:.5) (c5:1 g4:.5) (e4:1 d4:.5) | (c4:1 e4:.5) (f4:1 a4:.5) (b4:1 d5:.5) | (c5:1 g4:.5) (c5:1 a4:.5) (d5:1 f#4:.5) | (g4:1 d4:.5) (g4:1 f#4:.5) (g4:1 a4:.5)
 | (b4:1 a4:.5) (b4:1 g4:.5) (e4:1 d4:.5) | (e4:1 f#4:.5) (g4:1 d4:.5) (e4:1 b3:.5) | (a3:1 c#4:.5) (d4:1 e4:.5) (f#4:1 g4:.5) | (a4:1 c5:.5) (a4:1 f#4:.5) (d4:1 f#4:.5)
 | (g4:1 d4:.5) (g4:1 f#4:.5) (g4:1 a4:.5) | (b4:1 a4:.5) (g4:1 f#4:.5) (e4:1 g4:.5) | (a4:1 g4:.5) (f#4:1 g4:.5) (a4:1 c4:.5) | (b3:1 g4:.5) (b4:1 d5:.5) (g5:1 d5:.5)
 | (b4:1 g4:.5) (d5:1 b4:.5) c5:1.5 | (c5:1 a4:.5) b4:1.5 (b4:1 g4:.5) | (d4:1 f#4:.5) (a4:1 f#4:.5) (d4:1 f#4:.5) | (g4:1 d4:.5) (g4:1 f#4:.5) (g4:1 a4:.5)
 | (b4:1 a4:.5) (b4:1 g4:.5) (e4:1 d4:.5) | (e4:1 f#4:.5) (g4:1 d4:.5) (e4:1 b3:.5) | (a3:1 d4:.5) (a4:1 g4:.5) (a4:1 f#4:.5) | (d4:1 f#4:.5) (g4:1 f#4:.5) (g4:1 a4:.5)
 | (b4:1 a4:.5) (b4:1 g4:.5) (e4:1 g4:.5) | (a4:1 f#4:.5) (g4:1 e4:.5) (a3:1 c4:.5) | b3:4.5"""
VIOLA = """r:1.5 d4 e4 | g4 e4 b3 | a3 d4 c4 | c4 a3 f#4
 | g4 g3 e4 | g4 e4 b3 | c4 e4 d4 | d4 r:.5 d4 (b3:1 g3:.5) r
 | d4:1.5 r:3 | r:4.5 | r | r:1.5 a3:1 a3:.5 d4:1 d4:.5
 | (f#4:1 a4:.5) (f#4:1 d4:.5) (a3:1 d4:.5) | d4:1.5 d4 e4 | g4 d4 b3 | (c4:1 a3:.5) (d4:1 b3:.5) (c4:1 a3:.5)
 | b3:1.5 d4 e4 | g4 e4 b3 | a3 d4 c4 | c4 a3 f#4
 | g4 g3 e4 | g4 e4 b3 | c4 e4 d4 | d4 r:3
 | r:4.5 | r | r:1.5 a3:1 a3:.5 d4:1 d4:.5 | (f#4:1 a4:.5) (f#4:1 d4:.5) (a3:1 d4:.5)
 | d4:1.5 d4 e4 | g4 d4 b3 | (c4:1 a3:.5) (d4:1 b3:.5) (c4:1 a3:.5) | b3:1.5 d4 e4
 | g4 e4 b3 | a3 d4 c4 | c4 a3 f#4 | g4 g3 e4
 | g4 e4 b3 | c4 e4 d4 | d4 r:.5 g4 (d4:1 e4:.5) r | f#4:1.5 d4 d4
 | e4 a3 a4 | a4 a4 g#4 | e4 a3 f4 | a4 f4 c4
 | d4 f#4 e4 | e4 r:3 | r:1.5 a4 g4 | d4 f4 g4
 | g4 e4 g4 | f4 a4 g4 | g4 r:.5 d4 d4:1 d4:.5 r | d4:1.5 d4 e4
 | g4 e4 b3 | a3 d4 c4 | c4 a3:1 a3:.5 d4:1 d4:.5 | (f#4:1 a4:.5) (f#4:1 d4:.5) (a3:1 d4:.5)
 | d4:1.5 d4 e4 | g4 d4 b3 | c4:.75 a3 d4 b3 c4 a3 | b3:1.5 r:.5 g4 (d4:1 g4:.5) r
 | d4:1.5 r:.5 g4 (e4:1 c4:.5) r | a3:1.5 r:.5 d4 (b3:1 e4:.5) r | a3:1.5 (f#3:1 a4:.5) (f#4:1 d4:.5) | d4:1.5 d4 e4
 | g4 e4 b3 | a3 d4 c4 | c4 a3 f#4 | g4 g3 e4
 | g4 e4 b3 | c4 e4 d4 | d4:4.5"""
CONTINUO = """g2:1.5 g3 e3 | b2 e3 e2 | a2 b2 c3 | d3 f#3 d3
 | g3 e3 c3 | b2 e3 d3 | c3 c#3 d3 | d3 r:.5 g3 (d3:1 b2:.5) r
 | g2:1.5 f#3 e3 | f#3 e3 d3 | e3 f#3 g3 | d3 r:.5 d3 d3:1 d3:.5 r
 | d2:1.5 r:.5 d3 d3:1 d3:.5 r | g3:1.5 f#3 e3 | b3 b2 e3 | c3 d3 d2
 | g2 g3 e3 | b2 e3 e2 | a2 b2 c3 | d3 f#3 d3
 | g3 e3 c3 | b2 e3 d3 | c3 c#3 d3 | g2 f#3 e3
 | f#3 e3 d3 | e3 f#3 g3 | d3 r:.5 d3 d3:1 d3:.5 r | d2:1.5 r:.5 d3 d3:1 d3:.5 r
 | g3:1.5 f#3 e3 | b3 b2 e3 | c3 d3 d2 | g2 g3 e3
 | b2 e3 e2 | a2 b2 c3 | d3 f#3 d3 | g3 e3 c3
 | b2 e3 d3 | c3 c#3 d3 | g2 r:.5 g3 (f#3:1 e3:.5) r | d3:1.5 c3 b2
 | a2 a3:.75 g3 f3 e3 | d3:1.5 b2 e3 | a2 f3 d3 | c3 f3 e3
 | d3 d#3 e3 | a2 a3 b3 | c4 a3 e3 | f3 d3 g3
 | c3 e3 c3 | f3 d3 g3 | c3 r:.5 c3 (b2:1 d3:.5) r | g2:1.5 g3 e3
 | b2 e3 e2 | a2 b2 c3 | d3 r:.5 d3 d3:1 d3:.5 r | d2:1.5 r:.5 d3 d3:1 d3:.5 r
 | g3:1.5 f#3 e3 | b3 b2 e3 | c3 d3 d2 | g2:4.5
 | g2 | g2 | g2 | g2:1.5 g3 e3
 | b2 e3 e2 | a2 b2 c3 | d3 f#3 d3 | g3 e3 c3
 | b2 e3 d3 | c3 c#3 d3 | g2:4.5"""
SOPRANO = """r:4.5 | r | r | r
 | r | r | r | r
 | b4:3 c5:1.5 | d5:3 d5:1.5 | c5:3 b4:1.5 | r a4 a4
 | r:4.5 | b4:3 c5:1.5 | d5:3 b4:1.5 | (a4:.75 b4:.375 c5) b4:1.5 a4
 | g4:3 r:1.5 | r:4.5 | r | r
 | r | r | r | b4:3 c5:1.5
 | d5:3 d5:1.5 | c5:3 b4:1.5 | r a4 a4 | r:4.5
 | b4:3 c5:1.5 | d5:3 b4:1.5 | (a4:.75 b4:.375 c5) b4:1.5 a4 | g4:3 r:1.5
 | r:4.5 | r | r | r
 | r | r | r | a4:3 b4:1.5
 | c5:3 c5:1.5 | (b4:2.25 c5:.375 d5) b4:1.5 | a4 a4 r | r:4.5
 | r | c5:3 d5:1.5 | e5:3 e5:1.5 | (d5:2.25 e5:.375 f5) d5:1.5
 | c5 c5 r | r:4.5 | r | b4:3 c5:1.5
 | d5:3 d5:1.5 | c5 b4:3 | a4 r:1.5 | r:4.5
 | b4:3 c5:1.5 | d5:3 b4:1.5 | (a4:.75 b4:.375 c5) b4:1.5 a4 | g4:3 r:1.5
 | r:4.5 | r | r | r
 | r | r | r | r
 | r | r | r"""
ALTO = """r:4.5 | r | r | r
 | r | r | r | r
 | g4:3 g4:1.5 | a4 g4 f#4 | g4 d4:3 | r:1.5 d4 d4
 | r:4.5 | g4:3 g4:1.5 | g4 d4 g4 | e4 f#4:.75 e4 f#4:1.5
 | d4:3 r:1.5 | r:4.5 | r | r
 | r | r | r | g4:3 g4:1.5
 | a4 g4 f#4 | g4 d4:3 | r:1.5 d4 d4 | r:4.5
 | g4:3 g4:1.5 | g4 d4 g4 | e4 f#4:.75 e4 f#4:1.5 | d4:3 r:1.5
 | r:4.5 | r | r | r
 | r | r | r | f#4:3 g#4:1.5
 | a4:3 a4:1.5 | a4:3 g#4:1.5 | a4 a4 r | r:4.5
 | r | a4:3 g4:1.5 | g4 c5 g4 | f4 a4 g4
 | g4 g4 r | r:4.5 | r | g4:3 g4:1.5
 | g4:3 g4:1.5 | g4:.75 f#4 g4:3 | f#4 r:1.5 | r:4.5
 | g4:3 g4:1.5 | g4 d4 g4 | e4 f#4:.75 e4 f#4:1.5 | d4:3 r:1.5
 | r:4.5 | r | r | r
 | r | r | r | r
 | r | r | r"""
TENOR = """r:4.5 | r | r | r
 | r | r | r | r
 | d4:3 e4:1.5 | a3:3 b3:1.5 | b3 a3 g3 | r f#3 f#3
 | r:4.5 | d4:3 e4:1.5 | d4 b3:3 | c4:.75 a3 d4 b3 c4:1.5
 | b3:3 r:1.5 | r:4.5 | r | r
 | r | r | r | d4:3 e4:1.5
 | a3:3 b3:1.5 | b3 a3 g3 | r f#3 f#3 | r:4.5
 | d4:3 e4:1.5 | d4 b3:3 | c4:.75 a3 d4 b3 c4:1.5 | b3:3 r:1.5
 | r:4.5 | r | r | r
 | r | r | r | d4:3 d4:1.5
 | e4:3 f4:1.5 | f4 d4 e4 | c4 c4 r | r:4.5
 | r | e4:3 d4:1.5 | c4:3 c4:1.5 | a3:3 b3:1.5
 | e4 e4 r | r:4.5 | r | d4:3 e4:1.5
 | d4 b3 e4 | c4 d4 e4 | a3:3 r:1.5 | r:4.5
 | d4:3 e4:1.5 | d4 b3:3 | c4:.75 a3 d4 b3 c4:1.5 | b3:3 r:1.5
 | r:4.5 | r | r | r
 | r | r | r | r
 | r | r | r"""
BASS = """r:4.5 | r | r | r
 | r | r | r | r
 | g3:1.5 f#3 e3 | f#3 e3 d3 | e3 f#3 g3 | r d3 d3
 | r:4.5 | g3:1.5 f#3 e3 | b3 b2 e3 | c3 d3 d3
 | g2:3 r:1.5 | r:4.5 | r | r
 | r | r | r | g3:1.5 f#3 e3
 | f#3 e3 d3 | e3 f#3 g3 | r d3 d3 | r:4.5
 | g3:1.5 f#3 e3 | b3 b2 e3 | c3 d3 d3 | g2:3 r:1.5
 | r:4.5 | r | r | r
 | r | r | r | d3:1.5 c3 b2
 | a2 a3:.75 g3 f3 e3 | d3:1.5 b2 e3 | a2 a2 r | r:4.5
 | r | a3:3 b3:1.5 | c4 a3 e3 | f3 d3 g3
 | c3 c3 r | r:4.5 | r | g3:3 e3:1.5
 | b3 e4 e3 | a3 b3 c4 | d4:3 r:1.5 | r:4.5
 | g3:1.5 f#3 e3 | b3 b2 e3 | c3 d3:3 | g2 r:1.5
 | r:4.5 | r | r | r
 | r | r | r | r
 | r | r | r"""


def bowed(text):
    """One line from silence to silence: a section changes its bow without anybody hearing it, and with a slur for each beat, as it is printed, what is
    recorded is heard in slices"""
    out, open_ = [], False
    lines = [b.split() for b in text.replace("(", "").replace(")", "").split("|")]
    flat = [(i, k) for i, b in enumerate(lines) for k in range(len(b))]
    for n, (i, k) in enumerate(flat):
        w = lines[i][k]
        nxt = flat[n + 1] if n + 1 < len(flat) else None
        after = lines[nxt[0]][nxt[1]].split(":")[0] if nxt else "r"
        goes_on = after[0] != "r" and after != w.split(":")[0]  # the same note twice is said twice
        if w[0] != "r" and not open_ and goes_on:
            w, open_ = "(" + w, True
        elif open_ and not goes_on:
            w, open_ = w + ")", False
        out.append(("| " if n and not k else "") + w)
    return " ".join(out)


def coming_in(text):
    """What answers after a silence with a short note says it softly: it is the beginning of a line, and not a knock"""
    text = re.sub(r"r:1\.5 (\S+) (\S+) (\S+) (\S+) \|", r"r:1.5 pp \1 \2 p \3 \4 |", text)
    return re.sub(r"r:\.5 (\(?[a-g]#?\d\S*)", r"r:.5 pp \1 p", text)


def sung(text, top):
    """Each phrase of the hymn comes out of the stream: very soft on its first note, and grown when the next bar begins"""
    out, quiet = [], True
    for bar in text.split("|"):
        words = bar.split()
        first = next((k for k, w in enumerate(words) if w[0] != "r"), None)
        if first:  # it answers in the middle of a bar, that is all its phrase
            words.insert(first, "p")
            out.append(" ".join(words))
        elif first == 0 and quiet:
            words.insert(0, "pp <")
            out.append(" ".join(words))
        else:
            out.append(f"{top} {bar.strip()}" if first is not None and "pp <" in out[-1] else bar.strip())
        quiet = first is None or words[-1][0] == "r"
    return " | ".join(out)


def write(s, _):
    p = s.play
    # The stream: soft and even, so that the triplets of the flute stay on top. The low D is not on the basses: they take the one above
    p("violins", "p " + bowed(SECOND), 0, level=0.4)
    p("violas", "p " + coming_in(bowed(VIOLA)), 0, level=0.42)
    p("cellos", "p " + bowed(CONTINUO), 0, level=0.46)
    p("basses", "p " + bowed(CONTINUO.replace("d2", "d3")), 0, level=0.4, shift=-12)
    # The hymn: it comes in without a push, and it is a choir, not four soloists
    p("trumpet", sung(SOPRANO, "p"), 0)
    p("oboe", sung(ALTO, "p"), 0)
    p("horn", sung(TENOR, "p"), 0)
    p("bassoon", sung(BASS, "p"), 0)
    s.trim |= {
        "violins": -7,
        "violas": -2,
        "basses": -9,
        "trumpet": -11,
        "trumpet_short": -15,
        "oboe": -9,
        "horn": -8,
        "bassoon": -9,
    }
    s.dynamics(
        [(0, 0.85), (8, 0.9), (23, 0.88), (39, 0.95), (45, 1), (55, 1), (60, 0.92), (66, 0.9), (70, 0.8)]
    )
