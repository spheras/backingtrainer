"""Turns simple LilyPond (a voice in a file) into the ABC of scores/abc, so that copied.py can check it, draw it and play it.
  python -m bt.ly OUT.abc 'title' de|nl VOICE1.ly [VOICE2.ly] [part=N|part=N-M]        part: a new one begins at every \\time; N-M joins several in one
  A voice may be FILE.ly:name, for a `name = { ... }` with absolute pitches
It is read as text: nothing in it is run. What it does not know stops it."""

import re
import sys
from fractions import Fraction as F
from pathlib import Path

TOK = re.compile(
    r'\s+|[-^_]?(?P<cmd>\\[A-Za-z]+)|(?P<str>"[^"]*")|(?P<note>[a-h](?:isis|eses|is|es|s)?(?![a-z])|[rRs](?![a-z]))(?P<oct>[\',]*)[!?]?(?P<dur>\d+)?(?P<dots>\.*)(?:\*(?P<mul>\d+(?:/\d+)?))?|(?P<sig>\d+/\d+|\d+)|[-^_]?(?P<art>(?<=[-^_])[+|.>-])|[-^_]\s*(?P<txt>\"[^\"]*\")|(?P<other>[{}|~()\[\]=.^_-]|#\S+(?:\s\S+)?)',
    re.S,
)
STEP = "cdefgab"
PC = (0, 2, 4, 5, 7, 9, 11)
NAME = "Ab Eb Bb F C G D A E B".split()


def body(text, name=""):
    """The inside of \\relative x { ... } and x (or of name = { ... }, and nothing)"""
    text = re.sub(r"%\{.*?%\}|%[^\n]*|\\set[^\n]*|\\context[^\n]*", "", text, flags=re.S)
    text = re.sub(r"[-^_]?\s*\\markup\s*\{[^}]*\}", "", text)
    m = re.search(
        rf"^{name}\s*=()\s*\{{" if name else r"\\relative\s+([a-h](?:is|es|s)?[',]*)\s*\{", text, re.M
    )
    n, i = 1, m.end()
    while n:
        n += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return m[1], text[m.end() : i - 1], "" if name else text[: m.start()]


