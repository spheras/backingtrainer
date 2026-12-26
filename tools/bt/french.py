"""The French duets for two equal parts: Boismortier's suites op. 17 and op. 11, and three of La Barre's. What `duos.py` needs to make them, and where their notes come from. Also where the notes of Philidor's sonata come from, which is made by `sonatas.py`.
  python -m bt.french FOLDER [abc ...]        writes scores/abc again from the LilyPond of the edition, which is read as text, never run. FOLDER is Boismortier/SuitesADeuxMusettes of nenuvar, or that of Philidor's first book or of La Barre's suites by Kuhnen
In the prints a cross is a trill, a wavy line a short one, no sign says which note is above (!=tr! and !^tr! do here, after the music around it), and a small note without a slash leans on the next."""

import sys
from fractions import Fraction as F
from pathlib import Path

from . import copied, ly

HERE = Path(__file__).parent.parent / "scores/abc"
BOISMORTIER = dict(
    composer="Joseph Bodin de Boismortier",
    above=True,
)
NENUVAR = "Work in the public domain. LilyPond edition by Nicolas Sceaux (nenuvar), CC BY-SA 4.0, brought into this app and compared note by note with the engraving of {year}; the accidentals, repeats and marks are those of the edition, and this score is under the same licence."
# a dance: name, folders of the source (/ and the bars of the refrain, + when it is not written again at the end), pulse, speed of the quarter, level, about
OP17 = [
    (
        dict(palette=("#2f5a3c", "#9dbd6f", "#fff3c9"), ambience="petals"),
        [
            (
                "Allemande",
                "AAallemande",
                1,
                76,
                3,
                "One flute opens and the other answers a bar later with the same words. The semiquavers walk, they do not run: keep the long note at the start alive until they begin.",
            ),
            (
                "Rigaudon",
                "ABrigaudon",
                2,
                144,
                2,
                "A sailors’ dance from Provence, two big steps in a bar. It climbs like a bugle call; keep the crotchets short and the repeated notes cheerful.",
            ),
            (
                "Gavotte en rondeau",
                "ACgavotte/8",
                2,
                126,
                3,
                "The tune of the first eight bars keeps coming home between two episodes. A gavotte starts in the middle of the bar, so feel the weight arrive on the next bar line, not on your first note.",
            ),
            (
                "Gigue",
                "ADgigue",
                1.5,
                116,
                3,
                "A chase in 6/8: the second flute enters two bars later with the same tune. Near the end one holds its notes while the other laughs; swap parts and find out which is harder.",
            ),
            (
                "Sarabande",
                "AEsarabande",
                1,
                66,
                2,
                "The slowest dance of the suite, with its weight on the first beat of each bar and a sigh in the quavers. The two flutes move together nearly all the time, a third apart: tune those thirds.",
            ),
            (
                "Menuets",
                "AFmenuet AGmenuet",
                1,
                126,
                2,
                "Two minuets: a bright one in C major, another in C minor, and then the first again without repeats, as the print asks. The three flats of the second change the light, not the step.",
            ),
        ],
    ),
    (
        dict(palette=("#4b2140", "#c9668a", "#ffe6c9"), ambience="fireflies"),
        [
            (
                "Prélude",
                "BAprelude",
                1,
                60,
                2,
                "Grave, says Boismortier, but it must still walk. The second flute repeats the opening two bars behind; at the end the last phrase is written twice, so play it softer the second time.",
            ),
            (
                "Gigue",
                "BBgigue",
                1.5,
                120,
                3,
                "It bounces from low G up to the D of the fourth line and sits there for almost a whole bar while the other flute takes the tune. Count the long notes in twos and you will never come off them late.",
            ),
            (
                "Rondeaux",
                "BCrondeau BDrondeau/16",
                1.5,
                87,
                3,
                "Two rondeaux, G major and G minor, and then the first once more. The print has few notes and many crosses: take the trills from the note above, and let the long D of the second flute hum like a hurdy-gurdy.",
            ),
            (
                "Branle",
                "BEbranle",
                2,
                152,
                2,
                "A village round dance. In the middle one flute spins on the same few notes while the other rocks between two underneath: that is the drone of the instruments this book was also written for.",
            ),
            (
                "Rigaudons",
                "BFrigaudon BGrigaudon",
                2,
                152,
                3,
                "The first in G major, the second in G minor with its E natural and F sharp, and back to the first. Detach the crotchets and slur nothing that is not marked.",
            ),
        ],
    ),
    (
        dict(palette=("#2b4a6b", "#8fb7c9", "#ffedc4"), ambience="petals"),
        [
            (
                "Rondeau",
                "CArondeau/19",
                1,
                84,
                2,
                "Tenderly: a tune in short breaths of two bars that comes back whole after its only episode. Each upbeat G leans over the bar line; do not breathe between it and the next note.",
            ),
            (
                "Gaiement",
                "CB",
                1.5,
                116,
                2,
                "The shortest piece in the book, thirteen cheerful bars. Everything starts on the last quaver, so give that note to the bar that follows.",
            ),
            (
                "Chaconne",
                "CCchaconne",
                1,
                116,
                3,
                "The largest dance of the book, with a dark middle in C minor. Nearly every phrase is said twice: make the second an echo, and save air for the high G that lasts more than two bars.",
            ),
            (
                "Bourrée",
                "CDbourree",
                2,
                152,
                2,
                "Two quavers as a push, and off it goes on repeated notes. In the second half the flutes stop playing together and answer each other across the bar: listen for the G of the lower part.",
            ),
            (
                "Sarabande",
                "CEsarabande",
                1,
                66,
                2,
                "The second flute waits two bars and then imitates the first, note for note. Small notes lean on the beat and take half of the long one: play them with weight and let the main note fade.",
            ),
            (
                "Gavottes",
                "CFgavotte CGgavotte",
                1,
                88,
                2,
                "A tiny canon to begin with, two bars apart, then a second gavotte in C minor, and the first again. The dotted figure is the whole joke: long note long, short note late.",
            ),
        ],
    ),
    (
        dict(palette=("#5a1f28", "#c2714f", "#ffe9b8"), ambience="fireflies"),
        [
            (
                "Allemande",
                "DAallemande",
                1,
                58,
                3,
                "Grave, with a dotted figure that falls and gets up again; the second flute says it one bar later. Think in quavers at first, so that the semiquavers are sung and not squeezed.",
            ),
            (
                "Paysanne",
                "DBpaysanne",
                2,
                144,
                2,
                "Peasants in heavy shoes: two minims stamp, and the rest turns round and round. The second half says one bar three times, with the middle one a little different. Watch out for it, it is easy to miss.",
            ),
            (
                "Rondeau",
                "DCrondeau/16",
                1.5,
                88,
                3,
                "A gay refrain and two episodes; when it comes back for the last time it is decorated with semiquavers. Learn the plain one well first: the notes that matter are the same.",
            ),
            (
                "Loure",
                "DDloure",
                1,
                104,
                3,
                "The slow, noble cousin of the gigue: six crotchets, felt as two sways of three. Make the dotted note long and the quaver after it light, like a boat rocking.",
            ),
            (
                "Menuet",
                "DEmenuet",
                1,
                126,
                2,
                "It opens with a leap up to G and then steps down gracefully. In the second half there are two bars of a single repeated note: give them a direction, do not let them stand still.",
            ),
            (
                "Gavottes",
                "DFgavotte DGgavotte",
                1,
                88,
                3,
                "One gavotte in G major and one in G minor, where the F keeps changing colour, now natural, now sharp. Then the first again, without repeats.",
            ),
        ],
    ),
    (
        dict(palette=("#26203f", "#8a6fa8", "#ffe2c4"), ambience="stars"),
        [
            (
                "Prélude",
                "EAprelude",
                2,
                84,
                3,
                "Long notes tied over the beat, first in one flute and then in the other, make sweet collisions that melt a moment later. Swell a little on the tie and lean on the clash.",
            ),
            (
                "Marche",
                "EBmarche",
                2,
                126,
                2,
                "A march for a small procession. The quavers go up and down by step, nearly always in thirds, so the two flutes should sound like one instrument with two throats.",
            ),
            (
                "Gaiement",
                "EC",
                1.5,
                116,
                2,
                "A country song in 6/8, long and short, long and short. Let the long one sing and hardly touch the short one; near the end the lower flute does the running.",
            ),
            (
                "Rondeaux",
                "EDrondeau EErondeau/16",
                1.5,
                87,
                4,
                "The long piece of the suite: a graceful rondeau in C major, another in C minor and the first to finish. The refrain is varied when it returns, and the flats of the middle one come and go, so mark them.",
            ),
            (
                "Sarabande",
                "EFsarabande",
                1,
                60,
                3,
                "The only dance of the suite written entirely in C minor, and one of the best in the book. It is almost all crotchets: colour each one, and prepare the B natural, which turns the phrases round.",
            ),
            (
                "Passepieds",
                "EGpassepied EHpassepied",
                1.5,
                96,
                3,
                "A fast little minuet from Brittany, one beat to the bar. Just before the end of each one, two bars of three turn into one of three crotchets: count six and enjoy the stumble.",
            ),
        ],
    ),
    (
        dict(palette=("#27503a", "#86ad6a", "#fff0c2"), ambience="petals"),
        [
            (
                "Prélude",
                "FAprelude",
                2,
                84,
                3,
                "A ceremonious entry in dotted steps, the second flute one bar behind. The tied minims pull against the other part from the middle on: hold them to the end and let the next note release them.",
            ),
            (
                "Allemande",
                "FBallemande",
                1,
                92,
                3,
                "A merry Allemande, with a figure of quavers and semiquavers that one flute throws and the other catches two beats later. Repeated notes need a light tongue, not a fast one.",
            ),
            (
                "Rondeau",
                "FCrondeau/8",
                2,
                126,
                3,
                "The small notes between the crotchets fill the falling thirds, as French singers did: lean on them gently. When the refrain comes back at the end, it comes dressed in quavers.",
            ),
            (
                "Canaries",
                "FDcanaries",
                1.5,
                132,
                3,
                "A fast gigue with a hop on every beat: dotted quaver, semiquaver, quaver. Say it with the tongue before you play it, and leave a crumb of air after the dot.",
            ),
            (
                "Courante",
                "FEcourante",
                1,
                108,
                3,
                "The word means running, and the quavers do, up to a high C. The trills with two small notes at the end are written out in the print: finish them before the next note, without hurry.",
            ),
            (
                "Sarabande",
                "FFsarabande",
                1,
                60,
                3,
                "In G minor, and sung in canon: the second flute repeats the first line a bar later. F sharp, E natural and E flat take turns: read it slowly once before you play together.",
            ),
            (
                "Menuets",
                "FGmenuet FHmenuet",
                1,
                126,
                2,
                "The last word of the book, both minuets in G major. The first strides in crotchets on one note; the second is all scales in twos. Then the first again, without repeats.",
            ),
        ],
    ),
]
OP11 = [
    (
        dict(palette=("#2b4a6b", "#8fb7c9", "#ffedc4"), ambience="stars"),
        [
            (
                "Ouverture",
                "GAouverture",
                2,
                100,
                3,
                "A royal entrance in miniature: a stately beginning, a fugue in 3/8 that starts running without warning, and the slow steps again at the end. The crotchet keeps the same speed all through; only the bars change size.",
            ),
            (
                "Musette",
                "GBmusette/8",
                1.5,
                87,
                3,
                "Named after the little French bagpipe this book was written for. The refrain is soft and round; in the last episode the second flute copies the first one bar behind, so leave it room to be heard.",
            ),
            (
                "Vielle",
                "GCvielle",
                2,
                138,
                2,
                "The hurdy-gurdy, imitated by two flutes: many repeated notes and a figure said three times running. Keep the tongue light, and the repeated notes will turn like the wheel of the instrument.",
            ),
            (
                "Menuet",
                "GDmenuet",
                1,
                126,
                2,
                "Five notes up, three repeated, and one bar later the other flute says the same. It is a true canon at the start of both halves: whoever goes second must copy the first, length by length.",
            ),
            (
                "Sarabande",
                "GEsarabande",
                1,
                66,
                2,
                "Another conversation at one bar’s distance, now slow. While the other flute speaks you hold or move little: listen, and hand the phrase over without a gap.",
            ),
            (
                "Contredanses",
                "GFcontredanse GHcontredanse",
                2,
                152,
                2,
                "Two country dances, both in C major, and the first again. Rows of couples danced them for as long as the candles lasted, so the pulse matters more than anything else: two in a bar, like steps.",
            ),
        ],
    ),
    (
        dict(palette=("#4b2140", "#c9668a", "#ffe6c9"), ambience="fireflies"),
        [
            (
                "Prélude",
                "HAprelude",
                2,
                76,
                3,
                "Dotted steps in G major, very broad, with the second flute one bar behind. In the second half the first flute ties its long notes over the bar line: count the quaver that follows inside, and it will never be late.",
            ),
            (
                "Rondeau",
                "HBrondeau/8+",
                2,
                144,
                3,
                "Gay, and full of leaps in the lower part. In the last episode the second flute repeats two bars of the first; then the refrain, which the print asks for with a Da Capo and here is written out.",
            ),
            (
                "Passacaille",
                "HCpassacaille",
                1,
                104,
                4,
                "The great piece of the book: G minor, a clearing in G major, and G minor again, with hardly a phrase that is not repeated. Choose a colour for each section before you start, and breathe on the rests, for there are few.",
            ),
            (
                "Bourrée",
                "HDbourree",
                2,
                152,
                2,
                "The long note in the middle of the bar trips the dancer on purpose: short, long, short. Lean on it without pushing the next one, and the bourrée limps with grace.",
            ),
            (
                "Brunette",
                "HEbrunette",
                2,
                100,
                2,
                "A brunette was a tender song about shepherds. This one lasts ten bars; the second flute sings each phrase after the first, so agree on where to breathe.",
            ),
            (
                "Menuets",
                "HFmenuet HGmenuet",
                1,
                126,
                2,
                "One in G major that opens with a leap and small notes to soften it, another in G minor in canon, and the first again. The F sharps of the second pull upwards: do not let them hang low.",
            ),
        ],
    ),
    (
        dict(palette=("#5a1f28", "#c2714f", "#ffe9b8"), ambience="fireflies"),
        [
            (
                "Allemande",
                "IAallemande",
                1,
                54,
                4,
                "The most ornate page of the book. Grave: the quick notes are decoration around a slow tune, so find that tune first and play it bare. At the end, both flutes sigh after the beat, one across the other.",
            ),
            (
                "Fanfare",
                "IBfanfare",
                1.5,
                120,
                2,
                "Hunting horns in the distance: one calls and the other answers a bar later. Clean, round notes, with the third quaver of each group light, as if it bounced off the tongue.",
            ),
            (
                "Menuet",
                "ICmenuet",
                1,
                126,
                2,
                "Quiet crotchets, and in the second half a plunge from high to low G, said twice. Do not look for the low note: let the air go on and only open the lips a little.",
            ),
            (
                "Courante",
                "IDcourante",
                1,
                116,
                3,
                "Two flutes running after each other at one bar’s distance, up to a high C that each of them holds in turn. When you hold, get out of the way; when you move, make sure you are heard.",
            ),
            (
                "Rondeau",
                "IErondeau/8",
                2,
                112,
                3,
                "A conversation in short questions: what one flute leaves empty, the other fills. In the last episode they share every bar crotchet by crotchet, so practise that place slowly together.",
            ),
            (
                "Pavanne",
                "IFpavanne",
                2,
                120,
                2,
                "An old processional dance, long out of fashion in 1727, treated here with good humour. Mind the two endings of each half: the second is the one that lets you go on.",
            ),
            (
                "Doucement",
                "IG",
                2,
                92,
                2,
                "It has no title in the print, only an order: gently. The two flutes go in thirds almost from beginning to end; play one long note together first and tune it before you start.",
            ),
            (
                "Rigaudons",
                "IHrigaudon IIrigaudon",
                2,
                152,
                2,
                "The first in C major, with the second flute stepping into the footprints of the first; the other in C minor, a little shadow; and back to the light. Same speed for both.",
            ),
        ],
    ),
    (
        dict(palette=("#26203f", "#8a6fa8", "#ffe2c4"), ambience="stars"),
        [
            (
                "Prélude",
                "JAprelude",
                1,
                63,
                3,
                "Sung slowly, two bars apart. In the middle long notes hang across the bar line and rub against the other part: those are the most beautiful moments, so do not hurry past them.",
            ),
            (
                "Paysanne",
                "JBpaysanne",
                2,
                144,
                2,
                "Two heavy steps and a long rest for the feet; the second flute stamps in one bar later. The minims are clogs, the quavers are skirts: play them very differently.",
            ),
            (
                "Rondeaux",
                "JCrondeau JDrondeau/16",
                1.5,
                87,
                3,
                "One in C major and one in C minor, with the first again to finish. The repeated notes of the tune should be close but clear, as if each one said a new syllable.",
            ),
            (
                "Doucement",
                "JE",
                1,
                80,
                2,
                "Another piece without a title: gently, and in three. The second flute follows two bars behind until both reach the same phrase; the end is said twice, the second time as an echo.",
            ),
            (
                "Gavottes",
                "JFgavotte JGgavotte",
                2,
                126,
                3,
                "Two gavottes that start in mid-bar, one in C major and one in C minor. In the minor one watch the B, natural nearly always: it is what makes the music want to go home.",
            ),
        ],
    ),
    (
        dict(palette=("#2f5a3c", "#9dbd6f", "#fff3c9"), ambience="petals"),
        [
            (
                "Allemande",
                "KAallemande",
                1,
                84,
                4,
                "Merry and busy, with semiquavers passed from flute to flute. Practise in groups of four plus one, always landing on the beat, and the long runs will come together by themselves.",
            ),
            (
                "Marche des Oberés",
                "KBmarche",
                2,
                160,
                3,
                "A strange, solemn march in G minor. Four bars later the second flute repeats the opening, on the same notes, while the first goes on; later the first leaps from the same D higher and higher. Keep a steady step: nothing else moves it.",
            ),
            (
                "Musette",
                "KCmusette/8",
                1.5,
                87,
                3,
                "A lullaby of thirds that comes back after each episode. In the last one the first flute plays four bars alone and the second repeats them; let the other finish before you answer.",
            ),
            (
                "Gavotte",
                "KDgavotte",
                1,
                84,
                2,
                "Dotted notes throughout: long and proud, short and late. In the second half the lower flute copies the upper one, a bar behind, before both walk home together.",
            ),
            (
                "Gaiement",
                "KE",
                1.5,
                120,
                2,
                "A hopping dance without a title, fourteen bars long. The two flutes hop together all the time: agree on how short the semiquaver is, and it will sound like one.",
            ),
            (
                "Vite",
                "KF",
                2,
                168,
                2,
                "Fast, says the print, and nothing more. The repeated crotchets must be short to leave the others room; start at half speed and shorten them already there.",
            ),
            (
                "Sarabande",
                "KGsarabande",
                1,
                60,
                3,
                "Tender and very French: the small notes lean on the beat and the big ones melt away. The first half has two endings, and only the second leads on.",
            ),
            (
                "Passepieds",
                "KHpassepied KIpassepied",
                1.5,
                96,
                3,
                "Two quick dances in G major, one beat to the bar. Just before the end of each, two bars join into three long steps: count it aloud together once before you play it.",
            ),
        ],
    ),
    (
        dict(palette=("#27503a", "#86ad6a", "#fff0c2"), ambience="petals"),
        [
            (
                "Prélude",
                "LAprelude",
                2,
                88,
                3,
                "A noble opening in dotted notes; the second flute answers a bar later from a fourth below. Tongue the short note with the long one that follows it, not with the one before.",
            ),
            (
                "Rondeau",
                "LBrondeau/8+",
                2,
                144,
                3,
                "Under a simple tune the second flute turns without stopping, four quavers and four more. Change parts: one teaches you to sing and the other to be a wheel. The refrain is written out again at the end.",
            ),
            (
                "Allemande",
                "LCallemande",
                1,
                72,
                4,
                "The densest counterpoint of the book: while one flute holds, the other moves, and at once the other way round. Learn both parts, for each only makes sense with the other in your ear.",
            ),
            (
                "Villageoise",
                "LDvillageoise",
                2,
                144,
                2,
                "A village dance in which the first flute goes off on its own and the second catches up two bars later. In the second half they take turns with long notes: hold them like a drone.",
            ),
            (
                "Branle",
                "LEbranle",
                1.5,
                116,
                2,
                "A chain dance, everybody swaying together from side to side. The two flutes have the same rhythm nearly all the time, so breathe at the same moment.",
            ),
            (
                "Menuet",
                "LFmenuet",
                1,
                126,
                2,
                "In the second half the first flute begins every phrase alone and the other joins it a bar later. Those lonely bars are yours: play them as if you were inviting somebody to dance.",
            ),
            (
                "Brunette",
                "LGbrunette",
                2,
                88,
                2,
                "Ten tender bars in thirds. Practically nothing happens, and that is why it is hard: every note has to be worth hearing.",
            ),
            (
                "Gigues",
                "LHgigue LIgigue",
                1.5,
                120,
                3,
                "A gigue in C major, one in C minor and the first again to close the book. The second flute always comes in two bars later; if you play first, do not slow down to wait for it.",
            ),
        ],
    ),
]
# La Barre: the score in Kuhnen's file (/ and the bars of the refrain, + when Da Capo is only said; = when the end that is played twice comes in the first ending) and, after |, the word over its first note
KUHNEN = "Work in the public domain, from the pieces for two flutes without bass of {year}. Edition by Franz-Rudolf Kuhnen (noten.kuhnen-musik.de), CC BY-SA 3.0, brought into this app under the same licence."
BARRE = [
    (
        4,
        1711,
        2,
        dict(palette=("#3a2c4d", "#a58bb8", "#fbe9d0"), ambience="fireflies"),
        [
            (
                "Prélude",
                "1|Gravement",
                1,
                72,
                3,
                "The first flute begins alone, with a tune that climbs and thinks better of it; the second answers lower down. In the second half listen to how each of you leaves a bar free for the other to speak.",
            ),
            (
                "Allemande",
                "2",
                1,
                72,
                4,
                "It opens in thirds and soon breaks into a conversation: where one flute has semiquavers the other waits, so hand them over without a gap. Look ahead before each repeat, because the second ending goes somewhere else.",
            ),
            (
                "Rondeau",
                "3/12|Grave",
                1,
                76,
                3,
                "The sad tune of the start comes three times, and each time the second flute follows it two bars behind. Both couplets have a chain of sighs, a step lower each time: lean on every tied note and let go.",
            ),
            (
                "Fugue",
                "4",
                2,
                152,
                4,
                "A fugue for only two, walking in crotchets. Whenever the opening tune appears, whoever has it should come forward a little and the other should make room.",
            ),
        ],
    ),
    (
        5,
        1711,
        -2,
        dict(palette=("#1f3d3a", "#7fae9b", "#f8ecc8"), ambience="stars"),
        [
            (
                "Prélude",
                "1|Grave",
                2,
                92,
                3,
                "The second flute waits two bars and then says exactly what the first has said. Later it is the second that leads. Learn one part and you nearly know both: change places the next time.",
            ),
            (
                "Allemande",
                "2=",
                1,
                76,
                4,
                "The second flute chases the first one bar behind, so whoever goes first sets the pace for both. The last two bars are played twice at the very end: make them an echo.",
            ),
            (
                "Sarabande",
                "3/8+",
                1,
                69,
                3,
                "A slow dance in the form of a rondeau: its eight bars come back after each couplet. Do not hurry the second beat, which is where a sarabande sits down.",
            ),
            (
                "Fugue",
                "4",
                2,
                168,
                4,
                "Its tune falls and then leaps up a sixth, so you will always recognise it when it returns. The long tied notes are the ones that clash and resolve: keep them alive to the end.",
            ),
        ],
    ),
    (
        7,
        1713,
        3,
        dict(palette=("#6b2f2a", "#e0a458", "#fff1d6"), ambience="petals"),
        [
            (
                "Prélude",
                "1",
                1,
                60,
                3,
                "Only fourteen bars, made of long notes that rub against each other and give way. Enter without an accent and tune every clash before you leave it.",
            ),
            (
                "Allemande",
                "2",
                1,
                76,
                4,
                "The busiest piece of the suite, full of semiquavers that pass from one flute to the other. Study it slowly with a clear tongue, and it will end up sounding like laughter.",
            ),
            (
                "Fugue",
                "3",
                1,
                120,
                4,
                "Here it is the second flute that begins and the first that answers. It is in three and it dances: one accent in each bar is enough.",
            ),
            (
                "Gavotte en rondeau",
                "4/8+",
                2,
                120,
                3,
                "A tune everybody hums after hearing it once. It starts in the middle of the bar; the two crotchets before the bar line are light and the note after it is where you land.",
            ),
        ],
    ),
]
FIX = {  # slips of the source, seen in the print: what it says, what is engraved, times
    "boismortier-17-4-2": [
        ("d4 e4 |  d2c2B2c2 d4 e4 |  d2", "d4 e4 |  d2c2d2e2 d4 e4 |  d2", 1),
        ("|  a2g2f2g2 a4 b4 |\n", "|  a2g2a2b2 a4 b4 |\n", 1),
        ("|  f2e2d2e2 f4 g4 |\n", "|  f2e2f2g2 f4 g4 |\n", 1),
    ],
    "boismortier-17-5-4": [
        (" Tc4B2 |", " Te4d2 |", 2),
        (" e6 |  g4f2 |", " Te6 |  g4f2 |", 4),
        ("|  f2Te2d2 |", "|  f2!prall!e2d2 |", 1),
    ],
    "boismortier-11-2-3": [
        ("!prall!^f2e2 d2c2", "!prall!^f2=e2 d2c2", 1),
        ("c2B2 !prall!A6G2 ||", "c2B2 TA6G2 ||", 1),
    ],
    "philidor-re-2": [
        (" C4 A,4 ^F,4 |", " C4 A,4 ^G,4 |", 1),
        (" A4 f4 Te4 |", " TA4 f4 Te4 |", 1),
    ],
    "philidor-re-3": [
        ("=B2G2 B2d2 Tc2B2", "=B2G2 d2f2 Te2d2", 1),
        (" d4 |  e8 :|", " d4 |  Te8 :|", 1),
    ],
    "philidor-re-4": [("M:4/4\n", "M:2/2\n", 1)],
    "barre-4-1": [
        ("|  Tf8 ^g4 |", "|  !^tr!Tf8 ^g4 |", 1),
        ("|  Tf4 f4 ^g2f2 |", "|  !^tr!Tf4 f4 ^g2f2 |", 1),
    ],
    "barre-7-4": [
        ("|  Tf4 e4 a2b2a2=g2 |  Tf2e2", "|  !=tr!Tf4 e4 a2b2a2=g2 |  !=tr!Tf2e2", 1),
    ],
    "boismortier-17-6-1": [
        ("|  Te8 a6a2 |", "|  !=tr!Te8 a6a2 |", 1),
    ],
    "boismortier-17-6-3": [
        ("|  !prall!e4 d4 d4e2=f2 |", "|  !=tr!!prall!e4 d4 d4e2=f2 |", 1),
        (" Te8 c'2b2a2g2 |", " !=tr!Te8 c'2b2a2g2 |", 1),
    ],
    "philidor-re-1": [
        ("(^c12T=B2A2)", "(^c12!^tr!T=B2A2)", 2),
    ],
    "boismortier-11-1-1": [
        ("|  d4g2 |  g2f2e2 |", "|  Td4g2 |  g2f2e2 |", 1),
    ],
    "boismortier-11-1-2": [
        ("!prall!e4 |  d6 |", "!prall!e4 |  Td6 |", 1),
        (" g4f2 |  Te4d2 |", " g4f2 |  !prall!e4d2 |", 2),
    ],
    "boismortier-11-4-3": [
        (" c4 |  =B6 |", " c4 |  T=B6 |", 1),
    ],
    "boismortier-17-2-1": [
        (" d8 g2=f2 |", " d8 g2f2 |", 1),
    ],
    "boismortier-17-2-2": [
        ("|  d4c2 TB4A2 |", "|  d4c2 !prall!B4A2 |", 1),
    ],
    "boismortier-17-2-3": [
        (" Bc Tc4 |  {B1c1}d6 |", " Bc Tc4{>Bc} |  d6 |", 3),
    ],
    # No print of La Barre could be seen: only what cannot be otherwise. Where to repeat from, as the other flute has it;
    # a cadence on G that ends beside its note; and a trill whose own small notes say on which it is
    "barre-4-2": [("V:2\n|:  B4 d2c2 BcBc T^A2F2 | ", "V:2\nB4 d2c2 BcBc T^A2F2 |: ", 1)],
    "barre-5-1": [("|  A4B2c2 d4 d4 |", "|  G4B2c2 d4 d4 |", 1)],
    "barre-5-4": [("|  f8 Td8{>=d=e} |", "|  f8 T=e8{>=de} |", 1)],
    "philidor-re-5": [("|  c'2c2 a4 |", "|  c'2e2 a4 |", 1), ("|  E2D2 C4 |", "|  E2D2 ^C4 |", 1)],
}
ONE = {"Rondeaux": "Rondeau"}
BOOKS = [(17, 1727, OP17), (11, 1727, OP11)]
LIST = [
    dict(
        BOISMORTIER,
        **look,
        id=f"boismortier-op{op}-{n}-{k}",
        abc=f"boismortier-{op}-{n}-{k}",
        title=f"Suite, Op. {op} No. {n} · {k}",
        subtitle="{key} · " + name,
        beat=beat,
        bpm=bpm,
        level=level,
        about=about,
        rights=NENUVAR.format(year=year),
    )
    for op, year, book in BOOKS
    for n, (look, moves) in enumerate(book, 1)
    for k, (name, _, beat, bpm, level, about) in enumerate(moves, 1)
]
LIST += [
    dict(
        look,
        composer="Michel de La Barre",
        above=True,
        id=f"barre-suite-{n}-{k}",
        abc=f"barre-{n}-{k}",
        title=f"Suite No. {n} · {k}",
        subtitle="{key} · " + name,
        beat=beat,
        bpm=bpm,
        level=level,
        about=about,
        rights=KUHNEN.format(year=year),
    )
    for n, year, _, look, moves in BARRE
    for k, (name, _, beat, bpm, level, about) in enumerate(moves, 1)
]


