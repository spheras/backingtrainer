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
    (
        8,
        "B minor",
        "Molto moderato",
        dict(bpm=72),
        3,
        "Each phrase climbs, leans on a long note and lets it go. Give your best sound to the note that leans, not to the one before. In the middle, small murmurs around F sharp accompany a slow melody: play the lone notes as a singer and the murmur as a guitar.",
    ),
    (
        9,
        "B flat major",
        "Andantino mosso",
        dict(bpm=76, tempo={40: 92}),
        3,
        "Triplets and dotted quavers side by side: the first divide the beat in three, the second in four, and they must not become the same thing. Then it goes a little faster and it is all for the tongue: light, close to the teeth, with the air never stopping.",
    ),
    (
        10,
        "G minor",
        "Andante mosso",
        dict(bpm=81, beat=1.5),
        3,
        "A sad song that sways in two. The first time it climbs to D, the second to the high F: keep something back for that one. The semiquavers come only at the end; begin the study at a speed that suits them.",
    ),
    (
        11,
        "A major",
        "Andante",
        dict(bpm=66, tempo={31: 80, 47: 66}),
        3,
        "Three characters: a broad song, a dark march in the minor and a passage of murmurs. In the march the short notes are very short and stick to the next one. At the end, a long E fades down to the low A: count the beats and do not let the pitch sink with the sound.",
    ),
    (
        12,
        "F sharp minor",
        "Tempo di Valzer",
        dict(bpm=152),
        3,
        "A concert waltz: lean on the first beat and let the other two float. Later, slurred pairs jump from a low C sharp to notes that climb higher and higher; loosen the lips for the low one and let the air do the jump. The last note is a very high F sharp.",
    ),
    (
        13,
        "E flat major",
        "Andantino",
        dict(bpm=84, beat=1.5),
        3,
        "Three wide beats, each with three quavers inside. A lullaby full of tiny swells: make them with the air, without moving the head. Where the notes begin off the beat, keep the pulse with your foot and do not hurry to fill the gaps.",
    ),
    (
        14,
        "C minor",
        "Allegretto grazioso",
        dict(bpm=88),
        2,
        "Grace is in the endings: the first note leans, the second hardly weighs, and then there is silence. Do not hold the short note; the rest is part of the tune. After it, two slurred and two staccato quavers, over and over: always the same length for the short ones.",
    ),
    (
        15,
        "C major",
        "Moderato",
        dict(bpm=84, tempo={21: 92}),
        3,
        "An elegant tune with dotted upbeats: the short note belongs to the one that follows. In the second part, a little quicker, scales of semiquavers join one bar to the next. Practise them backwards too, from the last note, so that they arrive in time and without a push.",
    ),
    (
        16,
        "G major",
        "Allegretto",
        dict(bpm=93, beat=1.5),
        3,
        "The same B, repeated, has to go somewhere: make it grow towards the next bar. Then come playful turns, three quick notes that fall on a long one, and at the end long slurs of semiquavers around B and F sharp. Even fingers first, speed later.",
    ),
    (
        17,
        "E minor",
        "Allegro",
        dict(bpm=116),
        3,
        "A joke in a low voice: single quavers with a rest behind each, and suddenly a slurred twist with an accent. The same joke is told in the major, with G sharp, and again in the minor. Look for the G in every bar before you begin: it is what changes the face of the music.",
    ),
    (
        18,
        "D major",
        "Allegro brillante",
        dict(bpm=96, beat=1.5),
        3,
        "Notes as short as drops, each with its rest: the tongue lets the air out and the belly stops it. Feel one beat to the bar, or it will sound like a clock. The middle part sings, and it is there to let you rest from so much pecking.",
    ),
    (
        19,
        "A minor",
        "Moderato",
        dict(bpm=88),
        3,
        "First, quavers under slurs that cross the bar line: play to the end of the slur, not to the end of the bar. Afterwards a small turn, E F E, goes round and round while single notes jump out above it. Keep the turn soft and let the jumps be heard.",
    ),
    (
        20,
        "F major",
        "Andante cantabile",
        dict(bpm=63),
        3,
        "The last one gathers what the book has taught: a song with two small notes that decorate it without stopping it, runs that come down in little steps, a middle part in B flat and an ending with echoes. Learn the song first without the small notes, and then put them in without changing its rhythm.",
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
