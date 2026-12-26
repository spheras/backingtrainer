import type { EffectInfo } from './types';
export type * from './types';
export { rgb } from './types';

/** Every effect is loaded only when somebody chooses it */
export const EFFECTS: EffectInfo[] = [
  {
    id: 'smoke',
    name: 'Humo',
    note: 'Cada nota se deshace en humo',
    eats: true,
    make: async (cv) => (await import('./smoke')).Fluid.make(cv, 'smoke'),
  },
  {
    id: 'ink',
    name: 'Tinta',
    note: 'Se disuelve en los colores de la pieza',
    eats: true,
    make: async (cv) => (await import('./smoke')).Fluid.make(cv, 'ink'),
  },
  {
    id: 'strings',
    name: 'Cuerdas',
    note: 'El pentagrama vibra. El más ligero',
    staffs: true,
    make: async (cv) => (await import('./strings')).Strings.make(cv),
  },
];
export const effect = (id: string) => EFFECTS.find((e) => e.id === id);
