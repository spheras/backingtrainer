"""Music written for the recorder, or fit for it as it stands: the library of its teacher (`THEIRS` in bt/build.py, bt/shelf.py). DUOS are played by duos.py (alone or for two) and WITH by recital.py; bt/firsts.py hands them over.
The scores, in scores/abc, are written as they sound: a soprano recorder goes from C5 to A6, an octave above what is read."""

import re
from pathlib import Path

from . import french

OURS = dict(collection="For the recorder")
PDMX = "a transcription of the MuseScore community in the PDMX dataset"

SUSATO = dict(
    OURS,
    composer="Tielman Susato",
    beat=1,
    level=2,
    pedal=False,
    palette=("#5b3216", "#c98f3c", "#fff0c2"),
    ambience="confetti",
    rights="Work in the public domain: Het derde musyck boexken (Danserye), Antwerp, 1551. The four voices are those of Susato, from a transcription of the MuseScore community in the PDMX dataset, marked as in the public domain, written in notes of half their length; the third dance is a fourth higher. The instruments, the lute, the drum, the breaths and the loud and soft are ours, CC BY-SA 4.0.",
)

WITH = [
    dict(
        OURS,
        id="schiarazula-marazula",
        abc="schiarazula-marazula",
        title="Schiarazula Marazula",
        subtitle="Il primo libro de balli, 1578 · with drum",
        composer="Giorgio Mainerio",
        key="a",
        bpm=138,
        beat=1,
        level=1,
        pedal=False,
        palette=("#5a2418", "#d0762f", "#ffe3a8"),
        ambience="sparks",
        rights=f"Tune in the public domain, copied from {PDMX}, given to the public domain (CC0), and moved a fourth down, to A minor, where all its notes are easy. The drone, the second voice, the lute, the drum, the breaths and the loud and soft are ours, CC BY-SA 4.0.",
        about="A dance from Friuli, in the north of Italy, with only six notes: G, A, B, C, D and E. The drum calls you, and you go round three times: the first almost alone, then with a viola and a lute, and at last with a tambourine too. Keep the three equal notes short, like steps on a wooden floor.",
    ),
    dict(
        OURS,
        id="gervaise-bransle-champagne",
        abc="gervaise-bransle-champagne",
        title="Bransle de Champagne",
        subtitle="Numbers 9 and 10 · Sixième livre de danceries, 1555",
        composer="Claude Gervaise",
        key="g",
        bpm=192,
        beat=2,
        level=2,
        pedal=False,
        palette=("#23402c", "#8fa648", "#fbe9b0"),
        ambience="confetti",
        rights=f"Work in the public domain. The four voices are those of Gervaise, from {PDMX}, given to the public domain (CC0), corrected with the print of 1555 (Attaingnant’s widow, Paris). The sharps before the end of the phrases are the ones players used to add. The instruments, the lute, the drum, the breaths and the loud and soft are ours, CC BY-SA 4.0.",
        about="Two dances in a row, one after the other without stopping, as they were danced in a ring: two steps to a bar. Each part comes twice, and nearly always the second time is softer, like an echo; only the last one ends loud. When it goes up to the high F, open the thumb hole only a little and blow gently.",
    ),
    dict(
        OURS,
        id="encina-senora-de-hermosura",
        abc="encina-senora-de-hermosura",
        title="Señora de hermosura",
        subtitle="Song from the Cancionero de Palacio, about 1500",
        composer="Juan del Encina",
        key="d",
        bpm=126,
        beat=1,
        level=1,
        pedal=False,
        palette=("#4a1f2e", "#b5654a", "#f6dcae"),
        ambience="fireflies",
        rights="Work in the public domain. The four voices are those of Juan del Encina (1468–1529), from a transcription for four recorders of the MuseScore community in the PDMX dataset, marked as in the public domain. The instruments, the lute and the loud and soft are ours, CC BY-SA 4.0.",
        about="“Lady of beauty”, says the song, and it has only five notes: D, E, F, G and A. There are four lines of five bars: take a good breath and send the air slowly to the last long note. At first only a lute and a cello go with you; the second time the other strings come in, and each of them sings a tune of its own.",
    ),
    dict(
        SUSATO,
        id="susato-danserye-1",
        abc="susato-danserye-1",
        title="Dances from the Danserye · 1",
        subtitle="Ronde VII · Il estoit une fillette",
        key="g",
        bpm=104,
        about="“There was a little girl”: a song so well known that people danced it. Nearly every phrase lasts two bars, and at the end of each one you breathe. In the third part the quavers go in pairs, down and up: tongue them all, short and light.",
    ),
    dict(
        SUSATO,
        id="susato-danserye-2",
        abc="susato-danserye-2",
        title="Dances from the Danserye · 2",
        subtitle="Hoboecken dans",
        key="d",
        bpm=126,
        about="Hoboken is a village beside Antwerp, the city where Susato had his printing house. It is danced in three, and the tune starts on the last beat, as if it jumped in. In the middle it goes down to low C, and at the end of each round to C sharp: cover the holes well and blow gently.",
    ),
    dict(
        SUSATO,
        id="susato-danserye-3",
        abc="susato-danserye-3",
        title="Dances from the Danserye · 3",
        subtitle="Ronde III",
        key="g",
        bpm=100,
        about="The last one, to end the ball. The same idea comes three times in a row, each time one step lower: once you have the first, you have them all. Some of its long notes start at the end of a bar and go on into the next: do not tongue them again.",
    ),
]

