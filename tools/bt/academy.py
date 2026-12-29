"""The course of reading and theory of Maestro Tutti, which lives in the app and has the lessons of any teacher (docs/design/theory.md).

python -m bt.academy [FOLDER]      checks course.json and es.json: app/src/core/academy, if it is not said. Another folder may have only
                                   some of the topics, for whoever is writing them"""

import json
import re
import sys
from pathlib import Path

from bt import library as lib

HOME = Path(__file__).resolve().parents[2] / "app/src/core/academy"
KEYS = [f"k{n}" for n in range(60, 85)]  # of core/keyboard.ts
STEPS = lib.SCHEMAS["teacher"]["properties"]["lessons"]["items"]["properties"]["steps"]
COURSE = lib.record(
    "units lessons",
    units=lib.many(
        lib.record(
            "id grade title aim lessons drill needs",
            id=lib.like(lib.NAME),
            grade=lib.number(1, 5, "integer"),
            title=lib.text(80, 1),
            aim=lib.text(240, 1),
            lessons=lib.many(lib.like(lib.NAME), 20, 1),
            needs=lib.many(lib.like(lib.NAME), 8),  # the topics that it is built on, all of them before it
            test=lib.record(  # how one knows that it is known
                "long",
                long=lib.number(4, 24, "integer"),
                rules=lib.many(  # questions that the app writes
                    lib.record(
                        "subject kind grade many",
                        subject={"enum": ["reading", "rhythm", "theory"]},
                        kind=lib.like(lib.NAME),
                        grade=lib.number(1, 5, "integer"),
                        many=lib.number(1, 12, "integer"),
                        notes=lib.many(
                            lib.like("^[A-G][2-7]$"), 2, 2
                        ),  # for reading: from this note to that one
                    ),
                    8,
                ),
                questions=lib.many(lib.record("ask say why", **lib.QUESTION), 60),
            ),
            drill=lib.record(  # what is practised in it without an end
                "subject grade",
                subject={"enum": ["reading", "rhythm", "theory"]},
                grade=lib.number(1, 5, "integer"),
            ),
        ),
        200,
        1,
    ),
    lessons=lib.many(
        lib.record(
            "id title steps",
            id=lib.like(lib.NAME),
            title=lib.text(80, 1),
            steps=STEPS,
            hands=lib.HANDS,
            **{"is": lib.TIME},
        ),
        1000,
        1,
    ),
)
OURS = {"id": "keyboard", "transpose": 0}


def places(c):
    """Where each text is said: the id of a unit or of a lesson, and the text"""
    for u in c["units"]:
        yield from ((u["id"], x) for x in (u["title"], u["aim"]))
        for q in u.get("test", {}).get("questions", ()):
            yield from ((u["id"], x) for x in (q["ask"], *q["say"], q["why"]))
    for l in c["lessons"]:
        yield l["id"], l["title"]
        for s in l["steps"]:
            yield from ((l["id"], x) for x in lib.told(s))


def spoken(c):
    return (x for _, x in places(c))


def uneven(music, meter):
    """The bars that do not have what their time says. The first one may be short, if it begins before the beat, and then the last one is too."""
    if not meter or "|" not in music:
        return
    full = meter[0] * 4 / meter[1]
    l = music.split("|")

    def long(b):
        return sum(map(lib.lasts, lib.bare(b)))

    for i, b in enumerate(l):
        if new := re.search(r"[\[,](\d+)/(\d+)[],]", b):
            full = int(new[1]) * 4 / int(new[2])
        x = long(b)
        # What an upbeat takes, the last bar gives back
        if i == len(l) - 1 and abs(long(l[0]) + x - full) < 1e-6:
            continue
        if abs(x - full) > 1e-6 and not (i == 0 and x < full):
            yield f"a bar of {x:g} quarters: {b.strip()}"


