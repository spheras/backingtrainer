"""Makes a library of pieces for Tutti Academy. This single file is all you need, with Python 3.10 or later: nothing else to install.

    python library.py new my-library     starts a folder with everything explained inside
    python library.py build              turns your scores into the folder `site`, ready to publish
    python library.py try                lends it to the app on this computer, to test it before publishing
    python library.py check ADDRESS      looks at it once published, as the app will (or at a folder)

Without anything after the name (or with a double click) it starts a library, or builds the one it is in.
The guide, step by step: docs/make-a-library.md in https://github.com/tutti-academy/tutti-academy.github.io"""

import concurrent.futures
import copy
import datetime
import difflib
import hashlib
import html
import http.server
import io
import json
import os
import re
import secrets
import shutil
import sys
import unicodedata
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from fractions import Fraction as F
from pathlib import Path

APP = "https://tutti-academy.github.io/"
OURS = {
    "btmusicbooks": "tutti-academy/tutti-flute",
    "tuttirecorde": "tutti-academy/tutti-recorder",
    "tuttimelodic": "tutti-academy/tutti-melodica",
}  # ids that may get copied with our examples, and where each one is right
SCHEMA = 1  # goes up only when the apps already out there could not read what is new

# ── The format ──────────────────────────────────────────────────────────────────────────────────
# What the app takes, as JSON Schema (draft 7). The app reads these same rules from app/src/core/schemas,
# written by `python -m bt.library schemas`; a test sees that they are the same.

MB = 1_000_000
SIZES = {
    "piece.json": MB,
    "score.musicxml": 3 * MB,
    "score2.musicxml": 3 * MB,
    "backing.mp3": 20 * MB,
    "guide.mp3": 20 * MB,
    "sample.mp3": MB,
}
HEAD, LIST, WORDS = 64_000, 4 * MB, 2 * MB  # library.json, index.json and each list of texts
TUTOR, PICTURE, SOUND = (
    4 * MB,
    MB // 4,
    MB,
)  # each file of a teacher: the JSON ones, each drawing, and the notes of the voice or the model of the instrument
TRIANGLES = 80_000  # of the model of an instrument
WIDEST = 1600  # pixels of a drawing: once decoded, it takes four bytes for each one
LONGEST = 1200  # seconds: half an hour of music, once decoded, does not fit in a phone
RUNGS = {"rhythm": 15, "reading": 13}  # steps of the training of the app (app/src/core/ladder.ts)
FORMS = ["two voices", "canon", "fugue", "counterpoint"]  # how the voices of a piece go together
MOODS = ["fireflies", "stars", "snow", "petals", "bubbles", "confetti", "sparks", "none"]
FINGERS = ("thumb", "index", "middle", "ring", "little")
PART, PIC = "^[a-z0-9][a-z0-9-]{0,15}$", "^lesson-[a-z0-9-]{1,23}$"
# “G4 A4:0.5 r:0.5 | F#4:3~ | F#4”: notes and rests with their quarters, tied to the next one, and the bars; “:0.5t”, one of a triplet
# and, round a note, “(” and “)” for a slur, and in brackets what is written on it: “[f,staccato]” (docs/design/lessons.md has them all)
ROUND = "|".join(
    (
        "staccato|accent|marcato|tenuto|fermata|breath|trill|mordent|lower|turn|up|down|court|bpm|<|>|=",
        "pp|p|mp|mf|f|ff|fp|sfz|open|back|1st|2nd|double|end|segno|coda|tocoda|fine|dc|ds",
        r"key-?[0-7]|\d{1,2}/\d{1,2}|w=[A-Za-zà-ÿ0-9._-]{1,24}|(?:acci|appo)=[A-G](?:#|b)?[1-7]",
    )
)
SIGNS = (
    r"(?:r|[A-G](?:##?|bb?)?[1-7])(?::(?:0\.25|0\.375|0\.5|0\.75|1|1\.5|2|3|4|6)|:(?:0\.25|0\.5|1)t)?~?"
    rf"[()]{{0,2}}(?:\[(?:{ROUND})(?:,(?:{ROUND})){{0,5}}\])?"
)
MUSIC = f"^{SIGNS}(?: (?:\\| )?{SIGNS}){{0,63}}$"
PAGE = f"^{SIGNS}(?: (?:\\| )?{SIGNS}){{0,399}}$"  # a whole one
NAME, LICENCE = "^[a-z0-9][a-z0-9-]{0,63}$", "^[A-Za-z0-9][A-Za-z0-9.+-]{1,39}$"


def text(most, least=0):
    return {"type": "string", "maxLength": most} | ({"minLength": least} if least else {})


def like(pattern):
    return {"type": "string", "pattern": pattern}


def number(a, b, kind="number"):
    return {"type": kind, "minimum": a, "maximum": b}


def many(item, most, least=0):
    return {"type": "array", "items": item, "maxItems": most} | ({"minItems": least} if least else {})


def record(must, **fields):
    return {"type": "object", "required": must.split(), "properties": fields}


def table(value):
    return {"type": "object", "propertyNames": like(NAME), "additionalProperties": value}


def of(**fields):
    """What may be there, and nothing of it has to"""
    return {"type": "object", "properties": fields}


def when(what, most=400):
    """The sentences for an occasion: one is chosen each day"""
    return many(text(most, 1), 12, 1) | {"description": what}


YES = {"type": "boolean"}
PITCH, QUARTER = number(0, 127, "integer"), number(0, 20000)
NOTE = {"type": "array", "items": [QUARTER, number(0, 2000), PITCH, number(0, 4)], "minItems": 3}
NOTE["additionalItems"] = False
NOTES = many(NOTE, 30000)
PARTS = ("sound", "technique", "recall", "study", "work", "friend")  # of a class
SAID = {"title": text(120, 1), "subtitle": text(160), "about": text(1500)}
BOOK = re.compile(r"lessons-\d+\.json")  # pages of a teacher that `build` has put apart
FILE = r"^[a-z][a-z0-9-]{0,30}\.(json|webp|mp3|glb)$"
HAND = many(
    like("^([a-z0-9][a-z0-9-]{0,15})?$"), 5, 5
)  # where each finger rests, from the thumb; "" is nowhere
GRIP = of(**{f: many(number(0, 2000), 2, 2) for f in FINGERS})
HANDS = of(left=HAND, right=HAND)
QUESTION = dict(
    ask=text(240, 1),
    say=many(text(120, 1), 5, 2),  # the answers, the right one first
    why=text(300, 1),  # for whoever got it wrong
    picture=like(PIC),
    music=like(MUSIC),
    key=number(-7, 7, "integer"),  # sharps, or flats if negative
    clef={
        "enum": ["G", "F", "C", "G8"]
    },  # treble, bass, alto, and treble an octave higher; the first, if it is not said
    meter=many(number(1, 16, "integer"), 2, 2),
    hear=YES,  # the music is heard, and not seen
    bpm=number(30, 240),
)
WRITTEN = {k: QUESTION[k] for k in ("music", "key", "clef", "meter", "bpm")} | {
    "groups": many(number(0.25, 4), 8, 1)  # quarters that the beams join, if it is not a beat
}
DOING = dict(  # what is done in a page of a lesson: one of these, or nothing (docs/make-a-teacher.md)
    show=of(press=many(like(PART), 20), half=many(like(PART), 6), off=YES),
    finger=record("hand ask", hand={"enum": ["left", "right"]}, ask=many(number(1, 5, "integer"), 12, 1)),
    find=of(
        notes=many(PITCH, 16, 1),
        parts=many(like(PART), 16, 1),  # what is not a note
        any=YES,  # all of them, in any order
        hidden=YES,  # the next one is not lit
        names=many(like("^[A-G](##|bb|#|b)?$"), 16, 1),  # how each of the notes is said
        secret=YES,  # which ones they are is not said: it is what is asked
    ),
    tune=record(
        "music",
        **WRITTEN,
        words=many(text(12), 64, 1),  # a syllable or the number of a finger for each note
        ways=many({"enum": ["listen", "touch", "play"]}, 3, 1),
        exact=YES,  # in its octave
        unheard=YES,  # at first sight: it can only be heard once it has been played
        copy=YES,  # by ear: it is seen once it has been played
    ),
    blow=record(
        "seconds",
        seconds=number(1, 20),
        times=number(1, 6, "integer"),
        note=PITCH,
        exact=YES,  # in its octave
        air=YES,  # without the instrument: the microphone has nothing to hear
        shape={"enum": ["even", "grow", "fade", "swell"]},  # its loudness is drawn, over this one
        tuned=YES,  # with `note`: whether it is high or low is drawn
    ),
    clap=record(
        "music",
        **WRITTEN,
        words=many(text(12), 64, 1),  # “ti”, “ka”: what is said on each note
        hush=many(number(0, 64), 2, 2),  # the metronome is not heard from here to here, in quarters
        hold=YES,  # each note is held for as long as it lasts: only where that is what is taught
    ),
    both=record("music", **WRITTEN),  # the beat with one hand, and this rhythm with the other
    spot=record(  # the bar that is not as it sounds, or that is badly written, is touched
        "of",
        ask=text(160, 1),
        of=many(
            record(
                "music why",
                **WRITTEN,
                heard=like(MUSIC),  # what sounds, that is not what is written
                bars=many(number(1, 16, "integer"), 4, 1),  # without it: which bars are badly written, from 1
                why=text(300, 1),
            ),
            8,
            1,
        ),
    ),
    lines=record("music meter", **WRITTEN),  # its bar lines have to be put
    ask=record("ask say", **QUESTION),
    order=many(record("says", says=text(80, 1), picture=like(PIC)), 6, 2),  # as it should be
    check=many(text(120, 1), 6, 1),
    staff=record("music", **WRITTEN, names=YES),
    place=of(
        notes=many(PITCH, 8, 1),
        on={"enum": ["staff", "keys"]},
        names=many(like("^[A-G](#|b)?[4-5]$"), 8, 2),  # with their signs, and all of them on one stave
        key=number(-7, 7, "integer"),
        secret=YES,  # which ones they are is not said: it is what is asked
        exact=YES,  # in its octave
    ),
    drill=record(
        "subject grade",
        subject={"enum": ["reading", "rhythm", "theory", "positions"]},
        grade=number(1, 5, "integer"),
        long=number(1, 10, "integer"),
        only=many(like(NAME), 6, 1),  # these kinds of question (`by`, in app/src/core/exam)
        notes=many(like("^[A-G][2-7]$"), 2, 2),  # for reading: from this note to that one, at least five
    ),
    tell=record(  # music on the wall, that is explained without hurry: it stays there, and what is spoken of lights up
        "music beats",
        **WRITTEN,
        by=text(80, 1),  # what it is, and whose
        hear=YES,  # with the first sentence, that of the page
        beats=many(
            record(
                "says",
                says=text(300, 1),
                notes=many(number(0, 399, "integer"), 64, 1),  # the ones that light up, from 0
                sign={"enum": ["clef", "key", "meter"]},
                hear=YES,
            ),
            12,
            1,
        ),
        count=YES,  # with the lights of its bar, and the metronome
    ),
    mend=record(  # the notes with a sharp or a flat are looked for. Without `key`, it sounds wrong until they are found
        "music",
        **WRITTEN,
        gather=number(-7, 7, "integer"),  # and then all their signs go into this signature
    ),
    score=record(  # a whole page: its rhythm on a drum, and its notes by their names or on the drawn instrument
        "",
        **WRITTEN | {"music": like(PAGE)},
        rung=like(
            r"^(rhythm|reading)\.\d{1,2}$"
        ),  # instead of music: one that the app writes, another each time, of this step of the training
        bars=number(2, 16, "integer"),
        title=text(80, 1),
        by=text(80, 1),
        ways=many({"enum": ["drum", "names", "keys"]}, 3, 1),
        alone=YES,  # nothing is lit when it goes wrong
    ),
    work=record(  # a work of the catalogue of the app, as it is recorded, with the lights of its bar
        "id meter",
        **WRITTEN,  # the notes its tune begins with
        id=like(NAME),
        tap=YES,  # its beats are tapped on a drum
    ),
    versus=many(  # two things nearly the same, one under the other
        record("name says music meter", **WRITTEN, name=text(30, 1), says=text(300, 1)), 3, 2
    ),
    sort=record(  # the same question about several things, one after another
        "ask say of",
        ask=text(160, 1),
        say=many(text(60, 1), 4, 2),
        of=many(
            record(
                "is why",
                **WRITTEN,
                work=like(NAME),
                hear=YES,  # it is not seen until it is answered
                why=text(300, 1),
                **{"is": number(0, 3, "integer")},  # which of the answers
            ),
            12,
            2,
        ),
    ),
    write=record(  # bars to be written by the student
        "meter bars figures",
        meter=many(number(1, 16, "integer"), 2, 2),
        bars=number(1, 8, "integer"),
        figures=many(
            number(-4, 6), 10, 1
        ),  # in quarters; a rest, if negative; 0.3333, the quaver of a triplet
        given=many(number(-4, 6), 32, 1),  # those that are there from the beginning
        like=like(MUSIC),  # a dictation: this is heard, and has to be written
        notes=many(like("^[A-G](#|b)?[2-7]$"), 10, 2),  # for a tune, from the lowest one
        key=number(-7, 7, "integer"),
        clef={"enum": ["G", "F", "C", "G8"]},
        bpm=number(30, 240),
        across=YES,  # a note may go over a beat
    ),
    practise=of(  # practice made while it goes, for as long as somebody needs it, on a ribbon that goes by
        step=number(
            1, 15, "integer"
        ),  # what is new in this step of the training of rhythm, among what was before
        figures=many(many(number(-4, 4), 8, 1), 6, 1),  # or these: what goes in a beat or two, in quarters
        known=many(many(number(-4, 4), 8, 1), 8, 1),  # what goes with them
        notes=many(like("^[A-G](#|b)?[2-7]$"), 12, 2),  # with these notes, as they are read, home first
        fresh=many(like("^[A-G](#|b)?[2-7]$"), 6, 1),  # those of them that have to come often
        music=like(MUSIC),  # or this music, by pairs of bars, instead of making it
        on={"enum": ["drum", "names", "keys", "play"]},  # on a drum; or the notes: said, touched or played
        whose={
            "enum": ["new", "known", "hard"]
        },  # made for whoever is there: their last notes, all that they know, or those of the place that resists; on the drum, their step
        goal=number(2, 32, "integer"),  # bars that have to come out: 8, if it is not said
        meter=many(number(1, 16, "integer"), 2, 2),
        key=number(-7, 7, "integer"),
        bpm=number(30, 160),  # beats a minute
    ),
    recap=many(  # what was learnt; `back`, the page (`id`) where it is explained
        record("ask say", **QUESTION, back=like(NAME)), 10, 2
    ),
)
THEIRS = r"^[a-z2-7]{12}:[a-z0-9][a-z0-9-]{0,63}$"  # a work of another library
ID = r"^([a-z2-7]{12}:)?[A-Za-z0-9][A-Za-z0-9.-]{0,79}$"  # greensleeves, a7m2q3xw4t3a:minuet, x.scale.G.major.1.legato
THEORY = {  # the topics of the class of theory of the app, by courses: what a unit may ask to know before (`needs`). `bt/academy.py` checks it
    1: (
        "pulse high-and-low long-and-short the-stave bars-and-meters up-to-d down-to-c review-1-1 "
        "dot-and-tie bars-of-four whole-stave clefs single-quaver first-signs review-1-2 home c-major "
        "leaps dotted-crotchet speed-and-force upbeat the-road first-tunes"
    ).split(),
    2: (
        "again-2 semiquavers major-scales key-signature sharps-and-flats small-intervals "
        "semiquaver-cells review-2-1 compound-time ledger-lines ways-to-begin syncopation minor-keys signatures "
        "review-2-2 triplets dotted-quavers degrees answers more-signs reading-in-a-key"
    ).split(),
    3: (
        "again-3 semiquaver-rests three-signs interval-quality quaver-beat review-3-1 more-compound "
        "minor-scales triads duplets review-3-2 cut-time phrases octave-higher minor-tunes own-tune "
        "whole-page-3"
    ).split(),
    4: (
        "again-4 circle-of-fifths small-values all-intervals review-4-1 inversions cadences ornaments "
        "changing-meter review-4-2 transposing modulation articulation sixteen-bars whole-page-4"
    ).split(),
    5: (
        "again-5 irregular-meters double-accidentals modes review-5-1 other-scales seventh-chords "
        "far-and-back two-rhythms imitation review-5-2 forms sonata styles own-piece the-whole-score"
    ).split(),
}
PAGES = 30  # of a lesson, at the most
TIME = {
    "enum": ["class", "practice", "homework", "review"]
}  # what a lesson is for; a class, if it does not say it
COURSE_OF = {k: g for g, l in THEORY.items() for k in l}