CHEDEVILLE = [
    dict(
        OURS,
        id=f"chedeville-suite-{k}",
        abc=f"chedeville-suite-{k}",
        title=f"First Suite · {k}",
        subtitle=f"{name} · Premier recueil, about 1732",
        composer="Esprit Philippe Chédeville",
        key="C",
        bpm=bpm,
        beat=1,
        level=2,
        pedal=False,
        palette=("#3f4f2a", "#b9a64c", "#fff4cf"),
        ambience="petals",
        rights="Work in the public domain, copied for this app from the old print: Premier recueil de vaudevilles, menuets, contredanses et autres airs choisis pour la musette, Paris, about 1732 (library of Toulouse, in the Internet Archive). The print does not say who chose the tunes; it was sold by Chédeville the elder. The tune and the bass are those of the print, the tune an octave higher, as a soprano recorder sounds; four small signs that look like a v are left out. The right hand of the harpsichord is ours, worked out from the figures of the print, and so are the breaths and the loud and soft, CC BY-SA 4.0.",
        about=about,
    )
    for k, (name, bpm, about) in enumerate(
        [
            (
                "Vaudeville",
                126,
                "A vaudeville was a tune that everybody in Paris could sing. This one moves by step, with only a few jumps. In the old book the trills are little crosses; here they are marked tr: learn it first without them, and put them in when the notes come by themselves.",
            ),
            (
                "Ne m’entendez-vous pas",
                132,
                "“Don’t you hear me?” says the song. The first half is a question asked twice. In the second half you climb to the high G: give it more air, and never a harder tongue.",
            ),
            (
                "Bourrée",
                160,
                "A bourrée begins with one short step before the bar. Say “and ONE” and let that first note jump into the next. Nearly everything is on neighbouring notes, so it can go quite fast.",
            ),
            (
                "Menuet",
                126,
                "Three beats in a bar and small steps, as people danced it at court. Two bars make one long step: feel the first beat of every other bar and the tune will walk by itself.",
            ),
            (
                "D’une main je tiens mon pot",
                138,
                "“In one hand I hold my jug”: a song for the table. It starts on the low G twice, like somebody knocking on the wood, and goes up a whole octave before the end.",
            ),
            (
                "Tes beaux yeux, ma Nicole",
                132,
                "“Your lovely eyes, my Nicole.” It opens with a jump of a fifth to a long high G: prepare the air before you go, and come down the steps slowly. In the second half you go down to the low G, and two notes later you are on the high one again.",
            ),
            (
                "Vaudeville",
                104,
                "The one with the smallest notes: twice in the first half, after a dotted note, come two quick ones that slide into the next bar. Clap that place slowly before you play it. The rest is a tune that turns around the same few notes.",
            ),
            (
                "Menuet",
                126,
                "It begins like a top that spins: one long note and three short ones. In the second half you jump up to the G and back again; keep the D the same on both sides of the jump.",
            ),
            (
                "Cotillon",
                138,
                "A cotillon was the dance of the whole room, in a ring. In the middle the same four notes come down three times, one after another, like going round and round: begin softly and grow until the tune comes back.",
            ),
            (
                "Menuet",
                126,
                "It goes up the chord of C in three steps, C, E, G, and runs down again. The first half is said loud and then soft, like an echo. The second half does the opposite: the same four bars come back louder, and this time they close the door.",
            ),
            (
                "Bourrée",
                152,
                "The liveliest one: almost a whole scale comes running down from the high G. In the second half the bass stops and leaves you alone for a moment, jumping between G and D. Keep counting!",
            ),
            (
                "Menuet",
                126,
                "The last dance and the longest: its first eight bars come back at the end. In the middle, the G and the D answer each other like two people bowing. Let the last note ring; the suite is over.",
            ),
        ],
        1,
    )
]
WITH += CHEDEVILLE

