/**
 * What a teacher says, by its occasion. These are the words of the app, short and for anybody: those of each teacher come with them, in the
 * `words` of teacher.json (core/teachers.ts), and what one of them does not say is said like this. What goes in {0}, {1}… is told, for each
 * occasion, in the format of a teacher (`SCHEMAS["teacher"]` in tools/bt/library.py), and a test sees that they are the same ones.
 */
export const WORDS = {
  /* The first day */
  introduce:
    'Hello, {0}. I am {1}. I can prepare your classes, listen to you and set you homework. How long do you usually have to play?',
  level: 'Hello, {0}! I am {1}. How far have you got?',
  ear: 'May I listen to you, to tell you which notes did not come out?',
  begin: 'Each day there will be a class of {0} minutes ready for you. Shall we begin?',
  /* On opening the class */
  first: 'Every day there will be a class for you here. Shall we begin?',
  empty: 'There is nothing here to prepare a class with yet. Look in the library.',
  over: 'The class of today is done.',
  rest: 'See you tomorrow.',
  tasks: 'There is some homework for tomorrow.',
  one: 'One thing left.',
  left: '{0} things left.',
  now: 'Now, “{0}”.',
  handed: 'The homework is done.',
  owed: 'The homework is still to be done.',
  then: 'After it, the class.',
  lesson: 'Before playing, a lesson: {0}.',
  unit: 'Today, something new: {0}.',
  last: 'The last thing you played was “{0}”.',
  back: 'Hello again.',
  calm: 'We begin with something easy.',
  end: 'From here on, your works are chosen among all there is in the library.',
  /* Before the first note */
  sound: 'First, the sound.',
  technique: 'Now, the technique.',
  study: 'Now, the study.',
  work: 'Now, the work.',
  friend: 'And to finish, something you already know.',
  bar: 'Look at bar {0}: it went wrong last time.',
  bars: 'Look at bars {0} to {1}: they went wrong last time.',
  signs: 'Look at the key signature: {0}.',
  top: 'The highest note is {0}, in bar {1}.',
  low: 'The lowest note is {0}, in bar {1}.',
  breath: 'From bar {1} on there are {0} seconds without a rest.',
  fast: 'The fastest passage begins in bar {0}.',
  /* After it */
  good: 'Well played.',
  on: 'On to the next thing.',
  enough: 'That is enough of this for today.',
  given: 'It goes into your homework.',
  only: 'Now only bar {0}, at {1}%.',
  some: 'Now only bars {0} to {1}, at {2}%.',
  faster: 'Now a little faster: at {0}%.',
  same: 'Once more, at the same speed.',
  slower: 'Now slower: at {0}%.',
  neat: 'Clean. Tomorrow, another one.',
  again: 'Slower, and with all the notes alike.',
  learnt: 'You have learnt it. It will come back in a few days.',
  clean: 'Clean. Twice in a row, and the speed goes up a little.',
  quick: 'Clean and at full speed. One more day like that and you have learnt it.',
  slips: 'Nearly there. Look where the slips are.',
  nearly: 'Nearly there. Go back to the bar that failed.',
  lost: 'Take it slower, and only a few bars at a time.',
  /* When the music stops in the middle */
  whole: 'Good. Now, the whole thing.',
  stopped: 'Whenever you like, we go on from here.',
  heard: 'Listen to yourself without hurry. When you have finished, we go on.',
} as const;
export type Occasion = keyof typeof WORDS;