def events(path, de=True):
    """[(kind, value)]: ('note', (step 0-6, alter, octave, quarters, marks...)), ('rest', quarters), ('bar', '||'), ('key', sharps), ('time', (n, d)), ('partial', quarters)"""
    path, _, var = str(path).partition(".ly:")
    path += ".ly" * bool(var)
    first, s, before = body(Path(path).read_text(encoding="utf-8"), var)
    out = []
    i = 0
    dur = F(1)
    scale = [F(1)]
    stack = []
    sung = False
    owed = 0  # slurs that a grace note began: it is drawn with its own

    def name(t):
        if de and t[0] == "h":
            return 6, len(re.findall("is", t[1:])) - len(re.findall("es", t[1:]))
        if de and t == "b":
            return 6, -1
        return STEP.index(t[0]), len(re.findall("is", t[1:])) - len(
            re.findall("es|s$", re.sub("is", "", t[1:]))
        )

    def near(last, n):
        return 21 + n if not first else (k := last - last % 7 + n) + 7 * (k - last < -3) - 7 * (k - last > 3)

    last = (
        7 * (3 + first.count("'") - first.count(",")) + name(re.match("[a-z]+", first)[0])[0] if first else 0
    )
    if m := re.search(r"\\time\s+(\d+)/(\d+)", before):
        out.append(("time", (int(m[1]), int(m[2]))))
    major = {"c": 0, "g": 1, "d": 2, "a": 3, "e": 4, "f": -1, "b" if de else "bes": -2, "es": -3, "as": -4}

    def keyed(t, mode):
        return (
            major[t]
            if mode == "major"
            else major[t] - 3
            if t in major
            else {"fis": 3, "cis": 4, "h" if de else "b": 2}[t]
        )

    if m := re.search(r"\\key\s+([a-h]\w*)\s*\\(\w+)", before):
        out.append(("key", keyed(m[1], m[2])))
    while i < len(s):
        m = TOK.match(s, i)
        assert m, f"{path}: what is this? {s[i : i + 40]!r}"
        i = m.end()
        if m["cmd"]:
            c = m["cmd"][1:]
            if c in ("trill", "prall", "mordent", "fermata", "turn"):
                out.append(("mark", c))
            elif c in ("p", "f", "pp", "ff", "mf", "mp"):
                out.append(("word", f"!{c}!"))
            elif c == "repeat":
                i = re.compile(r"\s*volta\s+2\s*\{").match(s, i).end()
                out.append(("bar", "|:"))
                stack.append("repeat")
            elif c == "alternative":
                i = re.compile(r"\s*\{").match(s, i).end()
                stack.append("alternative")
                turn = 0
            elif c in ("grace", "appoggiatura"):
                b = re.compile(r"\s*(?:\{([^}]*)\}|([a-h]\w*[',]*\d*))").match(s, i)
                i = b.end()
                few = []
                for g in re.finditer(r"([a-h](?:is|es|s)?)([',]*)\d*", b[1] or b[2]):
                    n, a = name(g[1])
                    k = near(last, n)
                    k += 7 * (g[2].count("'") - g[2].count(","))
                    last = k
                    few.append((n, a, k // 7))
                out.append(("grace", few))
                owed += (b[1] or "").count("(")
            elif c == "clef":
                i = re.compile(r'\s*("[^"]*"|\w+)').match(s, i).end()
            elif c == "bar":
                b = re.compile(r'\s*"([^"]*)"').match(s, i)
                i = b.end()
                out.append(("bar", b[1]))
            elif c == "partial":
                b = re.compile(r"\s*(\d+)(\.*)").match(s, i)
                i = b.end()
                out.append(("partial", F(4, int(b[1])) * (2 - F(1, 2 ** len(b[2])))))
            elif c == "time":
                b = re.compile(r"\s*(\d+)/(\d+)").match(s, i)
                i = b.end()
                out += [("part", None)] * sung + [("time", (int(b[1]), int(b[2])))]
            elif c == "key":
                b = re.compile(r"\s*([a-h]\w*)\s*\\(\w+)").match(s, i)
                i = b.end()
                out.append(("key", keyed(b[1], b[2])))
            elif c == "times":
                b = re.compile(r"\s*(\d+)/(\d+)\s*\{").match(s, i)
                i = b.end()
                scale.append(F(int(b[1]), int(b[2])))
                stack.append("times")
            else:
                raise AssertionError(f"{path}: \\{c} at {s[i : i + 30]!r}")
        elif m["art"]:
            out.append(
                (
                    "mark",
                    {"+": "trill", "|": "staccato", ".": "staccato", ">": "accent", "-": "tenuto"}[m["art"]],
                )
            )
        elif m["txt"]:
            out.append(("word", f'"^{m["txt"][1:-1]}"'))
        elif m["note"]:
            sung = True
            if m["dur"]:
                dur = F(4, int(m["dur"])) * (2 - F(1, 2 ** len(m["dots"]))) * F(m["mul"] or 1)
            d = dur * scale[-1]
            if m["note"] in "rRs":
                out.append(("rest", d, 3) if len(scale) > 1 else ("rest", d))
                continue
            n, a = name(m["note"])
            k = near(last, n)
            k += 7 * (m["oct"].count("'") - m["oct"].count(","))
            last = k
            out.append(("note", [n, a, k // 7, d, len(scale) > 1]))
        elif m["other"] == ")" and owed:
            owed -= 1
        elif m["other"] in ("~", "(", ")"):
            out.append((m["other"], None))
        elif m["other"] == "{":
            assert stack and stack[-1] == "alternative", s[i - 20 : i + 20]
            turn += 1
            stack.append("ending")
            out.append(("ending", turn))
        elif m["other"] == "}":
            x = stack.pop()
            if x == "times":
                scale.pop()
            elif x == "repeat" and not re.match(r"\s*\\alternative", s[i:]) or x == "ending" and turn == 1:
                out.append(("bar", ":|"))
        elif m["other"] in ("|", "[", "]") or not m[0].strip():
            pass
        else:
            raise AssertionError(f"{path}: {m[0]!r} at {s[i : i + 30]!r}")
    return out


def size(d, unit):
    x = d / unit
    return (
        ""
        if x == 1
        else str(x)
        if x.denominator == 1
        else f"{x.numerator if x.numerator > 1 else ''}/{x.denominator}"
    )


def parts(ev):
    """What there is between one \\time and the next, each with the key in which it begins"""
    out, key = [[]], None
    for x in ev:
        if x[0] == "part":
            out.append([("key", key)] if key is not None else [])
            continue
        if x[0] == "key":
            key = x[1]
        out[-1].append(x)
    return out


def abc(ev, unit=F(1, 4)):
    """-> the voice in ABC, with its bar lines where they fall, and its head"""
    key = next((v for k, v in ev if k == "key"), 0)
    sig = next((v for k, v in ev if k == "time"), (4, 4))
    full = F(sig[0] * 4, sig[1])
    at = F(0)
    out = []
    seen = {}

    def fresh():
        return dict.fromkeys(
            ([3, 0, 4, 1, 5, 2, 6] if key > 0 else [6, 2, 5, 1, 4, 0, 3])[: abs(key)], 1 if key > 0 else -1
        )

    def pulse():
        return (
            full if sig[1] == 8 and sig[0] == 3 else F(3, 2) if sig[1] == 8 else F(2) if sig[1] == 2 else F(1)
        )

    def sign(n, a, o):
        """The accidental to write, if the key and the bar do not give it already"""
        was = seen.get((n, o), base.get(n, 0))
        seen[(n, o)] = a
        return "" if was == a else {0: "=", 1: "^", 2: "^^", -1: "_", -2: "__"}[a]

    base, beat = fresh(), pulse()
    trip = 0  # notes left in the triplet
    bars = 0
    head = (key, sig)
    tiny = ""
    for j, (k, v, *_) in enumerate(ev):
        if k in ("key", "time") and not any(x[0] in ("note", "rest") for x in ev[:j]):
            continue
        if k == "partial":
            at = full - v
        elif k in ("grace", "after"):
            lean = ev[j][2] if len(ev[j]) > 2 else 0  # their written length, if they lean on the beat
            few = "".join(
                sign(n, a, o)
                + (STEP[n].upper() + "," * (4 - o) if o <= 4 else STEP[n] + "'" * (o - 5))
                + ((size(lean, unit) or "1") if lean else "")
                for n, a, o in v
            )
            if k == "grace":
                tiny = "{" + few + "}"
            else:  # those that finish a trill go before the bar line, if it is already there
                out.insert(len(out) - (out[-1].strip() == "|"), "{" + few + "}")
        elif k == "ending":
            out.append(f" [{v} ")
        elif k in ("note", "rest"):
            after = ev[
                j + 1 : next(
                    (
                        i
                        for i in range(j + 1, len(ev))
                        if ev[i][0]
                        in ("note", "rest", "bar", "partial", "grace", "after", "ending", "key", "time")
                    ),
                    len(ev),
                )
            ]
            marks = [x[0] if x[0] in "~()" else x[1] for x in after if x[0] != "word"]
            words = "".join(x[1] for x in after if x[0] == "word")
            d = v[3] if k == "note" else v
            if out and out[-1] != " " and (at % beat == 0 or d >= 1):
                out.append(" ")
            if k == "rest" and len(ev[j]) > 2 and trip == 0:
                mark, trip = triplet(ev, j)
                out.append(mark)
            if k == "rest":
                while d > 0:
                    x = min(d, full - at)
                    three = len(ev[j]) > 2
                    out.append(words + f"z{size(x * F(3, 2) if three else x, unit)}")
                    words = ""
                    trip -= three
                    at += x
                    d -= x
                    at, bars = line(out, at, full, bars, seen)
                continue
            n, a, o, d, three = v
            tail = ""
            if three and trip == 0:
                mark, trip = triplet(ev, j)
                out.append(mark)
            real = d * F(3, 2) if three else d
            trip -= three
            for x in sorted(marks, key=lambda x: x == ")"):  # the tie goes with its note
                tail += {"~": "-", ")": ")"}.get(x, "")
            pre = "".join(
                {"trill": "T", "prall": "T", "fermata": "H", "staccato": ".", "accent": "L", "tenuto": "M"}[x]
                for x in marks
                if x in ("trill", "prall", "fermata", "staccato", "accent", "tenuto")
            )
            pre = words + "(" * marks.count("(") + tiny + pre
            tiny = ""
            acc = sign(n, a, o)
            assert at + d <= full, f"bar {bars}: a note over the bar line"
            low = o <= 4
            out.append(
                pre
                + acc
                + (STEP[n].upper() if low else STEP[n])
                + ("," * (4 - o) if low else "'" * (o - 5))
                + size(real, unit)
                + tail
            )
            at += d
            at, bars = line(out, at, full, bars, seen)
        elif k == "bar":
            if out and out[-1].strip() == "|":
                out[-1] = ""
            out.append({":|:": " :|: ", ":|": " :| ", "||": " || ", "|.": " |] ", "|:": " |: "}[v])
            seen.clear()
        elif k == "key":
            if v != key:
                key = v
                base = fresh()
                out.append(f"[K:{NAME[v + 4]}]")
                seen.clear()
        elif k == "time":
            if at and "|" not in out[-1]:  # a short bar before the change
                out.append(" | ")
            at, sig = F(0), v
            full = F(sig[0] * 4, sig[1])
            beat = pulse()
            out.append(f"[M:{sig[0]}/{sig[1]}]")
            seen.clear()
    text = re.sub(r"\|\s*(:\|:?|\|:|\|\||\|\])", r"\1", "".join(out))
    return re.sub(r":\|:?\s*\|:", ":|:", re.sub(r":\|:\s*$", ":|", text.strip())), head


def triplet(ev, j):
    """How to write the triplet that begins in the event `j`, and how many notes it has: three, unless they are unequal"""
    d, n = F(0), 0
    for x in ev[j:]:
        if x[0] in ("note", "rest"):
            d += x[1][3] if x[0] == "note" else x[1]
            n += 1
            if n > 1 and d.denominator % 3:  # a dotted note alone is not a whole one
                break
    return "(3" if n == 3 else f"(3:2:{n}", n


def line(out, at, full, bars, seen):
    if at < full:
        return at, bars
    out.append(" | " if (bars + 1) % 6 else " |\n")
    seen.clear()
    return F(0), bars + 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    dst, title, tongue, *src = sys.argv[1:]
    k, _, to = next((x[5:] for x in src if x.startswith("part=")), "1").partition("-")
    V = [
        sum(parts(events(f, tongue == "de"))[int(k) - 1 : int(to or k)], [])
        for f in src
        if not f.startswith("part=")
    ]
    for v in V[1:]:
        if not any(k == "time" for k, _ in v):
            v.insert(0, next(x for x in V[0] if x[0] == "time"))
    R = [abc(v) for v in V]
    key, sig = R[0][1]
    assert all(r[1] == R[0][1] for r in R), [r[1] for r in R]
    Path(dst).write_text(
        f"X:1\nT:{title}\nM:{sig[0]}/{sig[1]}\nL:1/16\nK:{NAME[key + 4]}\n"
        + "".join(f"V:{i + 1}\n{r[0].strip()}\n" for i, r in enumerate(R)),
        encoding="utf-8",
        newline="\n",
    )
