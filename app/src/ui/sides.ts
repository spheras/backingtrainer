import { NOTES } from '../audio/pitch';
import { signature } from '../core/filter';
import { t, tone } from '../core/i18n';
import { rungs } from '../core/ladder';
import type { Skill, Traits } from '../core/skills';

/** The sides of playing, as the head of a line */
export const SIDES: Record<Skill, string> = {
  high: 'High notes',
  low: 'Low notes',
  keys: 'Key',
  fingers: 'Fast notes',
  rhythm: 'Rhythm',
  leaps: 'Leaps',
  stamina: 'Breath',
};
const note = (midi: number) => tone(NOTES[((midi % 12) + 12) % 12]) + (Math.floor(midi / 12) - 1);

/** What a score has of each side, in figures that can be checked on the page. `up`: what is written for the instrument, above what is measured */
export function facts(m: Traits, keyName: string, rate = 1, up = 0): Record<Skill, string> {
  const n = signature(keyName) ?? 0,
    signs = !n
      ? t('no sharps or flats')
      : Math.abs(n) === 1
        ? t(n > 0 ? 'one sharp' : 'one flat')
        : t(n > 0 ? '{0} sharps' : '{0} flats', Math.abs(n)),
    figure = m.rhythm && rungs('rhythm')[m.rhythm - 1];
  return {
    high: t('up to {0}', note(m.hi + up)),
    low: t('down to {0}', note(m.lo + up)),
    keys: m.foreign > 0.05 ? t('{0}, and accidentals', signs) : signs,
    fingers: t('up to {0} a second', Math.round(m.nps * rate)),
    rhythm: !figure
      ? ''
      : m.rhythm === rungs('rhythm').length
        ? t('figures of every kind')
        : t('the hardest: {0}', t(figure.title).toLowerCase()),
    leaps: m.leap < 0.005 ? t('hardly any') : t('one in every {0} notes', Math.round(1 / m.leap)),
    stamina: t('{0} s without a rest', Math.round(m.span / rate)),
  };
}
