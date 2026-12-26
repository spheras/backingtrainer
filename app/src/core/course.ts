/**
 * The course: all the music of the app in the order in which a teacher of the transverse flute would give it, from the first three notes to the
 * whole instrument. Each unit has one theme, and its exercises, its studies and its works are about it; it leans on the ones before.
 * One or two of its works are enough to go on. In Spanish, in core/es-course.ts.
 *
 * How it was put in order: the range grows from an octave in the middle (level 1) to high C (2), high E (3) and high B (4); the keys go round the
 * circle of fifths to both sides (G and F, D and B♭, A and E♭…). A study may ask for a little more than the works, because it is played slowly.
 * The movements of a sonata are in different units, each where its own theme is: going back to a sonata that one half knows is part of the course.
 */
export interface Unit {
  /** kept for ever: the progress of people hangs from it */ id: string;
  level: 1 | 2 | 3 | 4 | 5;
  title: string;
  /** what one will be able to do at the end */ aim: string;
  /** what the teacher asks to listen to while practising it */ listen: string;
  /** exercises of sound (core/drills.ts) */ sound: string[];
  /** scales, arpeggios, patterns and articulation, in the keys of its works */ technique: string[];
  studies: string[];
  /** to choose from: one or two finish the unit */ works: string[];
  /** for two flutes */ duet?: string;
}

/** Our second library: its pieces are called so in the app (core/libraries.ts) */
const more = (id: string) => `btmusicbooks:${id}`;
const easy = (n: number) => more(`gariboldi-30-${n}`),
  mignonne = (n: number) => more(`gariboldi-131-${n}`),
  kohler = (book: 1 | 2, n: number) => more(`kohler-33-${book}-${n}`),
  andersen = (n: number) => `andersen-41-${n}`;