DUOS = [
    dict(
        OURS,
        id="rathgeber-menuett",
        abc="rathgeber-menuett",
        title="Menuett",
        subtitle="Little duets",
        composer="Valentin Rathgeber",
        bpm=108,
        level=2,
        palette=("#4b2f63", "#c39ad0", "#fff0cf"),
        ambience="petals",
        rights="Work in the public domain, by Valentin Rathgeber (1682–1750). Copied from a transcription for two recorders of the MuseScore community in the PDMX dataset, marked as in the public domain; the breaths and the loud and soft are ours.",
        about="Father Rathgeber was a monk who liked to make people laugh at table. The two recorders walk hand in hand, a third or a sixth apart. Each phrase begins on the last beat of a bar: breathe just before it.",
    ),
    dict(
        OURS,
        id="krieger-minuet-duet",
        abc="krieger-minuet-duet",
        title="Minuet in A minor, for two",
        subtitle="Sechs musicalische Partien, 1697 · originally for harpsichord",
        composer="Johann Krieger",
        bpm=108,
        level=2,
        palette=("#3a2f28", "#b08d63", "#f7ebd0"),
        ambience="fireflies",
        rights="Work in the public domain, from a transcription of the MuseScore community in the PDMX dataset, given to the public domain (CC0). Arranged for two recorders for this app: the second one has the left hand of the harpsichord, two or three octaves higher. The arrangement, the breaths and the loud and soft are ours, CC BY-SA 4.0.",
        about="When one of the two holds a long note the other one walks, a step on each beat, so that the music never stops. The tune says something and repeats it one step lower, like an echo. Learn both parts: the lower one is a tune too.",
    ),
    dict(
        OURS,
        id="so-treiben-wir-den-winter-aus",
        abc="so-treiben-wir-den-winter-aus",
        title="So treiben wir den Winter aus",
        subtitle="So we drive the winter out · Germany, 1545",
        composer="Traditional",
        key="d",
        bpm=138,
        level=1,
        palette=("#2b4a6b", "#8fc3a1", "#fff3b8"),
        ambience="snow",
        rights="Tune of 1545 in the public domain. The tune is copied from a transcription of the MuseScore community in the PDMX dataset, marked as in the public domain; the second voice, the breaths and the loud and soft are ours, CC BY-SA 4.0.",
        about="At the end of the winter, children walked through the streets singing and carried a straw man out of the town: that was the winter. The song has four lines, and each line is one breath. The second time begins softly, as if they came from another street.",
    ),
]

