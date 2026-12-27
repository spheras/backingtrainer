"""The course of reading and theory of Maestro Tutti, which lives in the app and has the lessons of any teacher (docs/design/theory.md).

python -m bt.academy [FOLDER]      checks course.json and es.json: app/src/core/academy, if it is not said"""

import json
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
            "id grade title aim lessons drill",
            id=lib.like(lib.NAME),
            grade=lib.number(1, 5, "integer"),
            title=lib.text(80, 1),
            aim=lib.text(240, 1),
            lessons=lib.many(lib.like(lib.NAME), 12, 1),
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
            "id title steps", id=lib.like(lib.NAME), title=lib.text(80, 1), steps=STEPS, hands=lib.HANDS
        ),
        1000,
        1,
    ),
)
OURS = {"id": "keyboard", "transpose": 0}


def spoken(c):
    for u in c["units"]:
        yield from (u["title"], u["aim"])
    for l in c["lessons"]:
        yield l["title"]
        for s in l["steps"]:
            yield from lib.told(s)


def faults(c, es):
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
            for k in ("tune", "clap", "staff", "ask"):
                music = s.get(k, {}).get("music")
                if not music:
                    continue
                n4, of = s[k].get("meter", (0, 4))
                for b in music.split("|"):
                    long = sum(float(x.split(":")[1]) if ":" in x else 1 for x in b.split())
                    if n4 and "|" in music and abs(long - n4 * 4 / of) > 1e-6:
                        yield at + f"{k}: a bar of {long:g} quarters: {b.strip()}"
        if sum(any(k in s for k in lib.DOING) for s in l["steps"]) * 2 < len(l["steps"]):
            yield f"{l['id']}: more than half of its pages are only words"
    said = set(spoken(c))
    for x in sorted(said - set(es)):
        yield f"not in Spanish: {x}"
    for x in sorted(set(es) - said):
        yield f"nobody says it any more: {x}"


def main(folder=HOME):
    folder = Path(folder)
    c, es = (json.loads((folder / f"{x}.json").read_text("utf-8")) for x in ("course", "es"))
    l = list(faults(c, es))
    print(*l, sep="\n")
    pages = sum(len(x["steps"]) for x in c["lessons"])
    print(f"{len(c['units'])} units, {len(c['lessons'])} lessons, {pages} pages, {len(l)} faults")
    return bool(l)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
