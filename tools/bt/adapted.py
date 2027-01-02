"""Famous works for the piano, the orchestra or the voice, arranged for flute with the piano: the tune is the flute's, and the piano keeps the rest of what the composer wrote.
python -m bt.adapted [id ...]     records them (with BT_CONTENT=FOLDER, somewhere else than the catalogue)
python -m bt.adapted --list       which there are

Each has a file of its own, scores/adapted/ID.json, so that several people can work at once: the fields of LIST in bt/recital.py, with its Spanish texts in `es` (title, subtitle, about) and how its voices go together in `forms` (a list: two voices, canon, fugue, counterpoint) and the rules of bt.check that it breaks on purpose in `excused` (rule: why). The notes are in scores/abc, ID.abc and ID.band, drafted by bt.adapt and corrected by hand; `python -m bt.recital --draw ID FOLDER` draws them."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

CARDS = Path(__file__).resolve().parent.parent / "scores" / "adapted"
NAME = "Arrangements"
FIELDS = {"title", "subtitle", "composer", "key", "bpm", "beat", "palette", "ambience", "about", "rights"}


def cards():
    out = {}
    for f in sorted(CARDS.glob("*.json")):
        try:
            out[f.stem] = json.loads(f.read_text(encoding="utf-8"))
        except ValueError as e:
            print(f"{f.name} cannot be read, and is left out: {e}", file=sys.stderr)
    return out


def texts():
    """The Spanish of each one, as the rows of texts/es.txt"""
    return [
        [k, *(c["es"][x] for x in ("title", "subtitle", "about"))] for k, c in cards().items() if "es" in c
    ]


def forms():
    """How the voices of each one go together, as in texts/forms.txt"""
    return {k: c["forms"] for k, c in cards().items() if "forms" in c}


def excused():
    return {(k, rule): why for k, c in cards().items() for rule, why in c.get("excused", {}).items()}


def recipe(id):
    c = cards()[id]
    lack = FIELDS - c.keys()
    assert not lack, f"{id}.json has no {', '.join(sorted(lack))}"
    c = {k: v for k, v in c.items() if k not in ("es", "excused", "forms")}
    return {"collection": NAME, **c, "id": id, "abc": id}


def one(id):
    from . import recital

    return recital.one(recipe(id))


def main(ids):
    from . import build, check

    if "--list" in ids:
        for k, c in cards().items():
            print(f"{k:28} {c['title']} · {c['composer']}")
        return 0
    bad = 0
    with ProcessPoolExecutor(1) as ex:
        for id, r in [(i, ex.submit(one, i)) for i in ids or cards()]:
            try:
                print(r.result(), flush=True)
            except Exception as e:
                import traceback

                bad += 1
                print("FAILED", id, type(e).__name__, e, traceback.format_exc()[-900:], flush=True)
    from . import reband

    reband.written(ids or cards())
    build.index()
    return bad or check.main(ids or list(cards()))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