# NIGHTINGALE
NIGHTINGALE = [
    dict(
        OURS,
        id=f"van-eyck-nightingale-{k}",
        abc=f"van-eyck-nightingale-{k}",
        title=f"The English Nightingale · {k}",
        subtitle=f"{name} · Der Fluyten Lust-hof, 1649",
        composer="Jacob van Eyck",
        key="C",
        bpm=bpm,
        beat=1,
        level=level,
        palette=("#1f3a33", "#7fae7a", "#fdf3c8"),
        ambience="fireflies",
        rights="Work in the public domain, copied note by note for this app from the first print, Der Fluyten Lust-hof, Amsterdam, 1649, in the facsimile of the National Library of Scotland (scan: CC BY-NC-SA 2.5 Scotland); one bar of the second variation, where the print does not add up, has been put right. The breaths and the loud and soft are ours. Our copy is CC BY-SA 4.0.",
        about=about,
    )
    for k, name, bpm, level, about in [
        (
            1,
            "Theme",
            96,
            3,
            "An English song about a nightingale that sings in the wood. In the second half the bird itself comes: a long note, then the same note again and again, now nearer and now farther away. The last long note is only for the end.",
        ),
        (
            2,
            "Modo 2",
            88,
            4,
            "The tune is still there, but now it jumps: a high note, and two or three low ones below that answer it like another bird. Play the high ones singing and the low ones light. When the B and the G knock, it is the nightingale again.",
        ),
        (
            3,
            "Modo 3",
            72,
            5,
            "All the bird’s little notes at once: runs, shakes and the same note over and over. Learn it slowly, four notes at a time, with a soft “did’ll did’ll”, and look for the tune, which hides in the first note of each four.",
        ),
    ]
]
DUOS += NIGHTINGALE

# DAPHNE
DAPHNE = [
    dict(
        OURS,
        id=f"van-eyck-daphne-{k}",
        abc=f"van-eyck-daphne-{k}",
        title=f"Doen Daphne · {k}",
        subtitle=f"{name} · Der Fluyten Lust-hof, 1649",
        composer="Jacob van Eyck",
        key="d",
        bpm=bpm,
        beat=1,
        level=level,
        palette=("#2b3f2a", "#a8a24e", "#fbeecb"),
        ambience="petals",
        rights="Work in the public domain, copied note by note for this app from the first print, Der Fluyten Lust-hof, Amsterdam, 1649, in the facsimile of the National Library of Scotland (scan: CC BY-NC-SA 2.5 Scotland); one doubtful rhythm of the fourth part has been put right, and three bar lines that are missing. The breaths and the loud and soft are ours. Our copy is CC BY-SA 4.0.",
        about=about,
    )
    for k, name, bpm, level, about in [
        (
            1,
            "Theme",
            108,
            2,
            "In the story, Daphne runs from Apollo and turns into a laurel tree. The song is in three, sad and quick at once. It has three parts, and each one is said twice: the second starts up on the high F, so take a full breath before it.",
        ),
        (
            2,
            "Modo 2",
            96,
            3,
            "The same tune with quavers between its steps. Keep the three beats of the theme in your head and let the little notes fall inside them. The low D and C must speak softly: warm air, and all the holes well closed.",
        ),
        (
            3,
            "Modo 3",
            84,
            4,
            "Daphne begins to run. Two quick notes slip in among the quavers, now before, now after: say the rhythm aloud first. In the second part the tune leaps up and down over more than an octave.",
        ),
        (
            4,
            "Modo 4",
            76,
            5,
            "The chase. Every part is varied twice, and in the last one there are whole bars without a rest, so plan your breaths before you begin. Towards the end the theme comes back for a moment, plain, as if to remember her.",
        ),
    ]
]
DUOS += DAPHNE

# MASCO
MASCO = [
    dict(
        OURS,
        id="van-eyck-prins-robbert",
        abc="van-eyck-prins-robbert",
        title="Prince Rupert’s Masque, for two recorders",
        subtitle="Prins Robbert Masco · Der Fluyten Lust-hof, 1649",
        composer="Jacob van Eyck",
        key="d",
        bpm=104,
        beat=1,
        level=3,
        palette=("#5a3a10", "#d1a13a", "#fff3cf"),
        ambience="fireflies",
        rights="Work in the public domain, copied note by note for this app from the first print, Der Fluyten Lust-hof, Amsterdam, 1649, in the facsimile of the National Library of Scotland (scan: CC BY-NC-SA 2.5 Scotland). The breaths and the loud and soft are ours. Our copy is CC BY-SA 4.0.",
        about="One of the very few pieces that van Eyck wrote for two recorders. It is a dance from London, named after a prince who fought on horseback. The two voices take turns: first yours has the quick notes, and afterwards it is the other one that runs. Learn both, and change with a friend.",
    ),
]
DUOS += MASCO

