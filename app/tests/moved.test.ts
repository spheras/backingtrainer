import { describe, expect, it } from 'vitest';
import { OURS } from '../src/core/homes';
import { uidOf } from '../src/core/history';
import { allNow, HERS, hers, now, sessionNow, sheetNow, stateNow } from '../src/core/moved';

/** The music of the flute went to the library of its teacher, and nobody may lose what hangs from it */
describe('what moved with the teacher', () => {
  it('goes to a library that the app brings by itself', () => expect(HERS).toBe(OURS.id));
  it('gets its new name, once, and the rest keeps its own', () => {
    expect(now('gluck-orphee-2')).toBe(`${HERS}:gluck-orphee-2`);
    expect(now(now('gluck-orphee-2'))).toBe(`${HERS}:gluck-orphee-2`);
    for (const id of ['greensleeves', 'gluck-orphee-3', 'drill:scale']) expect(now(id)).toBe(id);
    expect(new Set(hers).size).toBe(122);
  });
  it('takes the progress, the marks and the past along', () => {
    const s = stateNow({ key: 'me/ave-maria', profile: 'me', piece: 'ave-maria', stars: 2 } as never);
    expect(s).toEqual({ key: `me/${HERS}:ave-maria`, profile: 'me', piece: `${HERS}:ave-maria`, stars: 2 });
    const old = { profile: 'me', piece: 'ave-maria', at: 5, seconds: 60 } as never;
    // The name that a session has for ever was made with the old id: a copy that was made before must find it
    expect(sessionNow(old)).toMatchObject({ piece: `${HERS}:ave-maria`, uid: uidOf(old) });
    expect(sheetNow({ key: 'me/ave-maria', profile: 'me', piece: 'ave-maria' } as never).piece).toBe(
      `${HERS}:ave-maria`,
    );
    expect(allNow({ seen: ['ave-maria', 'greensleeves'] })).toEqual({
      seen: [`${HERS}:ave-maria`, 'greensleeves'],
    });
  });
});
