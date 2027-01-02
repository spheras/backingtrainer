"""The instruments of the orchestra (bt/band.py): which file, how loud among the others, where they sit, how they behave, how the app calls them."""

import re
from pathlib import Path
from typing import NamedTuple

V, W = "vsco/", "vcsl/"
CO, ED, ST = W + "Chordophones/", W + "Aerophones/Edge-blown Aerophones/", W + "Idiophones/Struck Idiophones/"
DR = W + "Membranophones/Struck Membranophones/"


class Sound(NamedTuple):
    sfz: str
    db: float  # how loud it is among the others, once every sound has been measured
    pan: float  # -1 left, 1 right
    wet: float  # how far away it is: share of the hall
    held: bool  # bows and breath hold a note; what is struck or plucked dies away by itself
    lo: int  # where it sounds well, in MIDI notes. Outside there may be samples, but not beauty
    hi: int
    short: str = ""  # the sound for short notes: a slow bow cannot play them
    ring: float = 0  # seconds that its last note is left to die


SOUNDS = {
    # keys
    "piano": Sound("ivy/piano.sfz", -23, -0.1, 0.14, False, 28, 96, ring=5),
    "piano_steinway": Sound(
        CO + "Zithers/Grand Piano, Steinway B.sfz", -23, -0.1, 0.14, False, 28, 96, ring=5
    ),
    "piano_upright": Sound("meta-piano/meta-piano.sfz", -23, -0.1, 0.12, False, 28, 96, ring=4),
    "harpsichord": Sound(CO + "Zithers/Harpsichord, French.sfz", -27, 0.2, 0.2, False, 33, 84, ring=3),
    "organ": Sound(V + "OrganQuiet.sfz", -29, 0, 0.3, True, 36, 88),
    # plucked
    "harp": Sound(V + "Harp.sfz", -26, 0.35, 0.25, False, 33, 90, ring=4),
    "folk_harp": Sound(CO + "Composite Chordophones/Folk Harp.sfz", -26, 0.3, 0.22, False, 41, 88, ring=3),
    "guitar": Sound("meta-nylon/meta-nylon-guitar.sfz", -25, 0.25, 0.14, False, 40, 81, ring=3),
    "steel_guitar": Sound("meta-steel/meta-steel-guitar.sfz", -26, 0.3, 0.12, False, 40, 81, ring=3),
    "bass_guitar": Sound("meta-bass/meta-electric-bass.sfz", -24, 0, 0.04, False, 28, 52, ring=2),
    "strumstick": Sound(CO + "Composite Chordophones/Strumstick.sfz", -27, -0.3, 0.14, False, 50, 81, ring=2),
    "dan_tranh": Sound(CO + "Zithers/Dan Tranh - Normal.sfz", -27, -0.25, 0.22, False, 48, 84, ring=3),
    "psaltery": Sound(
        CO + "Zithers/Psaltery, Bowed and Plucked - Pluck.sfz", -28, 0.3, 0.22, False, 69, 88, ring=3
    ),
    # bows
    "violins": Sound(V + "ViolinEnsSusVib.sfz", -27, -0.4, 0.32, True, 57, 84, "violins_short"),
    "violas": Sound(V + "ViolaEnsSusVib.sfz", -28, 0.15, 0.32, True, 50, 74, "violas_short"),
    "cellos": Sound(V + "CelloEnsSusVib.sfz", -26, 0.35, 0.28, True, 36, 64, "cellos_short"),
    "basses": Sound(V + "ContrabassSusVB.sfz", -28, 0.2, 0.2, True, 28, 48, "basses_short"),
    # The same bows with their beginning cut off, for what runs: they speak at once (RUNS, bt/band.py)
    "violins_quick": Sound(V + "ViolinEnsRun.sfz", -27, -0.4, 0.3, False, 57, 84, ring=0.4),
    "violin_quick": Sound(V + "SViolinRun.sfz", -24, -0.25, 0.28, False, 57, 91, ring=0.4),
    "violins_short": Sound(V + "ViolinEnsSpic.sfz", -27, -0.4, 0.28, False, 57, 86, ring=1),
    "violas_short": Sound(V + "ViolaEnsSpic.sfz", -28, 0.15, 0.28, False, 50, 80, ring=1),
    "cellos_short": Sound(V + "CelloEnsSpic.sfz", -26, 0.35, 0.25, False, 36, 67, ring=1),
    "basses_short": Sound(V + "ContrabassSpic.sfz", -27, 0.2, 0.18, False, 28, 50, ring=1),
    "violins_tremolo": Sound(V + "ViolinEnsTrem.sfz", -29, -0.4, 0.32, True, 57, 86),
    "violas_tremolo": Sound(V + "ViolaEnsTrem.sfz", -30, 0.15, 0.32, True, 50, 76),
    "cellos_tremolo": Sound(V + "CelloEnsTrem.sfz", -28, 0.35, 0.28, True, 36, 64),
    "violins_pizz": Sound(V + "ViolinEnsPizz.sfz", -28, -0.35, 0.25, False, 57, 86, ring=1.5),
    "violas_pizz": Sound(V + "ViolaEnsPizz.sfz", -29, 0.2, 0.25, False, 50, 80, ring=1.5),
    "cellos_pizz": Sound(V + "CelloEnsPizz.sfz", -27, 0.3, 0.22, False, 36, 64, ring=2),
    "basses_pizz": Sound(V + "ContrabassPizz.sfz", -24, 0.1, 0.12, False, 28, 52, ring=2.2),
    "violin": Sound(V + "SViolinVib.sfz", -24, -0.25, 0.28, True, 57, 91, "violin_short"),
    "violin_short": Sound(V + "SViolinSpic.sfz", -25, -0.25, 0.25, False, 57, 91, ring=1),
    # wind
    "flute": Sound(V + "FluteSusVib.sfz", -25, -0.05, 0.25, True, 62, 94, "flute_short"),
    "flute_short": Sound(V + "FluteStac.sfz", -26, -0.05, 0.22, False, 66, 94, ring=1),
    "piccolo": Sound(V + "PiccoloSus.sfz", -31, -0.1, 0.25, True, 74, 91),
    "recorder": Sound(
        ED + "Baroque Soprano Recorder - Sustain.sfz", -27, -0.1, 0.22, True, 78, 96, "recorder_short"
    ),
    "recorder_short": Sound(
        ED + "Baroque Soprano Recorder - Staccato.sfz", -28, -0.1, 0.2, False, 78, 96, ring=1
    ),
    "ocarina": Sound(ED + "Ocarina, Typical - SusVib.sfz", -26, 0, 0.26, True, 71, 86),
    "oboe": Sound(V + "OboeSusVib.sfz", -28, 0.2, 0.25, True, 60, 86, "oboe_short"),
    "oboe_short": Sound(V + "OboeStac.sfz", -28, 0.2, 0.22, False, 60, 86, ring=1),
    "clarinet": Sound(V + "ClarinetSus.sfz", -26, -0.25, 0.22, True, 52, 86, "clarinet_short"),
    "clarinet_short": Sound(V + "ClarinetStac.sfz", -27, -0.25, 0.2, False, 52, 86, ring=1),
    "bassoon": Sound(V + "BassoonVib.sfz", -27, 0.15, 0.22, True, 36, 67, "bassoon_short"),
    "bassoon_short": Sound(V + "BassoonStac.sfz", -27, 0.15, 0.2, False, 36, 67, ring=1),
    "sax": Sound(
        W + "Aerophones/Reed Aerophones/Tenor Saxophone - Vibrato.sfz", -26, 0.1, 0.16, True, 46, 74
    ),
    "harmonica": Sound(
        W + "Aerophones/Free Aerophones/Harmonica-Hohner-Special20-C - Vib.sfz", -28, 0.1, 0.16, True, 60, 91
    ),
    "horn": Sound(V + "FHornSus.sfz", -29, -0.2, 0.34, True, 43, 70, "horn_short"),
    "horn_short": Sound(V + "FHornStac.sfz", -29, -0.2, 0.3, False, 43, 72, ring=1),
    "trumpet": Sound(V + "TrumpetSusVib.sfz", -28, 0.2, 0.28, True, 55, 82, "trumpet_short"),
    "trumpet_short": Sound(V + "TrumpetStac.sfz", -28, 0.2, 0.26, False, 55, 82, ring=1),
    "trumpet_muted": Sound(V + "TrumpetStraightMuteSus.sfz", -31, 0.2, 0.22, True, 58, 81),
    "trombone": Sound(V + "TromboneSus.sfz", -29, 0.3, 0.28, True, 40, 65, "trombone_short"),
    "trombone_short": Sound(V + "TromboneStac.sfz", -29, 0.3, 0.26, False, 40, 67, ring=1),
    "tuba": Sound(V + "TubaSus.sfz", -29, 0.2, 0.24, True, 29, 55, "tuba_short"),
    "tuba_short": Sound(V + "TubaStac.sfz", -29, 0.2, 0.22, False, 34, 57, ring=1),
    # bells and bars
    "glockenspiel": Sound(V + "Glockenspiel.sfz", -32, 0.3, 0.25, False, 77, 96, ring=4),
    "marimba": Sound(V + "Marimba.sfz", -26, -0.3, 0.18, False, 45, 90, ring=2),
    "xylophone": Sound(V + "Xylophone.sfz", -30, -0.2, 0.2, False, 65, 96, ring=1.5),
    "vibraphone": Sound(ST + "Vibraphone - Soft Mallets.sfz", -27, 0.2, 0.2, False, 53, 89, ring=4),
    "vibraphone_bowed": Sound(ST + "Vibraphone - Bowed.sfz", -29, 0.2, 0.32, True, 57, 89),
    "balafon": Sound(ST + "Balafon - Soft Mallet.sfz", -28, -0.2, 0.16, False, 60, 84, ring=1),
    "kalimba": Sound(
        W + "Idiophones/Plucked Idiophones/Kalimba, Kenya.sfz", -27, 0.1, 0.18, False, 61, 79, ring=2
    ),
    "hand_chimes": Sound(ST + "Hand Chimes.sfz", -29, 0, 0.28, False, 60, 91, ring=4),
    "wine_glasses": Sound(
        W + "Idiophones/Friction Idiophones/Wine Glasses - Slow.sfz", -31, 0, 0.35, True, 74, 87
    ),
    "bells": Sound(ST + "Tubular Bells 1.sfz", -30, 0.1, 0.35, False, 60, 79, ring=6),
    "timpani": Sound(V + "Timpani.sfz", -27, 0, 0.3, False, 38, 57, ring=3),
    "timpani_roll": Sound(V + "TimpaniRolls.sfz", -30, 0, 0.3, True, 38, 57),
}