def faults(c, es, whole=True):
    if e := lib.wrong(c, COURSE):
        yield e
        return
    known = dict.fromkeys(range(60, 85))
    given = [l for u in c["units"] for l in u["lessons"]]
    ids = [l["id"] for l in c["lessons"]]
    for what, l in (("units", [u["id"] for u in c["units"]]), ("lessons", ids), ("units: the lesson", given)):
        if twice := next((x for x in l if l.count(x) > 1), None):
            yield f"{what}: {twice} is there twice"
    for x in set(given) ^ set(ids):
        yield f"{x} is only in the units, or only in the lessons"
    grades = [u["grade"] for u in c["units"]]
    if grades != sorted(grades):
        yield "units: the grades are not in order"
    if whole and {k: [u["id"] for u in c["units"] if u["grade"] == k] for k in lib.THEORY} != lib.THEORY:
        yield "THEORY, in bt/library.py, does not say the same topics in the same courses"
    before = []
    for u in c["units"]:
        for x in u["needs"]:
            if x not in (before if whole else lib.COURSE_OF):
                yield f"{u['id']}: it is built on {x}, which does not come before"
        before.append(u["id"])
        if t := u.get("test"):
            rules, own = sum(r["many"] for r in t.get("rules", ())), len(t.get("questions", ()))
            if rules + own < t["long"]:
                yield f"{u['id']}: its test asks {t['long']}, and there are {rules + own}"
            if own and rules + own < t["long"] + 2:
                yield f"{u['id']}: its test would nearly always be the same"
            for q in t.get("questions", ()):
                if len({x.casefold() for x in q["say"]}) < len(q["say"]):
                    yield f"{u['id']}: two answers are the same: {q['ask']}"
    for l in c["lessons"]:
        for n, s in enumerate(l["steps"], 1):
            at = f"{l['id']}, page {n}: "
            if e := lib.undone(s, l, KEYS, known, OURS):
                yield at + e
            if s.get("picture") or any("picture" in x for x in (s.get("ask", {}), *s.get("order", ()))):
                yield at + "he has no drawings"
            if "check" in s:
                yield at + "nobody can answer a list: something to do, that the app hears or sees"
            if (d := s.get("drill")) and d["subject"] not in ("reading", "rhythm", "theory"):
                yield at + f"there is no drill of {d['subject']}"
            for k in ("tune", "clap", "staff", "ask", "tell", "mend", "score", "both", "lines"):
                music = s.get(k, {}).get("music")
                if not music:
                    continue
                yield from (at + f"{k}: {x}" for x in uneven(music, s[k].get("meter")))
            for n, o in enumerate(s.get("spot", {}).get("of", ()), 1):
                if "heard" in o:
                    yield from (
                        f"{at}spot {n}: {x}" for k in ("music", "heard") for x in uneven(o[k], o.get("meter"))
                    )
        if sum(any(k in s for k in lib.DOING) for s in l["steps"]) * 2 < len(l["steps"]):
            yield f"{l['id']}: more than half of its pages are only words"
    said = set(spoken(c))
    for x in sorted(x for x in es if not (isinstance(es[x], str) and es[x].strip())):
        yield f"its Spanish is empty: {x}"
    for x in sorted(said - set(es)):
        yield f"not in Spanish: {x}"
    # “the-stave|The first”: said in another way there than in the rest
    for x in sorted(set(es) - said - {f"{at}|{x}" for at, x in places(c)}):
        yield f"nobody says it any more: {x}"


def main(folder=HOME):
    folder = Path(folder)
    c, es = (json.loads((folder / f"{x}.json").read_text("utf-8")) for x in ("course", "es"))
    l = list(faults(c, es, folder == HOME))
    print(*l, sep="\n")
    pages = sum(len(x["steps"]) for x in c["lessons"])
    print(f"{len(c['units'])} units, {len(c['lessons'])} lessons, {pages} pages, {len(l)} faults")
    return bool(l)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