SIDES = (
    "high low keys fingers rhythm leaps stamina".split()
)  # of playing, as the app measures them: core/skills.ts

PAGE = many(
    record(
        "says",
        says=text(300, 1),
        id=like(NAME),  # for whoever comes back to it (`recap`)
        part=text(60, 1),  # a new part of the lesson begins here
        picture=like(PIC),
        hands=HANDS,
        help=many(  # what may go wrong, as the student would say it, and what is to be done
            record("if do", **{"if": text(60, 1), "do": text(300, 1)}), 4, 1
        ),
        **DOING,
    ),
    PAGES,
)

SCHEMAS = {
    "library": record(
        "format schema id name by contact languages licence revision pieces",
        format={"enum": ["tutti-library"]},
        schema=number(1, 1000, "integer"),
        id=like("^([a-z2-7]{12}|tutti)$"),
        name=text(60, 1),
        about=text(400),
        by=text(80, 1),
        contact=like(r"^(https://[^\s]{4,200}|[^\s@:/?&]{1,64}@[^\s@:/?&]{3,120})$"),
        languages=many(like("^[a-z]{2,3}$"), 20, 1),
        instruments=many(text(40, 1), 40),
        licence=like(LICENCE),
        updated=like("^[0-9]{4}-[0-9]{2}-[0-9]{2}$"),
        revision=like("^[A-Za-z0-9]{1,64}$"),
        pieces=number(0, 3000, "integer"),
        moved=like(r"^https://[^\s]{4,280}$"),
        teacher=record(  # who teaches with it, if somebody does: the folder `teacher`
            "name revision files",
            name=text(40, 1),
            revision=like("^[A-Za-z0-9]{1,64}$"),
            files={
                "type": "object",
                "propertyNames": like(FILE),
                "additionalProperties": number(1, 4 * MB, "integer"),
            },
        ),
    ),
    "card": record(
        "id title subtitle composer level duration bpm palette instrument range contour size rev",
        id=like(NAME),
        title=SAID["title"],
        subtitle=SAID["subtitle"],
        composer=text(100),
        collection=text(60),
        forms=many({"enum": FORMS}, len(FORMS)),
        kids=YES,
        level=number(1, 5, "integer"),
        duration=number(1, LONGEST),
        bpm=number(10, 600),
        beat=number(0.25, 8),
        keyName=like("^([A-G][♭♯]? (major|minor))?$"),
        palette=many(like("^#[0-9a-fA-F]{6}$"), 3, 3),
        ambience={"enum": MOODS},
        instrument=like("^[A-Z][A-Za-z ♭♯'-]{1,39}$"),
        range=many(PITCH, 2, 2),
        voices=many(many(PITCH, 2, 2), 2, 2),  # of a duet, the range of each voice
        contour=many(PITCH, 64),
        size=number(0, 60 * MB, "integer"),
        rev=like("^[A-Za-z0-9]{1,40}$"),
        words=like("^[A-Za-z0-9]{1,40}$"),
        alone=YES,
        duo=YES,
        files={"type": "object", "properties": {k: number(1, v, "integer") for k, v in SIZES.items()}},
        traits=record(  # what the score asks for, if a program has measured it (app/src/core/skills.ts)
            "hi lo sig foreign nps kinds sync leap span notes points",
            hi=PITCH,
            lo=PITCH,
            sig=number(0, 7),
            foreign=number(0, 1),
            nps=number(0, 60),
            kinds=number(0, 1000),
            sync=number(0, 1),
            leap=number(0, 1),
            span=number(0, LONGEST),
            notes=number(0, 30000),
            points=number(0, 100),
            # the rung of the training where one can read it (app/src/core/ladder.ts)
            rhythm=number(1, 40, "integer"),
            reading=number(1, 40, "integer"),
        ),
    ),
    "piece": record(
        "meter beat bars end map solo rights",
        meter=many(number(1, 64, "integer"), 2, 2),
        beat=number(0.25, 8),
        swing=YES,
        bars=number(1, 3000, "integer"),
        end=number(0.25, 20000),
        map=record(
            "q t", q=many(QUARTER, 80000, 2), t=many(number(0, LONGEST), 80000, 2)
        ),  # quarters, and the second at which each one sounds
        solo=NOTES,
        second=NOTES,
        played=many(NOTES, 2),
        band=many(
            {
                "type": "array",
                "items": [text(20), QUARTER, number(0, 2000), PITCH],
                "minItems": 4,
                "additionalItems": False,
            },
            30000,
        ),
        parts=many(text(40, 1), 40),
        fire=many(QUARTER, 200),
        reasons=many(text(120, 1), 6),
        about=text(1500),
        rights=text(1000, 1),
        credits=text(1000),
        licence=like(LICENCE),
        source=like(r"^https://[^\s]{4,280}$"),
    ),
    "texts": table({"type": "object", "properties": SAID}),
    # ── A teacher (docs/make-a-teacher.md). All of it is data: the app knows how to do things, and the teacher says which, when and how much.
    "teacher": record(
        "name says instrument course",
        name=text(40, 1),
        says=text(160, 1),
        credits=text(1000, 1),  # what is by others in this folder, and its licence
        voice=of(who={"enum": ["woman", "man"]}, pitch=number(0.5, 2), rate=number(0.6, 1.5)),
        instrument=record(
            "id name title low high",
            id=like(NAME),
            name=like("^[A-Z][A-Za-z ♭♯'-]{1,39}$"),  # as in the pieces: Flute
            title=text(40, 1),  # as it is chosen: Transverse flute
            transpose=number(-36, 36, "integer"),  # semitones from what sounds to what is written
            low=PITCH,  # what a student reaches without trouble, as it sounds
            high=PITCH,
            fingerings=many(
                record("notes names", notes=many(PITCH, 20, 1), names=many(text(30, 1), 6, 2)), 60
            ),
            board=record(  # the drawing of the instrument on which the fingers are shown
                "size parts",
                size=many(number(10, 2000), 2, 2),
                parts=many(
                    record(
                        "id at look",
                        id=like(PART),
                        at=many(number(-200, 2200), 4, 4),  # left, top, width and height
                        look={"enum": ["body", "hole", "key", "white", "black"]},
                        round=number(0, 1),  # 0, square corners; 1, a circle
                        hand={"enum": ["left", "right"]},
                        finger={"enum": list(FINGERS)},
                        says=text(40, 1),  # how it is called, if it is worth saying: the G sharp key
                    ),
                    120,
                    1,
                ),
            ),
            numbers=of(  # what is written on each finger, from the thumb, if it is not 1 to 5
                left=many(text(3), 5, 5), right=many(text(3), 5, 5)
            ),
            grip=record(  # real hands holding it, and where the tip of each finger is
                "picture size tips",
                picture=like(PIC),
                size=many(number(10, 2000), 2, 2),  # that of the picture, in which the rest is said
                view=many(number(0, 2000), 4, 4),  # what is seen of it: left, top, width and height
                tips=of(left=GRIP, right=GRIP),
                behind=many({"enum": ["left", "right"]}, 2),  # hands whose thumb is not seen
            ),
            kinds=many(record("name tell", name=text(30, 1), tell=text(300, 1)), 4, 2),
            positions=many(
                record(
                    "notes press",
                    notes=many(PITCH, 20, 1),
                    press=many(like(PART), 20),
                    half=many(like(PART), 6),  # pressed or covered only in part
                    name=text(30, 1),  # if the note has several
                    kind=text(30, 1),  # one of `kinds`, if it is only of that one
                    says=text(240, 1),
                ),
                300,
            ),
            tones=many(  # the notes in voice.mp3, with which the guide plays
                record(
                    "midi at loop atk",
                    midi=number(0, 127),
                    at=number(0, 60),
                    loop=many(number(0, 30), 2, 2),
                    atk=number(0, 2),
                ),
                40,
                1,
            ),
            line=record(  # the notes in line.mp3, with which it phrases
                "tones vibrato",
                tones=many(
                    record(
                        "midi at cycle cycles",
                        midi=number(0, 127),
                        at=number(0, 60),
                        cycle=number(4, 4000, "integer"),
                        cycles=number(1, 100000, "integer"),
                        first=number(0, 4),  # how strong its fundamental is, if it is not 1
                    ),
                    40,
                    1,
                ),
                vibrato=many(number(-10, 10), 2000),
            ),
        ),
        places={  # left, top and width of each drawing over the one it goes on, in hundredths
            "type": "object",
            "propertyNames": like(r"^[a-z][a-z0-9-]{0,30}(\.head)?$"),
            "additionalProperties": many(number(-100, 200), 3, 3),
        },
        plan=record(  # how this teacher gives a class: docs/design/teaching.md
            "strands",
            strands=many(  # its parts, in their order, before the study and the work
                record(
                    "id title why",
                    id=like(NAME),
                    title=text(30, 1),
                    why=text(240, 1),  # what it is for: it is said before beginning
                    share=number(0.2, 6),  # of the time: a scale is 1.4, and the work 3.6
                    room=number(0, 60),  # from how many minutes on there is room for it
                ),
                12,
                1,
            ),
            week=many(
                many(like(NAME), 8, 1), 7, 1
            ),  # the strands of the first class of the week, of the second…
        ),
        growth=many(  # what goes on beside the course, for years: docs/design/growth.md
            record(
                "id strand title why steps",
                id=like(NAME),
                strand=like(NAME),  # the one of `plan` that it hangs from
                title=text(40, 1),
                why=text(240, 1),
                sides=many({"enum": SIDES}, 7, 1),  # what it makes better, of what the app can measure
                steps=many(
                    record(
                        "id title aim sign from practice",
                        id=like(NAME),
                        title=text(80, 1),
                        aim=text(240, 1),  # what one will be able to do
                        sign=text(240, 1),  # how one knows that it is there, alone and at home
                        **{"from": like(NAME)},  # the unit that teaches its notes
                        practice=many(like(ID), 12, 1),
                    ),
                    20,
                    1,
                ),
            ),
            16,
            1,
        ),
        course=many(
            record(
                "id level title aim sound technique studies works",
                id=like(NAME),
                level=number(1, 5, "integer"),
                title=text(80, 1),
                aim=text(240, 1),
                listen=text(240),
                sound=many(like(ID), 6),
                technique=many(like(ID), 8),
                studies=many(like(ID), 10),
                works=many(like(ID), 12),
                duet=like(ID),
                lessons=many(like(NAME), 12),
                needs=many({"enum": [*COURSE_OF]}, 8),
                practice={  # the exercises of each strand of `plan`, in the place of `sound` and `technique`
                    "type": "object",
                    "propertyNames": like(NAME),
                    "additionalProperties": many(like(ID), 12, 1),
                },
                week=many(many(like(NAME), 8, 1), 7, 1),  # its own, if it is not that of `plan`
                weeks=number(1, 12, "integer"),  # how many it usually takes
                tempo=number(30, 160),  # how fast its exercises are begun, in crotchets a minute
                trial=many(  # the exam of playing that closes a year: what may come, and what it is worth
                    record(
                        "title says of marks",
                        title=text(40, 1),
                        says=text(240, 1),
                        of=many(like(ID), 40, 1),
                        draw=number(1, 6, "integer"),  # how many of them
                        marks=number(1, 100, "integer"),
                        once={"enum": [True]},  # at sight: only the first time counts
                    ),
                    10,
                    2,
                ),
            ),
            200,
        ),
        lessons=many(  # about the instrument itself: how to hold it, how each note is made
            record(
                "id title",
                id=like(NAME),
                title=text(80, 1),
                **{"is": TIME},
                needs=many({"enum": [*COURSE_OF]}, 6, 1),  # the theory that it takes for granted
                steps=PAGE,
                pages=number(
                    1, 40, "integer"
                ),  # they are in lessons-<this number>.json: `build` parts a course so
                hands=HANDS,  # where the fingers rest in this lesson, if the instrument does not say it
                notes=many(PITCH, 12, 1),  # the ones that are learnt in it
                game=record(  # played by ear with the teacher at the end
                    "is",
                    notes=many(
                        PITCH, 8, 2
                    ),  # only with these ones, home first; without them, those that are known
                    **{"is": {"enum": ["echo", "answer"]}},
                ),
            ),
            600,
        ),
        exams=many(  # a bank of questions about anything: some are drawn each time
            record(
                "id title says questions",
                id=like(NAME),  # for ever: the results of people hang from it
                title=text(80, 1),
                says=text(240, 1),
                level=number(1, 5, "integer"),
                long=number(5, 30, "integer"),  # how many are asked: ten, if it does not say
                questions=many(
                    record("ask say", **QUESTION),
                    300,
                    5,
                ),
            ),
            40,
        ),
        path=of(  # the way through the exercises, for whoever goes on their own
            stages=many(number(0, 500, "integer"), 5, 5),  # how many there are of each level
            steps=many(record("id title purpose", id=like(ID), title=text(80, 1), purpose=text(240, 1)), 500),
        ),
        notes={"type": "object", "propertyNames": like(ID), "additionalProperties": text(400, 1)},
        words=of(
            introduce=when(
                "Offering to teach somebody who already uses the app. {0}: the student, {1}: the teacher"
            ),
            level=when(
                "The first day, asking how far the student has got. {0}: the student, {1}: the teacher"
            ),
            ear=when("Asking whether the microphone may be used"),
            begin=when("The end of the first day, before the first class. {0}: minutes of each class"),
            first=when("On opening the class, before anything has been played"),
            empty=when("There is no music to make a class with"),
            over=when("The class of today is finished"),
            rest=when("After it: there is nothing left to do (and `until` is said next)"),
            tasks=when("After it: there is homework (and `until` is said next)"),
            one=when("Only one thing is left of the class"),
            left=when("Several things are left. {0}: how many"),
            now=when("What comes now. {0}: the title"),
            handed=when("The homework of the other day is done"),
            owed=when("The homework of the other day is not done"),
            then=when("After that one: the class comes next"),
            lesson=when("There is a lesson about the instrument to begin with. {0}: its title"),
            unit=when("A unit begins; its aim is said after it. {0}: the title"),
            last=when("What was played last. {0}: the title"),
            back=when("Greeting somebody who has not played for two weeks"),
            calm=when("After that one: how to begin"),
            week=when("The first class of a week. {0}: the work it is for"),
            weekOn=when("Another class of the same week. {0}: the work"),
            weekWhole=when("The last class of the week: the student plays the work for you. {0}: the work"),
            weekPart=when("Which part of the work is read today. {0}: “the first half”, or “bars 1–16”"),
            lead=when("The end of the greeting: you say what comes after each thing"),
            moved=when("The class of another day, which could not be, is today"),
            dayOff=when("There is no class today. {0}: the day of the next one, like this: Thursday"),
            until=when("After that: see you on the day of the next class. {0}: the day, like this: Thursday"),
            weekOver=when("There are no more classes this week"),
            meanwhile=when("After one of those two: the homework can be done"),
            end=when("The course is over, and the works are chosen from the whole library"),
            sound=when("Before the first exercise of sound of the class"),
            technique=when("Before the first exercise of technique"),
            recall=when("Before a passage that resisted, some other day and in another work"),
            study=when("Before the study"),
            work=when("Before the work"),
            friend=when("Before the piece that is already known"),
            bar=when("One bar went wrong last time. {0}: the bar"),
            bars=when("Some bars went wrong last time. {0} and {1}: the first and the last"),
            signs=when("What to look at in the score: the key signature. {0}: its sharps or flats"),
            top=when("What to look at: the highest note. {0}: the note, {1}: the bar"),
            low=when("What to look at: the lowest note. {0}: the note, {1}: the bar"),
            breath=when(
                "What to look at: a long stretch without rests. {0}: seconds, {1}: the bar where it begins"
            ),
            fast=when("What to look at: the fastest passage. {0}: the bar"),
            good=when("It came out clean, and the class goes on"),
            on=when("After that one: to the next thing"),
            enough=when("It has not come out, and it is time to go on"),
            given=when("After that one: it will be homework"),
            only=when("Repeat a single bar. {0}: the bar, {1}: the speed in hundredths"),
            some=when("Repeat some bars. {0} and {1}: the first and the last, {2}: the speed"),
            faster=when("Clean: once more, faster. {0}: the speed"),
            same=when("Nearly: once more at the same speed"),
            slower=when("Lost: once more, slower. {0}: the speed"),
            neat=when("An exercise came out clean"),
            again=when("An exercise did not come out"),
            learnt=when("The work is learnt"),
            clean=when("Clean, but not yet at full speed"),
            quick=when("Clean and at full speed"),
            slips=when("Nearly, with the slips shown on the page"),
            nearly=when("Nearly, and nobody was listening"),
            lost=when("The student got lost"),
            whole=when("A passage has been repeated: now, all of it"),
            stopped=when("The student stopped in the middle, and nothing went wrong"),
            heard=when("The student is listening to what they played"),
            placeAgain=when(
                "Going back to a place that resisted. {0}: which one, like this: “Title”, bars 3–5"
            ),
            placeCheck=when(
                "Going back to a place that was settled, to see whether it stays. {0}: which one"
            ),
            placeStuck=when("Before a work with a place that resists. {0}: its bars, {1}: how many days"),
            placeOut=when("A place that resisted has come out today. {0}: its bars"),
            placeOver=when("A place that resisted has come out for two days in a row. {0}: which one"),
            placeStill=when("A place that resisted still does. {0}: its bars"),
            topicOver=when("Something that was hard is not any more. {0}: what, like this: the high notes"),
            topicBetter=when("Something hard is getting better. {0}: what"),
            topicStuck=when("What costs the student most these days. {0}: what"),
            kidHello=when("The first class of a child. {0}: their name, {1}: yours"),
            kidLesson=when("A child is going to be shown something. {0}: the title of the lesson"),
            kidNotes=when("A child is going to learn some notes. {0}: which ones"),
            kidSong=when("A song for a child. {0}: its title"),
            kidFriend=when("A song that the child has played before. {0}: its title"),
            kidQuiz=when("The child is going to be asked for the notes they know, as a game"),
            kidGame=when("The child is going to play a game"),
            kidReady=when("The child is before the score, and has not begun"),
            kidStopped=when("The child has stopped in the middle of a song"),
            kidBravo=when("A song, or a game, came out perfect"),
            kidGreat=when("A song came out well"),
            kidWell=when("A song was played to the end"),
            kidOver=when("The class of a child is over, and they get a sticker"),
        ),
        rules=of(
            share=of(**{k: number(0, 10) for k in PARTS}),  # how the time is shared out
            room=of(
                **{k: number(0, 120) for k in PARTS}
            ),  # from how many minutes on there is room for each thing
            clean=number(0.5, 1),  # the speed at which a clean work is learnt, and a clean study
            cleanStudy=number(0.5, 1),
            enough=number(0.2, 1),  # share of its minutes after which a step is done
            times=number(1, 10, "integer"),  # nobody plays the same thing more often than this in a class
            slowest=number(0.3, 1),
            tasks=number(0, 5, "integer"),  # homework at the most
            handed=number(10, 1800),  # seconds on it that make it done
        ),
    ),
    "speech": {  # the same in another language: what teacher.json says -> how it is said
        "type": "object",
        "propertyNames": text(500, 1),
        "additionalProperties": text(700, 1),
    },
}
SCHEMAS["lessons"] = (
    record(  # the pages of some lessons of a teacher, and how they are said in other languages
        "lessons",
        lessons=table(PAGE),
        speech={
            "type": "object",
            "propertyNames": like("^[a-z]{2,3}$"),
            "additionalProperties": SCHEMAS["speech"],
        },
    )
)
SCHEMAS["index"] = record(
    "pieces",
    pieces=many(SCHEMAS["card"], 3000),
    works=table(SAID["about"]),
    withdrawn=many(like(NAME), 3000),
    also=many(like(THEIRS), 3000),
)
KINDS = {"object": dict, "array": list, "string": str, "boolean": bool}


