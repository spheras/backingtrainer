"""The taste of a piece (sample.mp3) with the instrument of its teacher, played as the app plays it:

  python -m bt.taste TEACHER FOLDER [id ...]       TEACHER, the folder with teacher.json; FOLDER, pieces as the app opens them (id/piece.json) or
                                                   the `pieces` of a library, already built beside it in `site`

`bt.build` makes it with our flute, which is right for the pieces of the app; a piece for the melodica is not known by the sound of a flute."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

from . import render as R
from . import voice
from .build import sample

APP = R.ROOT.parent / "app"
LONG = 22


def guide(teacher, says, m, xml, a, b):
    """The line of the piece between two moments, in seconds. With several notes at once, or without line.mp3, as the app does: note by note."""
    voices = m.get("played") or [m["solo"]]
    voices = voices if isinstance(voices[0][0], list) else [voices]
    sec = lambda q: float(np.interp(q, m["map"]["q"], m["map"]["t"]))  # noqa: E731
    out = np.zeros(int((b - a) * R.SR) + 1, "f4")
    for played in voices:
        at = sorted(n[0] for n in played if n[1] > 0)
        if "line" in says and min(np.diff(at), default=1) > 0.01:
            line = sf.read(teacher / "line.mp3", dtype="float32", always_2d=True)[0]
            order = dict(xml=xml, played=played, map=m["map"], says=says["line"], **{"from": a, "to": b})
            got = subprocess.run(
                ["node", "tests/guide.mjs"],
                cwd=APP,
                input=json.dumps(order).encode() + b"\n" + line.T.copy().tobytes(),
                capture_output=True,
            )
            assert got.returncode == 0, got.stderr.decode()[-800:]
            x = np.frombuffer(got.stdout, "f4")
        else:
            near = [[*n[:3], n[3] if len(n) > 3 else 0.8] for n in played if a <= sec(n[0]) < b]
            x = voice.live(near, lambda q: sec(q) - a, b - a)
        n = min(len(x), len(out))
        out[:n] += x[:n]
    return out


def main(teacher, folder, *ids):
    teacher, folder = Path(teacher), Path(folder)
    os.environ["BT_TEACHER"] = str(teacher)
    voice.HOME = teacher
    says = json.loads((teacher / "teacher.json").read_text("utf-8"))["instrument"]
    flat = folder.name == "pieces"
    built = folder.parent / "site" if flat else folder
    for f in sorted(built.glob("*/piece.json")):
        d, id = f.parent, f.parent.name
        to = folder / f"{id}.sample.mp3" if flat else d / "sample.mp3"
        if (ids and id not in ids) or not to.exists():
            continue
        m = json.loads(f.read_text("utf-8"))
        solo = m.get("played") or m["solo"]
        solo = solo if not isinstance(solo[0][0], list) else sum(solo, [])
        start = min(float(np.interp(n[0], m["map"]["q"], m["map"]["t"])) for n in solo if n[1] > 0)
        a = max(0, start - 0.25)
        fl = guide(teacher, says, m, (d / "score.musicxml").read_text("utf-8"), a, a + LONG)
        acc = None
        if (d / "backing.mp3").exists():
            acc = sf.read(d / "backing.mp3", dtype="float32", always_2d=True)[0][int(a * R.SR) :]
            acc = np.pad(acc[: len(fl)], ((0, max(0, len(fl) - len(acc))), (0, 0)))
        n = min(len(fl), int((m["duration"] - a) * R.SR))
        with tempfile.TemporaryDirectory() as new:
            sample(Path(new), fl[:n], None if acc is None else acc[:n], [[0, 1]], lambda q: 0)
            to.write_bytes((Path(new) / "sample.mp3").read_bytes())
        over = (
            "" if acc is None else f", {R.level(fl[:, None]) - R.level(acc):+.1f} dB over the accompaniment"
        )
        print(f"{id}: {n / R.SR:.0f} s{over}", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(*sys.argv[1:])
