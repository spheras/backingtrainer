"""Books of flute studies for duos.py, which makes them: only what each study is, how it goes and what is said of it.
In these books the comma of the print is copied as `!,!`: it is where the author asks for air."""

GARIBOLDI = dict(composer="Giuseppe Gariboldi", collection="Studies")

# (number, key, name, what goes to the recipe, level, what is said of it)
MIGNONNES = [
    (
        1,
        "C major",
        "Allegro moderato",
        dict(bpm=104),
        3,
        "A calm tune and, in the middle, quavers in fours: two slurred, two short. Practise that pattern on a single note first; when the tongue has it, add the fingers. The commas say where to breathe.",
    ),
    (
        2,
        "A minor",
        "Allegretto",
        dict(bpm=116),
        3,
        "It begins by falling a fifth under a slur: keep the air going so that the low note speaks as easily as the high one. The dotted quavers near the end grow little by little, first high and then an octave lower.",
    ),
    (
        3,
        "G major",
        "Moderato",
        dict(bpm=92),
        3,
        "Long notes tied over the bar line, which you have to hold to the end, and then a game: the D stays still while the notes above it move. Lean on those that move and let the D be only an echo.",
    ),
    (
        4,
        "E minor",
        "Allegretto",
        dict(bpm=99, beat=1.5),
        2,
        "Two wide beats to a bar. The dotted groups in the middle have three notes: long, very short, short; say them aloud before playing them. The last part is all staccato, light and with no more air than a whisper needs.",
    ),
    (
        5,
        "F major",
        "Andante",
        dict(bpm=63),
        3,
        "Triplets that hang from a tied note: do not play the tie again, only feel the beat inside it and move on. Set a slow, steady pulse; there is time for everything, even for the small swells of the print.",
    ),
    (
        6,
        "D minor",
        "Andantino",
        dict(bpm=76),
        2,
        "A song that starts in the minor, sees the sun in the major and comes back. Colour is the exercise: darker sound at both ends, clearer in the middle. When E keeps returning between other notes, bring out the ones that go down.",
    ),
    (
        7,
        "D major",
        "Allegro",
        dict(bpm=144),
        3,
        "First a waltz in long lines up to the highest G; then runs of four quavers that begin after a rest. Breathe in that rest, quickly and quietly, and arrive at the note after the bar line as if it were the only one.",
    ),
]

PRINTS = {
    "gariboldi-131": "Old edition in the public domain: Études mignonnes op. 131 by Giuseppe Gariboldi (Alphonse Leduc, Paris, 1877), copied note by note for this app from the one in the Bibliothèque nationale de France.",
}


def book(id, title, opus, rows, look, **common):
    """The entries of a whole book: `gariboldi-131-1` is made from scores/abc/gariboldi-131-01.abc"""
    return [
        dict(
            common,
            **look,
            **how,
            id=f"{id}-{n}",
            abc=f"{id}-{n:02}",
            title=f"{title} No. {n}",
            subtitle=f"{key} · {name} · {opus}",
            level=level,
            about=about,
            rights=PRINTS[id],
        )
        for n, key, name, how, level, about in rows
    ]


LIST = book(
    "gariboldi-131",
    "Étude mignonne",
    "Op. 131",
    MIGNONNES,
    dict(palette=("#3b2347", "#c07fa0", "#ffeecb"), ambience="petals"),
    **GARIBOLDI,
)