export const COURSE: Unit[] = [
  // Level 1: the middle of the flute, where the sound is made
  {
    id: 'first-notes',
    level: 1,
    title: 'The first five notes',
    aim: 'You play from G to D with a steady sound, and start each note with the tongue.',
    listen: 'Listen to the end of each note: it should stop, not fall.',
    sound: ['x.long.G.major.5.tongued'],
    technique: ['x.scale.G.major.5.tongued', 'x.scale.G.major.5.legato'],
    studies: [],
    works: ['tres-notas', 'cucu', 'abejita', 'adios-invierno'],
  },
  {
    id: 'b-flat',
    level: 1,
    title: 'B flat and low F',
    aim: 'You play in F major, with a B flat as clear as the notes next to it.',
    listen: 'Listen whether B flat comes out as open as A, or a little covered.',
    sound: ['x.long.F.major.5.tongued'],
    technique: ['x.scale.F.major.5.tongued', 'x.scale.F.major.5.slur2'],
    studies: [],
    works: ['hansel-gretel', 'atardecer', 'cuco-burro', 'fuente-clara'],
  },
  {
    id: 'the-break',
    level: 1,
    title: 'From C to D: the break',
    aim: 'You go from C to D and back without a bump, although nearly every finger moves.',
    listen: 'Listen between C and D: there should be no third note in the middle.',
    sound: ['x.long.A.major.5.tongued', 'x.semitones.G.chromatic.5.legato'],
    technique: ['x.scale.C.major.5.tongued', 'x.scale.C.major.5.slur2', 'x.scale.A.minor.5.legato'],
    studies: [],
    works: ['estrellita', 'pajarito', 'lavanda'],
  },
  {
    id: 'low-d',
    level: 1,
    title: 'Down to low E and D',
    aim: 'You go down to low D without the sound fading on the way.',
    listen: 'Listen to low E and low D: they should be wide and calm, never blown harder.',
    sound: ['x.long.D.major.1.tongued'],
    technique: ['x.scale.D.major.1.tongued', 'x.scale.D.major.1.legato'],
    studies: [],
    works: ['claro-de-luna', 'ye-banks', 'arirang', 'oda-alegria', 'hejo'],
  },
  // Level 2: two octaves of simple tunes, and the first studies
  {
    id: 'one-octave',
    level: 2,
    title: 'From one G to the next',
    aim: 'You jump from one G to the next with the air, and the high one is not louder than the low one.',
    listen: 'Listen to the high G just as it begins: is it there at once, or does the low one sound first?',
    sound: ['x.long.G.major.1.tongued'],
    technique: ['x.scale.G.major.1.tongued', 'x.scale.G.major.1.legato', 'x.arpeggio.G.major.1.tongued'],
    studies: ['notas-largas'],
    works: ['largo-nuevo-mundo', 'nana-brahms', 'agur-jaunak', 'amazing-grace'],
    duet: more('boismortier-op11-2-5'),
  },
  {
    id: 'above-the-stave',
    level: 2,
    title: 'Above the stave: A, B and C',
    aim: 'You reach high B and C with fast air and loose lips.',
    listen: 'Listen to the highest note of each phrase: it should sing, not whistle.',
    sound: ['x.long.A.minor.1.tongued'],
    technique: ['x.scale.A.minor.1.legato', 'x.threes.G.major.1.tongued', 'x.broken.G.major.1.slur3'],
    studies: [easy(1)],
    works: ['planxty-irwin', 'varmland', 'londonderry'],
    duet: more('boismortier-op11-1-5'),
  },
  {
    id: 'long-phrases',
    level: 2,
    title: 'Long phrases, few breaths',
    aim: 'You decide where to breathe before you start, and reach the end of the phrase with air to spare.',
    listen: 'Listen to the last note of each phrase: it tells you whether you shared out the air well.',
    sound: ['x.swell.G.major.1.tongued'],
    technique: ['x.scale.G.pentatonic.1.legato', 'x.fours.G.major.1.legato'],
    studies: [easy(3)],
    works: ['si-amas-belleza', 'acorde-perdido', 'aloha-oe', 'nana-arroyo', 'hector'],
    duet: more('boismortier-op11-6-7'),
  },
  {
    id: 'six-eight',
    level: 2,
    title: 'Six-eight, and D major',
    aim: 'You feel two beats in each bar of six quavers, and you play F sharp and C sharp without thinking.',
    listen: 'Listen to the third quaver of each group: it should be light, and never late.',
    sound: ['x.swell.D.major.1.tongued'],
    technique: ['x.arpeggio.D.major.1.legato', 'x.broken.D.major.1.tongued', 'x.threes.D.major.1.slur3'],
    studies: [easy(8)],
    works: ['nana-cornelius', 'flores-primavera', 'pastoral-haydn'],
    duet: more('devienne-duos-1-3'),
  },
  {
    id: 'dotted-notes',
    level: 2,
    title: 'Dotted notes and upbeats',
    aim: 'You give the dot its full length, and the short note belongs to the one that follows.',
    listen: 'Listen to the short note after the dot: is it really short, or has it turned into a triplet?',
    sound: ['x.swell.F.major.1.tongued'],
    technique: [
      'x.scale.F.major.1.slur2',
      'x.arpeggio.F.major.1.legato',
      'x.turns.D.major.1.tongued',
      'x.thirds.G.major.1.tongued',
    ],
    studies: [easy(12)],
    works: ['trucha', 'santa-lucia', 'scotland-brave'],
    duet: more('boismortier-op11-5-4'),
  },
  {
    id: 'minor',
    level: 2,
    title: 'E minor and its D sharp',
    aim: 'You hear at once whether a tune is in minor, and you know when the seventh note goes up.',
    listen: 'Listen to D sharp: it wants to go up to E, so let it lean that way.',
    sound: ['x.long.E.minor.1.tongued'],
    technique: ['x.scale.E.harmonic.1.tongued', 'x.arpeggio.E.minor.1.slur2', 'x.scale.D.melodic.1.legato'],
    studies: [easy(21)],
    works: ['golondrinas-brahms', 'stella-splendens', 'agujero-muro'],
    duet: more('devienne-duos-2-2'),
  },
  {
    id: 'two-flats',
    level: 2,
    title: 'Two flats: E flat joins in',
    aim: 'You play in B flat major and in G minor, and E flat no longer takes you by surprise.',
    listen: 'Listen to middle E flat: if it sounds stuffy, the left first finger has not lifted.',
    sound: ['x.long.G.minor.1.tongued'],
    technique: ['x.scale.G.minor.1.slur2', 'x.arpeggio.G.minor.1.legato', 'x.scale.Eb.major.1.legato'],
    studies: [easy(9)],
    works: ['saludo-manana', 'korobushka', 'lorelei'],
    duet: more('boismortier-op17-6-6'),
  },
  // Level 3: the intermediate student, who already plays real pieces and now learns to say something with them
  {
    id: 'slurs-and-tongue',
    level: 3,
    title: 'Slurred or tongued',
    aim: 'You play the slurs exactly as they are written, and you can choose good ones when there are none.',
    listen: 'Listen to the last note under each slur: it should be light, but not cut short.',
    sound: ['x.semitones.D.chromatic.1.legato'],
    technique: ['x.scale.C.major.1.legato', 'x.turns.G.major.1.two2', 'x.turns.G.major.1.all'],
    studies: [easy(4), easy(11), easy(16)],
    works: ['jesus-alegria', 'gluck-orphee-1', 'cancion-pastor'],
    duet: more('devienne-duos-1-1'),
  },
  {
    id: 'low-c',
    level: 3,
    title: 'The very bottom: low C',
    aim: 'You go down to low C and it speaks at once, softly too.',
    listen: 'Listen to the start of low C: if it takes a moment to come, use slower air, not more of it.',
    sound: ['x.long.C.major.2.tongued'],
    technique: ['x.scale.C.major.2.tongued', 'x.arpeggio.C.dom7.1.tongued', 'x.scale.E.minor.1.slur2'],
    studies: [easy(10)],
    works: ['boda-mairi', 'fado-coimbra', 'je-te-veux'],
  },
  {
    id: 'singing-line',
    level: 3,
    title: 'Singing like a voice',
    aim: 'You play a song so that one can almost understand the words.',
    listen: 'Listen to the repeated notes: a singer would never give two of them the same weight.',
    sound: ['x.swell.C.major.1.tongued'],
    technique: ['x.arpeggio.Eb.major.1.legato', 'x.scale.Bb.major.1.legato', 'x.fives.G.major.1.legato'],
    studies: [easy(6)],
    works: ['eres-el-reposo', 'a-la-musica', 'suenos-wagner', 'no-guardo-rencor'],
    duet: more('devienne-duos-5-2'),
  },
  {
    id: 'triplets',
    level: 3,
    title: 'Three against two',
    aim: 'You change from two notes in a beat to three and back without the beat moving.',
    listen: 'Listen to the second note of each triplet: it is the one that always runs.',
    sound: ['x.swell.D.minor.1.tongued'],
    technique: ['x.threes.D.melodic.1.slur3', 'x.broken.D.minor.1.slur3', 'x.scale.D.harmonic.1.legato'],
    studies: [easy(23)],
    works: ['tras-un-sueno', 'serenata-schubert', 'cancion-mayo'],
  },
  {
    id: 'up-to-high-e',
    level: 3,
    title: 'The third octave: D, E flat and E',
    aim: 'You go through high D up to E without squeezing, and come back down just as easily.',
    listen: 'Listen to high E: if it is hard or cracks, there is too much lip and too little air.',
    sound: ['x.octaves.G.major.5.legato', 'x.long.G.major.2.tongued'],
    technique: ['x.scale.E.minor.2.legato', 'x.thirds.C.major.1.slur2', 'x.arpeggio.E.minor.2.legato'],
    studies: [mignonne(4), easy(5), mignonne(1)],
    works: ['koehler-op30-3', 'nielsen-taagen', 'greensleeves'],
    duet: 'koehler-andante',
  },
  {
    id: 'off-the-beat',
    level: 3,
    title: 'Off the beat',
    aim: 'You place the notes that fall between the beats, with the foot quiet and sure below.',
    listen: 'Listen to the silence on the beat: it has to be as exact as a note.',
    sound: ['x.semitones.G.chromatic.1.legato'],
    technique: ['x.scale.G.blues.1.tongued', 'x.turns.G.major.1.off', 'x.arpeggio.G.dom7.1.off'],
    studies: [mignonne(3), easy(26)],
    works: ['trigueira', 'when-the-saints', 'diva-imperio', 'escalera-swing'],
  },
  {
    id: 'baroque-ornaments',
    level: 3,
    title: 'Trills and leaning notes',
    aim: 'You begin a baroque trill from the note above, and lean on the appoggiaturas before you let them go.',
    listen: 'Listen to the first note of the trill: it clashes with the bass, and that is the beauty of it.',
    sound: ['x.semitones.C.chromatic.1.legato'],
    technique: ['x.turns.Bb.major.1.legato', 'x.turns.D.minor.1.legato', 'x.scale.G.melodic.1.slur2'],
    studies: [easy(14)],
    works: ['philidor-re-1', 'valentine-12-3-3', 'haendel-do-1', 'boismortier-44-2-3'],
    duet: more('barre-suite-5-3'),
  },
  {
    id: 'a-minor',
    level: 3,
    title: 'A minor and its G sharp',
    aim: 'You go through F and G sharp with calm fingers, and play a slow and a quick movement of the same sonata.',
    listen: 'Listen to the step from F to G sharp: it is wide, but it must not sound like a jump.',
    sound: ['x.swell.A.minor.1.tongued'],
    technique: ['x.scale.A.harmonic.1.legato', 'x.scale.A.melodic.1.legato', 'x.arpeggio.E.dom7.1.legato'],
    studies: [easy(17), mignonne(19)],
    works: ['marcello-2-10-3', 'haendel-do-3', 'marcello-2-10-1', 'para-elisa', 'marcello-2-10-4'],
    duet: more('devienne-duos-1-2'),
  },
  {
    id: 'dance-steps',
    level: 3,
    title: 'Minuets and jigs',
    aim: 'You make the first beat dance and let the others go, each dance with its own step.',
    listen: 'Listen to the bar as a whole: if every beat weighs the same, nobody will dance.',
    sound: ['x.semitones.E.chromatic.1.legato'],
    technique: ['x.thirds.G.major.1.staccato', 'x.broken.C.major.1.two1', 'x.arpeggio.C.major.1.tongued'],
    studies: [easy(7)],
    works: ['minueto-sol', 'musica-acuatica', 'valentine-12-3-4', 'haendel-do-5'],
    duet: more('boismortier-op17-6-4'),
  },
  {
    id: 'playing-alone',
    level: 3,
    title: 'Playing alone',
    aim: 'You hold a whole piece on your own: the pulse, the harmony and the silences are yours.',
    listen: 'Listen to the pulse during the long notes: nobody else is going to keep it for you.',
    sound: ['x.octaves.D.minor.1.legato'],
    technique: ['x.fours.C.major.1.one3', 'x.sixths.D.minor.1.tongued', 'x.fourths.G.harmonic.1.tongued'],
    studies: [mignonne(6), kohler(1, 1), easy(19)],
    works: ['flauta-para-hugo', 'telemann-fantasia-6-3', 'telemann-fantasia-5-3'],
  },
  // Level 4: the whole range, the harder keys, and the works that every flautist plays
  {
    id: 'trills-in-time',
    level: 4,
    title: 'Trills that keep time',
    aim: 'You play short trills in a quick movement without losing the beat.',
    listen: 'Listen to the note after the trill: if it is late, the trill had one turn too many.',
    sound: ['x.semitones.Bb.chromatic.1.legato'],
    technique: ['x.turns.D.major.2.legato', 'x.scale.E.harmonic.2.one3', 'x.scale.D.minor.2.tongued'],
    studies: [mignonne(15), mignonne(20)],
    works: ['philidor-re-3', 'philidor-re-2', 'valentine-12-5-4'],
    duet: more('barre-suite-5-4'),
  },
  {
    id: 'two-sharps',
    level: 4,
    title: 'Two sharps: D major and B minor',
    aim: 'You play in D major and in B minor through two octaves, and A sharp has its place in your hand.',
    listen: 'Listen to A sharp before B: it should pull upwards without being out of tune.',
    sound: ['x.octaves.D.major.1.legato'],
    technique: [
      'x.scale.D.major.2.three1',
      'x.scale.B.melodic.1.legato',
      'x.arpeggio.B.minor.1.legato',
      'x.broken.D.major.2.two1',
    ],
    studies: [mignonne(7), easy(22), mignonne(8)],
    works: ['boismortier-44-2-4', 'rey-montana', 'boismortier-44-2-1'],
    duet: more('devienne-duos-3-1'),
  },
  {
    id: 'two-voices',
    level: 4,
    title: 'Two voices in one flute',
    aim: 'You make the listener hear a bass and a melody where there is only one line.',
    listen: 'Listen to the low notes one after another, as if someone else were playing them.',
    sound: ['x.octaves.E.minor.1.legato'],
    technique: ['x.sixths.F.major.1.slur2', 'x.fourths.E.melodic.2.three1', 'x.arpeggio.D.dim7.1.legato'],
    studies: [andersen(3), andersen(11)],
    works: ['bach-partita-3', 'fuga-mi-menor', 'telemann-fantasia-6-1', 'telemann-fantasia-8-3'],
    duet: more('telemann-canon-1-3'),
  },
  {
    id: 'many-sharps',
    level: 4,
    title: 'Three sharps and more',
    aim: 'You play in A and in E major, and the key signature stops being something to count.',
    listen:
      'Listen to G sharp and D sharp: the hand is ready for them before the note comes, or it is too late.',
    sound: ['x.octaves.E.major.1.legato'],
    technique: [
      'x.scale.A.major.2.slur2',
      'x.scale.E.major.2.slur2',
      'x.arpeggio.A.major.2.legato',
      'x.scale.B.major.1.legato',
    ],
    studies: [mignonne(11), andersen(8), easy(27)],
    works: ['ave-maria', 'sonata-la-1', 'telemann-fantasia-9-1', 'fuga-fa-sostenido', 'la-manana'],
    duet: more('devienne-duos-4-1'),
  },
  {
    id: 'the-top',
    level: 4,
    title: 'Singing in the high notes',
    aim: 'You sing from high F up to A and B, and you can also do it softly.',
    listen: 'Listen to the colour of the high notes: they should be the same voice, only higher.',
    sound: ['x.octaves.G.major.1.legato', 'x.swell.G.major.2.tongued'],
    technique: ['x.scale.G.major.3.tongued', 'x.arpeggio.A.minor.2.legato', 'x.scale.D.major.3.legato'],
    studies: [mignonne(10), easy(24), easy(18)],
    works: ['lago-cisnes', 'silva-serata', 'massenet-meditation', 'silva-amor-perdido'],
    duet: 'koehler-cancion-alemana',
  },
  {
    id: 'slow-movements',
    level: 4,
    title: 'The great slow movements',
    aim: 'You keep a slow melody alive from its first note to its last, with nothing to hide behind.',
    listen: 'Listen to the long notes: each one should be going somewhere, even when nothing moves.',
    sound: ['x.swell.C.major.2.tongued'],
    technique: ['x.scale.C.major.2.legato', 'x.fives.D.major.2.legato', 'x.arpeggio.D.minor.2.legato'],
    studies: [mignonne(13), easy(29)],
    works: ['concierto-sol-2', 'mozart-andante', 'aus-liebe', 'gluck-orphee-2', 'koehler-op30-2'],
    duet: 'koehler-lamentoso',
  },
  {
    id: 'dance-tunes',
    level: 4,
    title: 'Quick dances without a rest',
    aim: 'You play a jig or a hornpipe up to speed and still have air at the end.',
    listen: 'Listen to the pulse and not to the notes: the quavers should roll by themselves.',
    sound: ['x.long.D.major.2.tongued'],
    technique: ['x.broken.G.major.2.tongued', 'x.fours.D.major.2.tongued', 'x.thirds.G.major.2.slur2'],
    studies: [kohler(1, 4), easy(20), mignonne(16)],
    works: ['pelirrojo', 'alondra-manana', 'hornpipe-marinero', 'lavandera', 'staten-island'],
    duet: 'chopin-mazurca-duo',
  },
  {
    id: 'light-staccato',
    level: 4,
    title: 'A light staccato',
    aim: 'You play short notes that ring, at any height, with the air never stopping behind them.',
    listen: 'Listen to how each note ends: a small bell, not a dry knock.',
    sound: ['x.octaves.C.major.1.legato'],
    technique: ['x.scale.F.major.2.staccato', 'x.turns.G.major.2.staccato', 'x.arpeggio.C.major.2.staccato'],
    studies: [mignonne(14), easy(28), andersen(2)],
    works: ['bizet-arlesienne', 'habanera-viardot', 'marcello-2-10-2', 'haendel-do-4'],
    duet: 'mozart-non-piu-andrai',
  },
  {
    id: 'french-sound',
    level: 4,
    title: 'The French sound',
    aim: 'You change the colour of the sound without changing how loud it is, above all in the low notes.',
    listen: 'Listen to the vowel inside the sound: first “ah”, then “oh”, then “oo”.',
    sound: ['x.swell.Eb.major.2.tongued'],
    technique: [
      'x.scale.Eb.major.2.slur2',
      'x.arpeggio.Eb.major.2.legato',
      'x.scale.G.melodic.2.legato',
      'x.scale.D.whole.1.legato',
    ],
    studies: [easy(15), andersen(15)],
    works: ['bizet-carmen', 'faure-sicilienne', 'gaubert-madrigal'],
  },
  // Level 5: the end of the road, and the start of another
  {
    id: 'double-tongue',
    level: 5,
    title: 'Double tongue: t-k',
    aim: 'You use “t-k” where a single tongue would arrive late, and nobody can tell which one it is.',
    listen: 'Listen to the “k”: play a bar with nothing else, and make it sound like the “t”.',
    sound: ['x.long.F.major.2.tongued'],
    technique: ['x.turns.F.major.1.double', 'x.turns.C.major.1.double', 'x.turns.D.major.2.double'],
    studies: [kohler(1, 9), andersen(16)],
    works: ['drowsy-maggie', 'concierto-carolan', 'pequenos-cisnes', 'cosecha', 'haste-wedding'],
  },
  {
    id: 'bach-in-company',
    level: 5,
    title: 'Bach, one voice among others',
    aim: 'You keep your line going for pages, and you know when the tune is yours and when it is not.',
    listen: 'Listen to the other parts: when they have the tune, give way without losing your sound.',
    sound: ['x.swell.G.minor.2.tongued'],
    technique: ['x.arpeggio.G.dim7.2.legato', 'x.fours.A.major.2.one3', 'x.scale.G.major.2.off'],
    studies: [andersen(14), kohler(1, 10)],
    works: ['fuga-sol-menor', 'concierto-sol-1', 'concierto-sol-3'],
    duet: more('telemann-canon-4-1'),
  },
  {
    id: 'alone-with-bach',
    level: 5,
    title: 'Alone on a stage',
    aim: 'You carry a great work for flute alone, and find in it where to breathe and where to wait.',
    listen: 'Listen to where the harmony rests: that is where the breaths are, not where the air runs out.',
    sound: ['x.octaves.A.minor.1.legato'],
    technique: ['x.arpeggio.A.minor.3.legato', 'x.scale.A.melodic.2.legato', 'x.sixths.D.major.2.slur2'],
    studies: [andersen(12), kohler(2, 4)],
    works: ['telemann-fantasia-12-1', 'bach-partita-4', 'bach-partita-1', 'quantz-capricho'],
  },
  {
    id: 'rubato',
    level: 5,
    title: 'Stealing time and giving it back',
    aim: 'You bend the time for the sake of the melody and still arrive together with the piano.',
    listen: 'Listen to the bass of the piano: it walks steadily, and only you go early or late.',
    sound: ['x.octaves.Eb.major.1.legato'],
    technique: ['x.scale.Ab.major.2.legato', 'x.arpeggio.Ab.major.3.legato', 'x.scale.C.melodic.3.slur2'],
    studies: [kohler(2, 3), kohler(2, 10), andersen(17)],
    works: ['chopin-nocturno', 'vals-adios', 'silva-sonho'],
  },
  {
    id: 'whole-flute',
    level: 5,
    title: 'The flute from end to end',
    aim: 'You go from the bottom to the top at full speed, and there is no corner of the flute left to fear.',
    listen: 'Listen to the joins between the octaves: the public should not notice that there are any.',
    sound: ['x.octaves.B.minor.1.legato'],
    technique: [
      'x.scale.C.major.3.legato',
      'x.scale.C.chromatic.3.legato',
      'x.scale.Fs.harmonic.3.legato',
      'x.turns.G.major.2.all',
    ],
    studies: [andersen(10), andersen(7), kohler(2, 12)],
    works: ['sonata-la-2', 'silva-primeiro-amor', 'sonata-la-4'],
  },
];

