"""Takes pieces from the factory to the sources of a library: our second one, https://github.com/spheras/backingtrainer-music

    python -m bt.shelf LIBRARY [--from CONTENT] [id ...]

Leaves in LIBRARY/pieces what a person would write (score, page, recording), with what only the factory knows
in `.more.json`, and puts there today's program and guide. A work is named whole: `telemann-canon-1`."""

import json
import re
import shutil
import sys
from pathlib import Path

from .library import ABOUT_LIBRARY, Fault, build, notes_of

APP = Path(__file__).resolve().parents[2]
ORDER = "title subtitle composer collection about rights licence credits level children bpm beat key colours mood with instrument".split()
FILES = {
    "score.musicxml": ".musicxml",
    "score2.musicxml": ".2.musicxml",
    "backing.mp3": ".mp3",
    "sample.mp3": ".sample.mp3",
}


def page(p, es):
    """The page of a piece, as in docs/make-a-library.md"""
    bare = lambda s: re.sub(r" · \d+$", "", s)  # noqa: E731
    said = {
        "title": bare(p["title"]),
        "subtitle": p["subtitle"],
        "composer": p["composer"],
        "collection": p["collection"],
        "about": p["about"],
        "rights": p["rights"],
        "licence": "LicenseRef-Public-Domain" if re.match("Old edition|Work in", p["rights"]) else "",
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


def main(args):
    source = APP / "app/public/content"
    if "--from" in args:
        i = args.index("--from")
        source = Path(args[i + 1])
        args = args[:i] + args[i + 2 :]
    to, ids = Path(args[0]), args[1:]
    (to / "docs").mkdir(exist_ok=True)
    shutil.copy(APP / "tools/bt/library.py", to)
    shutil.copy(APP / "docs/make-a-library.md", to / "docs")
    es = json.loads((source / "es.json").read_text("utf-8"))
    works = json.loads((source / "index.json").read_text("utf-8"))["works"]
    said = notes_of(to / "library.txt", ABOUT_LIBRARY)
    for want in ids:
        found = [source / want] if (source / want).is_dir() else sorted(source.glob(f"{want}-[0-9]*"))
        if not found:
            raise Fault(f"there is no {want} in {source}")
        for d in found:
            p = json.loads((d / "piece.json").read_text("utf-8"))
            at = to / "pieces" / d.name
            for a, b in FILES.items():
                if (d / a).exists():
                    shutil.copy(d / a, f"{at}{b}")
            Path(f"{at}.txt").write_text(page(p, es.get(d.name, {})), "utf-8", newline="\n")
            more = {k: p[k] for k in ("map", "played", "band", "swing") if p.get(k)}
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
