"""For whoever writes or goes over a course (docs/design/writing-courses.md).

python -m bt.course read [LIBRARY] [UNIT or LESSON ...] [--en]    prints it as somebody reads it, page by page. LIBRARY is the folder of a
                                                                  teacher (../.tools/tutti-flute); without it, the course of theory
python -m bt.course fits NOTES YEAR [LEVEL] [--of LIBRARY]        the pieces that can be played with those notes ("D4..D5 -G#4") and the
                                                                  theory of that year, up to that level of difficulty"""

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from bt import library as lib

APP = Path(__file__).resolve().parents[2] / "app"
SCALE = "C C# D Eb E F F# G G# A Bb B".split()
STEP = dict(zip("CDEFGAB", (0, 2, 4, 5, 7, 9, 11)))
LEFT = re.compile(r"[-+]?[A-G][#b]?\d(\.\.[A-G][#b]?\d)?")


def of(folder):
    "(units, lessons, Spanish, notes about the pieces) of a teacher, or of the course of theory"
    if folder:
        files = lib.joined({f.name: f.read_bytes() for f in (folder / "teacher").glob("*.json")})
        c, es = json.loads(files["teacher.json"]), json.loads(files["es.json"])
        return c["course"], c["lessons"], es, c.get("notes", {})
    home = APP / "src/core/academy"
    c = json.loads((home / "course.json").read_text("utf-8"))
    return c["units"], c["lessons"], json.loads((home / "es.json").read_text("utf-8")), {}


def read(folder, names, english):
    units, lessons, es, notes = of(folder)
    by, where = {x["id"]: x for x in lessons}, ""

    def said(v):
        if isinstance(v, str):
            # A text may be said in another way in one lesson
            return v if english else es.get(f"{where}|{v}", es.get(v, v))
        if isinstance(v, list):
            if all(isinstance(x, (int, float, str)) for x in v):
                return "[" + " | ".join(str(said(x)) for x in v) + "]"
            return "".join("\n      - " + str(said(x)) for x in v)
        if isinstance(v, dict):
            return "; ".join(f"{k}: {said(x)}" for k, x in v.items())
        return json.dumps(v)

    for u in units:
        whole = not names or u["id"] in names
        if not whole and not set(u["lessons"]) & set(names):
            continue
        year = u.get("level", u.get("grade"))
        print(f"\n######## {u['id']} «{said(u['title'])}», year {year}\n{said(u['aim'])}")
        for k in u.keys() - {"id", "level", "grade", "title", "aim", "test"}:
            print(f"{k}: {said(u[k])}")
        for i in u["lessons"]:
            if not whole and i not in names:
                continue
            x, where = by[i], i
            print(
                f"\n=== {i} «{said(x['title'])}» {x.get('is', 'class')}, notes {x.get('notes')}, needs {x.get('needs')}"
            )
            for n, page in enumerate(x.get("steps", ()), 1):
                print(f"  {n}. " + "\n     ".join(f"{k}: {said(v)}" for k, v in page.items()))
            where = ""
        if whole and "test" in u:
            print(f"\n=== test of {u['test']['long']}: {json.dumps(u['test'].get('rules'))}")
            for q in u["test"].get("questions", ()):
                print("  ? " + "; ".join(f"{k}: {said(v)}" for k, v in q.items()))
        for i in [*u.get("studies", ()), *u.get("works", ()), u.get("duet")] if whole else ():
            if i in notes:
                print(f"\n{i}: {said(notes[i])}")


def midi(name):
    return SCALE.index(name[:-1]) + 12 * (int(name[-1]) + 1)


def named(n):
    return SCALE[n % 12] + str(n // 12 - 1)


def span(text):
    "The notes of “D4..D5 -G#4”"
    out = set()
    for w in text.replace(",", " ").split():
        if not LEFT.fullmatch(w):
            sys.exit(f"{w}: a note is C4, F#4 or Bb4; from one to another, D4..D5; and without one, -G#4")
        ends = [midi(x) for x in w.lstrip("+-").split("..")]
        some = set(range(ends[0], ends[-1] + 1))
        out = out - some if w[0] == "-" else out | some
    return out


def asks(score):
    "(the notes of the tune as they are written, the topics of theory without which it cannot be read)"
    part, notes, topics, compound = ET.parse(score).getroot().find("part"), set(), set(), False
    for e in part.iter():
        if e.tag == "time" and e.find("beats") is not None:
            a, b = int(e.findtext("beats")), int(e.findtext("beat-type"))
            compound |= b == 8
            if b == 8:
                topics.add(
                    {6: "compound-time", 9: "more-compound", 12: "more-compound"}.get(a, "quaver-beat")
                )
            elif b == 2:
                topics.add("cut-time")
            else:
                topics.add(
                    {2: "bars-and-meters", 3: "dot-and-tie", 4: "bars-of-four"}.get(a, "irregular-meters")
                )
        elif e.tag == "fifths" and abs(int(e.text)) > 1:
            topics.add({2: "signatures", 3: "three-signs"}.get(abs(int(e.text)), "circle-of-fifths"))
        elif e.tag == "note" and e.find("cue") is None and e.findtext("staff") in (None, "1"):
            kind, dots = e.findtext("type"), e.find("dot") is not None
            if (p := e.find("pitch")) is not None:
                notes.add(
                    STEP[p.findtext("step")]
                    + int(p.findtext("alter") or 0)
                    + 12 * (int(p.findtext("octave")) + 1)
                )
            if e.find("grace") is not None:
                continue
            if kind == "16th":
                topics.add("semiquavers" if e.find("rest") is None else "semiquaver-rests")
            elif kind in ("32nd", "64th"):
                topics.add("small-values")
            elif kind == "eighth" and dots:
                topics.add("dotted-quavers")
            elif kind == "quarter" and dots:
                topics.add("dotted-crotchet")
            if e.find("time-modification") is not None:
                topics.add("triplets")
    # In 6/8 the dotted crotchet is the beat
    return notes, topics - {"dotted-crotchet"} if compound else topics


def fits(notes, year, level, folder):
    order = [t for c in lib.THEORY.values() for t in (c.split() if isinstance(c, str) else c)]
    found = []
    for root in filter(None, (APP / "public/content", folder and folder / "site")):
        for c in json.loads((root / "index.json").read_text("utf-8"))["pieces"]:
            if c["level"] > level or c.get("private"):
                continue
            has, topics = asks(root / c["id"] / "score.musicxml")
            if has <= notes and all(lib.COURSE_OF[t] <= year for t in topics):
                last = max(topics, key=order.index, default="nothing")
                found.append((c["level"], len(has), c["id"], named(min(has)), named(max(has)), last, c))
    for rank, _, i, low, high, last, c in sorted(found, key=lambda x: x[:3]):
        seconds = round(c["duration"])
        print(
            f"{i}: level {rank}, {low} to {high}, {seconds} s, up to {last} | {c['title']}, {c.get('composer', '')}"
        )
    print(len(found), "pieces")


def main(args):
    english = "--en" in args
    folder = None
    if "--of" in args:
        folder = Path(args[args.index("--of") + 1])
        args = [a for a in args if a != "--of" and a != str(folder) and Path(a) != folder]
    what, *rest = [a for a in args if a != "--en"] or ["help"]
    if what == "read":
        if rest and (Path(rest[0]) / "teacher/teacher.json").exists():
            folder, rest = Path(rest[0]), rest[1:]
        read(folder, rest, english)
    elif what == "fits" and len(rest) > 1:
        fits(span(rest[0]), int(rest[1]), int(rest[2]) if len(rest) > 2 else 5, folder)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