# PURCELL
PURCELL = [
    dict(
        OURS,
        id="purcell-two-in-one",
        abc="purcell-two-in-one",
        title="Two in one upon a ground",
        subtitle="Dioclesian, 1690 · canon for two recorders and bass",
        composer="Henry Purcell",
        key="g",
        bpm=112,
        beat=1,
        level=4,
        pedal=False,
        palette=("#2a2440", "#8a7bb5", "#fbe9c6"),
        ambience="stars",
        rights="Work in the public domain. The two recorders and the ground from a transcription of the MuseScore community in the PDMX dataset, given to the public domain (CC0), compared with another one, and moved so that a soprano recorder reaches every note. The harpsichord, the breaths and the loud and soft are ours, CC BY-SA 4.0. The second recorder is heard here on a flute.",
        about="Two in one: two players with one tune. The other recorder plays exactly what you played, two bars later, and the bass repeats the same six bars from the beginning to the end. You always go first, so the other one copies you: play each idea clearly, and listen in your rests to how it comes back.",
    ),
]
WITH += PURCELL

# RICCIO
RICCIO = [
    dict(
        OURS,
        id="riccio-canzon-flautin",
        abc="riccio-canzon-flautin",
        title="Canzona for a little flute",
        subtitle="Canzon a una flautin, Venice, about 1620",
        composer="Giovanni Battista Riccio",
        key="F",
        bpm=88,
        beat=1,
        level=4,
        pedal=False,
        palette=("#4b1f2a", "#c9853f", "#ffeac0"),
        ambience="sparks",
        rights="Work in the public domain. Tune and bass from a transcription of the MuseScore community in the PDMX dataset, given to the public domain (CC0). For this app the parts in three are written in shorter notes, two notes have a sharp that a player of the time would add, and one sharp of the bass, which was a wrong reading, is taken away. The chords of the organ and of the lute, the breaths and the loud and soft are ours, CC BY-SA 4.0.",
        about="“Flautin” is the little flute: yours. In Venice they played this kind of piece in church, with an organ. It is like a conversation with many short ideas: some come back softly, as an echo, and twice everything changes to a dance in three. Breathe between one idea and the next, as when you speak.",
    ),
]
WITH += RICCIO

# KRAHMER
KRAHMER = [
    dict(
        OURS,
        id=f"krahmer-10-{n}",
        abc=f"krahmer-10-{n}",
        title=title,
        subtitle=f"For two csakans, Op. 10 No. {n}",
        composer="Ernst Krähmer",
        key=key,
        bpm=bpm,
        beat=beat,
        level=level,
        palette=("#3d2a55", "#b07fb0", "#ffeccb"),
        ambience="petals",
        rights="Work in the public domain, copied for this app from a modern engraving published on IMSLP by Csakan-2011, CC BY 3.0, and compared with it note by note; the marks to breathe and a few of the loud and soft are ours"
        + more,
        about=about,
    )
    for n, title, key, beat, bpm, level, more, about in [
        (
            12,
            "Two Ländler",
            "C",
            1,
            144,
            2,
            ". The set has a third one, which goes too high for the soprano recorder at school.",
            "A Ländler is a country dance from the mountains of Austria, the grandmother of the waltz: three beats, and the first one is a stamp. Krähmer played it on the csakan, a walking stick with a recorder inside. In the second dance the little notes are quick, just before the beat.",
        ),
        (
            2,
            "Adagio in F",
            "F",
            1,
            76,
            2,
            ".",
            "A quiet song for two friends. It begins with a sigh, two notes slurred and one short, and that sigh comes back all the time. Krähmer wrote it in Vienna for the csakan, a walking stick that was also a recorder. Listen to each other at the end of each phrase and breathe together.",
        ),
        (
            7,
            "Adagio in E minor",
            "e",
            1,
            72,
            3,
            ".",
            "The saddest of the set, in E minor. One recorder holds a long note while the other walks below: keep the air steady and let the other one be heard. Watch the D sharp, which is always just under the E; at the end one recorder climbs while the other comes down to rest.",
        ),
        (
            6,
            "Allegro in G",
            "G",
            2,
            152,
            3,
            ".",
            "Two short notes and a turn, like somebody who nods and spins. When the tune comes back it is all in quavers: practise it slowly, one short note and the other three in one breath, slurred. The second recorder is the drum and the bass at once, always coming back to its low D.",
        ),
        (
            11,
            "Duettino in F",
            "F",
            1.5,
            116,
            3,
            ". The engraving marks where a repeat of the second half begins but not where it ends, so here that half is played once.",
            "A boat song in six quavers, with two big beats in each bar. First you have the tune and your friend rocks below; then you change places. In the middle there is a joke: one plays a note, the other answers in the gap. Count well there and do not laugh too soon.",
        ),
    ]
]
DUOS += KRAHMER