GM = V + "GM-StylePerc.sfz"
# name: file, key, dB, pan, hall. `python band.py keys FILE` tells which keys a file has.
DRUMS = {
    "kick": (GM, 36, -25, 0, 0.1),
    "snare": (GM, 38, -28, 0.05, 0.14),
    "snare_tap": (GM, 37, -33, 0.05, 0.14),
    "snare_roll": (GM, 39, -33, 0.05, 0.16),
    "tambourine": (GM, 54, -33, 0.3, 0.14),
    "tambourine_shake": (GM, 53, -35, 0.3, 0.14),
    "crash": (GM, 49, -30, -0.25, 0.2),
    "cymbal_swell": (GM, 48, -31, 0.2, 0.2),
    "cymbal_swell_long": (GM, 50, -31, 0.2, 0.2),
    "ride": (GM, 59, -35, 0.3, 0.16),
    "gong": (GM, 46, -29, 0, 0.3),
    "cowbell": (GM, 56, -34, 0.2, 0.12),
    "claves": (GM, 75, -34, -0.3, 0.18),
    "guiro": (GM, 72, -34, -0.3, 0.14),
    "conga_high": (GM, 61, -29, -0.2, 0.12),
    "conga": (GM, 63, -28, -0.1, 0.12),
    "conga_low": (GM, 65, -28, 0.1, 0.12),
    "log_high": (GM, 76, -31, -0.25, 0.16),
    "log_low": (GM, 77, -31, 0.25, 0.16),
    "triangle": (GM, 81, -37, 0.35, 0.22),
    "triangle_muted": (GM, 80, -38, 0.35, 0.2),
    "sleigh_bells": (GM, 82, -34, 0.3, 0.18),
    "bell_tree": (GM, 84, -36, 0.3, 0.26),
    "hihat": (ST + "Hi-Hat Cymbal.sfz", 42, -36, 0.25, 0.06),
    "hihat_open": (ST + "Hi-Hat Cymbal.sfz", 46, -35, 0.25, 0.08),
    "shaker": (ST + "Shaker, Small.sfz", 64, -38, -0.3, 0.08),
    "shaker_back": (ST + "Shaker, Small.sfz", 65, -39, -0.3, 0.08),
    "clap": (ST + "Claps.sfz", 60, -33, 0.1, 0.14),
    "cajon": (ST + "Cajon.sfz", 60, -28, 0, 0.1),
    "cajon_slap": (ST + "Cajon.sfz", 62, -30, 0, 0.1),
    "snare_modern": (DR + "Snare Drum, Modern 1.sfz", 61, -29, 0.05, 0.1),
    "tom_high": (DR + "Tom 1.sfz", 62, -28, -0.2, 0.16),
    "tom_low": (DR + "Tom 2.sfz", 62, -27, 0.2, 0.16),
    "bass_drum": (DR + "Bass Drum 2.sfz", 62, -25, 0, 0.26),
    "bass_drum_roll": (DR + "Bass Drum 2.sfz", 63, -28, 0, 0.26),
    "frame_drum": (DR + "Frame Drum.sfz", 61, -27, 0.1, 0.2),
    "frame_drum_small": (DR + "Frame Drum.sfz", 64, -29, -0.15, 0.18),
    "darbuka_low": (DR + "Darbuka.sfz", 60, -29, 0.1, 0.12),
    "darbuka_high": (DR + "Darbuka.sfz", 62, -31, 0.1, 0.12),
    "bongo_high": (DR + "Bongos.sfz", 60, -31, -0.25, 0.1),
    "bongo_low": (DR + "Bongos.sfz", 63, -30, -0.15, 0.1),
    "anvil": (GM, 67, -33, 0, 0.22),
}