def dance(folder, name, source):
    """The two voices of a dance, or of two with the first played again, as they sound"""
    source, _, refrain = source.partition("/")
    both = []
    for d in source.split():
        plan = ly.events(folder / d / "global.ily", None)
        V = [ly.planned(plan, ly.events(folder / d / f"voix{v}.ily", None)) for v in (1, 2)]
        if refrain:
            m = next(e[1] for e in V[0] if e[0] == "time")
            if refrain[-1] == "+":
                V = [ly.again(v) for v in V]
            V, _ = ly.rondeau(V, int(refrain.strip("+")) * F(4 * m[0], m[1]))
        both.append(V)
    if len(both) == 1:
        return both[0]
    one = ONE.get(name, name[:-1])
    return [ly.dacapo(a, b, (one + " I", one + " II")) for a, b in zip(*both)]


# Philidor's sonata, 1712: a part for the flute and another for the bass, without the flat of its key, which the print has not either
PHILIDOR = ("Lentement", "Fugue", "Courante", "Les Notes égales et détachez", "Fugue")


def corrected(f):
    """What the edition misread is put right, and the result has to add up"""
    t = f.read_text(encoding="utf-8")
    for old, new, times in FIX.get(f.stem, ()):
        assert t.count(old) == times, (f.stem, old, t.count(old))
        t = t.replace(old, new)
    f.write_text(t, encoding="utf-8", newline="\n")
    voices = copied.read(f)[1]
    bad = copied.faults(voices)
    assert not bad, (f.stem, bad)
    assert len({tuple(copied.unfold(v)) for v in voices}) == 1, f"{f.stem}: each voice repeats in its own way"
    print(f.stem)


