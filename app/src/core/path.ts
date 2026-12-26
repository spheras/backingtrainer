/**
 * The chosen path through the exercises (core/drills.ts), from the first five notes to the whole flute: what each one is called and what it is for,
 * with one thing to listen to. The order follows the levels, which are worked out from the notes; a test says if one is out of place.
 * In Spanish, in core/es-path.ts.
 */
export interface Step {
  id: string;
  title: string;
  purpose: string;
}
/** How many there are of each level */
export const STAGES = [16, 23, 20, 29, 12];
const steps: [recipe: string, title: string, purpose: string][] = [
  [
    'long.G.major.5.tongued',
    'Your first five notes',
    'Hold each note as steady as a line drawn with a ruler, from beginning to end.',
  ],
  [
    'scale.G.major.5.tongued',
    'Five steps up, five steps down',
    'Start every note with the tongue and give them all the same length.',
  ],
  [
    'scale.G.major.5.legato',
    'The same steps in one breath',
    'Only the fingers move: the air goes on as if there were a single note.',
  ],
  [
    'long.F.major.5.tongued',
    'A little lower',
    'Lower notes want slow, wide air: let them open without pushing.',
  ],
  [
    'scale.F.major.5.tongued',
    'B flat joins in',
    'Find the fingering of B flat before you play, and bring it out like its neighbours.',
  ],
  [
    'scale.F.major.5.slur2',
    'Two by two',
    'The tongue on the first note of each pair; the second one falls by itself.',
  ],
  [
    'swell.G.major.5.tongued',
    'Grow and fade',
    'Go from very soft to full and back without the pitch moving with you.',
  ],
  [
    'scale.A.minor.5.legato',
    'Five notes in minor',
    'Listen to the third note: it is the one that makes the music darker.',
  ],
  [
    'scale.G.minor.5.tongued',
    'G, now in minor',
    'Compare it with the first scale: a single note has changed.',
  ],
  [
    'scale.C.major.5.tongued',
    'Crossing the break',
    'From C to D nearly every finger moves: make it sound like one small step.',
  ],
  [
    'scale.C.major.5.slur2',
    'The break, slurred',
    'Move all the fingers at once, so that no stray note slips in between.',
  ],
  [
    'semitones.G.chromatic.5.legato',
    'Down by semitones',
    'Come back to each note with exactly the sound you left it with.',
  ],
  [
    'scale.A.major.5.tongued',
    'The open C sharp',
    'C sharp has hardly any fingers and wants to go sharp: hold it with the air.',
  ],
  [
    'scale.G.major.5.staccato',
    'Short and light',
    'The tongue touches and goes; the air keeps waiting behind it.',
  ],
  [
    'swell.F.major.5.tongued',
    'A longer wave',
    'Keep some air for the way down: fading is harder than growing.',
  ],
  ['long.A.major.5.tongued', 'From A to E', 'Keep the same colour on both sides of the break.'],
  ['scale.G.major.1.tongued', 'A whole octave', 'Think of the top note before you leave the bottom one.'],
  [
    'scale.G.major.1.legato',
    'One octave, slurred',
    'Going up, let the air run faster; do not squeeze the lips.',
  ],
  [
    'long.G.major.1.tongued',
    'From the middle outwards',
    'Make the ends of the octave sound as easy as its centre.',
  ],
  [
    'arpeggio.G.major.1.tongued',
    'The chord of G',
    'Prepare the jump to the octave with the air, not with the tongue.',
  ],
  [
    'scale.F.major.1.slur2',
    'F major in pairs',
    'Both notes of each pair last the same: do not run to the next one.',
  ],
  ['arpeggio.F.major.1.legato', 'The chord of F', 'Join the notes as if the ones in between were there too.'],
  ['scale.D.major.1.tongued', 'Down to low D', 'Close every key well before blaming the air.'],
  [
    'long.D.major.1.tongued',
    'The bottom of the flute',
    'Lower the air stream a little and leave the throat open.',
  ],
  ['threes.G.major.1.tongued', 'Three steps at a time', 'Lean lightly on the first of every three.'],
  [
    'thirds.G.major.1.tongued',
    'First thirds',
    'Hear the scale inside: the first notes of each pair climb it step by step.',
  ],
  [
    'scale.A.minor.1.legato',
    'A natural minor',
    'Nothing is raised here: enjoy the old, calm sound of the seventh note.',
  ],
  [
    'scale.E.harmonic.1.tongued',
    'The seventh that pulls',
    'The raised seventh wants to go home: place it close to the tonic.',
  ],
  [
    'scale.D.melodic.1.legato',
    'Two faces of D minor',
    'Up with two altered notes, down without them: hear the light change.',
  ],
  [
    'arpeggio.E.minor.1.slur2',
    'The chord of E minor',
    'Leave the pairs round, without a bump on the second note.',
  ],
  [
    'scale.G.pentatonic.1.legato',
    'Five notes that never clash',
    'Play it as a melody: any of its notes can follow any other.',
  ],
  [
    'semitones.C.chromatic.5.legato',
    'Semitones around the break',
    'Listen for the change of colour between D and D flat, and undo it.',
  ],
  ['fours.F.major.1.legato', 'Groups of four', 'The fingers fall in fours, but the line has a single slope.'],
  [
    'turns.D.major.1.tongued',
    'A tongue like a clock',
    'Say a small “t” against the air, always in the same place.',
  ],
  [
    'arpeggio.C.dom7.1.tongued',
    'The chord that asks',
    'The dominant seventh leaves a question open; the last note answers it.',
  ],
  [
    'semitones.D.chromatic.1.legato',
    'An octave of semitones',
    'Twelve small steps with a single colour of sound.',
  ],
  [
    'broken.G.major.1.slur3',
    'A chord in waves',
    'Each wave begins a little higher and all of them weigh the same.',
  ],
  ['threes.D.melodic.1.slur3', 'Threes in D minor', 'Let the altered notes pass without slowing down.'],
  [
    'scale.D.whole.1.legato',
    'A scale without a home',
    'There are no semitones here to guide you: trust your ear.',
  ],
  [
    'scale.Bb.major.1.legato',
    'B flat major',
    'Choose one fingering for B flat and keep it through the whole scale.',
  ],
  [
    'scale.C.major.1.legato',
    'C major, from the middle up',
    'From G upwards, aim the air a little higher instead of blowing harder.',
  ],
  [
    'scale.A.major.1.slur2',
    'Three sharps',
    'G sharp arrives twice in a hurry: have the little finger ready.',
  ],
  [
    'swell.C.major.1.tongued',
    'Swelling in the second octave',
    'High and soft goes flat: raise the air stream as you fade.',
  ],
  [
    'octaves.G.major.5.legato',
    'Octaves without a seam',
    'The lips come forward and the air speeds up: the fingers have little to do.',
  ],
  [
    'scale.D.chromatic.1.tongued',
    'All twelve notes',
    'Tongue slowly until no semitone is shorter than the others.',
  ],
  [
    'scale.G.chromatic.1.legato',
    'Chromatic, slurred',
    'Fingers close to the keys: the smaller the movement, the more even the scale.',
  ],
  [
    'scale.A.harmonic.1.legato',
    'The wide step',
    'Between F and G sharp there is a step and a half: do not let it sound like a jump.',
  ],
  [
    'scale.G.melodic.1.slur2',
    'G melodic minor',
    'Decide which way you are going before you reach the sixth note.',
  ],
  ['arpeggio.Bb.major.1.legato', 'The chord of B flat', 'Reach the top note with the air already there.'],
  [
    'arpeggio.C.minor.1.three1',
    'C minor, three and one',
    'The note on its own is light: it leaves the way clear for the next three.',
  ],
  [
    'thirds.C.major.1.slur2',
    'Thirds, slurred in twos',
    'Do not cut the second note of the pair to get to the next one.',
  ],
  ['fourths.G.harmonic.1.tongued', 'Fourths', 'Sing each fourth inside before you play it.'],
  [
    'fours.Bb.major.1.one3',
    'One alone and three together',
    'The short note gives the push and the slur takes it from there.',
  ],
  ['fives.G.major.1.legato', 'Runs of five', 'Run towards the long note, and rest on it.'],
  [
    'turns.G.major.1.two2',
    'Two slurred, two tongued',
    'The most useful articulation there is: keep the two short ones as light as the slur.',
  ],
  ['turns.F.major.1.double', 'First double tongue', 'Slowly: “k” has to weigh as much as “t”.'],
  [
    'turns.G.major.1.all',
    'Eight ways of saying it',
    'The notes repeat and the tongue changes: look at the slurs of the next phrase in good time.',
  ],
  [
    'scale.G.blues.1.tongued',
    'Blues in G',
    'Lean on the blue note and slide off it: it is only passing through.',
  ],
  [
    'long.G.major.2.tongued',
    'Two octaves from the centre',
    'The two ends must feel close to each other, and to the middle.',
  ],
  [
    'arpeggio.D.dim7.1.legato',
    'Four equal steps',
    'In a diminished seventh every step is a minor third: make them all alike.',
  ],
  ['scale.C.major.2.legato', 'Two octaves of C', 'From low C to high C with one idea of sound.'],
  ['scale.G.major.2.slur2', 'Two octaves of G', 'Think of the high G while you are still in the middle.'],
  [
    'scale.D.major.2.three1',
    'D major, three and one',
    'The high D changes register: get the air there first.',
  ],
  [
    'scale.F.major.2.staccato',
    'F major, staccato',
    'Short notes, long air: the support does not stop between them.',
  ],
  [
    'scale.Eb.major.2.slur2',
    'E flat major',
    'In the middle E flat the left first finger lifts: do not let the note sound covered.',
  ],
  [
    'scale.A.melodic.2.legato',
    'A melodic minor, two octaves',
    'High F sharp and G sharp are awkward together: take them apart slowly.',
  ],
  ['scale.E.harmonic.2.one3', 'E harmonic minor', 'Do not let the articulation hide the wide step.'],
  [
    'scale.C.chromatic.2.legato',
    'Chromatic from low C',
    'Group it in fours in your head and it will stop feeling endless.',
  ],
  ['octaves.D.major.1.legato', 'Octaves up to the third register', 'Place the high note, do not hit it.'],
  [
    'swell.G.major.2.tongued',
    'Swelling through two octaves',
    'The same wave at the bottom and at the top, and the pitch quite still.',
  ],
  [
    'arpeggio.C.major.2.tongued',
    'C major arpeggio, two octaves',
    'Four notes to a beam, three to a chord: count the beats, not the chord.',
  ],
  [
    'arpeggio.A.minor.2.legato',
    'A minor arpeggio, two octaves',
    'Keep the corners of the lips still as you go up.',
  ],
  [
    'arpeggio.F.dom7.2.slur2',
    'Dominant seventh of F, two octaves',
    'Hear where it is going from the very first note.',
  ],
  [
    'arpeggio.G.dim7.2.legato',
    'Diminished seventh, two octaves',
    'The same shape again and again: the fingers must not notice the octave.',
  ],
  ['broken.D.major.2.two1', 'Broken chord in D', 'Two slurred and one tongued, always with the same swing.'],
  [
    'thirds.G.major.2.slur2',
    'Thirds through two octaves',
    'Keep the lower notes full: the higher ones look after themselves.',
  ],
  [
    'sixths.F.major.1.slur2',
    'Sixths',
    'Two voices at once: a low one and a high one, each with its own line.',
  ],
  [
    'fours.C.major.2.three1',
    'Fours through two octaves',
    'Give the tongued note the same length as the slurred ones.',
  ],
  [
    'fives.D.major.2.legato',
    'Runs of five through two octaves',
    'Breathe where it is marked, even if you could go on.',
  ],
  [
    'turns.Bb.major.1.off',
    'Slurs off the beat',
    'The foot goes with the beat and the slur against it: do not let either give way.',
  ],
  [
    'turns.C.major.1.double',
    'Double tongue across the break',
    'Fingers and tongue have to meet: if they do not, go slower.',
  ],
  [
    'scale.E.minorpent.2.legato',
    'Pentatonic from low E',
    'Fewer notes, wider steps: leave no holes between them.',
  ],
  [
    'scale.A.blues.2.slur2',
    'Blues, two octaves',
    'The same blue note in each octave, each time in a different voice.',
  ],
  [
    'scale.G.major.3.tongued',
    'The whole flute in G',
    'Up to high B and down to low D without leaving the key.',
  ],
  [
    'scale.E.major.2.slur2',
    'Four sharps, two octaves',
    'D sharp and G sharp: the two little fingers take turns.',
  ],
  [
    'sixths.D.major.2.slur2',
    'Sixths through two octaves',
    'Tune the high notes with the low ones, not on their own.',
  ],
  [
    'fourths.E.melodic.2.three1',
    'Fourths in E minor',
    'Leave the fingers down when the next note is going to need them.',
  ],
  ['thirds.Db.major.2.legato', 'Thirds with five flats', 'Read the key signature once and then listen.'],
  [
    'scale.Bb.major.2.legato',
    'B flat major, two octaves',
    'Go through the high F without tightening the hands.',
  ],
  ['thirds.A.melodic.2.legato', 'Thirds in A minor', 'The altered notes change on the way down: look ahead.'],
  [
    'scale.C.major.3.legato',
    'The whole flute in C',
    'From the first C to the last: the highest one wants fast air and calm hands.',
  ],
  ['scale.B.major.2.legato', 'B major', 'Five sharps lie well under the hand once the thumb stops worrying.'],
  [
    'scale.Fs.harmonic.3.legato',
    'F sharp harmonic minor',
    'E sharp is F with another meaning: think of where it leads.',
  ],
  [
    'scale.C.melodic.3.slur2',
    'C melodic minor, the whole flute',
    'Know the way down as well as you know the way up.',
  ],
  [
    'scale.C.chromatic.3.legato',
    'Three octaves by semitones',
    'The third octave has its own fingerings: learn them in fours.',
  ],
  ['arpeggio.Ab.major.3.legato', 'A flat, from end to end', 'Big leaps, small movements.'],
  [
    'arpeggio.E.dim7.3.slur2',
    'Diminished seventh, the whole flute',
    'Nothing tells you where you are except your ear.',
  ],
  ['turns.D.major.2.double', 'Double tongue through two octaves', 'The higher you go, the smaller the “k”.'],
  [
    'turns.G.major.2.all',
    'Eight articulations, two octaves',
    'If you can tell them apart with your eyes closed, you have them.',
  ],
  ['scale.B.blues.3.off', 'Blues from end to end', 'Let the slurs swing against the beat.'],
];
export const PATH: Step[] = steps.map(([recipe, title, purpose]) => ({ id: `x.${recipe}`, title, purpose }));
