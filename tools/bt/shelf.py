"""Takes pieces from the factory to the sources of the library of a teacher: https://github.com/tutti-academy/tutti-flute

    python -m bt.shelf LIBRARY [--from CONTENT] [id ...]     without ids, all that is hers (`THEIRS` in bt/build.py) and is not there or has changed

Leaves in LIBRARY/pieces what a person would write (score, page, recording), with what only the factory knows
in `.more.json`, and puts there today's program and guide. A work is named whole: `telemann-canon-1`."""

import json
import re
import shutil
import sys
from pathlib import Path

import soundfile as sf

from . import adapted
from . import build as factory
from .library import ABOUT_LIBRARY, Fault, build, notes_of

APP = Path(__file__).resolve().parents[2]
ORDER = "title subtitle composer collection form about rights licence credits level children bpm beat key colours mood with instrument".split()
FILES = {
    "score.musicxml": ".musicxml",
    "score2.musicxml": ".2.musicxml",
    "backing.mp3": ".mp3",
    "sample.mp3": ".sample.mp3",
}


def licence(rights):
    """The licence that the sentence of the rights names, or the public domain. When an edition is prepared with
    another, the narrower one counts, and then the newer one"""
    named = re.findall(r"CC[ -](BY(?:-NC)?(?:-SA)?)[ -](\d\.\d)", rights)
    if named:
        kind, number = max(named, key=lambda n: ("NC" in n[0], "SA" in n[0], n[1]))
        return f"CC-{kind}-{number}"
    if "CC0" in rights:
        return "CC0-1.0"
    if "GPL-3.0" in rights:
        return "GPL-3.0-only"
    return "LicenseRef-Public-Domain" if "n the public domain" in rights else ""


def page(p, es, instrument="Flute", forms=()):
    """The page of a piece, as in docs/make-a-library.md. In the library of another instrument the guide is not our flute."""
    if instrument != "Flute":
        p = {**p, "credits": re.sub(r"(?:Sounds: |, )Cams Flute \(Campbell Barton\)\.?", "", p["credits"])}
    bare = lambda s: re.sub(r" · \d+$", "", s)  # noqa: E731
    said = {
        "title": bare(p["title"]),
        "subtitle": p["subtitle"],
        "composer": p["composer"],
        "collection": p["collection"],
        "form": ", ".join(forms),
        "about": p["about"],
        "rights": p["rights"],
        "licence": licence(p["rights"]),
        "credits": p["credits"],
        "level": p["level"],
        "children": "yes" if p.get("kids") else "",
        "bpm": f"{p['bpm'] / p['beat']:g}",
        "beat": f"{p['beat']:g}",
        "key": p["keyName"],
        "colours": " ".join(p["palette"]),
        "mood": p["ambience"],
        "with": ", ".join(p["parts"]),
        "instrument": p["instrument"] if p["instrument"] != "Flute" else "",
    }
    lines = []
    for k in ORDER:
        if said[k]:
            lines.append(f"{k}: {said[k]}")
        if k in es:
            lines.append(f"{k}.es: {bare(es[k])}")
    return "\n".join(lines) + "\n"


def hers(source, to):
    """The pieces and the works of a teacher that are not in the library as they are here"""
    out = {}
    for f in sorted(source.glob("*/piece.json")):
        p = json.loads(f.read_text("utf-8"))
        there = to / "pieces" / f.parent.name
        if p["collection"] not in factory.THEIRS or p.get("private"):
            continue
        if all(
            Path(f"{there}{b}").exists() and Path(f"{there}{b}").read_bytes() == (f.parent / a).read_bytes()
            for a, b in FILES.items()
            if (f.parent / a).exists()
        ):
            continue
        whole = re.search(r" · \d+$", p["title"])
        out[f.parent.name.rsplit("-", 1)[0] if whole else f.parent.name] = 1
    return list(out)


def main(args):
    source = APP / "app/public/content"
    if "--from" in args:
        i = args.index("--from")
        source = Path(args[i + 1])
        args = args[:i] + args[i + 2 :]
    to, ids = Path(args[0]), args[1:]
    (to / "docs").mkdir(exist_ok=True)
    shutil.copy(APP / "tools/bt/library.py", to)
    for guide in ("make-a-library", "make-a-teacher"):
        shutil.copy(APP / f"docs/{guide}.md", to / "docs")
    es = json.loads((source / "es.json").read_text("utf-8"))
    # What is hers alone, the index of the app does not know
    es |= {
        k: dict(zip(("title", "subtitle", "about"), v))
        for k, *v in [*factory.lines("es.txt"), *adapted.texts()]
        if len(v) == 3
    }
    counted = factory.forms()
    works = json.loads((source / "index.json").read_text("utf-8"))["works"]
    said = notes_of(to / "library.txt", ABOUT_LIBRARY)
    for want in ids or hers(source, to):
        found = [source / want] if (source / want).is_dir() else sorted(source.glob(f"{want}-[0-9]*"))
        if not found:
            raise Fault(f"there is no {want} in {source}")
        for d in found:
            p = json.loads((d / "piece.json").read_text("utf-8"))
            at = to / "pieces" / d.name
            for a, b in FILES.items():
                if (d / a).exists():
                    shutil.copy(d / a, f"{at}{b}")
            if p.get(
                "round"
            ):  # only the app goes round: after the piece its recording has the way back, that a library does not have
                x, sr = sf.read(d / "backing.mp3", always_2d=True, dtype="float32")
                factory.keep(Path(f"{at}.mp3"), x[: int(p["duration"] * sr)])
            Path(f"{at}.txt").write_text(
                page(p, es.get(d.name, {}), said.get("instrument", "Flute"), counted.get(d.name, ())),
                "utf-8",
                newline="\n",
            )
            if not p.get("played") and len(p["solo"][0]) > 3:
                # the ornaments and the strength of each note, measured in the performance: the score does not say them
                p["played"] = [x for x in (p["solo"], p.get("second")) if x]
            more = {k: p[k] for k in ("map", "played", "band", "swing", "fire") if p.get(k)}
            Path(f"{at}.more.json").write_text(json.dumps(more, separators=(",", ":")), "utf-8")
        for key, text in (
            (f"work.{want}", works.get(want)),
            (f"work.{want}.es", es.get(want, {}).get("about")),
        ):
            if text and key not in said and len(found) > 1:
                with open(to / "library.txt", "a", encoding="utf-8", newline="\n") as f:
                    f.write(f"{key}: {text}\n")
    build(to)


if __name__ == "__main__":
    main(sys.argv[1:])
