/**
 * What there is to know by heart, for the exams of theory: words, signs and facts, each with the grade where it is asked for the first time.
 * In English, as everything else; the Spanish of all of it is in es-exam.ts, and tests/exam.test.ts sees that nothing is missing.
 */
import type { Mark } from './snippet';

/** A word that is in the scores, and what it says. Only words of the same kind are mixed as answers. */
export interface Term {
  g: number;
  kind: 'speed' | 'change' | 'force' | 'way' | 'road';
  word: string;
  means: string;
}
const term = (g: number, kind: Term['kind'], word: string, means: string): Term => ({ g, kind, word, means });
export const TERMS: Term[] = [
  term(1, 'speed', 'Allegro', 'fast and cheerful'),
  term(1, 'speed', 'Andante', 'at a walking pace'),
  term(1, 'speed', 'Adagio', 'slow'),
  term(1, 'speed', 'Moderato', 'neither fast nor slow'),
  term(2, 'speed', 'Presto', 'very fast'),
  term(2, 'speed', 'Largo', 'very slow and broad'),
  term(2, 'speed', 'Allegretto', 'a little less fast than Allegro'),
  term(3, 'speed', 'Vivace', 'lively and quick'),
  term(3, 'speed', 'Andantino', 'a little quicker than Andante'),
  term(4, 'speed', 'Grave', 'slow and solemn'),
  term(4, 'speed', 'Prestissimo', 'as fast as one can'),
  term(4, 'speed', 'Larghetto', 'a little less slow than Largo'),
  term(2, 'change', 'ritardando', 'slowing down little by little'),
  term(2, 'change', 'accelerando', 'getting faster little by little'),
  term(2, 'change', 'a tempo', 'back to the speed of before'),
  term(3, 'change', 'più mosso', 'faster, from here on'),
  term(3, 'change', 'meno mosso', 'slower, from here on'),
  term(4, 'change', 'ritenuto', 'held back at once'),
  term(4, 'change', 'rubato', 'taking time from some notes to give it to others'),
  term(5, 'change', 'stringendo', 'pressing on, more and more urgent'),
  term(5, 'change', 'allargando', 'broader and louder at the same time'),
  term(5, 'change', 'l’istesso tempo', 'the beat stays the same though the meter changes'),
  term(1, 'force', 'piano', 'soft'),
  term(1, 'force', 'forte', 'loud'),
  term(2, 'force', 'crescendo', 'louder little by little'),
  term(2, 'force', 'diminuendo', 'softer little by little'),
  term(2, 'force', 'mezzo forte', 'moderately loud'),
  term(3, 'force', 'subito piano', 'suddenly soft'),
  term(3, 'force', 'sforzando', 'a sudden accent on one note'),
  term(4, 'force', 'morendo', 'dying away'),
  term(4, 'force', 'fortepiano', 'loud, and soft at once'),
  term(5, 'force', 'smorzando', 'fading out, in sound and in speed'),
  term(2, 'way', 'legato', 'joining the notes, without a break'),
  term(2, 'way', 'staccato', 'short and detached'),
  term(3, 'way', 'dolce', 'sweetly'),
  term(3, 'way', 'cantabile', 'as if it were sung'),
  term(3, 'way', 'marcato', 'every note marked'),
  term(4, 'way', 'leggiero', 'lightly'),
  term(4, 'way', 'espressivo', 'with expression'),
  term(4, 'way', 'maestoso', 'majestically'),
  term(4, 'way', 'sostenuto', 'holding every note for its full length'),
  term(5, 'way', 'con brio', 'with spirit'),
  term(5, 'way', 'scherzando', 'playfully'),
  term(5, 'way', 'tranquillo', 'calmly'),
  term(5, 'way', 'giocoso', 'full of joy'),
  term(2, 'road', 'Da Capo', 'back to the beginning'),
  term(2, 'road', 'Fine', 'it ends here'),
  term(3, 'road', 'Dal Segno', 'back to the sign'),
  term(3, 'road', 'Coda', 'a last part, to finish'),
  term(3, 'road', 'tacet', 'this movement is not played'),
  term(4, 'road', 'attacca', 'on to the next movement without stopping'),
  term(4, 'road', 'ossia', 'another way of playing it'),
  term(4, 'road', 'tutti', 'everybody together'),
];