/**
 * One piece of advice of a teacher for a study or a work of the course, about that very score. The bars are those printed on the page; the scores
 * that begin with an upbeat numbered 0 have none, because there the page and the loops do not count alike. A test looks after it.
 */
export const NOTES: Record<string, string> = {
  'tres-notas': 'The whole notes in bars 6 and 10 last four beats: count them all, and only then breathe.',
  cucu: 'The cuckoo of bars 5 and 6 is short: two notes, and a whole beat of silence.',
  abejita: 'In bars 9 to 12 the quavers fly on without a rest: breathe before bar 9.',
  'adios-invierno': 'Bars 10 and 12 are twins, one step apart: the pair of quavers is equally calm in both.',
  'hansel-gretel': 'The B flat of bar 14 lasts two beats: it is the place to check its sound.',
  atardecer: 'From bar 17 there are four bars of low F: each one starts again as calm as the first.',
  'cuco-burro': 'In bar 6 the cuckoo leaves a hole before the last B flat: the silence is part of the joke.',
  'fuente-clara': 'The two semiquavers in bars 14 and 15 are only a passing sigh: do not hurry towards them.',
  estrellita:
    'Bar 3 jumps over the break, from G to D. If the high G of bar 25 does not come yet, stay on the low one.',
  pajarito: 'Bar 7 ends on E and bar 8 falls on D: the left first finger is down for E and up for D.',
  lavanda: 'In bar 7 the tune climbs a sixth, from G to E: the air gets there before the fingers do.',
  hejo: 'Bars 9 and 10 repeat the same E over and over: the tongue taps, and the air never stops.',
  'claro-de-luna': 'Bars 13 and 14 walk down to low D: open the lips a little more with every step.',
  'ye-banks': 'Bar 10 goes down to low D and bar 11 climbs out of it: take the breath before, not there.',
  arirang: 'The D of bar 13 is the top of the song, and it lasts the whole bar: give it time to open.',
  'oda-alegria': 'Bar 14 falls from A to low D: hold it for its two beats, and then the theme comes home.',
  'notas-largas': 'From bar 19 you go below G: slower air, and the same colour as in the notes above.',
  'largo-nuevo-mundo':
    'Bars 11 and 15 go up to the high G: get there with the air, and do not make it louder.',
  'nana-brahms': 'Bar 12 whispers two low Gs and bar 13 opens an octave above: keep it a lullaby.',
  'agur-jaunak': 'Everything grows towards the high G in bar 26: until then, keep something back.',
  'amazing-grace': 'The D of bar 11 goes on into bar 12: it is the top of the verse, so let it grow.',
  [easy(1)]: 'In bar 27 G drops to the G an octave below: the low one should sound as full as the high.',
  'planxty-irwin':
    'Bars 21, 23 and 25 start on G, A and B: one climb in three steps, so save the best for the last.',
  varmland:
    'The G sharp in bar 4 goes straight to B: lean on it a little, it is what gives the song its colour.',
  londonderry: 'The top of the tune is the B in bar 15: save the best air of the whole song for it.',
  [easy(3)]:
    'The breath in bar 14 is for the low D that follows: take it calmly, without raising the shoulders.',
  'si-amas-belleza':
    'The song knocks three times on G in bar 3 and opens on the C of bar 4: sing towards it.',
  'acorde-perdido': 'The repeated Gs of bars 10 to 12 are somebody speaking: never two of them alike.',
  'aloha-oe': 'In bar 8 a G sharp slips in on the way back to A: lean on it a little.',
  'nana-arroyo': 'The A flat in bar 20 darkens the tune for a single beat: give it another colour.',
  hector: 'Bars 38 and 46 both go up to G: make the second one different from the first.',
  [easy(8)]: 'After so much legato, bars 44 and 45 are staccato: change the tongue, not the pulse.',
  'nana-cornelius': 'Bar 12 ends low, on E and D: keep air for the last word of the lullaby.',
  'flores-primavera': 'The C sharp in bar 11 lights up the phrase for a moment: go through it towards the D.',
  'pastoral-haydn':
    'From bar 29 there are rests between the quavers: each one is short, but it still has a sound of its own.',
  [easy(12)]: 'Bars 11 and 12 are the echo of 9 and 10, an octave higher: softer, but not flatter.',
  trucha: 'The trout darts in the semiquavers of bar 4: light, and without running ahead of the piano.',
  'santa-lucia': 'In bar 10 F sharp slides down to F: there is the whole sigh of the boatman’s song.',
  'scotland-brave':
    'If low C does not come yet in bars 4 and 36, play it an octave higher: the march begins in the next bar.',
  [easy(21)]:
    'In bars 1 and 2 the chord of D minor climbs with rests in between: the pulse lives in the rests.',
  'golondrinas-brahms':
    'The F natural in bar 12 is the saddest note of the song: come down to it without hurry.',
  'stella-splendens': 'C is natural in bar 9 and sharp from bar 25: that change lights up the whole song.',
  'agujero-muro': 'In bar 20 D sharp leans on E, and in bar 22 too: play it close to E, almost too high.',
  [easy(9)]: '“Delicato” in bar 17 brings an A flat: change the colour there, not only the finger.',
  'saludo-manana': 'The triplet in bar 16 fills one beat and no more: three even steps down.',
  korobushka: 'E flat arrives in bar 20 and the music opens: say it as an answer to the first part.',
  lorelei: 'Bar 4 is nothing but C sharp: it is the rock of the story, so do not hurry to leave it.',
  [easy(4)]: 'From the low D of bar 1 to the high D of bar 4: a single line, as if there were no octaves.',
  [easy(11)]: 'From bar 13 the accent is on the low note: let it ring while you climb the arpeggio.',
  [easy(16)]: 'In bar 6 the last three quavers have dots under a slur: separate them with the air, gently.',
  'jesus-alegria':
    'There is no rest from beginning to end: breathe after the first quaver of a group, never before it.',
  'gluck-orphee-1': 'The long crescendo of bars 25 and 26 ends on high C: start it from nearly nothing.',
  'cancion-pastor': 'Nobody has written slurs here: try bar 3 in pairs, then in one breath, and choose.',
  [easy(5)]:
    'In bar 5 the opening comes back an octave lower: for low C, more room in the mouth, not more air.',
  [easy(10)]: 'Bar 8 rests on low C after a long way down: the breath in bar 7 is for it.',
  'boda-mairi': 'The low C in bar 11 comes from E: slide the little finger there without squeezing.',
  'fado-coimbra': 'The low C in bar 14 is only a semiquaver: the little finger must already be on its way.',
  'je-te-veux': 'The low C of bar 36 ends a long phrase and rings for four beats: arrive softly and stay.',
  [easy(6)]: 'The low C sharp in bar 6 comes after a wide fall: open the throat and let it come.',
  'eres-el-reposo':
    'From bar 54 the tune climbs step by step up to bar 60: grow a little in each bar, not all at once.',
  'a-la-musica':
    'The second verse, from bar 23, has the same notes and other words: let the sound change too.',
  'suenos-wagner':
    'From bar 42 almost every note has an accidental: play it slowly as a scale, and then as a song.',
  'no-guardo-rencor': 'The song goes up to B only once, in bar 27: everything before it is on the way there.',
  [easy(23)]: 'The F sharp of bar 20 falls an octave in bar 22: the low one comes in like an echo.',
  'tras-un-sueno':
    'In bar 3 the triplets come after a tie: feel the beat inside the tie, or they will come late.',
  'serenata-schubert':
    'In bar 5 the piano is the guitar and you are the voice: a light triplet, and then stay on the D.',
  'cancion-mayo': 'The first triplet of bar 9 begins on a tied note: feel that third without tonguing it.',
  [mignonne(1)]:
    'When the accents come, lean on the first of the two slurred notes, and let the next ones be light.',
  [mignonne(3)]: 'The notes held over the bar line ask for patience: let them grow until they move.',
  [mignonne(4)]:
    'The high E in bar 9 comes after a G: the lips stay where they are, and the air goes faster.',
  'koehler-op30-3':
    'The E in bar 39 is the top of the piece: broaden towards it from bar 38, as “allargando” asks.',
  'nielsen-taagen':
    'The five repeated Gs in bar 3 are under one slur: a soft “du” for each, as if in the mist.',
  greensleeves: 'From bar 21 the tune is dressed in semiquavers: keep singing bars 5 to 12 underneath.',
  [easy(26)]: 'In bar 1 the crotchets fall between the beats: the accents are theirs, not the foot’s.',
  trigueira: 'In bars 25 and 26 the long note falls off the beat: lean on it, and keep the foot honest.',
  'when-the-saints':
    'The F natural in bar 30 and the E flat in bar 32 are the blue notes: lean on them with pleasure.',
  'diva-imperio':
    'The G sharp in bar 31 is a wink: everybody should notice it, and nobody should hear an effort.',
  'escalera-swing':
    'Each flight of stairs starts a note higher, in bars 5, 7, 9, 11 and 13: let the volume climb too.',
  [easy(14)]:
    'The trills of bars 1 and 2 end with two small notes that lead to the A above: do not stop there.',
  'philidor-re-1':
    'The rest in bar 1 is already music: breathe in it, in time, and the phrase starts by itself.',
  'valentine-12-3-3':
    'The very short pairs go on the beat, quick and light: the dotted note after them is the one that sings.',
  'haendel-do-1': 'Bars 1 and 2 come again in 3 and 4: the second time softer, or with a trill of your own.',
  'boismortier-44-2-3': 'In bar 2 low E answers high G: two voices are talking, so give each one its colour.',
  [easy(17)]:
    'The A of bar 47 is right at the top of the flute: if it does not come yet, play it an octave lower.',
  [mignonne(19)]: 'From bar 32 the two semiquavers only adorn the E: the E has to sound through them.',
  'marcello-2-10-3': 'In bars 10 and 11 C goes to C sharp and D to D sharp: each step hurts a little more.',
  'haendel-do-3': 'It stops on E in bar 43 without closing: leave the door open for the next movement.',
  'marcello-2-10-1':
    'In bars 15 to 17 the notes without a slur go down A, G, F: let them be heard, and the rest hangs from them.',
  'para-elisa': 'In bar 3 the arpeggio starts on low C: quiet air, or it will jump the octave.',
  'marcello-2-10-4':
    'From bar 7 every answer comes after a silence on the beat: feel it in the foot, not in the throat.',
  [easy(7)]: 'Slur two and let go of the third: in bars 1 to 3 that is the whole dance.',
  'minueto-sol':
    'The C sharp in bar 24 takes you to D, and in bar 29 the way home begins: two different rooms.',
  'musica-acuatica':
    'The tie into bar 42 shifts the weight: feel the beat under it without pushing the note.',
  'valentine-12-3-4':
    'In bar 13 D jumps down an octave and back: the low one is a step of the dance, not an accident.',
  'haendel-do-5':
    'From bar 33 the music goes to E minor: let it grow darker, and come back to the light in bar 65.',
  [mignonne(6)]: 'In bar 33 D minor turns into D major: the same song with the window open.',
  [kohler(1, 1)]:
    'The scale that falls from bar 11 meets G sharp twice: the fingers lead, and the ear checks.',
  [easy(19)]: 'Bar 32 is silent: count it, and start bar 33 as if the study began again.',
  'flauta-para-hugo':
    'From bar 72 the dotted figure is all slurred: mark it with the air, not with the tongue.',
  'telemann-fantasia-6-3':
    'The first six bars come back in 13, 25 and 37: each time you return from somewhere else.',
  'telemann-fantasia-5-3':
    'The second bar repeats the first: play it as an echo, and the whole jig has found its key.',
  [mignonne(20)]: 'The small pair in bar 1 is a turn around F: sing it calmly, inside the slur.',
  'philidor-re-3':
    'The upbeat and the long A belong together: lean on it, and let the quavers walk away from it.',
  'philidor-re-2':
    'The D trilled in bar 22 is tied to the one before: start the trill without tonguing again.',
  'valentine-12-5-4':
    'In bar 7 the short notes come first: on the beat, quick, and then the dotted one sings.',
  [mignonne(7)]: 'From bar 9 to the high G of bar 12 there is one line: grow without pushing the last note.',
  [easy(22)]: 'The Cs are natural from bar 11 to 21, and sharp again in 22: say so aloud before playing it.',
  'boismortier-44-2-4':
    'When the quavers fall to a low note again and again, that note is the bass: let it be heard.',
  'rey-montana':
    'The tune of bar 3 never stops coming back: start almost in secret, and save the force for the end.',
  'boismortier-44-2-1':
    'Where the triplets appear, the beat does not move: think of three a little before you get there.',
  [andersen(3)]: 'Play only the lowest note of each group first: that is the harmony to keep in your ear.',
  [andersen(11)]: 'Bar 1 is one chord broken into four leaps: hear it whole before you play it.',
  'bach-partita-3':
    'The G sharps of bars 1 and 3 belong to a voice below the tune: place them, do not hit them.',
  'fuga-mi-menor': 'Bar 13 says the same as bar 12, one step lower: let it be softer.',
  'telemann-fantasia-6-1':
    'The low notes that open the bars are a bass: lean on them, and the upper line will float.',
  'telemann-fantasia-8-3':
    'In bars 1 to 3 the low notes walk down B, A, G, F sharp, E: that is the bass, so let it be heard.',
  [mignonne(11)]:
    'From bar 9 B flat and C natural change everything: go from warm to cold without slowing down.',
  [andersen(8)]:
    'The B sharp at the end of bar 2 lives for the C sharp that follows: keep them close together.',
  [easy(27)]: 'The trills of bars 26 to 28 end with two small notes: in time, and straight into the low E.',
  'ave-maria': 'The highest note, the F sharp in bar 22, is short: the weight is on the E that follows it.',
  'fuga-fa-sostenido':
    'The theme climbs from the F sharp of bar 15 to the C sharp of bar 17: do not hurry the long notes on the way.',
  'sonata-la-1': 'The C natural in bar 34 darkens the whole movement for a moment: give it time.',
  'telemann-fantasia-9-1':
    'It opens with a leap of a tenth, from low E to G sharp: the E is the floor from which you jump.',
  'la-manana': 'In bar 11 D and G turn natural: the sun goes behind a cloud until bar 15.',
  [mignonne(10)]: 'Where high D falls to F sharp, keep the lips of the D: the lower note comes by itself.',
  [easy(24)]: 'The semiquavers of bar 3 turn around F: play it plain first, and then dress it.',
  [easy(18)]: 'From bar 40 the arpeggios jump off low D: the low note is the spring, so give it air.',
  'lago-cisnes':
    'The C natural in bar 17 opens the way to the loud return of the theme: let it grow from there.',
  'silva-serata': 'At “lontano” there is a low B: if your flute ends on C, play that note an octave higher.',
  'massenet-meditation':
    'Bar 3 falls from F sharp to low A and turns up again: one long sigh, triplet and all.',
  'silva-amor-perdido':
    'The same waltz begins low in bar 2 and an octave higher in bar 18: first tell it, then sing it.',
  [mignonne(13)]: 'From bar 16 the low G fades away: at “pp” the sound is thin, but still in tune.',
  [easy(29)]: 'The trills of bars 23 to 26 last a whole bar each: start them slowly and share out the air.',
  'concierto-sol-2':
    'There are only ten bars, and the last one waits on a low E: let it fade, do not cut it.',
  'mozart-andante':
    'The pause in bar 92 asks for a cadenza: a short one, made of the tune you have just played.',
  'aus-liebe': 'The rest in bar 19 is the first real place to breathe: plan the small breaths before it.',
  'gluck-orphee-2': 'The run in bar 8 is a sigh that climbs to high F, not an exercise: start it slowly.',
  'koehler-op30-2':
    'The theme comes back more than once: the time it goes up to high F is the one to wait for.',
  [kohler(1, 4)]: 'The D sharp of bar 1 is only a bite under the E: the accent stays on the E.',
  [easy(20)]:
    'The six semiquavers of the upbeat run towards the next beat: the weight is there, not at the start.',
  [mignonne(16)]: 'At “scherzando” the three small notes are a chuckle: very close to the note that follows.',
  pelirrojo: 'The F natural in bar 8 is the wild note of the tune: give it all its length.',
  'alondra-manana':
    'In bar 37 a crotchet D opens the group of quavers: there is where you may steal a breath.',
  'hornpipe-marinero':
    'In bar 23 a C sharp gets into the arpeggio of bar 21: practise the two bars one after the other.',
  lavandera:
    'In bars 21 and 22 D keeps sounding under the tune: it is the drone of the pipes, so keep it soft.',
  'staten-island': 'C turns natural in bars 23 and 24: two rough, happy bars. Enjoy them.',
  [mignonne(14)]: 'In bar 1 a rest cuts the semiquaver short: like a hiccup, always soft and in time.',
  [easy(28)]: 'From bar 1 the notes go in twos: the second of each pair must be as clear as the first.',
  [andersen(2)]: 'It asks for “molto leggiero”: in bar 3, up at high A, the tongue gets even smaller.',
  'bizet-arlesienne': 'From bar 11 it is the same tune with more notes: keep hearing bars 3 to 6 inside it.',
  'habanera-viardot': 'The piano keeps its habanera under your triplet in bar 16: do not give in to it.',
  'marcello-2-10-2':
    'Bars 13 and 14 say the same thing twice: an echo or an insistence. Choose, and make it clear.',
  'haendel-do-4':
    'There are two beats in the bar, not four: count in two, and the quavers become light by themselves.',
  [easy(15)]: 'Bar 1 climbs from low E flat: start it with a round “oh” and keep that colour up to G.',
  [andersen(15)]: 'In bar 1 every group falls from the top to a quaver, B flat: do not let it bump.',
  'bizet-carmen': 'It ends on a G held from bar 41 to 43, “ppp”: keep air and calm for it.',
  'faure-sicilienne':
    'The E natural in bar 4 is the colour of the whole piece: look for it in the sound, not the volume.',
  'gaubert-madrigal':
    'When the quavers walk down from G, one after another, it is a curtain falling: no accents.',
  [kohler(1, 9)]: '“Martellate”: from bar 1 each note is struck twice, and the “k” as hard as the “t”.',
  [andersen(16)]:
    'Before double tonguing bar 1, play it all with “k”: what sounds worst there is what to practise.',
  'drowsy-maggie':
    'The low E of bar 5 comes back between all the others: that is the drone, so let it growl.',
  'concierto-carolan':
    'From bar 13 to 15 the lower notes walk down B, A, G: that is the line, and the rest is air.',
  'pequenos-cisnes': 'The repeated Ds of bar 10 are dancers hand in hand: none of them takes a step ahead.',
  cosecha: 'The triplets on A in bar 21 are the place for “t-k-t”: light, and leaning forward.',
  'haste-wedding':
    'The A in bar 22 is the top of the tune: get there with the air of the phrase, without a push.',
  [andersen(14)]: 'The high D of bar 1 is a pedal: keep it soft, and sing the notes that move below it.',
  [kohler(1, 10)]:
    'In bar 1 the pairs come down one step at a time: lean on the first of each, and a scale appears.',
  'fuga-sol-menor':
    'The theme starts after a quaver of silence in bar 1: feel that rest, or the Ds will come early.',
  'concierto-sol-1':
    'In bar 8 the first triplets arrive while the others go on in two: do not drag them along.',
  'concierto-sol-3':
    'The only rest of the movement is in bar 29: mark all the breaths before the first rehearsal.',
  [andersen(12)]: 'In bar 1 the held D turns into an arpeggio without an accent: nobody should notice when.',
  [kohler(2, 4)]:
    'In bar 1 the pairs are slurred and the repeated notes tongued: calm fingers, small tongue.',
  'telemann-fantasia-12-1': '“Grave” in bar 1 and “Allegro” in bar 5: two characters, not one at two speeds.',
  'bach-partita-4':
    'The low E that keeps returning between the others is a drum: short, and always in its place.',
  'bach-partita-1':
    'After the first semiquaver of bar 1 nobody gives you a rest: breathe after the first note of a beat.',
  'quantz-capricho':
    'Bar 1 springs from low D to the D above and comes down: the low note holds up the whole scale.',
  [kohler(2, 3)]:
    'It is “like a cadenza”: in bar 1 the loud run asks, and the soft one answers from far away.',
  [kohler(2, 10)]: 'The cadenza is in bar 45: learn it slowly and in time, and only then set it free.',
  [andersen(17)]: 'In bar 1 high E flat never leaves: keep it as a pedal, and sing A flat, B flat, A flat.',
  'chopin-nocturno':
    'The left hand of the piano is the clock: fit the small notes between its beats, however many there are.',
  'vals-adios':
    'The run in bar 28 fits no beat: start it calmly, and the piano will wait for you at the top.',
  'silva-sonho': 'Bar 20 is a cadenza: decide where it rests before you decide how fast it goes.',
  [andersen(7)]:
    'Each of bars 1 to 3 starts with an accented A: the rest flies off from it, light and short.',
  [kohler(2, 12)]: 'Bar 29 begins another piece, in A major and in two: change the pulse, and the smile too.',
  'sonata-la-2':
    'The E of bar 12 is held up to bar 14 while the keyboard runs: listen to it, and leave the note with it.',
  'silva-primeiro-amor':
    'From bar 3 the upper notes are the waltz and the others its orchestra: two voices, two sounds.',
  'sonata-la-4':
    'The E of bar 12 goes on through bar 13 while the other parts run: wait in tempo, with the sound alive.',
};
