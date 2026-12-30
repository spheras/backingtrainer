"""Brings the sounds of the orchestra (bt/band.py), into tools/samples/orchestra, which is not in git. All of them are CC0, except the piano of Ivy Audio.

    python -m bt.fetch                 the player, the orchestra, percussion and colours, piano, guitars and bass (about 4.5 GB)
    python -m bt.fetch vsco vcsl ...   only some of them: sfizz vsco vcsl piano nylon steel bass steinway
    python -m bt.fetch ivy --from DIR  the grand piano of Ivy Audio, from the folder of its sfz version once it is unzipped

What is there already is not brought again."""

import json
import re
import shutil
import ssl
import sys
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import certifi  # the certificates of Windows are sometimes out of date

SAFE = ssl.create_default_context(cafile=certifi.where())
ROOT = Path(__file__).resolve().parent.parent / "samples" / "orchestra"
SFIZZ = "https://github.com/sfztools/sfizz/releases/download/1.2.3/sfizz-1.2.3-win64.zip"
VSCO = "https://codeload.github.com/sgossner/VSCO-2-CE/zip/refs/heads/SFZ"
META = "https://github.com/facebookincubator/Meta-open-sound/releases/download/meta-{0}/meta-open-sound-meta-{1}-wav.zip"
VCSL_RAW = "https://raw.githubusercontent.com/sgossner/VCSL/v1.2.2-RC/"
VCSL_TREE = "https://api.github.com/repos/sgossner/VCSL/git/trees/v1.2.2-RC?recursive=1"
A, C, I, M = "Aerophones/", "Chordophones/", "Idiophones/", "Membranophones/Struck Membranophones/"
STEINWAY = [C + "Zithers/Grand Piano, Steinway B"]
VCSL = [
    A + "Edge-blown Aerophones/Ocarina, Typical - Sus", A + "Edge-blown Aerophones/Ocarina, Typical - SusVib",
    A + "Edge-blown Aerophones/Baroque Soprano Recorder - Sustain", A + "Edge-blown Aerophones/Baroque Soprano Recorder - Staccato",
    A + "Reed Aerophones/Tenor Saxophone - Vibrato", A + "Reed Aerophones/Tenor Saxophone - Staccato",
    A + "Free Aerophones/Harmonica-Hohner-Special20-C - Vib",
    C + "Composite Chordophones/Folk Harp", C + "Composite Chordophones/Strumstick", C + "Zithers/Dan Tranh - Normal",
    C + "Zithers/Harpsichord, French", C + "Zithers/Psaltery, Bowed and Plucked - Pluck",
    I + "Friction Idiophones/Wine Glasses - Slow", I + "Plucked Idiophones/Kalimba, Kenya", I + "Struck Idiophones/Hand Chimes",
    I + "Struck Idiophones/Balafon - Soft Mallet", I + "Struck Idiophones/Tubular Bells 1", I + "Struck Idiophones/Tubular Glockenspiel",
    I + "Struck Idiophones/Vibraphone - Soft Mallets", I + "Struck Idiophones/Vibraphone - Bowed",
    I + "Struck Idiophones/Hi-Hat Cymbal", I + "Struck Idiophones/Shaker, Small", I + "Struck Idiophones/Claps", I + "Struck Idiophones/Cajon",
    M + "Bass Drum 1", M + "Bass Drum 2", M + "Snare Drum, Modern 1", M + "Tom 1", M + "Tom 2", M + "Frame Drum", M + "Darbuka", M + "Bongos",
]  # fmt: skip


def fetch(url, to, tries=4):
    to.parent.mkdir(parents=True, exist_ok=True)
    if to.exists():
        return
    part = to.with_name(to.name + ".part")
    for k in range(tries):
        try:
            with (
                urllib.request.urlopen(
                    urllib.request.Request(url, headers={"User-Agent": "get-sounds"}),
                    timeout=60,
                    context=SAFE,
                ) as r,
                open(part, "wb") as f,
            ):
                shutil.copyfileobj(r, f, 1 << 20)
            part.replace(to)
            return
        except OSError:
            if k + 1 == tries:
                raise