/** Words that say nearly the same: they are never together among the answers of a question */
export const NEARLY: Record<string, string> = Object.fromEntries(
  Object.entries({
    slow: 'Adagio Largo Grave Larghetto',
    middle: 'Andante Andantino Moderato Allegretto',
    fast: 'Allegro Presto Vivace Prestissimo',
    back: 'ritardando ritenuto allargando meno_mosso rubato',
    on: 'accelerando più_mosso stringendo',
    same: 'a_tempo l’istesso_tempo',
    fade: 'diminuendo morendo smorzando',
    blow: 'sforzando fortepiano',
    merry: 'scherzando giocoso con_brio leggiero',
    long: 'legato sostenuto cantabile',
    soft: 'dolce tranquillo espressivo',
  }).flatMap(([k, l]) => l.split(' ').map((w) => [w.replace('_', ' '), k])),
);

/** What is drawn over or under a note */
export const MARKS: { g: number; mark: Mark; means: string }[] = [
  { g: 1, mark: 'p', means: 'Play softly' },
  { g: 1, mark: 'f', means: 'Play loudly' },
  { g: 1, mark: 'breath', means: 'Breathe here' },
  { g: 1, mark: 'slur', means: 'Only one breath and one tongue for both notes' },
  { g: 2, mark: 'staccato', means: 'Play the note short' },
  { g: 2, mark: 'fermata', means: 'Hold the note longer than it lasts' },
  { g: 2, mark: 'accent', means: 'Play the note with more force than the others' },
  { g: 2, mark: 'louder', means: 'Louder little by little' },
  { g: 2, mark: 'softer', means: 'Softer little by little' },
  { g: 3, mark: 'tenuto', means: 'Hold the note for its full length' },
  { g: 3, mark: 'pp', means: 'Play very softly' },
  { g: 3, mark: 'ff', means: 'Play very loudly' },
  { g: 3, mark: 'trill', means: 'Alternate it quickly with the note above' },
  { g: 4, mark: 'mordent', means: 'The note, its neighbour and the note again, very quickly' },
  { g: 4, mark: 'turn', means: 'Go around the note: above, on it, below and on it' },
  { g: 4, mark: 'sfz', means: 'A sudden accent on this note' },
];