CALLED = {
    "piano_steinway": "Piano", "piano_upright": "Piano", "folk_harp": "Harp", "steel_guitar": "Guitar", "basses": "Double basses", "basses_pizz": "Double basses",
    "cellos": "Cellos", "strumstick": "Guitar", "timpani_roll": "Timpani", "vibraphone_bowed": "Vibraphone", "trumpet_muted": "Trumpet",
}  # fmt: skip


def called(k):
    """The name that is shown: all the drums are percussion, and an ensemble is the same whether it bows or plucks"""
    if k[0] == "*":
        return "Percussion"
    k = re.sub("_(short|tremolo|pizz|quick)$", "", k) if k not in CALLED else k
    return CALLED.get(k) or k.replace("_", " ").capitalize()


# Who plays the slurred notes that are too fast for its own bow, and how loud each one is beside what is written: one violin draws the line, the section
# gives it its body, and a bow that bounces says each note
RUNS = {"violins": {"violin_quick": 0.92, "violins_quick": 0.67, "violins_short": 0.47}}
RUN_OF = {"ViolinEnsRun.sfz": "ViolinEnsSusVib.sfz", "SViolinRun.sfz": "SViolinVib.sfz"}


def cut(source, f):
    """A long bow that begins inside its own sound, 0.2 s after its attack"""
    t = source.read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"(?:amp|pitch|offset|delay|fil)_random=\S+|ampeg_(?:release|attack)=\S+", "", t)
    t = t.replace("<region>", "<region>\noffset=9600 ampeg_attack=0.045 ampeg_release=0.15\n")
    f.write_text(t, encoding="utf-8")


def home():
    """Where the sounds are, outside git: `python -m bt.fetch` brings them"""
    root = Path(__file__).resolve().parent.parent / "samples" / "orchestra"
    if not root.exists():
        raise SystemExit("The sounds of the orchestra are not there:  python -m bt.fetch")
    for f, source in RUN_OF.items():
        if not (root / (V + f)).exists() and (root / (V + source)).exists():
            cut(root / (V + source), root / (V + f))
    return root
