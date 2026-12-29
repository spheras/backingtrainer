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
  term(2, 'speed', 'Moderato', 'neither fast nor slow'),
  term(2, 'speed', 'Presto', 'very fast'),
  term(2, 'speed', 'Largo', 'very slow and broad'),
  term(3, 'speed', 'Allegretto', 'a little less fast than Allegro'),
  term(3, 'speed', 'Vivace', 'lively and quick'),
  term(4, 'speed', 'Grave', 'slow and solemn'),
  term(2, 'change', 'ritardando', 'slowing down little by little'),
  term(2, 'change', 'accelerando', 'getting faster little by little'),
  term(2, 'change', 'a tempo', 'back to the speed of before'),
  term(3, 'change', 'più mosso', 'faster, from here on'),
  term(3, 'change', 'meno mosso', 'slower, from here on'),
  term(4, 'change', 'ritenuto', 'held back at once'),
  term(4, 'change', 'rubato', 'taking time from some notes to give it to others'),
  term(5, 'change', 'allargando', 'slowing down, and with more sound'),
  term(5, 'change', 'l’istesso tempo', 'the beat stays the same though the meter changes'),
  term(1, 'force', 'piano', 'soft'),
  term(1, 'force', 'forte', 'loud'),
  term(2, 'force', 'crescendo', 'louder little by little'),
  term(2, 'force', 'diminuendo', 'softer little by little'),
  term(2, 'force', 'mezzo forte', 'moderately loud'),
  term(3, 'force', 'sforzando', 'a sudden accent on one note'),
  term(5, 'force', 'morendo', 'dying away'),
  term(2, 'way', 'legato', 'joining the notes, without a break'),
  term(2, 'way', 'staccato', 'short and detached'),
  term(4, 'way', 'dolce', 'sweetly'),
  term(4, 'way', 'cantabile', 'as if it were sung'),
  term(4, 'way', 'marcato', 'every note marked'),
  term(4, 'way', 'leggiero', 'lightly'),
  term(4, 'way', 'espressivo', 'with expression'),
  term(4, 'way', 'maestoso', 'majestically'),
  term(4, 'way', 'sostenuto', 'holding every note for its full length'),
  term(4, 'way', 'con brio', 'with energy'),
  term(5, 'way', 'scherzando', 'playfully'),
  term(4, 'way', 'tranquillo', 'calmly'),
  term(5, 'way', 'giocoso', 'full of joy'),
  term(2, 'road', 'Da Capo', 'back to the beginning'),
  term(2, 'road', 'Fine', 'it ends here'),
  term(3, 'road', 'Dal Segno', 'back to the sign'),
  term(3, 'road', 'Coda', 'a last part, to finish'),
  term(4, 'road', 'tutti', 'everybody together'),
];

/** Words that say nearly the same: they are never together among the answers of a question */
export const NEARLY: Record<string, string> = Object.fromEntries(
  Object.entries({
    slow: 'Adagio Largo Grave',
    middle: 'Andante Moderato Allegretto',
    fast: 'Allegro Presto Vivace',
    back: 'ritardando ritenuto allargando meno_mosso rubato',
    on: 'accelerando più_mosso',
    same: 'a_tempo l’istesso_tempo',
    fade: 'diminuendo morendo',
    merry: 'scherzando giocoso con_brio leggiero',
    smooth: 'legato sostenuto cantabile dolce tranquillo espressivo',
  }).flatMap(([k, l]) => l.split(' ').map((w) => [w.replace('_', ' '), k])),
);

