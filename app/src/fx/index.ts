import type { EffectInfo } from './types';
export type * from './types';
export { rgb } from './types';

/** Every effect is loaded only when somebody chooses it */
export const EFFECTS: EffectInfo[] = [
  {
    id: 'smoke',
    name: 'Smoke',
    note: 'Each note turns into smoke',
    eats: true,
    make: async (cv) => (await import('./smoke')).Fluid.make(cv, 'smoke'),
  },
  {
    id: 'ink',
    name: 'Ink',
    note: 'It dissolves into the colours of the piece',
    eats: true,
    make: async (cv) => (await import('./smoke')).Fluid.make(cv, 'ink'),
  },
  {
    id: 'strings',
    name: 'Strings',
    note: 'The staff vibrates. The lightest one',
    staffs: true,
    make: async (cv) => (await import('./strings')).Strings.make(cv),
  },
];
export const effect = (id: string) => EFFECTS.find((e) => e.id === id);