# BOISMORTIER
FIFTH = ((17, 1), (17, 4))  # suites of french.py that fit whole, all their notes a fifth higher
SAYS = {
    "17-1-6": "Two minuets: a bright one in G major, another in G minor, and then the first again without repeats, as the print asks. The two flats of the second change the light, not the step.",
    "17-4-5": "It begins with a leap up to the D and comes down the steps with grace. In the second half there are two bars on a single repeated note: give them a direction, do not let them stand still.",
    "17-4-6": "A gavotte in D major and another in D minor, where the F and the B come down half a step and all grows darker. Then the first one again, without repeats.",
}
BOISMORTIER = [
    dict(
        r,
        **OURS,
        id=f"boismortier-recorder-{op}-{n}-{k}",
        abc=f"recorder-{op}-{n}-{k}",
        title=f"Suite, Op. {op} No. {n}, for recorders · {k}",
        about=SAYS.get(f"{op}-{n}-{k}", r["about"].replace("flute", "recorder")),
        rights=r["rights"]
        + " For the recorder everything is a fifth higher than it was printed, and the marks to breathe are ours.",
    )
    for op, n in FIFTH
    for r in french.LIST
    if r["id"].startswith(f"boismortier-op{op}-{n}-")
    for k in [r["id"].rsplit("-", 1)[1]]
]
DUOS += BOISMORTIER
BREATHS = {  # where to breathe, which the print does not say, for each voice: the bar, as it is written and from 0, and after which of its notes; the last if it is not said
    "17-1-1": ("3.2 4.1 5.1 10.2 11.1 12.1 14.6 15.6 16.6 17.6", "2.7 4.1 11.2 13.7 14.7 15.7 16.7 17.7"),
    "17-1-2": ("4.4 8 13.3 15.1", "8 13.1 15.3"),
    "17-1-3": ("4.2 8 11.1 13.1 17.1 21.2 25.1 29.1 31.1 33.1 37.2", "13.2 29.2 31.2"),
    "17-1-4": ("4.2 8 13.1 15.1 19.1 21.1 25.1", "6.2 8 13.2 15.1 19.1 21.2 25.2"),
    "17-1-5": ("1 3 5 7 9 11 13", "1 3 5 7 9 11 13"),
    "17-1-6": (
        "3 7 11 15 19 23 27 31 35 39 43 47 51 55 59 63 67",
        "3 7 11 15 19 23 27 31 35.1 39 43.1 47 51 55 59 63 67",
    ),
    "17-4-1": ("2.2 3.6 4.6 8.2 9.7 10.9 11.7 12.5", "4.7 9.7 10.9 11.6 12.5"),
    "17-4-2": ("3 7 11.1 15 19.1", "3 7 11.1 15 19.1"),
    "17-4-3": (
        "4.1 8.1 12.1 16 21 25.1 29 33.1 37.1 41.1 45.1 49.1 53.1 57.1 61 65.1 69.1 73.1 77.1",
        "4.1 12 16 21 25.1 29 33 37.1 45 53.1 57.1 61.1 69.1 77.1",
    ),
    "17-4-4": ("2.2 4.3 6.3 8 11.3 13.1 15.2 17.1 19.2", "2.2 4.1 6.2 8 11.3 13.1 15.2 17.1 19.2"),
    "17-4-5": ("3.1 7 11 15 19", "3.1 7 11 15 19"),
    "17-4-6": (
        "3 7 11 15 19 23 27 31.1 35 39 43 47 51 55 59 63 67.1 71 75 79 83 87 91 95 99 103.1",
        "3 7 11 19 23 27 31.1 35 39 43 47 51 55 59 63 67.1 71 75 79 83 91 95 99 103.1",
    ),
}
UP = {"C": "G", "G": "D", "Bb": "F", "Eb": "Bb", "F": "C"}  # the keys, a fifth higher
SHARPER = {"_": "=", "": "", "=": "^", "^": "^^"}