def wrong(x, s, at=""):
    """What there is in `x` that the schema `s` does not let through; None if it is all right"""
    if "enum" in s:
        return None if x in s["enum"] else f"{at}: {show(x)} is not one of {', '.join(map(str, s['enum']))}"
    kind = s["type"]
    if kind in ("number", "integer"):
        if isinstance(x, bool) or not isinstance(x, (int, float)) or kind == "integer" and x != int(x):
            return f"{at}: a {'whole ' * (kind == 'integer')}number is expected, not {show(x)}"
        a, b = s["minimum"], s["maximum"]
        return None if a <= x <= b else f"{at}: {x:g} is not between {a:g} and {b:g}"
    if not isinstance(x, KINDS[kind]):
        return f"{at}: {show(x)} should be a {kind}"
    if kind == "string":
        if len(x) > s.get("maxLength", 9e9):
            return f"{at}: {len(x)} letters, and there is room for {s['maxLength']}"
        if len(x) < s.get("minLength", 0):
            return f"{at}: it is empty"
        if "pattern" in s and not re.fullmatch(s["pattern"][1:-1], x):
            return f"{at}: {show(x)} is not written as it should be"
    if kind == "array":
        if not s.get("minItems", 0) <= len(x) <= s.get("maxItems", 9e9):
            return f"{at}: it has {len(x)} things"
        row = s["items"]
        if isinstance(row, list) and len(x) > len(row):
            return f"{at}: it has {len(x)} things"
        for i, v in enumerate(x):
            if e := wrong(v, row[i] if isinstance(row, list) else row, f"{at}[{i}]"):
                return e
    if kind == "object":
        for k in s.get("required", ()):
            if k not in x:
                return f"{at}.{k}: it is missing"
        for k, v in x.items():
            if "propertyNames" in s and (e := wrong(k, s["propertyNames"], f"{at}.{k}")):
                return e
            r = s.get("properties", {}).get(k) or s.get("additionalProperties")
            if r and (e := wrong(v, r, f"{at}.{k}")):
                return e
    return None


def show(x):
    s = json.dumps(x, ensure_ascii=False)
    return s if len(s) < 60 else s[:57] + "…"


def sense(card, piece=None):
    """What no schema can say: that the numbers agree with each other"""
    if card["range"][0] > card["range"][1]:
        return "range: the lowest note is above the highest"
    if card.get("alone") and card.get("duo"):
        return "alone, duo: it cannot be both"
    f = card.get("files")
    if f is not None:
        for k in ["piece.json", "score.musicxml"] + ["score2.musicxml"] * bool(card.get("duo")):
            if k not in f:
                return f"files: {k} is missing"
        if "backing.mp3" not in f and not card.get("alone") and not card.get("duo"):
            return "files: backing.mp3 is missing"
    if piece is None:
        return None
    q, t = piece["map"]["q"], piece["map"]["t"]
    if len(q) != len(t):
        return "map: q and t are not equally long"
    for a in (q, t):
        if any(y <= x for x, y in zip(a, a[1:])):
            return "map: it does not move forwards"
    for k in ("solo", "second"):
        n = piece.get(k, [])
        if any(y[0] < x[0] for x, y in zip(n, n[1:])):
            return f"{k}: the notes are not in order"
    if card.get("duo") and not piece.get("second"):
        return "second: the other voice of the duet is missing"
    return None


# ── Sound ───────────────────────────────────────────────────────────────────────────────────────

RATES = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}
BITS = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320]
BITS2 = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160]


def frame(b, i):
    """(length in bytes, seconds) of the piece of mp3 that begins at `i`, or None if there is none"""
    if i + 4 > len(b) or b[i] != 0xFF or b[i + 1] & 0xE6 != 0xE2:
        return None  # only layer III
    v, rate, bits = b[i + 1] >> 3 & 3, b[i + 2] >> 2 & 3, b[i + 2] >> 4
    if v == 1 or rate == 3 or bits in (0, 15):
        return None
    hz = RATES[v][rate]
    size = (144 if v == 3 else 72) * (BITS if v == 3 else BITS2)[bits] * 1000 // hz + (b[i + 2] >> 1 & 1)
    return size, (1152 if v == 3 else 576) / hz


def mp3(b):
    """[(where it begins, seconds up to there)] and the seconds in all. Its frames are counted: what a file says of itself may be a lie"""
    i = n = 0
    while b[i : i + 3] == b"ID3" and len(b) > i + 10:
        i += 10 + sum((x & 127) << 7 * (3 - k) for k, x in enumerate(b[i + 6 : i + 10]))
    first, at, t = i, [], 0.0
    while i < len(b):
        f = frame(b, i)
        if f and (at or frame(b, i + f[0])):
            at.append((i, t))
            t += f[1]
            n += f[0]
            i += f[0]
        else:
            i += 1
            if not at and i - first > 5000:
                break
    if not at or n < 0.9 * (len(b) - first):
        raise Fault(
            "it is not an mp3 (changing the name of a file does not turn it into one: export it as mp3)"
        )
    return at, t


# ── The score ───────────────────────────────────────────────────────────────────────────────────


class Fault(Exception):
    """Something that whoever makes the library has to put right, in words they can use"""


TRANSPOSED = "it is written for a transposing instrument (B♭, E♭…), and the app needs the notes as they sound: it transposes by itself. In MuseScore, turn “Concert pitch” on and export again"
JUMP = re.compile(r"^\s*(D\.? ?[CS]\.?( |$)|da capo|dal segno|to coda|fine\b)", re.I)


def opened(data):
    """The MusicXML of a file, also of a compressed one"""
    if data[:2] == b"PK":
        z = zipfile.ZipFile(io.BytesIO(data))
        names = [n for n in z.namelist() if not n.startswith("META-INF") and n.endswith(("xml", ".XML"))]
        if not names or z.getinfo(names[0]).file_size > 60 * MB:
            raise Fault("there is no score inside")
        data = z.read(names[0])
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        raise Fault(f"it is not MusicXML ({e}). In your music program: Export, MusicXML") from None
    if root.tag != "score-partwise" or root.find("part/measure") is None:
        raise Fault("it is not a MusicXML score. In your music program: Export, MusicXML")
    return root


class Marks:
    """What a bar says about where to go next"""

    def __init__(self, m):
        def sound(k):
            return any(s.get(k) not in (None, "no") for s in m.iter("sound"))

        r = {x.get("direction"): x for x in m.iter("repeat")}
        self.begin = "forward" in r
        self.end = min(8, int(r["backward"].get("times") or 2)) if "backward" in r else 0
        self.dacapo, self.dalsegno = sound("dacapo"), sound("dalsegno")
        self.fine, self.tocoda = sound("fine"), sound("tocoda")
        self.segno = sound("segno") or m.find(".//segno") is not None
        self.coda = sound("coda") or m.find(".//coda") is not None and not self.tocoda
        self.opens = {x for e in m.iter("ending") if e.get("type") == "start" for x in number_list(e)}
        self.shuts = any(e.get("type") in ("stop", "discontinue") for e in m.iter("ending"))
        self.volta, self.last = set(), 0


def number_list(e):
    return [int(x) for x in re.findall(r"\d+", e.get("number") or "")] or [1]


def order(measures):
    """The bars as they are played: with the repeats, their endings, and the D.C. and D.S."""
    k = [Marks(m) for m in measures]
    now, group = set(), []
    for x in k:
        now = x.opens or now
        x.volta = now
        if now:
            group.append(x)
        elif group:
            group = []
        for g in group:
            g.last = max(g.last, *x.volta)
        if x.shuts:
            now = set()
    out, i, start, lap, jumped = [], 0, 0, 1, False
    while i < len(k):
        if len(out) > 3000:
            raise Fault("its repeats never end")
        x = k[i]
        if x.begin and i != start:
            start, lap = i, 1
        if x.volta and not (x.last in x.volta if jumped else lap in x.volta):
            i += 1
            continue
        out.append(i)
        if x.end and not jumped and lap < (x.last or x.end):
            lap += 1
            i = start
            continue
        if x.end or x.volta and (i + 1 == len(k) or not k[i + 1].volta):
            start, lap = i + 1, 1
        if jumped and x.fine:
            break
        if jumped and x.tocoda:
            i = next((j for j, y in enumerate(k) if y.coda and j > i), i + 1)
        elif (x.dacapo or x.dalsegno) and not jumped:
            jumped = True
            i = 0 if x.dacapo else next((j for j, y in enumerate(k) if y.segno), 0)
        else:
            i += 1
    return out


FORCE = ("divisions", "key", "time", "staves", "clef")  # in the order that MusicXML wants


def in_force(measures):
    """The key, the metre, the clefs… that each bar finds when it begins, and at the end what the last one leaves"""
    now, out = {}, []
    for m in measures:
        out.append(dict(now))
        for a in m.iter("attributes"):
            for e in a:
                if e.tag in FORCE:
                    now[e.tag, e.get("number")] = e
    return [*out, now]


def unroll(root):
    """Writes the repeats out: on the stand the score only moves forwards. -> whether there was anything to write"""
    parts = root.findall("part")
    path = order(parts[0].findall("measure"))
    if not any(root.iter("repeat")) and path == list(range(len(path))):
        return False
    for part in parts:
        ms = part.findall("measure")
        state = in_force(ms)
        for m in ms:
            part.remove(m)
        for n, i in enumerate(path):
            if i >= len(ms):
                raise Fault("its parts do not have the same number of bars")
            m = copy.deepcopy(ms[i])
            for e in m.iter():
                e.attrib.pop("id", None)
            if n and path[n - 1] != i - 1:
                own = {
                    (e.tag, e.get("number")) for a in m.findall("attributes")[:1] for e in a if a is head(m)
                }
                left = state[path[n - 1] + 1]
                back = [
                    e for k, e in state[i].items() if left.get(k) is not e and k not in own
                ]  # what was different here the first time
                if back:
                    a = ET.Element("attributes")
                    a.extend(sorted(map(copy.deepcopy, back), key=lambda e: FORCE.index(e.tag)))
                    m.insert(0, a)
            plain(m)
            part.append(m)
    return True


def head(m):
    return next((e for e in m if e.tag not in ("print", "barline")), None)


def plain(m):
    """Takes away the signs of the repeats that are already written out"""
    for b in m.findall("barline"):
        had = [e for e in b if e.tag in ("repeat", "ending")]
        for e in had:
            b.remove(e)
        if had:
            m.remove(b)
    for d in m.findall("direction"):
        said = "".join(w.text or "" for w in d.iter("words"))
        if d.find(".//segno") is not None or d.find(".//coda") is not None or JUMP.search(said):
            m.remove(d)


PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
UNIT = {"whole": 4, "half": 2, "quarter": 1, "eighth": F(1, 2), "16th": F(1, 4)}


def pitch(p):
    """The number of a note, 60 for the C in the middle"""
    alter = round(float(p.findtext("alter") or 0))
    return PC[p.findtext("step")] + alter + 12 * int(p.findtext("octave")) + 12


