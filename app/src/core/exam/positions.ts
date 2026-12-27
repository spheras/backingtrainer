import { t } from '../i18n';
import { texts, type Make, type Subject } from './question';

const press: Make = (_, r, a) => {
  if (!a.notes.length) return null;
  const midi = r.one(a.notes);
  return {
    kind: 'press',
    topic: `press${midi}`,
    ask: t('How is this note played? Press it on the instrument.'),
    midi,
    name: a.call(midi),
    options: [],
    right: 0,
  };
};
const place: Make = (_, r, a) => {
  if (a.notes.length < 2) return null;
  const midi = r.one(a.notes),
    near = [...a.notes]
      .filter((n) => n % 12 !== midi % 12 && !a.alike?.(n, midi))
      .sort((x, y) => Math.abs(x - midi) - Math.abs(y - midi));
  return {
    kind: 'place',
    topic: `place${midi}`,
    ask: t('Which note comes out like this?'),
    midi,
    ...r.among({ text: a.call(midi) }, texts(near.slice(0, 6).map(a.call))),
  };
};

const PLAN: [Make, number][] = [
  [press, 6],
  [place, 4],
];
/** The grade is in the notes that are asked (`About.notes`) */
export const POSITIONS: Subject = {
  id: 'fingers',
  name: 'Positions',
  says: 'Where the fingers go for each note, on the drawing of the instrument',
  own: true,
  by: { press, place },
  plan: { 1: PLAN, 2: PLAN, 3: PLAN, 4: PLAN, 5: PLAN },
};