/** What is drawn over or under a note */
export const MARKS: { g: number; mark: Mark; means: string }[] = [
  { g: 1, mark: 'p', means: 'Play softly' },
  { g: 1, mark: 'f', means: 'Play loudly' },
  { g: 1, mark: 'breath', means: 'Breathe here' },
  { g: 2, mark: 'slur', means: 'Join both notes: nothing is heard between them' },
  { g: 2, mark: 'staccato', means: 'Play the note short' },
  { g: 2, mark: 'fermata', means: 'Hold the note longer than what is written' },
  { g: 2, mark: 'accent', means: 'Play the note with more force than the others' },
  { g: 2, mark: 'louder', means: 'Play louder little by little' },
  { g: 2, mark: 'softer', means: 'Play softer little by little' },
  { g: 4, mark: 'tenuto', means: 'Hold the note for its full length' },
  { g: 3, mark: 'pp', means: 'Play very softly' },
  { g: 3, mark: 'ff', means: 'Play very loudly' },
  { g: 4, mark: 'trill', means: 'Alternate the note, very quickly, with the one above' },
  { g: 4, mark: 'mordent', means: 'Play the note, its neighbour and the note again, very quickly' },
  { g: 4, mark: 'turn', means: 'Go around the note: above, on it, below and on it' },
  { g: 4, mark: 'sfz', means: 'Give a sudden accent to this note' },
];

/**
 * The rest: a question, the right answer first, why, and the topic of the course (academy/course.json) where it is explained. Nothing is asked
 * that is not explained there, nor before it is; and only what is missed when it is not known: in front of a score, one reads, counts, hears or
 * plays it worse. What other instruments do, dates, names and curiosities are not that (docs/design/exams.md, “What is worth asking”).
 */