class Score:
    """A score, already unrolled. `notes`: (quarter, length, midi) of the tune; `bars`: the quarter at which each begins"""

    def __init__(self, data):
        root = opened(data)
        for t in root.iter("transpose"):
            if int(t.findtext("chromatic") or 0):
                raise Fault(TRANSPOSED)
        said = " ".join(w.text or "" for w in root.iter("words"))
        self.lost = bool(re.search(r"\bD\.? ?[CS]\.", said)) and not any(
            s.get("dacapo") or s.get("dalsegno") for s in root.iter("sound")
        )
        self.changed = unroll(root) or data[:2] == b"PK"
        self.data = (
            b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, "utf-8") if self.changed else data
        )
        parts = [p.findall("measure") for p in root.findall("part")]
        self.parts = len(parts)
        self.title = (root.findtext("work/work-title") or root.findtext("movement-title") or "").strip()
        self.composer = next(
            ((c.text or "").strip() for c in root.iter("creator") if c.get("type") == "composer"), ""
        )
        self.meter, self.fifths, self.mode = None, 0, ""
        self.bars, self.notes, self.tempos = [], [], []
        q = F(0)
        div = [1] * len(parts)
        for i in range(len(parts[0])):
            size = F(0)
            for n, ms in enumerate(parts):
                if i < len(ms):
                    top, div[n] = self.bar(ms[i], q, div[n], not n)
                    size = max(size, top)
            if size:  # some editions leave empty bars behind
                self.bars.append(q)
            q += size
        self.end = q
        self.tie()
        if not self.notes:
            raise Fault(
                "the first part has no notes: the instrument that is going to be played has to be the first one"
            )

    def bar(self, m, q, div, tune):
        pos = top = last = F(0)
        lean = []  # small notes without a slash: they lean on the beat, and take half of the note after them
        for e in m:
            if e.tag == "attributes":
                div = int(float(e.findtext("divisions") or div))
                if tune:
                    self.signs(e)
            elif e.tag == "backup":
                pos -= F(e.findtext("duration") or 0) / div
            elif e.tag == "forward":
                pos += F(e.findtext("duration") or 0) / div
            elif e.tag in ("direction", "sound"):
                self.tempo(e, q + pos)
            elif e.tag == "note" and e.find("grace") is not None:
                if tune and e.find("grace").get("slash") != "yes" and e.find("pitch") is not None:
                    lean += [] if e.find("chord") is not None else [pitch(e.find("pitch"))]
            elif e.tag == "note":
                d = F(e.findtext("duration") or 0) / div
                at = last if e.find("chord") is not None else pos
                if e.find("chord") is None:
                    last = pos
                    pos += d
                p = e.find("pitch")
                if tune and p is not None and e.find("cue") is None and (e.findtext("staff") or "1") == "1":
                    ties = {t.get("type") for t in e.findall("tie")}
                    if lean and "stop" not in ties and e.find("chord") is None:
                        d /= 2
                        w = d / len(lean)
                        self.notes += [[q + at + w * i, w, m, set()] for i, m in enumerate(lean)]
                        at += d
                    lean = []
                    self.notes.append([q + at, d, pitch(p), ties])
            top = max(top, pos)
        return top, div

    def signs(self, e):
        t, k = e.find("time"), e.find("key")
        if t is not None and self.meter is None and (t.findtext("beats") or "").isdigit():
            self.meter = [int(t.findtext("beats")), int(t.findtext("beat-type"))]
        if k is not None and not self.notes:
            self.fifths, self.mode = int(k.findtext("fifths") or 0), k.findtext("mode") or ""

    def tempo(self, e, q):
        s = e if e.tag == "sound" else e.find("sound")
        bpm = s is not None and s.get("tempo")
        m = e.find(".//metronome")
        if not bpm and m is not None and re.fullmatch(r"[\d.]+", (m.findtext("per-minute") or "").strip()):
            unit = UNIT.get(m.findtext("beat-unit"), 1) * (
                F(3, 2) if m.find("beat-unit-dot") is not None else 1
            )
            bpm = float(m.findtext("per-minute")) * float(unit)
        if bpm and 10 <= float(bpm) <= 600:
            self.tempos.append((q, float(bpm)))

    def tie(self):
        """Joins what is tied, and of what sounds at once keeps the highest"""
        out, open_ = [], {}
        for q, d, midi, tie in sorted(self.notes, key=lambda n: (n[0], -n[2])):
            o = open_.get(midi)
            if "stop" in tie and o and o[0] + o[1] == q:
                o[1] += d
            elif not d or out and out[-1][0] == q:
                continue
            else:
                o = [q, d, midi]
                out.append(o)
            if "start" in tie:
                open_[midi] = o
            else:
                open_.pop(midi, None)
        self.notes = out

    @property
    def beat(self):
        n, unit = self.meter or [4, 4]
        return 1.5 if unit == 8 and n % 3 == 0 else 2 if (n, unit) == (2, 2) else 4 / unit


SHARPS, TONICS = [6, 1, 8, 3, 10, 5, 0], "F♭ C♭ G♭ D♭ A♭ E♭ B♭ F C G D A E B F♯ C♯ G♯ D♯ A♯".split()


def key_of(score, said):
    """The name of the key (“E minor”), and the notes of its scale"""
    n = score.fifths
    root = 7 * n % 12  # of the major one
    if said:
        if not re.fullmatch("[A-G][♭♯]? (major|minor)", said):
            raise Fault(f"key: “{said}” should be like “G major” or “B♭ minor”")
        name = said
    else:
        minor = score.mode == "minor" or not score.mode and (score.notes[-1][2] - root) % 12 == 9
        name = f"{TONICS[n + 8 + 3 * minor]} {'minor' if minor else 'major'}" if -7 <= n <= 7 else ""
    return name, {(root + x) % 12 for x in (0, 2, 4, 5, 7, 9, 11)}


SPELT = ["C", "C♯", "D", "E♭", "E", "F", "F♯", "G", "G♯", "A", "B♭", "B"]