def unzip(url, to, strip=1):
    """The zip, without its first `strip` folders"""
    if (to / ".done").exists():
        return
    z = to.parent / (to.name + ".zip")
    fetch(url, z)
    root = to.resolve()
    with zipfile.ZipFile(z) as f:
        for n in f.infolist():
            p = n.filename.split("/")[strip:]
            if n.is_dir() or not p or not p[-1]:
                continue
            out = (to / Path(*p)).resolve()
            if root not in out.parents:
                raise RuntimeError(f"a path that goes out of its folder: {n.filename}")
            out.parent.mkdir(parents=True, exist_ok=True)
            with f.open(n) as a, open(out, "wb") as b:
                shutil.copyfileobj(a, b, 1 << 20)
    (to / ".done").touch()
    z.unlink()


def samples_of(sfz):
    """Every sample of an sfz, by its path from the folder of the sfz"""
    t = sfz.read_text(encoding="utf-8", errors="replace").replace("\\", "/")
    base = (re.findall(r"default_path=(.*?)\s*(?:$|(?=\s\w+=))", t, re.M) or [""])[-1].strip()
    return sorted({base + s.strip() for s in re.findall(r"sample=(.+?)\s*(?:$|(?=\s\w+=))", t, re.M)})


def vcsl(to, names):
    """Only the instruments in the list: the whole library is some four gigabytes"""
    raw = lambda p: VCSL_RAW + urllib.parse.quote(p)  # noqa: E731
    fetch(raw("README.md"), to / "README.md")  # it says there that it is CC0
    for n in names:
        fetch(raw(n + ".sfz"), to / (n + ".sfz"))
    jobs = []
    for n in names:
        folder = n.rsplit("/", 1)[0]
        jobs += [f"{folder}/{s}" for s in samples_of(to / (n + ".sfz"))]
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda p: fetch(raw(p), to / p), sorted(set(jobs))))


def ivy(to, source):
    """The original picks one of two takes at random. Here they take turns, so that the same music is always the same recording."""
    file = next(p for p in Path(source).rglob("*.sfz") if "close" in p.name.lower())
    text = file.read_text(encoding="utf-8", errors="replace").replace("\\", "/")
    text = re.sub(r"hirand=\S+", "seq_length=2\nseq_position=1", text)
    text = re.sub(r"lorand=\S+", "seq_length=2\nseq_position=2", text)
    to.mkdir(parents=True, exist_ok=True)
    out = to / "piano.sfz"
    out.write_text(text, encoding="utf-8")
    for s in samples_of(out):
        if not (to / s).exists():
            (to / s).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file.parent / s, to / s)


def main():
    args, source = sys.argv[1:], None
    if "--from" in args:
        i = args.index("--from")
        source = args[i + 1]
        del args[i : i + 2]
    root = ROOT.resolve() if ROOT.exists() else ROOT
    root.mkdir(parents=True, exist_ok=True)
    what = args or ["sfizz", "vsco", "vcsl", "piano", "nylon", "steel", "bass"]
    jobs = {
        "sfizz": lambda: unzip(SFIZZ, root / "sfizz", 0),
        "vsco": lambda: unzip(VSCO, root / "vsco"),
        "vcsl": lambda: vcsl(root / "vcsl", VCSL),
        "steinway": lambda: vcsl(root / "vcsl", STEINWAY),
        "piano": lambda: unzip(META.format("piano-v1.0.1", "piano"), root / "meta-piano", 0),
        "nylon": lambda: unzip(META.format("nylon-guitar-v1.0.1", "nylon-guitar"), root / "meta-nylon", 0),
        "steel": lambda: unzip(META.format("steel-guitar-v1.0.1", "steel-guitar"), root / "meta-steel", 0),
        "bass": lambda: unzip(META.format("electric-bass-v1.0.0", "electric-bass"), root / "meta-bass", 0),
        "ivy": lambda: ivy(root / "ivy", source),
    }
    for w in what:
        if w == "ivy" and not source:
            raise SystemExit("ivy: say with --from where its sfz version is")
        print(w, "…", flush=True)
        jobs[w]()
    lost = [
        f"{f}: {s}"
        for f in root.rglob("*.sfz")
        for s in samples_of(f)
        if "~" not in f.name
        and "-KS" not in f.name
        and "$" not in s
        and not s.startswith("*")
        and not (f.parent / s).exists()
    ]
    print(
        json.dumps(
            {"folder": str(root), "samples that are missing": lost[:10], "how many": len(lost)}, indent=1
        )
    )


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