export interface Fact {
  g: number;
  from: string;
  ask: string;
  say: string[];
  why: string;
}
const fact = (g: number, from: string, ask: string, say: string[], why: string): Fact => ({
  g,
  from,
  ask,
  say,
  why,
});
export const FACTS: Fact[] = [
  fact(
    1,
    'the-stave',
    'How are the lines of the staff counted?',
    ['From the bottom up', 'From the top down', 'From the middle outwards', 'From left to right'],
    'The first one is the lowest: the higher a note is written, the higher it sounds.',
  ),
  fact(
    1,
    'the-stave',
    'What does the treble clef tell us?',
    ['Where G is', 'Where C is', 'How fast it goes', 'How loud it is'],
    'It curls round the second line, and that line is G. That is why it is also called the G clef.',
  ),
  fact(
    1,
    'first-signs',
    'What does a sharp do to a note?',
    ['It makes it a little higher', 'It makes it a little lower', 'It makes it longer', 'It makes it louder'],
    'It goes up to the note just beside it, by the smallest step there is.',
  ),
  fact(
    1,
    'first-signs',
    'What does a flat do to a note?',
    [
      'It makes it a little lower',
      'It makes it a little higher',
      'It makes it shorter',
      'It makes it softer',
    ],
    'It goes down to the note just beside it, by the smallest step there is.',
  ),
  fact(
    1,
    'first-signs',
    'What does a natural sign do?',
    ['Cancels a sharp or a flat', 'Raises the note a semitone', 'Repeats the bar', 'Ends the piece'],
    'The note is again as it is without anything.',
  ),
  fact(
    1,
    'bars-and-meters',
    'What is the vertical line that crosses the staff for?',
    ['To separate the bars', 'To separate the notes', 'To breathe', 'To play louder'],
    'Every bar has the same number of beats, and the first one is a little stronger.',
  ),
  fact(
    1,
    'bars-and-meters',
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
    'first-signs',
    'What do two dots before a double bar line mean?',
    ['Repeat', 'Stop', 'Play softer', 'Turn the page'],
    'Back to the other dots, or to the beginning if there are none.',
  ),
  fact(
    2,
    'dot-and-tie',
    'What does a dot after a note do?',
    ['Adds half of its length', 'Makes it twice as long', 'Makes it short', 'Adds one beat'],
    'A dotted quarter note lasts one beat and a half; a dotted half note, two and one more: three.',
  ),
  fact(
    2,
    'sharps-and-flats',
    'A sharp is written beside one note. How far does it hold?',
    [
      'Until the end of the bar',
      'Until the end of the piece',
      'Only for that note',
      'Until the end of the staff',
    ],
    'It holds for that same note, at that height, each time that it comes in the bar. The bar line cancels it.',
  ),
  fact(
    2,
    'leaps',
    'What is an octave?',
    [
      'The distance from a note to the next one with the same name',
      'A group of eight bars',
      'A piece for eight',
      'A figure of eight beats',
    ],
    'Eight names, counting both ends: from one G to the next one.',
  ),
  fact(
    2,
    'sharps-and-flats',
    'Between which notes is there only a semitone, with no sharps or flats?',
    ['E–F and B–C', 'C–D and F–G', 'D–E and A–B', 'E–F and A–B'],
    'Between all the others there is a tone.',
  ),
  fact(
    2,
    'the-road',
    'At the end of a part that is repeated there is a bar with a 1 above, and another with a 2. How are they played?',
    [
      'The first time, that of the 1; on repeating, only that of the 2',
      'Both of them, one after the other, both times',
      'That of the 1 once, and that of the 2 twice',
      'One person plays that of the 1, and another that of the 2',
    ],
    'On repeating, one leaps over the bar with the 1.',
  ),
  fact(
    2,
    'dot-and-tie',
    'What does a tie join?',
    [
      'Two notes of the same height, which sound as one',
      'Two different notes in one breath',
      'Two bars that are repeated',
      'Two voices',
    ],
    'The second one is not played again. If the notes are different, it is a slur.',
  ),
  fact(
    2,
    'upbeat',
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
    2,
    'key-signature',
    'At the beginning of the staff, beside the clef, there is one sharp. Which notes are played sharp?',
    ['Every F, high or low', 'Only the F of the top line', 'Only the first F of each bar', 'All the notes'],
    'That sharp is always F sharp. It is written once, and it holds for all of them until the end.',
  ),
  fact(
    3,
    'interval-quality',
    'How many semitones are there in an octave?',
    ['Twelve', 'Eight', 'Seven', 'Ten'],
    'Five tones and two semitones: ten, and two more.',
  ),
  fact(
    3,
    'major-scales',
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
    'minor-keys',
    'What do C major and A minor have in common?',
    ['The key signature', 'The tonic', 'The dominant', 'The speed'],
    'They are relatives: the minor one begins three semitones below.',
  ),
  fact(
    3,
    'degrees',
    'What is the name of the first degree of a scale?',
    ['Tonic', 'Dominant', 'Subdominant', 'Leading note'],
    'It is home: where the music rests and usually ends.',
  ),
  fact(
    3,
    'degrees',
    'What is the name of the fifth degree of a scale?',
    ['Dominant', 'Tonic', 'Mediant', 'Leading note'],
    'After the tonic, it is the one that rules most, and it always wants to go back to it.',
  ),
  fact(
    3,
    'compound-time',
    'At an ordinary speed, how many beats are felt in a bar of 6/8?',
    ['Two, of three eighth notes each', 'Six', 'Three, of two eighth notes each', 'Eight'],
    'Only when it is very slow is it counted in six. Each beat is divided into three: it is a compound meter.',
  ),
  fact(
    3,
    'syncopation',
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
    'phrases',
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
    'upbeat',
    'What is an upbeat, or anacrusis?',
    ['Notes before the first strong beat', 'The last bar', 'A fast bar', 'The first note of each bar'],
    'Usually the last bar lacks what the upbeat took.',
  ),
  fact(
    4,
    'minor-scales',
    'Compared with the natural minor scale, which degree is higher in the harmonic one?',
    ['The seventh degree', 'The third degree', 'The sixth and the seventh degrees', 'The fourth degree'],
    'So it has a leading note a semitone from the tonic, and that wide step from the sixth to the seventh.',
  ),
  fact(
    4,
    'minor-scales',
    'Compared with the natural minor scale, which degrees are higher in the melodic one, going up?',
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
    'cadences',
    'In a perfect cadence, from which chord to which does the music go?',
    [
      'From the dominant to the tonic',
      'From the subdominant to the tonic',
      'From the tonic to the dominant',
      'From the dominant to the sixth degree',
    ],
    'It is the full stop of music.',
  ),
  fact(
    4,
    'cadences',
    'Which cadence ends on the dominant, and leaves the phrase open?',
    ['The half cadence', 'The perfect cadence', 'The plagal cadence', 'The deceptive cadence'],
    'It is like a comma: something has to come after it.',
  ),
  fact(
    4,
    'cadences',
    'In a deceptive cadence, which chord comes after the dominant?',
    [
      'That of the sixth degree',
      'That of the tonic',
      'That of the fourth degree',
      'That of the second degree',
    ],
    'The ear waits for the tonic and gets its relative.',
  ),
  fact(
    4,
    'ornaments',
    'What is an appoggiatura?',
    [
      'A note that leans on the beat and then moves by step',
      'A note that is played short and detached',
      'A note that is repeated',
      'A note without a beat',
    ],
    'It takes its time from the note it leans on: usually half of it. That is where the expression is.',
  ),
  fact(
    4,
    'triplets',
    'What is a hemiola?',
    [
      'Two bars of three that sound as three of two',
      'A bar with one beat too many',
      'A bar of five',
      'A rest of a whole bar',
    ],
    'Baroque music uses it before the cadences.',
  ),
  fact(
    4,
    'ornaments',
    'How does a trill of the Baroque usually begin?',
    ['On the note above', 'On the written note', 'On the note below', 'An octave higher'],
    'It leans on the note above, which clashes with the bass, and then resolves.',
  ),
  fact(
    4,
    'articulation',
    'Four notes under a slur. How are they played?',
    [
      'Joined, with nothing between them',
      'Short, and apart from each other',
      'Each one louder',
      'As one long note',
    ],
    'Only the first one is begun afresh: the others come out of it one after another.',
  ),
  fact(
    5,
    'modulation',
    'What is a modulation?',
    ['A change of key', 'A change of speed', 'A change of meter', 'A change of instrument'],
    'Music usually goes to neighbours: those with one sharp or flat more or less.',
  ),
  fact(
    5,
    'modulation',
    'A piece in C major begins to have F sharps, and rests on G. Which key has it moved to?',
    ['To G major', 'To F major', 'To D minor', 'To none: it is still in C major'],
    'F sharp is the leading note of G. The new accidental tells which house one is going to.',
  ),
  fact(
    5,
    'seventh-chords',
    'In a dominant seventh chord, where does the seventh usually move next?',
    ['Down, to the next note', 'Up, to the next note', 'Up, by a leap', 'It does not move'],
    'In G, B, D, F, the F goes down to E: that is where the phrase can rest.',
  ),
  fact(
    5,
    'double-accidentals',
    'What does a double sharp do to a note?',
    ['Raises it a whole tone', 'Raises it a semitone', 'Takes away its sharp', 'Raises it an octave'],
    'Two semitones. It is written when each degree of the scale has to keep its own name.',
  ),
  fact(
    5,
    'double-accidentals',
    'What does 8va over some notes mean?',
    [
      'They are played an octave higher',
      'They are played eight times',
      'They are played faster',
      'They are left out',
    ],
    'It saves many little lines. It ends where its dotted line does.',
  ),
  fact(
    5,
    'irregular-meters',
    'How are the five beats of 5/4 usually grouped?',
    [
      'Three and two, or two and three',
      'All five equally strong',
      'Two and a half, twice',
      'All five without any accent',
    ],
    'The second accent tells which of the two it is.',
  ),
  fact(
    5,
    'sonata',
    'In a concerto, what is the cadenza?',
    [
      'A passage for the soloist alone, free in time',
      'The first time that the orchestra plays',
      'A melody of the orchestra',
      'A passage that is repeated twice',
    ],
    'It usually comes just before the end of a movement, while the orchestra waits.',
  ),
  fact(
    5,
    'modes',
    'Which mode is like a natural minor scale with its sixth degree raised?',
    ['Dorian', 'Phrygian', 'Lydian', 'Mixolydian'],
    'From D to D, without sharps or flats. Scarborough Fair is in this mode.',
  ),
  fact(
    5,
    'modes',
    'Which mode is like a major scale with its seventh degree lowered?',
    ['Mixolydian', 'Lydian', 'Dorian', 'Phrygian'],
    'From G to G, without sharps or flats. It is everywhere in the music of Ireland.',
  ),
  fact(
    5,
    'forms',
    'What is a rondo?',
    [
      'A piece whose refrain comes back between different episodes',
      'A canon for three voices',
      'A dance in three',
      'A piece without a key',
    ],
    'A B A C A: the refrain always comes home.',
  ),
];