def fifth(text):
    """A score a fifth higher: each letter goes up four, and only the B needs a sign with one sharp more, since the key has it for the rest"""

    def note(m):
        sign, letter, octave = m.groups()
        step = "CDEFGAB".index(letter.upper()) + 4
        up = letter.islower() + octave.count("'") - octave.count(",") + step // 7
        name = "CDEFGAB"[step % 7]
        name = name + "," * -up if up < 1 else name.lower() + "'" * (up - 1)
        return (SHARPER[sign] if letter in "Bb" else sign) + name

    def part(t):
        if t[0] == "[":
            return re.sub(r"K:(\w+)", lambda m: "K:" + UP[m[1]], t)
        return t if t[0] in '"!' else re.sub(r"([_=^]*)([A-Ga-g])([',]*)", note, t)

    out = []
    for line in text.splitlines():
        if line.startswith("K:"):
            line = "K:" + UP[line[2:].strip()]
        elif line[1:2] != ":":
            line = "".join(part(t) for t in re.findall(r'"[^"]*"|![^!]*!|\[\w:[^\]]*\]|[^"!\[]+|\[', line))
        out.append(line)
    return "\n".join(out) + "\n"


def breathing(text, places):
    """The marks to breathe of one voice, which go after a note"""
    bars = re.split(r"(:\|:|:\||\|:|\|\||\|\]|\|)", text)
    for place in places.split():
        bar, _, k = place.partition(".")
        notes = [
            m
            for m in re.finditer(r'"[^"]*"|![^!]*!|\{[^}]*\}|\[[^]]*\]|[a-g]\x27*\d*(-?)', bars[2 * int(bar)])
            if m[0][0] in "abcdefg"
        ]
        m = notes[int(k or 0) - 1]
        assert not m[1], (place, "it is tied to the next")
        t = bars[2 * int(bar)]
        bars[2 * int(bar)] = t[: m.end()] + "!,!" + t[m.end() :]
    return re.sub(  # and before the last repeat, but not when it is over
        r"\|([^|]*?) *:\|\s*$", lambda m: f"|[1{m[1]}!,! :|[2{m[1]} |]\n", "".join(bars)
    )


if (
    __name__ == "__main__"
):  # python -m bt.recorder writes again the scores that are those of the flute, a fifth higher
    HERE = Path(__file__).parent.parent / "scores/abc"
    for r in BOISMORTIER:
        f = HERE / f"{r['abc']}.abc"
        source = HERE / f"{r['abc'].replace('recorder', 'boismortier')}.abc"
        head, one, two = re.split(r"V:[12]\n", fifth(source.read_text(encoding="utf-8")))
        one, two = map(breathing, (one, two), BREATHS[r["abc"].removeprefix("recorder-")])
        f.write_text(f"{head}V:1\n{one}V:2\n{two}", encoding="utf-8", newline="\n")
        print(f.stem)