/** The rest: a question, the right answer first, and why */
export interface Fact {
  g: number;
  ask: string;
  say: string[];
  why: string;
}
const fact = (g: number, ask: string, say: string[], why: string): Fact => ({ g, ask, say, why });
export const FACTS: Fact[] = [
  fact(
    1,
    'How many lines does a staff have?',
    ['Five', 'Four', 'Six', 'Seven'],
    'Five lines, and the four spaces between them.',
  ),
  fact(
    1,
    'What does the treble clef tell us?',
    ['Where G is', 'Where C is', 'How fast it goes', 'How loud it is'],
    'It curls round the second line, and that line is G. That is why it is also called the G clef.',
  ),
  fact(
    1,
    'What does a sharp do to a note?',
    ['Raises it a semitone', 'Lowers it a semitone', 'Makes it longer', 'Makes it louder'],
    'A semitone is the smallest step there is: from one key of a piano to the next.',
  ),
  fact(
    1,
    'What does a flat do to a note?',
    ['Lowers it a semitone', 'Raises it a semitone', 'Makes it shorter', 'Makes it softer'],
    'A semitone is the smallest step there is: from one key of a piano to the next.',
  ),
  fact(
    1,
    'What does a natural sign do?',
    ['Cancels a sharp or a flat', 'Raises the note a semitone', 'Repeats the bar', 'Ends the piece'],
    'The note is again as it is without anything.',
  ),
  fact(
    1,
    'What is the vertical line that crosses the staff for?',
    ['To separate the bars', 'To separate the notes', 'To breathe', 'To play louder'],
    'Every bar has the same number of beats, and the first one is a little stronger.',
  ),
  fact(
    1,
    'In 3/4, what does the 3 say?',
    [
      'How many beats each bar has',
      'How many bars there are',
      'How fast it goes',
      'How many times it is played',
    ],
    'Above, how many; below, which figure is one beat: 4 is the quarter note.',
  ),
  fact(
    1,
    'What do two dots before a double bar line mean?',
    ['Repeat', 'Stop', 'Play softer', 'Turn the page'],
    'Back to the other dots, or to the beginning if there are none.',
  ),
  fact(
    2,
    'What does a dot after a note do?',
    ['Adds half of its length', 'Makes it twice as long', 'Makes it short', 'Adds one beat'],
    'A dotted half note lasts two beats and one more: three.',
  ),
  fact(
    2,
    'How long does an accidental last?',
    ['Until the end of the bar', 'Until the end of the piece', 'Only for that note', 'Until the next line'],
    'It serves for the same note at the same height. The bar line cancels it.',
  ),
  fact(
    2,
    'What is an octave?',
    [
      'The distance from a note to the next one with the same name',
      'A group of eight bars',
      'A piece for eight',
      'A figure of eight beats',
    ],
    'Eight notes counting both ends, and twice the vibrations.',
  ),
  fact(
    2,
    'Between which notes is there only a semitone, with no sharps or flats?',
    ['E–F and B–C', 'C–D and F–G', 'D–E and A–B', 'E–F and A–B'],
    'On a piano, they are the two places without a black key in between.',
  ),
  fact(
    2,
    'What do 1 and 2 over the last bars mean?',
    [
      'The first time, the one with 1; the second time, the one with 2',
      'Play them once and twice',
      'Two players take turns',
      'Count one and two',
    ],
    'On repeating, the bar with the 1 is skipped.',
  ),
  fact(
    2,
    'What joins a tie?',
    [
      'Two notes of the same height, which sound as one',
      'Two different notes in one breath',
      'Two bars that are repeated',
      'Two voices',
    ],
    'The second one is not tongued again. If the notes are different, it is a slur.',
  ),
  fact(
    2,
    'Where is it best to breathe?',
    [
      'At the end of a phrase, or after a long note',
      'In the middle of a slur',
      'At every bar line',
      'Only when there is no air left',
    ],
    'A breath is part of the music: it separates the phrases, as a comma does with words.',
  ),
  fact(
    3,
    'How many semitones are there in an octave?',
    ['Twelve', 'Eight', 'Seven', 'Ten'],
    'Seven white keys and five black ones.',
  ),
  fact(
    3,
    'How is a major scale built?',
    [
      'Tone, tone, semitone, tone, tone, tone, semitone',
      'Tone, semitone, tone, tone, semitone, tone, tone',
      'All tones',
      'Semitone, tone, tone, tone, semitone, tone, tone',
    ],
    'The semitones are between the third and the fourth, and between the seventh and the eighth.',
  ),
  fact(
    3,
    'What do C major and A minor share?',
    ['The key signature', 'The tonic', 'The dominant', 'The speed'],
    'They are relatives: the minor one begins three semitones below.',
  ),
  fact(
    3,
    'What is the name of the first degree of a scale?',
    ['Tonic', 'Dominant', 'Subdominant', 'Leading note'],
    'It is home: where the music rests and usually ends.',
  ),
  fact(
    3,
    'What is the name of the fifth degree of a scale?',
    ['Dominant', 'Tonic', 'Mediant', 'Leading note'],
    'After the tonic, it is the one that rules most, and it always wants to go back to it.',
  ),
  fact(
    3,
    'In 6/8, how many beats does the bar have?',
    ['Two, of three eighth notes each', 'Six', 'Three, of two eighth notes each', 'Eight'],
    'It is counted in two and each beat is divided into three: a compound meter.',
  ),
  fact(
    3,
    'What is a syncopation?',
    [
      'A note that begins on a weak part and goes on over a strong one',
      'Three notes in the time of two',
      'A very short note',
      'A bar without the first beat',
    ],
    'The accent arrives before it is expected: that is why it pushes.',
  ),
  fact(
    3,
    'What is a phrase in music?',
    [
      'A musical idea that begins and comes to rest',
      'Four notes in a row',
      'All that fits on one line',
      'The words of a song',
    ],
    'As in speech: it goes somewhere and it breathes at the end. Four or eight bars are usual.',
  ),
  fact(
    3,
    'What is an upbeat, or anacrusis?',
    ['Notes before the first strong beat', 'The last bar', 'A fast bar', 'The first note of each bar'],
    'Usually the last bar lacks what the upbeat took.',
  ),
  fact(
    4,
    'What does the harmonic minor scale raise?',
    ['The seventh degree', 'The third degree', 'The sixth and the seventh degrees', 'The fourth degree'],
    'So it has a leading note a semitone from the tonic, and that wide step from the sixth to the seventh.',
  ),
  fact(
    4,
    'And going up, what does the melodic minor scale raise?',
    [
      'The sixth and the seventh degrees',
      'The seventh degree',
      'The third degree',
      'The second and the third degrees',
    ],
    'Going down they return to their place, and it is the natural minor scale.',
  ),
  fact(
    4,
    'Which chords make a perfect cadence?',
    ['Dominant and tonic', 'Subdominant and tonic', 'Tonic and dominant', 'Dominant and sixth degree'],
    'It is the full stop of music.',
  ),
  fact(
    4,
    'Which cadence stays in the air, as a comma?',
    ['The half cadence', 'The perfect cadence', 'The plagal cadence', 'The deceptive cadence'],
    'It stops on the dominant, and asks to go on.',
  ),
  fact(
    4,
    'What is an appoggiatura?',
    [
      'A note that leans on the beat and then moves by step',
      'A very fast note before the beat',
      'A note that is repeated',
      'A note without a beat',
    ],
    'It takes its time from the note it leans on: usually half of it. That is where the expression is.',
  ),
  fact(
    4,
    'What is a hemiola?',
    [
      'Two bars of three that sound as three of two',
      'Three notes in the time of two',
      'A bar of five',
      'A rest of a whole bar',
    ],
    'Baroque music uses it before the cadences.',
  ),
  fact(
    4,
    'How does a trill of the Baroque usually begin?',
    ['On the note above', 'On the written note', 'On the note below', 'An octave higher'],
    'It leans on the note above, which clashes with the bass, and then resolves.',
  ),
  fact(
    4,
    'What is a modulation?',
    ['A change of key', 'A change of speed', 'A change of meter', 'A change of instrument'],
    'Music usually goes to neighbours: those with one sharp or flat more or less.',
  ),
  fact(
    5,
    'What is a cadenza?',
    [
      'A passage for the soloist alone, free in time',
      'The end of every phrase',
      'A melody of the orchestra',
      'A passage that is repeated twice',
    ],
    'It usually comes just before the end of a movement, while the orchestra waits.',
  ),
  fact(
    5,
    'Which mode is like a minor scale with its sixth degree raised?',
    ['Dorian', 'Phrygian', 'Lydian', 'Mixolydian'],
    'On the white keys, from D to D. Scarborough Fair is in this mode.',
  ),
  fact(
    5,
    'Which mode is like a major scale with its seventh degree lowered?',
    ['Mixolydian', 'Lydian', 'Dorian', 'Locrian'],
    'On the white keys, from G to G. It is everywhere in the music of Ireland.',
  ),
  fact(
    5,
    'Which are the parts of a movement in sonata form?',
    [
      'Exposition, development and recapitulation',
      'Theme and variations',
      'Minuet, trio and minuet',
      'Prelude and fugue',
    ],
    'It shows two themes, plays with them, and brings them back in the home key.',
  ),
  fact(
    5,
    'What is a rondo?',
    [
      'A piece whose refrain comes back between different episodes',
      'A canon for three voices',
      'A dance in three',
      'A piece without a key',
    ],
    'A B A C A: the refrain always comes home.',
  ),
  fact(
    5,
    'Where does a deceptive cadence go from the dominant?',
    ['To the sixth degree', 'To the tonic', 'To the fourth degree', 'To the second degree'],
    'The ear waits for the tonic and gets its relative.',
  ),
  fact(
    5,
    'In the Baroque, how are equal eighth notes played in the French style?',
    [
      'Unequal: the first of each two longer',
      'All staccato',
      'Faster and faster',
      'In triplets, leaving out the second one',
    ],
    'They are the notes inégales. They go by step and in moderate movements.',
  ),
  fact(
    5,
    'What is the basso continuo?',
    [
      'A bass with figures from which the chords are made up',
      'A very long bass note',
      'The lowest voice of a choir',
      'A bass that repeats the same bars',
    ],
    'A cello plays the line, and a harpsichord fills in the harmony. The one that repeats is an ostinato.',
  ),
  fact(
    5,
    'Which is the usual order of a Baroque suite?',
    [
      'Allemande, courante, sarabande and gigue',
      'Allegro, adagio, minuet and rondo',
      'Prelude, fugue, aria and choral',
      'Gigue, sarabande, courante and allemande',
    ],
    'Between the sarabande and the gigue there was room for minuets, bourrées or gavottes.',
  ),
];