def grade(notes, sec, fifths, scale):
    """How hard it is, from 1 to 5, and why. The yardstick is that of tools/bt/level.py (the pieces of the app)"""
    ms = sorted(n[2] for n in notes)
    lo, hi = ms[len(ms) // 100], ms[-1 - len(ms) // 100]
    durs = [sec(q + d) - sec(q) for q, d, _ in notes]
    span = max(1, sec(notes[-1][0] + notes[-1][1]) - sec(notes[0][0]))
    why = []

    def part(x):
        return sum(d < x for d in durs) / len(durs)

    def named(m):
        return f"{SPELT[m % 12]}{m // 12 - 1}"

    pts = 0 if hi <= 76 else 1 if hi <= 79 else 2 if hi <= 83 else 3 if hi <= 88 else 4
    pts += 0 if lo >= 65 else 0.5 if lo >= 62 else 1
    if hi > 79:
        why.append(f"goes up to {named(ms[-1])}")
    if lo < 65:
        why.append(f"goes down to {named(ms[0])}")
    f = 1.5 * part(0.45) + 2.5 * part(0.27) + 3 * part(0.18)
    if f >= 2.4:
        why.append("has fast passages")
    elif f < 0.15:
        why.append("calm notes")
    dens = len(notes) / span
    pts += f + (0 if dens < 1.6 else 0.5 if dens < 2.4 else 1 if dens < 3.6 else 2)
    pts += [0, 0, 0.5, 1, 1.5, 2, 2.5, 3][min(7, abs(fifths))]
    if abs(fifths) >= 3:
        why.append(f"{abs(fifths)} {'sharps' if fifths > 0 else 'flats'} in the key signature")
    chrom = sum(m % 12 not in scale for m in ms) / len(ms)
    if chrom > 0.06:
        why.append("many accidentals")
    leaps = sum(abs(a[2] - b[2]) > 7 for a, b in zip(notes, notes[1:])) / len(notes)
    if leaps > 0.1:
        why.append("wide leaps")
    pts += min(1.5, chrom * 10) + min(1.5, leaps * 7)
    return sum(pts >= x for x in (0, 2, 4, 6, 9)), why[:3] or ["few notes, close together"]


# ── What the maker writes ───────────────────────────────────────────────────────────────────────

ABOUT_LIBRARY = (
    "id name about by contact language licence rights credits instrument moved withdrawn also".split()
)
ABOUT_PIECE = "title subtitle composer collection form about licence rights credits source level children bpm beat starts key colours mood with instrument".split()
MORE = (
    "map",
    "played",
    "band",
    "swing",
    "fire",
    "traits",
)  # what another program may know better than the score: minuet.more.json
MANY = ("title", "subtitle", "about")  # what can be said in several languages: about.es
FILL = "WRITE HERE"


def notes_of(path, known):
    """Reads a page of `name: what it is`. A line that begins with a space goes on with the one before; # is a comment"""
    out, last = {}, None
    raw = path.read_bytes()
    try:
        page = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        page = raw.decode("cp1252")  # the old Notepad
    for n, l in enumerate(page.splitlines(), 1):
        if not l.strip() or l.lstrip()[0] == "#":
            continue
        if l[0] in " \t" and last:
            out[last] = f"{out[last]} {l.strip()}".strip()
            continue
        k, colon, v = l.partition(":")
        k = k.strip().lower()
        base = k.split(".")[0]
        ok = base in known and (
            k == base or base in MANY and "title" in known and re.fullmatch(r"[a-z]{2,3}", k[len(base) + 1 :])
        )
        if not colon or not (ok or base == "work" and "id" in known):
            near = difflib.get_close_matches(base, known, 1)
            raise Fault(
                f"line {n}, “{l.strip()[:50]}”: "
                + (
                    f"there is no “{k}” here" + (f"; did you mean “{near[0]}”?" if near else "")
                    if colon
                    else "it should be a name, a colon and what it is (begin with a space to go on with the line above)"
                )
            )
        if k in out:
            raise Fault(f"line {n}: “{k}” is said twice")
        out[k] = v.strip()
        last = k
    for k, v in out.items():
        if FILL in v:
            raise Fault(f"“{k}” is still to be written")
    return {k: tidy(v) for k, v in out.items() if v}


def tidy(s):
    """Without the invisible characters that the app takes away"""
    return "".join(c for c in s if unicodedata.category(c) not in ("Cc", "Cf", "Co", "Cs")).strip()


def slug(name):
    s = unicodedata.normalize("NFD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:64].strip("-")


def figure(said, k, a, b, otherwise=None):
    if k not in said:
        return otherwise
    try:
        x = float(said[k].replace(",", "."))
    except ValueError:
        raise Fault(f"{k}: “{said[k]}” is not a number") from None
    if not a <= x <= b:
        raise Fault(f"{k}: {x:g} is not between {a} and {b}")
    return x


PALETTES = [
    "#12343b #2c7a7b #ffb454",
    "#2b2050 #7a5cc4 #ffc2d4",
    "#5b2a4a #e06c5a #ffd28a",
    "#0b3350 #1f8a9e #ffe08a",
    "#174a3a #5fa84f #ffe36e",
    "#3a1a1a #b0603f #ffe7bf",
    "#101f3d #5b78b5 #f8dcc0",
    "#4b2140 #c9668a #ffe6c9",
]
LICENCES = "CC0-1.0 CC-BY-4.0 CC-BY-3.0 CC-BY-SA-4.0 CC-BY-SA-3.0 CC-BY-NC-4.0 CC-BY-NC-SA-4.0 CC-BY-ND-4.0 CC-BY-NC-ND-4.0 GPL-3.0-only GPL-3.0-or-later LicenseRef-Public-Domain LicenseRef-With-Permission".split()
SCORES = (".musicxml", ".xml", ".mxl")
LEAD, TAIL = 0.6, 1.2  # seconds before and after a piece without a recording


class Piece:
    """One piece of the folder `pieces`: name.musicxml, and beside it, if there are any, name.txt, name.mp3, name.2.musicxml…"""

    def __init__(self, path, library):
        self.path, self.library, self.warnings = path, library, []
        self.stem = path.name[: -len(path.suffix)]
        self.id = slug(self.stem)
        self.files = {}

    def beside(self, *ends):
        for e in ends:
            p = self.path.with_name(self.stem + e)
            if p.exists():
                return p
        return None

    def sound(self, end, name):
        p = self.beside(end)
        if not p:
            return 0
        b = p.read_bytes()
        if len(b) > SIZES[name]:
            raise Fault(
                f"{p.name}: {len(b) / MB:.0f} MB, and there is room for {SIZES[name] / MB:.0f}. Export it at 160 kbps"
            )
        try:
            at, long = mp3(b)
        except Fault as e:
            raise Fault(f"{p.name}: {e}") from None
        self.files[name] = b
        if name == "backing.mp3" and not self.beside(".sample.mp3"):
            cut = next((i for i, t in at if t >= 22), len(b))
            self.files["sample.mp3"] = b[at[0][0] : min(cut, MB)]
        return long

    def score(self, p, name):
        try:
            s = Score(p.read_bytes())
        except Fault as e:
            raise Fault(f"{p.name}: {e}") from None
        except (ValueError, KeyError, TypeError, ZeroDivisionError, zipfile.BadZipFile) as e:
            raise Fault(f"{p.name}: it cannot be understood ({type(e).__name__}: {e})") from None
        if len(s.data) > SIZES[name]:
            raise Fault(f"{p.name}: the score is too big: {len(s.data) / MB:.1f} MB")
        if s.lost:
            self.warnings.append(
                f"{p.name}: it says D.C. or D.S. only in words, so it will not be obeyed. Use the sign of your music program"
            )
        self.files[name] = s.data
        return s

    def times(self, s, said, long):
        """The second at which every beat sounds: (quarters, seconds), and how long the piece is"""
        beat = figure(said, "beat", 0.25, 8, s.beat)
        bpm = figure(said, "bpm", 10, 400)
        marks = self.beside(".bars.txt")
        if marks:
            if not long:
                raise Fault(
                    f"{marks.name}: it marks the bars of a recording, and there is no {self.stem}.mp3"
                )
            t = [
                float(m[1].replace(",", "."))
                for m in re.finditer(r"^\s*(\d+(?:[.,]\d+)?)", marks.read_text("utf-8-sig"), re.M)
            ]
            if not 2 <= len(t) <= len(s.bars) + 1 or any(b <= a for a, b in zip(t, t[1:])):
                raise Fault(
                    f"{marks.name}: {len(t)} marks for {len(s.bars)} bars (with the repeats). One is needed at the beginning of each bar, at least the first two, and in order"
                )
            q = [float(x) for x in [*s.bars, s.end][: len(t)]]
            if q[-1] < s.end:
                t.append(t[-1] + (float(s.end) - q[-1]) * (t[-1] - t[-2]) / (q[-1] - q[-2]))
                q.append(float(s.end))
            return q, t, beat, long
        first = figure(said, "starts", 0, 600, 0.0 if long else LEAD)
        points = [(F(0), bpm * beat)] if bpm else s.tempos or [(F(0), 100 * beat)]
        if long and not bpm:
            self.warnings.append(
                f"no bpm in {self.stem}.txt: taking {points[0][1] / beat:g}, "
                + ("from the score" if s.tempos else "for want of anything better")
            )
        if long and "starts" not in said:
            self.warnings.append(
                f"no starts in {self.stem}.txt: taking for granted that the first bar begins with the recording"
            )
        points = [(F(0), points[0][1]), *[p for p in points if 0 < p[0] < s.end]]
        q, t = [0.0], [first]
        for (a, v), (b, _) in zip(points, [*points[1:], (s.end, 0)]):
            if b > a:
                q.append(float(b))
                t.append(t[-1] + float(b - a) * 60 / v)
        return q, t, beat, long or t[-1] + TAIL

    def more(self):
        """What a program that made the piece says of how it is played, instead of what comes out of the score"""
        p = self.beside(".more.json")
        if not p:
            return {}
        try:
            x = json.loads(p.read_text("utf-8-sig"))
        except ValueError as e:
            raise Fault(f"{p.name}: {e}") from None
        if not isinstance(x, dict) or set(x) - set(MORE):
            raise Fault(f"{p.name}: only {', '.join(MORE)} can be there")
        for k, v in x.items():
            if e := wrong(v, SCHEMAS["card" if k == "traits" else "piece"]["properties"][k], k):
                raise Fault(f"{p.name}: {e}")
        return x

    def make(self):
        """-> its card for the index and its page (piece.json), and self.files"""
        txt, lib = self.beside(".txt"), self.library
        try:
            said = notes_of(txt, ABOUT_PIECE) if txt else {}
        except Fault as e:
            raise Fault(f"{txt.name}, {e}") from None
        s = self.score(self.path, "score.musicxml")
        other = self.beside(*(".2" + x for x in SCORES))
        long = self.sound(".mp3", "backing.mp3")
        self.sound(".sample.mp3", "sample.mp3")
        guide = self.sound(".guide.mp3", "guide.mp3")
        two = other and self.score(other, "score2.musicxml")
        if two and long:
            raise Fault(
                "a duet needs no recording: the app plays the other voice. Take away the mp3 or the second score"
            )
        if two and (two.end != s.end or len(two.bars) != len(s.bars)):
            raise Fault(f"the two voices are not equally long: {len(s.bars)} and {len(two.bars)} bars")
        if guide and not long:
            raise Fault(f"{self.stem}.guide.mp3 goes with an accompaniment, {self.stem}.mp3")
        q, t, beat, long = self.times(s, said, long)
        more = self.more()
        if "map" in more:
            q, t = more["map"]["q"], more["map"]["t"]
            if len(q) != len(t) or abs(q[-1] - float(s.end)) > 0.01:
                raise Fault(f"{self.stem}.more.json: the map does not end where the score does")
            long = long if "backing.mp3" in self.files else t[-1] + TAIL
        if t[-1] > long + 0.5:
            raise Fault(
                f"with those times the score ends at {t[-1]:.1f} s, and the recording at {long:.1f}. Look at bpm and starts, and that every repeat of the score is played"
            )
        if long > LONGEST:
            raise Fault(
                f"it lasts {long / 60:.0f} minutes, and the most is {LONGEST // 60}: split it in movements"
            )

        def sec(x):
            i = next((i for i in range(1, len(q) - 1) if q[i] >= x), len(q) - 1)
            return t[i - 1] + (float(x) - q[i - 1]) * (t[i] - t[i - 1]) / (q[i] - q[i - 1])

        name, scale = key_of(s, said.get("key"))
        hard, why = grade(s.notes, sec, s.fifths, scale)
        licence = said.get("licence") or lib["licence"]
        if licence not in LICENCES:
            self.warnings.append(f"licence “{licence}” is not one of the usual ones: is it well written?")
        rights = said.get("rights") or lib.get("rights")
        if not rights:
            raise Fault(
                f"where does the music come from, and why may it be published? Write it in {self.stem}.txt: “rights: …”"
            )
        tune = [n[2] for v in (s, two) if v for n in v.notes]
        pics = said.get("colours", PALETTES[int(hashlib.sha1(self.id.encode()).hexdigest(), 16) % 8]).split()
        k = max(1, len(s.notes) // 28)
        title = said.get("title") or tidy(s.title) or self.stem
        card = {
            "id": self.id,
            "title": title,
            "subtitle": said.get("subtitle", ""),
            "composer": said.get("composer") or tidy(s.composer),
            "collection": said.get("collection", ""),
            "kids": said.get("children", "no").lower() in ("yes", "true", "1", "si", "sí"),
            "level": int(figure(said, "level", 1, 5, hard)),
            "duration": round(long, 2),
            "bpm": round(
                float(said["bpm"].replace(",", ".")) * beat
                if "map" in more and "bpm" in said
                else float(s.end) * 60 / (t[-1] - t[0]),
                1,
            ),
            "beat": beat,
            "keyName": name,
            "palette": pics,
            "ambience": said.get("mood", "none"),
            "instrument": said.get("instrument") or lib.get("instrument", "Flute"),
            "range": [min(tune), max(tune)],
            "contour": [n[2] for n in s.notes[::k]][:32],
        }
        if "form" in said:
            card["forms"] = list(dict.fromkeys(filter(None, map(str.strip, said["form"].lower().split(",")))))
            odd = [x for x in card["forms"] if x not in FORMS]
            if odd:
                raise Fault(f"form: {odd[0]}? It is one or several of these, with commas: {', '.join(FORMS)}")
        if two:
            card["duo"] = True
            card["voices"] = [[min(n[2] for n in v.notes), max(n[2] for n in v.notes)] for v in (s, two)]
        elif "backing.mp3" not in self.files:
            card["alone"] = True
        if "traits" in more:
            card["traits"] = more.pop("traits")
        if not card["composer"]:
            self.warnings.append("nobody signs it: composer (“Traditional, Irish” if it is so)")
        page = {
            "meter": s.meter or [4, 4],
            "beat": beat,
            "bars": len(s.bars),
            "end": float(s.end),
            "map": {"q": [round(x, 4) for x in q], "t": [round(x, 4) for x in t]},
            "solo": rows(s),
            **({"second": rows(two)} if two else {}),
            "parts": [x.strip() for x in said.get("with", "").split(",") if x.strip()],
            "reasons": [] if "level" in said and card["level"] != hard else why,
            "about": said.get("about", ""),
            "rights": rights,
            "credits": said.get("credits") or lib.get("credits", ""),
            "licence": licence,
            **{k: v for k, v in more.items() if k != "map"},
        } | ({"source": said["source"]} if "source" in said else {})
        self.texts = {}
        for x, v in said.items():
            if "." in x:
                what, tongue = x.split(".")
                self.texts.setdefault(tongue, {})[what] = v
        full = {**card, "size": 0, "rev": "0"}  # the rest is known once everything is written
        if e := wrong(full, SCHEMAS["card"]) or wrong(page, SCHEMAS["piece"]) or sense(card, page):
            raise Fault(e.lstrip("."))
        return card, page


# ── The teacher ─────────────────────────────────────────────────────────────────────────────────

# The exercises of the app (app/src/core/drills.ts, and a test there sees that they are the same): “x.scale.Bb.major.1.legato” is its kind, its
# key, its mode, how far it goes and how it is tongued. For each kind, which modes, which spans and which ways there are; for each mode, its keys
DRILLS = json.loads("""{"kinds": {
 "long": ["major minor","5 1 2","tongued"],
 "swell": ["major minor","5 1 2","tongued"],
 "semitones": ["chromatic","5 1","legato"],
 "octaves": ["major minor","5 1","legato"],
 "scale": ["major minor harmonic melodic chromatic pentatonic minorpent blues whole","5 1 2 3","tongued legato slur2 three1 one3 two2 off staccato double"],
 "arpeggio": ["major minor dom7 dim7","1 2 3","tongued legato slur2 three1 one3 two2 off staccato double"],
 "broken": ["major minor dom7 dim7","1 2","tongued legato slur3 two1 one2 staccato"],
 "thirds": ["major minor harmonic melodic","1 2","tongued legato slur2 three1 one3 two2 off staccato double"],
 "fourths": ["major minor harmonic melodic","1 2","tongued legato slur2 three1 one3 two2 off staccato double"],
 "sixths": ["major minor harmonic melodic","1 2","tongued legato slur2 three1 one3 two2 off staccato double"],
 "threes": ["major minor harmonic melodic","1 2","tongued legato slur3 two1 one2 staccato"],
 "fours": ["major minor harmonic melodic","1 2","tongued legato slur2 three1 one3 two2 off staccato double"],
 "fives": ["major minor harmonic melodic","1 2","tongued legato slur2 three1 one3 two2 off staccato double"],
 "turns": ["major minor harmonic melodic","1 2","all tongued legato slur2 three1 one3 two2 off staccato double"]
}, "keys": {
 "major": "Cb Gb Db Ab Eb Bb F C G D A E B Fs Cs",
 "minor": "Ab Eb Bb F C G D A E B Fs Cs Gs Ds As",
 "harmonic": "Ab Eb Bb F C G D A E B Fs Cs Gs Ds As",
 "melodic": "Ab Eb Bb F C G D A E B Fs Cs Gs Ds As",
 "chromatic": "C Db D Eb E F Fs G Ab A Bb B",
 "pentatonic": "Cb Gb Db Ab Eb Bb F C G D A E B Fs Cs",
 "minorpent": "Ab Eb Bb F C G D A E B Fs Cs Gs Ds As",
 "blues": "Ab Eb Bb F C G D A E B Fs Cs Gs Ds As",
 "whole": "C Db D Eb E F Fs G Ab A Bb B",
 "dom7": "Cb Gb Db Ab Eb Bb F C G D A E B Fs Cs",
 "dim7": "Ab Eb Bb F C G D A E B Fs Cs Gs Ds As"
}}""")


def drill(k):
    """What is wrong with the name of an exercise of the app, or None"""
    x, kind, key, mode, span, art, *more = [*k.split("."), *[""] * 6][: max(6, k.count(".") + 1)]
    if x != "x" or more or kind not in DRILLS["kinds"]:
        return "no exercise is written so"
    modes, spans, arts = (l.split() for l in DRILLS["kinds"][kind])
    if kind == "scale" and mode not in ("major", "minor", "harmonic", "melodic"):
        spans.remove("5")
    if kind == "broken" and mode in ("dom7", "dim7"):  # chords of four notes go in fours
        arts = DRILLS["kinds"]["arpeggio"][2].split()
    for what, said, there in (
        ("mode", mode, modes),
        ("key", key, DRILLS["keys"].get(mode, "").split()),
        ("span", span, spans),
        ("way", art, arts),
    ):
        if said not in there:
            return f"there is no {what} “{said}” in {kind}: {', '.join(there)}"
    return None


TOOLS = {  # the exercises that are made on the spot: how many notes, and how they are played (app/src/core/workshop.ts)
    "hold": (1, 8, "short long swell fade".split()),
    "change": (2, 3, "legato tongued".split()),
    "leap": (2, 8, "legato tongued".split()),
    "tongue": (1, 6, "crotchets quavers mixed staccato triplets semiquavers".split()),
    "figure": (2, 10, [str(n) for n in range(1, 16)]),  # a step of the training of rhythm
    "tune": (3, 10, [str(n) for n in range(1, 16)]),
    "rhythms": (3, 16, "all slow".split()),
}
WANTED = (
    "new",
    "known",
    "hard",
)  # in the place of their notes: those just learnt, all of them, or those of the bar that resists


def crafted(k):
    """An exercise made on the spot, “x.change.B4-C5.legato” or “x.tune.known.3” -> its tool and its notes (None, if they are looked for on the day);
    or None, if it is not one"""
    _, tool, notes, how, *seed = [*k.split("."), "", "", ""][: max(4, k.count(".") + 1)]
    if tool not in TOOLS or not k.startswith("x."):
        return None
    least, most, ways = TOOLS[tool]
    if how not in ways or len(seed) > (tool in ("figure", "tune")):
        return None
    if notes in WANTED:
        return None if seed else (tool, None)
    l = notes.split("-")
    if not least <= len(l) <= most or not all(re.fullmatch("[A-G][sb]?[2-7]", n) for n in l):
        return None
    if tool in ("figure", "tune") and not (seed and re.fullmatch(r"\d{1,6}", seed[0])):
        return None
    return tool, [n.replace("s", "#") for n in l]


FACE = "face"  # the only drawing that cannot be missing
OVER = {  # what may be drawn over the face, or on its own, and what it is; `2` is the second moment of a gesture
    "a e o happy lids eyes": "a mouth, the smile, the eyelids and the smiling eyes",
    "down listen serious think surprise proud wait": "a mood",
    "hold play clap mind count cross": "a gesture: with the instrument in the hand, playing, applauding, a finger up, counting, arms crossed",
    "instrument": "the instrument, to choose it by",
    "board": "the instrument on which the fingers are shown, with the shape of instrument.board",
}
DRAWINGS = {FACE} | {
    x + two for k in OVER for x in k.split() for two in (("", "2") if k.startswith("hold") else ("",))
}


def webp(b):
    """(width, height) of a WebP"""
    if b[:4] != b"RIFF" or b[8:12] != b"WEBP":
        raise Fault("it is not a WebP picture (changing the name of a file does not turn it into one)")
    kind = b[12:16]
    if kind == b"VP8X":
        return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
    if kind == b"VP8L":
        n = int.from_bytes(b[21:25], "little")
        return 1 + (n & 0x3FFF), 1 + (n >> 14 & 0x3FFF)
    if kind == b"VP8 ":
        return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF
    raise Fault("it is a WebP of a kind that is not known")


def solid(b, needed):
    """What is wrong with the model of the instrument (model.glb), or None. `needed`: the parts that are pressed"""
    if b[:4] != b"glTF" or len(b) < 20 or b[16:20] != b"JSON":
        return "it is not a binary glTF"
    try:
        g = loads(b[20 : 20 + int.from_bytes(b[12:16], "little")])
        nodes, points = g["nodes"], [a["count"] for a in g["accessors"] if a["type"] == "SCALAR"]
        names = {nodes[i].get("name") for i in g["scenes"][0]["nodes"]}
        credit = g["asset"].get("copyright")
    except (ValueError, KeyError, IndexError, TypeError) as e:
        return f"it cannot be read ({type(e).__name__}: {e})"
    if any("uri" in x for k in ("buffers", "images") for x in g.get(k, ())):
        return "everything has to be inside of it"
    if odd := set(g.get("extensionsRequired", ())) - {"KHR_mesh_quantization"}:
        return f"the app does not know {min(odd)}"
    if sum(points) > 3 * TRIANGLES:
        return f"{sum(points) // 3} triangles, and the most is {TRIANGLES}"
    if lost := sorted(needed - names):
        return f"no node on top is called {lost[0]}, which is pressed"
    if not credit:
        return "asset.copyright: whose is it, and with which licence?"
    return None


def room(name):
    """How big a file of the teacher may be"""
    return TUTOR if name.endswith(".json") else SOUND if name.endswith((".mp3", ".glb")) else PICTURE


def parted(files):
    """The lessons of a teacher weigh more than all the rest, and nobody needs those of the third year in their first class: their pages go in
    files of their own, one for each level of the course, with how they are said in other languages. In the folder it is all together."""
    t = json.loads(files["teacher.json"])
    if not any(l.get("steps") for l in t.get("lessons", ())):
        return files
    level = {l: u["level"] for u in t["course"] for l in u.get("lessons", ())}
    speech = {n[:-5]: json.loads(b) for n, b in files.items() if re.fullmatch(r"[a-z]{2,3}\.json", n)}
    books = {}
    for l in t["lessons"]:
        if pages := l.pop("steps", None):
            l["pages"] = level.get(l["id"], 1)
            books.setdefault(l["pages"], {})[l["id"]] = pages
    out = files | {"teacher.json": dumps(t)}

    def said(all_, there):
        """What is said here, also when it is said in another way in that lesson: “the-stave|The first”"""
        return {
            k: {x: y for x, y in say.items() if x in all_ or tuple(x.split("|", 1)) in there}
            for k, say in speech.items()
        }

    for k, say in said(set(spoken(t)), {(l["id"], l["title"]) for l in t["lessons"]}).items():
        out[f"{k}.json"] = dumps(say)
    for n, ls in books.items():
        there = {(i, s) for i, pages in ls.items() for p in pages for s in told(p)}
        out[f"lessons-{n}.json"] = dumps({"lessons": ls, "speech": said({s for _, s in there}, there)})
    return out


def joined(files):
    """The same, together again"""
    books = {n: json.loads(b) for n, b in files.items() if BOOK.fullmatch(n)}
    if not books:
        return files
    t = json.loads(files["teacher.json"])
    out = {n: b for n, b in files.items() if n not in books}
    for l in t.get("lessons", ()):
        if (n := l.pop("pages", None)) and (
            pages := books.get(f"lessons-{n}.json", {}).get("lessons", {}).get(l["id"])
        ):
            l["steps"] = pages
    out["teacher.json"] = dumps(t)
    for x in books.values():
        for k, say in x.get("speech", {}).items():
            out[f"{k}.json"] = dumps(json.loads(out.get(f"{k}.json", b"{}")) | say)
    return out


def told(s):
    """Every sentence of a page of a lesson"""
    yield s["says"]
    if "part" in s:
        yield s["part"]
    for q in (*([s["ask"]] if "ask" in s else ()), *s.get("recap", ())):
        yield from (q["ask"], *q["say"], *([q["why"]] if "why" in q else []))
    for v in s.get("versus", ()):
        yield from (v["name"], v["says"])
    if q := s.get("sort"):
        yield from (q["ask"], *q["say"], *(o["why"] for o in q["of"]))
    if q := s.get("spot"):
        yield from (*([q["ask"]] if "ask" in q else ()), *(o["why"] for o in q["of"]))
    yield from (c["says"] for c in s.get("order", ()))
    yield from s.get("check", ())
    yield from (h[k] for h in s.get("help", ()) for k in ("if", "do"))
    yield from (b["says"] for b in s.get("tell", {}).get("beats", ()))
    yield from (s[k][x] for k in ("tell", "score") for x in ("title", "by") if x in s.get(k, {}))
    for k in ("tune", "clap"):
        yield from (w for w in s.get(k, {}).get("words", ()) if re.search(r"[^\W\d_]", w))


def shown(s):
    """Every drawing of a page of a lesson, or of a question"""
    yield from (
        y["picture"]
        for y in (s, s.get("ask"), *s.get("order", ()), *s.get("recap", ()))
        if type(y) is dict and "picture" in y
    )


def undone(s, l, parts, known, i):
    """What does not agree in a page of a lesson, or None"""
    if len(what := [k for k in DOING if k in s]) > 1:
        return f"it is {what[0]} and {what[1]}: one thing in each page"
    hands = [h for x in (l, s) for h in x.get("hands", {}).values()]
    used = [
        *(p for h in hands for p in h if p),
        *(s.get("show", {}).get("press", ())),
        *(s.get("show", {}).get("half", ())),
    ]
    if lost := next((p for p in [*used, *s.get("find", {}).get("parts", ())] if p not in parts), None):
        return f"there is no {lost} in the board"
    if "find" in s and ("notes" in s["find"]) == ("parts" in s["find"]):
        return "find: it wants notes, or parts"
    if lost := next((n for n in s.get("find", {}).get("notes", ()) if n not in known), None):
        return f"find: the note {lost} has no position"
    if "place" in s and ("notes" in s["place"]) == ("names" in s["place"]):
        return "place: it wants notes, or names"
    for k in ("tune", "clap"):
        t = s.get(k, {"music": ""})
        notes = [x for x in bare(t["music"]) if x[0] != "r"]
        if len(t.get("words", notes)) != len(notes):
            return f"{k}: {len(notes)} notes, and {len(t['words'])} words"
    if t := s.get("tell"):
        notes = [x for x in bare(t["music"]) if x[0] != "r"]
        if lost := next((n for b in t["beats"] for n in b.get("notes", ()) if n >= len(notes)), None):
            return f"tell: there is no note {lost}"
        if any(b.get("sign") == "key" for b in t["beats"]) and not t.get("key"):
            return "tell: there is no key signature to look at"
    for k in ("tune", "clap", "mend", "score", "both", "lines"):
        if re.search(
            r"open|back|\bd[cs]\b", " ".join(re.findall(r"\[[^]]*\]", s.get(k, {}).get("music", "")))
        ):
            return f"{k}: a repeat can be heard and looked at, but not touched"
    if re.search("(acci|appo)=", s.get("mend", {}).get("music", "")):
        return "mend: a small note cannot be mended"
    if t := s.get("mend"):
        notes = [x for x in bare(t["music"]) if x[0] != "r"]
        if not any(x[1] in "#b" for x in notes):
            return "mend: nothing in it has a sharp or a flat"
        if (k := t.get("key") or t.get("gather")) and (
            lost := next(
                (x for x in notes if x[1:].rstrip("0123456789:.t~") != altered(k).get(x[0], "")), None
            )
        ):
            return f"mend: the signature does not say {lost}"
    if (t := s.get("tune") or s.get("score")) and "music" in t:
        notes = [x for x in bare(t["music"]) if x[0] != "r"]
        sounds = [pitched(x) - i.get("transpose", 0) for x in notes]
        if known and (lost := next((x for x, n in zip(notes, sounds) if n not in known), None)):
            return f"{'tune' if 'tune' in s else 'score'}: the note {lost} has no position"
    for q in (
        *([s["ask"]] if "ask" in s else ()),
        *s.get("recap", ()),
        *([s["sort"]] if "sort" in s else ()),
    ):
        if len({x.casefold() for x in q["say"]}) < len(q["say"]):
            return "ask: two of its answers are the same"
    for q in s.get("recap", ()):
        if "back" in q and q["back"] not in [x.get("id") for x in l["steps"]]:
            return f"recap: no page of this lesson is called {q['back']}"
    for n, o in enumerate(s.get("sort", {}).get("of", ())):
        if o["is"] >= len(s["sort"]["say"]):
            return f"sort: there is no answer {o['is']} for the thing {n + 1}"
        if not o.keys() & {"music", "work"}:
            return f"sort: there is nothing to look at or to hear in the thing {n + 1}"
    for n, o in enumerate(s.get("spot", {}).get("of", ())):
        if ("heard" in o) == ("bars" in o):
            return f"spot: the thing {n + 1} wants what is heard, or the bars that are badly written"
        a, b = (" ".join(o.get(k, "").split()).split(" | ") for k in ("music", "heard"))
        if "heard" in o and (len(a) != len(b) or a == b):
            return f"spot: in the thing {n + 1}, what is heard has other bars, or is the same"
        if max(o.get("bars", [1])) > len(a):
            return f"spot: the thing {n + 1} has no bar {max(o['bars'])}"
    if (x := s.get("practise")) is not None and (e := unpractised(x, known, i)):
        return f"practise: {e}"
    if (x := s.get("lines")) and not 2 <= len(x["music"].split("|")) <= 6:
        return "lines: from two to six bars"
    if (x := s.get("score")) and ("music" in x) == ("rung" in x):
        return "score: it wants music, or a rung"
    if x and "rung" in x:
        kind, n = x["rung"].split(".")
        if not 1 <= int(n) <= RUNGS[kind]:
            return f"score: the training of {kind} goes from 1 to {RUNGS[kind]}, and not to {n}"
    if (x := s.get("score")) and "music" in x and "title" not in x:
        return "score: it has no title"
    if w := s.get("write"):
        if (
            "like" in w
            and "given" in w
            and [round(silent(x), 3) for x in bare(w["like"])][: len(w["given"])]
            != [round(x, 3) for x in w["given"]]
        ):
            return "write: what is given is not how the dictation begins"
        if "like" in w and (
            lost := {round(silent(x), 3) for x in bare(w["like"])} - {round(x, 3) for x in w["figures"]}
        ):
            return f"write: the dictation has {lost}, and it is not among the figures"
        bar, (n, of) = w["meter"][0] * 4 / w["meter"][1], w["meter"]
        beat = 1.5 if of == 8 and n % 3 == 0 else 4 / of
        if 0 in w["figures"] or max(map(abs, w["figures"])) > bar:
            return "write: one of its figures does not fit in a bar"
        if not any(abs(beat / abs(d) - round(beat / abs(d))) < 1e-6 for d in w["figures"]):
            return "write: none of its figures alone fills a beat, and one could be left without a way on"
    if "says" in s and len({c["says"] for c in s.get("order", ())}) < len(s.get("order", ())):
        return "order: two cards are the same"
    return None


def unpractised(x, known, i):
    """What does not agree in practice that is made while it goes, or None"""
    ways = [k for k in ("step", "figures", "music") if k in x]
    if len(ways) > 1:
        return f"{ways[0]} and {ways[1]}: one of them"
    if "whose" in x and (more := next((k for k in ("notes", "fresh", "music", "key") if k in x), None)):
        return f"whose and {more}: the app looks for the notes, or they are said"
    if not ways and not x.keys() & {"notes", "whose"}:
        return "it wants a step, some figures, some notes, music, or whose it is"
    if x.get("on", "drum") != "drum" and not x.keys() & {"notes", "whose"}:
        return "to read notes, it wants them in `notes`"
    if x.get("on") == "drum" and "notes" in x:
        return "on a drum there are no notes"
    n, u = x.get("meter", (4, 4))
    if f"{n}/{u}" not in ("2/4", "3/4", "4/4", "6/8", "9/8", "12/8"):
        return f"there is no practice in {n}/{u}"
    if "step" in x and "meter" in x and (x["step"] in (12, 13)) != (u == 8):
        return f"the step {x['step']} is not in {n}/{u}"
    three = u == 8 or (
        "meter" not in x and all(abs(sum(map(abs, f)) % 1.5) < 1e-3 for f in x.get("figures", ()))
    )
    for f in (*x.get("figures", ()), *x.get("known", ())):
        beats = sum(map(abs, f)) / (1.5 if three and "figures" in x else 1)
        if 0 in f or abs(beats - round(beats)) > 1e-2 or not 1 <= round(beats) <= n * 4 / u:
            return f"{f} does not fill a beat, or it does not fit in a bar"
    if lost := next((f for f in x.get("fresh", ()) if f not in x.get("notes", ())), None):
        return f"{lost} is new, and it is not among its notes"
    if known and (
        lost := next((a for a in x.get("notes", ()) if pitched(a) - i.get("transpose", 0) not in known), None)
    ):
        return f"the note {lost} has no position"
    if "music" in x:
        notes = [a.partition(":")[0] for a in bare(x["music"]) if a[0] != "r"]
        if "notes" in x and (lost := next((a for a in notes if a not in x["notes"]), None)):
            return f"{lost} is in its music, and not among its notes"
        for b, bar in enumerate(x["music"].split("|"), 1):
            if abs(sum(map(lasts, bare(bar))) - n * 4 / u) > 1e-2:
                return f"its bar {b} is not whole"
    return None


def bare(music):
    """Its notes and rests, without its bars nor what is written round them"""
    return re.sub(r"[()]|\[[^]]*\]", "", music).replace("|", " ").split()


def lasts(x):
    """“F#4:0.5t” -> quarters"""
    d = x.rstrip("~").partition(":")[2] or "1"
    return float(d[:-1]) * 2 / 3 if d[-1] == "t" else float(d)


def silent(x):
    """The same, and negative if it is a rest: as they are in `write`"""
    return -lasts(x) if x[0] == "r" else lasts(x)


def altered(key):
    """What a signature does: 1 -> {"F": "#"}"""
    return dict.fromkeys("FCGDAEB"[:key], "#") if key > 0 else dict.fromkeys("BEADGCF"[:-key], "b")


def pitched(x):
    """“F#4:3” -> 66"""
    _, letter, sign, octave = re.match(r"(([A-G])(#*|b*)(\d))", x).groups()
    return 12 * (int(octave) + 1) + "C D EF G A B".index(letter) + sign.count("#") - sign.count("b")


def spoken(x):
    """Every sentence of a teacher that can be said in another language"""
    i, p = x["instrument"], x.get("path", {})
    yield from (x["says"], i["name"], i["title"])
    if "credits" in x:
        yield x["credits"]
    for f in i.get("fingerings", ()):
        yield from f["names"]
    yield from (a["says"] for a in i.get("board", {}).get("parts", ()) if "says" in a)
    for k in i.get("kinds", ()):
        yield from (k["name"], k["tell"])
    for a in i.get("positions", ()):
        yield from (a[k] for k in ("name", "says") if k in a)
    for l in x.get("lessons", ()):
        yield l["title"]
        for s in l.get("steps", ()):
            yield from told(s)
    for u in x["course"]:
        yield from (u["title"], u["aim"], *([u["listen"]] if u.get("listen") else []))
    for e in x.get("exams", ()):
        yield from (e["title"], e["says"])
        for q in e["questions"]:
            yield from (q["ask"], *q["say"], *([q["why"]] if "why" in q else []))
    for s in p.get("steps", ()):
        yield from (s["title"], s["purpose"])
    for s in x.get("plan", {}).get("strands", ()):
        yield from (s["title"], s["why"])
    for g in x.get("growth", ()):
        yield from (g["title"], g["why"], *(s[k] for s in g["steps"] for k in ("title", "aim", "sign")))
    for u in x["course"]:
        for p in u.get("trial", ()):
            yield from (p["title"], p["says"])
    yield from x.get("notes", {}).values()
    for l in x.get("words", {}).values():
        yield from l


def uses(x):
    """Every piece and exercise that the teacher names"""
    for u in x["course"]:
        yield from (
            *u["sound"],
            *u["technique"],
            *u["studies"],
            *u["works"],
            *(k for l in u.get("practice", {}).values() for k in l),
            *(k for p in u.get("trial", ()) for k in p["of"]),
            *([u["duet"]] if "duet" in u else []),
        )
    yield from (k for g in x.get("growth", ()) for s in g["steps"] for k in s["practice"])
    yield from (s["id"] for s in x.get("path", {}).get("steps", ()))
    yield from x.get("notes", {})


def gaps(s):
    return set(re.findall(r"\{(\d)\}", s))


def unplanned(t):
    """What does not agree in the way of giving a class (`plan`, and `practice` in the units), or None"""
    plan, units = t.get("plan"), t["course"]
    strands = [s["id"] for s in plan["strands"]] if plan else []
    if twice := next((s for s in strands if strands.count(s) > 1), None):
        return f"plan: {twice} is there twice"
    taught, up = set(), t["instrument"].get("transpose", 0)
    notes = {l["id"]: l.get("notes", []) for l in t.get("lessons", ())}
    for where, w in (("plan", (plan or {}).get("week")), *((u["id"], u.get("week")) for u in units)):
        if lost := next((s for d in w or () for s in d if s not in strands), None):
            return f"{where}: week: there is no strand {lost}"
    for u in units:
        for p in u.get("trial", ()):
            if len(set(p["of"])) < max(len(p["of"]), p.get("draw", 1)):
                return (
                    f"course: {u['id']}: trial, {p['title']}: the same thing twice, or fewer than are drawn"
                )
            if any(k.startswith("x.") and "." + "hard." in k for k in p["of"]):
                return f"course: {u['id']}: trial, {p['title']}: “hard” is not there every day"
        if "trial" in u and (n := sum(p["marks"] for p in u["trial"])) != 100:
            return f"course: {u['id']}: the marks of its trial add up to {n}, and not to 100"
    for u in units:
        taught |= {n + up for l in u.get("lessons", ()) for n in notes.get(l, ())}
        for s, l in u.get("practice", {}).items():
            here = f"course: {u['id']}: practice.{s}"
            if s not in strands:
                return f"{here}: there is no such strand in plan"
            if twice := next((k for k in l if l.count(k) > 1), None):
                return f"{here}: {twice} is there twice"
            for tool, of in filter(None, map(crafted, l)):
                if of is None:
                    if len(taught) < TOOLS[tool][0]:
                        return (
                            f"{here}: {tool} wants {TOOLS[tool][0]} notes, and there are {len(taught)} taught"
                        )
                elif lost := next((n for n in of if pitched(n) not in taught), None):
                    return f"{here}: {tool} asks for {lost}, and it has not been taught yet"
    return outgrown(t, strands, notes, up)


def outgrown(t, strands, notes, up):
    """What does not agree in the threads that go on beside the course (`growth`), or None"""
    threads, units = t.get("growth", []), t["course"]
    ids = [u["id"] for u in units]
    if twice := next((g["id"] for g in threads if sum(x["id"] == g["id"] for x in threads) > 1), None):
        return f"growth: {twice} is there twice"
    for g in threads:
        here, before, names = f"growth: {g['id']}", 0, [s["id"] for s in g["steps"]]
        if g["strand"] not in strands:
            return f"{here}: there is no strand {g['strand']} in plan"
        if twice := next((s for s in names if names.count(s) > 1), None):
            return f"{here}: the step {twice} is there twice"
        for s in g["steps"]:
            if s["from"] not in ids:
                return f"{here}: {s['id']}: there is no unit {s['from']}"
            if (at := ids.index(s["from"])) < before:
                return f"{here}: {s['id']} can be done before the step that goes before it"
            before = at
            taught = {n + up for u in units[: at + 1] for l in u.get("lessons", ()) for n in notes.get(l, ())}
            for tool, of in filter(None, map(crafted, s["practice"])):
                if of is None:
                    if len(taught) < TOOLS[tool][0]:
                        return f"{here}: {s['id']}: {tool} wants {TOOLS[tool][0]} notes, and there are {len(taught)} taught"
                elif lost := next((n for n in of if pitched(n) not in taught), None):
                    return f"{here}: {s['id']}: {tool} asks for {lost}, which is not taught by then"
    return None


def amiss(t):
    """What does not agree inside teacher.json, or None"""
    i, units = t["instrument"], t["course"]
    if i["low"] >= i["high"]:
        return "instrument: low is not under high"
    ids = [u["id"] for u in units]
    if len(set(ids)) < len(ids):
        return f"course: {next(k for k in ids if ids.count(k) > 1)} is there twice"
    if any(a["level"] > b["level"] for a, b in zip(units, units[1:])):
        return "course: the levels go down on the way"
    for u in units:
        if late := next((k for k in u.get("needs", ()) if COURSE_OF[k] > u["level"]), None):
            return (
                f"course: {u['id']}, of level {u['level']}, needs “{late}”, "
                f"which is of course {COURSE_OF[late]} of theory: both go side by side"
            )
    parts = [p["id"] for p in i.get("board", {}).get("parts", ())]
    if g := i.get("grip"):
        (w, h), (x, y, a, b) = g["size"], g.get("view", [0, 0, *g["size"]])
        if x + a > w or y + b > h:
            return "instrument.grip.view: it goes out of the picture"
        for hand, tips in g["tips"].items():
            for finger, (l, m) in tips.items():
                if not (x <= l <= x + a and y <= m <= y + b):
                    return f"instrument.grip.tips: the {hand} {finger} is out of what is seen"
    kinds, places = {k["name"] for k in i.get("kinds", ())}, i.get("positions", [])
    if twice := next((p for p in parts if parts.count(p) > 1), None):
        return f"instrument.board: {twice} is there twice"
    for n, p in enumerate(places):
        if lost := next((x for x in [*p["press"], *p.get("half", ())] if x not in parts), None):
            return f"instrument.positions[{n}]: there is no {lost} in the board"
        if "kind" in p and p["kind"] not in kinds:
            return f"instrument.positions[{n}]: {show(p['kind'])} is not one of its kinds"
    lessons, known = [l["id"] for l in t.get("lessons", ())], {n for p in places for n in p["notes"]}
    given = [l for u in units for l in u.get("lessons", ())]
    for what, l in (("lessons", lessons), ("course: the lesson", given)):
        if twice := next((x for x in l if l.count(x) > 1), None):
            return f"{what}: {twice} is there twice"
    if lost := next((x for x in given if x not in lessons), None):
        return f"course: there is no lesson {lost}"
    for l in t.get("lessons", ()):
        if "pages" in l:
            return f"lessons: {l['id']}: its pages go in `steps`; `pages` is written by `build`"
        if not l.get("steps") and not l.get("notes") and "game" not in l:
            return f"lessons: {l['id']} is empty"
        if lost := next((n for n in l.get("notes", ()) if n not in known), None):
            return f"lessons: {l['id']} teaches the note {lost}, and its position is not there"
        for n, s in enumerate(l.get("steps", ())):
            if e := undone(s, l, parts, known, i):
                return f"lessons: {l['id']}, page {n + 1}: {e}"
    if e := unplanned(t):
        return e
    exams = [e["id"] for e in t.get("exams", ())]
    if twice := next((x for x in exams if exams.count(x) > 1), None):
        return f"exams: {twice} is there twice"
    for e in t.get("exams", ()):
        for n, q in enumerate(e["questions"]):
            here = f"exams: {e['id']}, question {n + 1}"
            if len({s.casefold() for s in q["say"]}) < len(q["say"]):
                return f"{here}: two of its answers are the same"
            if not q.keys() & {"music"} and q.keys() & {"key", "meter", "hear", "bpm"}:
                return f"{here}: it has no music"
        asked = [(q["ask"], q.get("music"), q.get("picture")) for q in e["questions"]]
        if twice := next((q for q in asked if asked.count(q) > 1), None):
            return f"exams: {e['id']} asks twice {show(twice[0])}"
    for k in uses(t):
        if k.startswith("x.") and not crafted(k) and (e := drill(k)):
            return f"{k}: {e}"
    steps, stages = t.get("path", {}).get("steps", []), t.get("path", {}).get("stages", [])
    if sum(stages) != len(steps):
        return f"path: its stages add up to {sum(stages)}, and there are {len(steps)} steps"
    for k, l in t.get("words", {}).items():
        want = gaps(SCHEMAS["teacher"]["properties"]["words"]["properties"].get(k, {}).get("description", ""))
        for s in l:
            if gaps(s) - want:
                return f"words.{k}: nothing is known to go in {{{min(gaps(s) - want)}}}: {show(s)}"
    return None


def tutor(files, languages):
    """What is wrong with the files of a teacher ({name: bytes}), beyond what the schemas say, or None"""
    if "teacher.json" in files and any(BOOK.fullmatch(n) for n in files):
        try:
            for n in filter(BOOK.fullmatch, files):
                if e := wrong(loads(files[n]), SCHEMAS["lessons"]):
                    return f"{n}{e if e[0] in '.[' else ' ' + e}"
            files = joined(files)
        except ValueError as e:
            return f"the lessons: {e}"
    x = {}
    for n, b in files.items():
        if len(b) > room(n):
            return f"{n}: {len(b) / MB:.2f} MB, and there is room for {room(n) / MB:g}"
        if n.endswith(".json"):
            try:
                x[n] = loads(b)
            except ValueError as e:
                return f"{n}: {e}"
            if e := wrong(x[n], SCHEMAS["teacher" if n == "teacher.json" else "speech"]):
                return f"{n}{e if e[0] in '.[' else ' ' + e}"
        elif n.endswith(".webp"):
            if n[:-5] not in DRAWINGS and not re.fullmatch(PIC, n[:-5]):
                near = difflib.get_close_matches(n[:-5], DRAWINGS, 1)
                return f"{n}: no drawing is called so" + (f"; is it “{near[0]}”?" if near else "")
            try:
                if max(webp(b)) > WIDEST:
                    return f"{n}: {'×'.join(map(str, webp(b)))} pixels, and the most is {WIDEST}"
            except Fault as e:
                return f"{n}: {e}"
        elif n not in ("voice.mp3", "line.mp3", "model.glb"):
            return f"{n}: it has no use here"
    t = x.get("teacher.json")
    if not t:
        return "teacher.json: it is missing"
    if f"{FACE}.webp" not in files:
        return f"{FACE}.webp: a teacher needs a face at least"
    if e := next((e for e in map(untidy, x.items()) if e), None):
        return e
    if e := amiss(t):
        return e
    seen = {
        f"{p}.webp"
        for l in (
            *(x.get("steps", ()) for x in t.get("lessons", ())),
            *(x["questions"] for x in t.get("exams", ())),
        )
        for s in l
        for p in shown(s)
    }
    if grip := t["instrument"].get("grip"):
        seen.add(f"{grip['picture']}.webp")
    if lost := sorted(seen - files.keys()):
        return f"{lost[0]}: it is shown, and it is not there"
    if left := sorted(n for n in files if n.startswith("lesson-") and n not in seen):
        return f"{left[0]}: nothing shows it"
    i = t["instrument"]
    if "board.webp" in files:
        if "board" not in i:
            return "board.webp: there is no instrument.board to say where its keys are"
        (w, h), (a, b) = webp(files["board.webp"]), i["board"]["size"]
        if abs(w * b / (h * a) - 1) > 0.02:
            return f"board.webp: {w}×{h} pixels do not have the shape of instrument.board.size, {a:g}×{b:g}"
    if "grip" in i:
        (w, h), (a, b) = webp(files[f"{i['grip']['picture']}.webp"]), i["grip"]["size"]
        if abs(w * b / (h * a) - 1) > 0.02:
            return f"instrument.grip.size: the picture is {w}×{h}, and not {a:g}×{b:g}"
    if "model.glb" in files:
        if "board" not in i:
            return "model.glb: there is no instrument.board to say what its parts are"
        used = {x for p in i.get("positions", ()) for x in (*p["press"], *p.get("half", ()))}
        if e := solid(files["model.glb"], used):
            return f"model.glb: {e}"
    if ("tones" in i) != ("voice.mp3" in files):
        return "instrument.tones and voice.mp3 go together: the notes of the guide, and where each one is"
    if i.get("tones"):
        try:
            long = mp3(files["voice.mp3"])[1]
        except Fault as e:
            return f"voice.mp3: {e}"
        if long > 60 or any(
            n["at"] + n["loop"][1] > long or n["loop"][0] >= n["loop"][1] for n in i["tones"]
        ):
            return "instrument.tones: some of them are not inside voice.mp3 (a minute at the most)"
    if ("line" in i) != ("line.mp3" in files):
        return "instrument.line and line.mp3 go together: the notes with which the guide phrases, and where each one is"
    if "line" in i:
        if "tones" not in i:
            return "instrument.line: voice.mp3 is needed as well, for a note alone and for chords"
        try:
            long = mp3(files["line.mp3"])[1]
        except Fault as e:
            return f"line.mp3: {e}"
        L = i["line"]["tones"]
        if long > 60 or any(n["at"] + n["cycle"] * n["cycles"] / 44100 > long for n in L):
            return "instrument.line: some of them are not inside line.mp3 (a minute at the most)"
        if [n["midi"] for n in L] != sorted({n["midi"] for n in L}):
            return "instrument.line: its notes go from the lowest to the highest"
    all_ = set(spoken(t))
    # “the-stave|The first”: said in another way in that lesson than in the rest
    there = {
        f"{l['id']}|{s}"
        for l in t.get("lessons", ())
        for s in (l["title"], *(y for p in l.get("steps", ()) for y in told(p)))
    }
    for lang in languages:
        said = x.get(f"{lang}.json", {})
        if lost := sorted(all_ - said.keys() - {i["name"]}):
            return f"{lang}.json: {len(lost)} sentences are not there, for example {show(lost[0])}"
        if left := sorted(said.keys() - all_ - there):
            return f"{lang}.json: {len(left)} are not said by the teacher, for example {show(left[0])}"
        if odd := next((k for k, v in said.items() if gaps(k) != gaps(v)), None):
            return f"{lang}.json: the gaps are not the same in {show(odd)}"
    return None


def untidy(named):
    """The app takes away what cannot be seen, and then the sentences of one language would not be found in the other"""
    name, x = named
    for s in strings(x):
        if s != tidy(re.sub(r"\s+", " ", s)):
            return f"{name}: there are spaces or signs to spare in {show(s)}"


def strings(x):
    if isinstance(x, str):
        yield x
    for v in x.values() if isinstance(x, dict) else x if isinstance(x, list) else ():
        yield from strings(v)
    if isinstance(x, dict):
        yield from x


def teacher_of(folder, base, own):
    """The folder `teacher` -> its files, for `site`; None if there is none"""
    d = Path(folder) / "teacher"
    if not d.is_dir():
        return None
    files = {
        p.name: p.read_bytes()
        for p in sorted(d.iterdir())
        if p.suffix.lower() in (".json", ".webp", ".mp3", ".glb")
    }
    langs = [n[:-5] for n in files if re.fullmatch(r"[a-z]{2,3}\.json", n)]
    if base in langs:
        raise Fault(f"teacher/{base}.json: that is the language of teacher.json itself")
    for n in files:
        if not re.fullmatch(FILE, n):
            raise Fault(f"teacher/{n}: use small letters, numbers and hyphens in its name")
        if n.endswith(".json"):  # as short as it can be
            try:
                files[n] = dumps(loads(files[n].removeprefix(b"\xef\xbb\xbf")))
            except ValueError as e:
                raise Fault(f"teacher/{n}: {e}") from None
    if e := tutor(files, langs):
        raise Fault(f"teacher/{e}")
    t = json.loads(files["teacher.json"])
    out = sorted({k for k in uses(t) if not k.startswith("x.")} - own)
    print(f"ok     the teacher, {t['name']}: {len(t['course'])} units, {len(langs) + 1} languages")
    if out:
        print(
            f"       look at this: {len(out)} pieces are not in this library. They have to be among those of the app, or be written with the id of their library: {', '.join(out[:8])}{'…' if len(out) > 8 else ''}"
        )
    return parted(files)


def rows(s):
    return [[round(float(q), 4), round(float(d), 4), m] for q, d, m in s.notes]


# ── Building ────────────────────────────────────────────────────────────────────────────────────


def digest(*parts):
    h = hashlib.sha1()
    for p in parts:
        h.update(p)
    return h.hexdigest()[:12]


def dumps(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def seal(folder, head=None):
    """Writes library.json: who it is, and a mark that changes when anything in the lists does"""
    folder = Path(folder)
    f = folder / "library.json"
    if head is None and not f.exists():
        return None
    head = head or json.loads(f.read_text("utf-8"))
    index = (folder / "index.json").read_bytes()
    lists = [(folder / f"{x}.json").read_bytes() for x in head["languages"][1:]]
    head = {
        "format": "tutti-library",
        "schema": SCHEMA,
        **head,
        "updated": datetime.date.today().isoformat(),
        "revision": digest(index, *lists),
        "pieces": len(json.loads(index)["pieces"]),
    }
    f.write_text(json.dumps(head, ensure_ascii=False, indent=2) + "\n", "utf-8")
    return head


def work(x):
    """A piece with its card and its page, or with what is wrong in it"""
    try:
        return x, x.make()
    except Fault as e:
        return x, e


def worked(pieces):
    """A big library, with every processor there is: counting the frames of an hour of mp3 takes a while"""
    if len(pieces) < 12 or os.environ.get("ONE_BY_ONE"):
        return map(work, pieces)
    with concurrent.futures.ProcessPoolExecutor(min(8, os.cpu_count() or 1)) as all_:
        return list(all_.map(work, pieces, chunksize=4))


def build(folder):
    folder = Path(folder)
    if not (folder / "library.txt").exists():
        raise Fault(
            f"there is no library.txt in {folder.resolve()}. To start one:  python library.py new my-library"
        )
    try:
        lib = notes_of(folder / "library.txt", ABOUT_LIBRARY)
        for k in ("id", "name", "by", "contact", "licence"):
            if k not in lib:
                raise Fault(f"“{k}” is missing")
        if (
            lib["id"] == "tutti"
            or os.environ.get("GITHUB_REPOSITORY", home := OURS.get(lib["id"])) != home
            and home
        ):
            raise Fault(
                f"id: that one is ours. Write another, for example this, which is new:  id: {fresh()}"
            )
    except Fault as e:
        raise Fault(f"library.txt, {e}") from None
    base = lib.get("language", "en")
    found = sorted(
        p
        for p in (folder / "pieces").glob("*")
        if p.suffix.lower() in SCORES and not p.name[: -len(p.suffix)].endswith(".2")
    )
    if not found and not (folder / "teacher").is_dir():  # a teacher may do with the tunes of the app
        raise Fault(f"there are no scores (.musicxml) in {(folder / 'pieces').resolve()}")
    made, bad, ids = [], 0, {}
    for x, page in worked([Piece(p, lib) for p in found]):
        try:
            if not x.id:
                raise Fault("its name needs some plain letter or number")
            if x.id in ids:
                raise Fault(f"its name is too much like that of {ids[x.id]}")
            ids[x.id] = x.path.name
            if isinstance(page, Fault):
                raise page
            made.append((x, *page))
            print(
                f"ok     {x.stem}: {made[-1][1]['duration']:.0f} s, level {made[-1][1]['level']}, {made[-1][2]['bars']} bars"
            )
        except Fault as e:
            bad += 1
            print(f"WRONG  {x.stem}: {e}")
        for w in x.warnings:
            print(f"       look at this: {w}")
    if bad:
        raise Fault(f"{bad} of {len(found)} pieces have to be put right. Nothing has been changed in `site`")
    who = teacher_of(folder, base, set(ids))
    movements(made)
    texts = {}
    for x, *_ in made:
        for k, v in x.texts.items():
            texts.setdefault(k, {})[x.id] = v
    works = {}
    for k, v in lib.items():
        if k.startswith("work."):
            _, w, *tongue = k.split(".")
            if tongue:
                texts.setdefault(tongue[0], {}).setdefault(w, {})["about"] = v
            else:
                works[w] = v
    texts.pop(base, None)
    tmp, to = folder / "site.new", folder / "site"
    if to.exists() and not (to / "library.json").exists():
        raise Fault(f"{to.resolve()} is not a library made by this program: move it somewhere else")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    cards = []
    for x, card, page in made:
        d = tmp / x.id
        d.mkdir()
        x.files["piece.json"] = dumps({**card, **page})
        for n, b in x.files.items():
            (d / n).write_bytes(b)
        cards.append(
            card
            | {
                "size": sum(map(len, x.files.values())),
                "rev": digest(*(b for n, b in sorted(x.files.items()) if n != "piece.json")),
                "words": digest(x.files["piece.json"]),
                "files": {n: len(b) for n, b in x.files.items()},
            }
        )
    cards.sort(key=lambda c: (c["collection"], c["level"], c["title"]))
    index = {"version": 1, "works": works, "pieces": cards}
    if "withdrawn" in lib:
        index["withdrawn"] = re.findall(r"[a-z0-9-]+", lib["withdrawn"])
    if "also" in lib:
        index["also"] = list(dict.fromkeys(re.split(r"[\s,]+", lib["also"].strip(" ,"))))
        for x in index["also"]:
            if not re.fullmatch(THEIRS, x) or x.startswith(lib["id"] + ":"):
                raise Fault(
                    f"library.txt, “also”: “{x}” is not a work of another library. It is the id of that library, a colon and that of the work: btmusicbooks:telemann-canon-1"
                )
    (tmp / "index.json").write_bytes(dumps(index))
    for k, v in texts.items():
        (tmp / f"{k}.json").write_bytes(dumps(v))
    head = {k: lib[k] for k in ("id", "name", "about", "by", "contact", "licence", "moved") if k in lib}
    head |= {"languages": [base, *sorted(texts)], "instruments": sorted({c["instrument"] for c in cards})}
    if who:
        (tmp / "teacher").mkdir()
        for n, b in who.items():
            (tmp / "teacher" / n).write_bytes(b)
        head["teacher"] = {
            "name": json.loads(who["teacher.json"])["name"],
            "revision": digest(*(x for n, b in sorted(who.items()) for x in (n.encode(), b))),
            "files": {n: len(b) for n, b in sorted(who.items())},
        }
    head = seal(tmp, head)
    (tmp / "index.html").write_text(page_of(head, cards), "utf-8")
    (tmp / ".nojekyll").touch()  # GitHub leaves the files as they are
    faults = check(lambda n, most: (tmp / n).read_bytes(), sounds=False)  # they have just been counted
    if faults:
        shutil.rmtree(tmp)
        raise Fault("\n".join(faults))
    shutil.rmtree(to, ignore_errors=True)
    tmp.rename(to)
    size = sum(f.stat().st_size for f in to.rglob("*") if f.is_file()) / MB
    print(f"\n{len(cards)} pieces, {size:.1f} MB, in {to.resolve()}")
    if size > 900:
        print("Look at this: GitHub Pages takes up to 1 GB. Make a second library with part of them")
    return to


def movements(made):
    """sonata-1, sonata-2… with the same title are the movements of a work: the app joins them by their titles"""
    of = {}
    for m in made:
        w = re.fullmatch(r"(.+)-(\d+)", m[1]["id"])
        if w:
            of.setdefault((w[1], m[1]["title"]), []).append((m, int(w[2])))
    for l in of.values():
        if len(l) > 1:
            for (x, card, _), n in l:
                card["title"] += f" · {n}"
                for v in x.texts.values():
                    if "title" in v:
                        v["title"] += f" · {n}"


def page_of(head, cards):
    """The page that people see when they open the address of the library in a browser"""
    e = html.escape
    c = cards[0]["palette"] if cards else ("#1f5f6b", "#e0a050")
    what, how = (
        ("a library of pieces", f"{len(cards)} pieces. ") if cards else ("the library of a teacher", "")
    )
    by = "".join(
        f"<li><b>{e(p['title'])}</b> <span>{e(' · '.join(x for x in (p['composer'], p['subtitle']) if x))}</span></li>"
        for p in cards
    )
    return f"""<!doctype html>
<html lang="{head["languages"][0]}">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(head["name"])} · Tutti Academy</title>
<style>
body {{ margin: 0; background: #0c2027; color: #f7f0e1; font: 18px/1.5 system-ui, sans-serif; }}
header {{ padding: 12vh 24px 40px; background: linear-gradient({c[0]}, {c[1]}); }}
header > *, main {{ max-width: 680px; margin-inline: auto; }}
h1 {{ font-size: clamp(34px, 8vw, 60px); line-height: 1.05; margin-block: 0 12px; }}
main {{ padding: 32px 24px 80px; }}
code {{ display: block; padding: 14px 18px; border-radius: 14px; background: #1c414b; font-size: 18px; overflow-wrap: anywhere; user-select: all; }}
ul {{ list-style: none; padding: 0; }}
li {{ padding: 12px 0; border-bottom: 1px solid #ffffff1c; }}
span, small {{ color: #a8bfc2; }}
a {{ color: #ffb454; }}
</style>
<header><h1>{e(head["name"])}</h1><p>{e(head.get("about", ""))}</p></header>
<main>
<p>This is {what} for <a href="{APP}">Tutti Academy</a>. To use it, open the app, go to Settings, Libraries, Add a library, and write this address:</p>
<code id="a">the address of this page</code>
<ul>{by}</ul>
<p><small>{how}{e(head["by"])} answers for them: {e(head["contact"])}. Licence: {e(head["licence"])}, unless the piece says otherwise.</small></p>
</main>
<script>document.getElementById("a").textContent = location.href.replace(/[^/]*$/, "")</script>
</html>
"""


# ── Checking ────────────────────────────────────────────────────────────────────────────────────


def loads(b):
    def no(x):
        raise ValueError(f"{x} is not a number")

    return json.loads(b.decode("utf-8"), parse_constant=no)


def check(read, sounds=True):
    """Everything the app would refuse. `read(name, most)` gives back a file of the library"""
    out = []

    def get(name, most, schema):
        try:
            b = read(name, most)
            if len(b) > most:
                raise ValueError(f"{len(b)} bytes, and there is room for {most}")
            x = loads(b)
        except (OSError, ValueError) as e:
            out.append(f"{name}: {e}")
            return None
        if e := wrong(x, SCHEMAS[schema]):
            out.append(f"{name}{e if e[0] in '.[' else ' ' + e}")
            return None
        return x

    head = get("library.json", HEAD, "library")
    index = head and get("index.json", LIST, "index")
    if not index:
        return out
    if head["schema"] > SCHEMA:
        return ["library.json: it was made with a newer version of this program"]
    if head["pieces"] != len(index["pieces"]):
        out.append(f"library.json says {head['pieces']} pieces, and index.json has {len(index['pieces'])}")
    for x in head["languages"][1:]:
        get(f"{x}.json", WORDS, "texts")
    if who := head.get("teacher"):
        files = {}
        for n, size in who["files"].items():
            try:
                files[n] = read(f"teacher/{n}", room(n))
                if len(files[n]) != size:
                    raise ValueError(f"it has {len(files[n])} bytes, and library.json says {size}")
            except (OSError, ValueError) as e:
                out.append(f"teacher/{n}: {e}")
        if len(files) == len(who["files"]) and (
            e := tutor(files, [n[:-5] for n in files if re.fullmatch(r"[a-z]{2,3}\.json", n)])
        ):
            out.append(f"teacher/{e}")
    seen = set()
    for c in index["pieces"]:
        id = c["id"]
        if id in seen:
            out.append(f"{id}: it is twice in index.json")
        seen.add(id)
        p = get(f"{id}/piece.json", SIZES["piece.json"], "piece")
        if e := p and sense(c, p):
            out.append(f"{id}: {e}")
        for n, size in c.get("files", {}).items():
            if n == "piece.json" or not sounds and n.endswith("mp3"):
                continue
            try:
                b = read(f"{id}/{n}", SIZES[n])
                if len(b) != size:
                    raise ValueError(
                        f"it has {len(b)} bytes, and index.json says {size}: is it half uploaded?"
                    )
                if n.endswith(".mp3") and mp3(b)[1] > LONGEST:
                    raise ValueError("it is too long")
                if n.endswith("xml") and b[:2] == b"PK":
                    raise ValueError("it is compressed")
            except (OSError, ValueError, Fault) as e:
                out.append(f"{id}/{n}: {e}")
    return out


def address(x):
    """name/library, github.com/name/library or the address itself -> https://name.github.io/library/"""
    x = x.strip()
    m = re.fullmatch(r"(?:https://)?(?:www\.)?(?:github\.com/)?([\w-]+)/([\w.-]+?)/?", x)
    if m:
        return f"https://{m[1].lower()}.github.io/{m[2]}/"
    if "://" not in x:
        x = ("http://" if re.match(r"localhost|127\.", x) else "https://") + x
    return re.sub(r"(library\.json|index\.html)?$", "", re.sub(r"[?#].*", "", x)).rstrip("/") + "/"


class Still(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, to):
        raise OSError(
            f"it sends elsewhere, to {to}. The app does not follow: give people that address instead"
        )


def online(url):
    """Reads a published library, and complains about what stops the app from reading it"""
    door = urllib.request.build_opener(Still)
    said = []

    def read(name, most):
        r = urllib.request.Request(
            url + name, headers={"Origin": "https://example.org", "User-Agent": "library-check"}
        )
        try:
            with door.open(r, timeout=30) as f:
                if f.headers.get("Access-Control-Allow-Origin") not in ("*", "https://example.org"):
                    if not said:
                        said.append(1)
                        raise OSError(
                            "this site does not let other pages read its files (the header Access-Control-Allow-Origin: * is missing), so the app cannot open them. GitHub Pages does"
                        )
                return f.read(most + 1)
        except urllib.error.HTTPError as e:
            raise OSError(
                f"the site says {e.code}"
                + (": it is not there. A new site takes a few minutes to appear" if e.code == 404 else "")
            ) from None
        except urllib.error.URLError as e:
            raise OSError(f"no answer ({e.reason})") from None

    return read


# ── The rest of the commands ────────────────────────────────────────────────────────────────────

ALPHABET = "abcdefghijklmnopqrstuvwxyz234567"
LIBRARY_TXT = """# This page says who your library is. After each colon, write what it asks for.
# The lines that begin with # are explanations: the program does not read them.

# Never change this once people use your library: their progress hangs from it.
id: {id}

name: {name}
about: {about}

# Who answers for it, and where to write if something is wrong: an https address or an e-mail. Everybody will see them.
by: {by}
contact: {contact}

# The language you write in: en, es, fr, de…
language: en

# The licence of what you publish, for the pieces that do not say another. The usual ones:
#   CC0-1.0        do as you like with it
#   CC-BY-4.0      do as you like, saying that it is mine
#   CC-BY-SA-4.0   the same, and what you make with it has to be as free
licence: {licence}

# The instrument of the pieces that do not say another
instrument: Flute
"""
README = """Put here, for each piece, files with the same name and these endings:

  minuet.musicxml      the score: the only one that is needed (.mxl is fine too)
  minuet.txt           title, composer, where it comes from… (see example.txt)
  minuet.mp3           the accompaniment, without the solo instrument
  minuet.bars.txt      if the tempo moves: the second at which each bar begins
  minuet.guide.mp3     the solo instrument on its own, as long as the accompaniment
  minuet.sample.mp3    some twenty seconds, to know what it is about
  minuet.2.musicxml    the second voice of a duet (without an mp3: the app plays it)

The name of the score is for ever: people's progress hangs from it.
This file and example.txt are not read. You can delete them.
"""
EXAMPLE = """# Copy this page with the name of your score: minuet.txt for minuet.musicxml.
# Only `rights` is compulsory; delete the lines you do not need.

title: Minuet in G
subtitle: From the notebook for Anna Magdalena Bach
composer: Christian Petzold
about: Two or three sentences for whoever is going to play it: what it is, and what to watch.

# Where the music comes from, and why it may be published
rights: Work in the public domain (1725). Typed by me from the manuscript.
licence: CC0-1.0

# With an mp3: beats a minute, and the second at which the first bar begins
bpm: 104
starts: 0.6

# From 1 (first notes) to 5. Without it, the program works it out
level: 2
# yes: it can also be seen in the children's mode, if the grown-ups allow it
children: no
"""


def fresh():
    return "".join(secrets.choice(ALPHABET) for _ in range(12))


def new(folder):
    folder = Path(folder)
    if (folder / "library.txt").exists():
        raise Fault(f"there is already a library in {folder.resolve()}")
    ask = sys.stdin.isatty()

    def of(question):
        try:
            return ask and input(f"{question} ").strip() or FILL
        except EOFError:  # nobody is there
            return FILL

    said = {
        "name": of("What will your library be called?"),
        "about": of("What is in it? (a sentence)"),
        "by": of("Who makes it? (a name that everybody will see)"),
        "contact": of("Where can people write if something is wrong? (an e-mail or an https address)"),
        "licence": "CC-BY-SA-4.0",
    }
    (folder / "pieces").mkdir(parents=True, exist_ok=True)
    (folder / "library.txt").write_text(LIBRARY_TXT.format(id=fresh(), **said), "utf-8")
    (folder / "pieces/README.txt").write_text(README, "utf-8")
    (folder / "pieces/example.txt").write_text(EXAMPLE, "utf-8")
    mine = Path(__file__).resolve()
    if not (folder / "library.py").exists():
        shutil.copy(mine, folder / "library.py")
    print(
        f"\nDone: {folder.resolve()}\n"
        "  1. Open library.txt and finish it.\n"
        "  2. Put your scores in the folder pieces (its README.txt says how).\n"
        "  3. python library.py build"
    )


class Lend(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *a):
        pass


def lend(folder, port=8000):
    to = Path(folder)
    to = to if (to / "library.json").exists() else to / "site"
    if not (to / "library.json").exists():
        raise Fault("there is nothing to try yet:  python library.py build")

    def handler(*a):
        return Lend(*a, directory=str(to))

    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as s:
        print(
            f"In Chrome or Edge, on this computer, open  {APP}\n"
            f"Settings, Libraries, Add a library, and write:  localhost:{port}\n\n"
            "If the browser asks whether that page may reach this computer, say yes.\n"
            "Leave this window open while you try it. To finish: Ctrl+C",
            flush=True,
        )
        try:
            s.serve_forever()
        except KeyboardInterrupt:
            pass


def schemas(folder):
    for k, v in SCHEMAS.items():
        v = {"$schema": "http://json-schema.org/draft-07/schema#", "title": k, **v}
        (Path(folder) / f"{k}.json").write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n", "utf-8")


def main(args):
    what, rest = (args[0], args[1:]) if args else ("build" if Path("library.txt").exists() else "new", [])
    if what == "new":
        new(rest[0] if rest else "my-library")
    elif what == "build":
        build(rest[0] if rest else ".")
        print("To try it before publishing:  python library.py try")
    elif what == "try":
        lend(rest[0] if rest else ".", int(rest[1]) if len(rest) > 1 else 8000)
    elif what == "check" and rest:
        d = Path(rest[0])
        here = d if (d / "library.json").exists() else d / "site"
        if d.is_dir():
            if not (here / "library.json").exists():
                raise Fault("there is nothing to look at yet:  python library.py build")
            faults = check(lambda n, most: (here / n).read_bytes())
        else:
            url = address(rest[0])
            print(f"Looking at {url} …")
            faults = check(online(url))
        if faults:
            raise Fault(
                "\n".join(faults[:40]) + (f"\n… and {len(faults) - 40} more" if len(faults) > 40 else "")
            )
        print("Everything is right: the app can open it.")
    elif what == "schemas" and rest:
        schemas(rest[0])
    else:
        print(__doc__)


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    os.chdir(Path(__file__).resolve().parent if len(sys.argv) == 1 else ".")
    code = 0
    try:
        main(sys.argv[1:])
    except Fault as e:
        print(f"\n{e}")
        code = 1
    if len(sys.argv) == 1 and sys.stdin.isatty():
        input("\nPress Enter to close.")
    sys.exit(code)