def philidor(folder, only):
    for k, name in enumerate(PHILIDOR, 1):
        f = HERE / f"philidor-re-{k}.abc"
        if only and f.stem not in only:
            continue
        parts = [
            ly.events(folder / f"Sonate_stimmen_0{k}-{x}.ly", de=True, lean=True)
            for x in ("01-solo", "03-lh")
        ]
        ly.write(f, name, parts, key=-1)
        corrected(f)


def swapped(ev):
    """What the first ending has goes to the second: the last bars, played once more, belong at the very end"""
    a = max(i for i, x in enumerate(ev) if x == ("ending", 1))
    b, c = ev.index(("bar", ":|"), a), ev.index(("ending", 2), a)
    end = len(ev) - (ev[-1][0] == "bar")
    return [*ev[: a + 1], *ev[c + 1 : end], *ev[b : c + 1], *ev[a + 1 : b], ("bar", "|.")]


def barre(folder, only):
    for n, _, key, _, moves in BARRE:
        for k, (name, source, *_) in enumerate(moves, 1):
            f = HERE / f"barre-{n}-{k}.abc"
            if only and f.stem not in only:
                continue
            source, _, word = source.partition("|")
            source, _, refrain = source.partition("/")
            voices = []
            for x in ly.events(
                folder / f"de-la-barre_Pieces-a-deux-flutes_{n:02}-fl.ly", True, True, int(source.strip("="))
            ):
                if x[0] == "staff":
                    voices.append([])
                elif x[0] != "check":
                    voices[-1].append(x)
            if "=" in source:
                voices = [swapped(v) for v in voices]
            if refrain:
                m = next(x[1] for x in voices[0] if x[0] == "time")
                size = int(refrain.strip("+")) * F(4 * m[0], m[1])
                if refrain[-1] == "+":
                    voices = [ly.again(v, size) for v in voices]
                if any(x[0] == "partial" for x in voices[0]):  # the double bars fall in the middle of a bar
                    voices = [[x for x in v if x != ("bar", "||")] for v in voices]
                voices, _ = ly.rondeau(voices, size)
            if word:
                voices[0] = ly.titled(voices[0], word)
            ly.write(f, name, voices, key=key)
            corrected(f)


def main(folder, only):
    if (Path(folder) / "de-la-barre_Pieces-a-deux-flutes_04-fl.ly").exists():
        return barre(Path(folder), only)
    if (Path(folder) / "Sonate_stimmen_01-01-solo.ly").exists():
        return philidor(Path(folder), only)
    for op, _, book in BOOKS:
        for n, (_, moves) in enumerate(book, 1):
            for k, (name, source, *_) in enumerate(moves, 1):
                f = HERE / f"boismortier-{op}-{n}-{k}.abc"
                if only and f.stem not in only:
                    continue
                ly.write(f, name, dance(Path(folder), name, source))
                corrected(f)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
