import { describe, expect, it } from 'vitest';
import { byHand, later, quiet } from '../src/core/install';

const SAFARI = 'AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.2 Safari/605.1.15';
describe('the advice to install', () => {
  it('knows where the steps have to be explained', () => {
    expect(byHand(`Mozilla/5.0 (iPhone; CPU iPhone OS 18_2 like Mac OS X) ${SAFARI}`, 5)).toBe('ios');
    expect(byHand(`Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) ${SAFARI}`, 5)).toBe('ios');
    expect(byHand(`Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) ${SAFARI}`, 0)).toBe('mac');
    expect(byHand('Mozilla/5.0 (Android 15; Mobile; rv:140.0) Gecko/140.0 Firefox/140.0', 5)).toBe('menu');
    expect(byHand('Mozilla/5.0 (Windows NT 10.0) Chrome/143.0.0.0 Safari/537.36', 0)).toBeNull();
  });
  it('leaves a way in the settings where Android does not offer it by itself', () => {
    const CHROME = 'AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/106.0.0.0 Safari/537.36';
    expect(quiet(`Mozilla/5.0 (Linux; Android 6.0; Nexus 9) ${CHROME}`)).toBe('menu');
    expect(quiet(`Mozilla/5.0 (Linux; Android 6.0; Nexus 9; wv) ${CHROME}`)).toBeNull(); // inside another app
    expect(quiet(`Mozilla/5.0 (Windows NT 10.0) ${CHROME}`)).toBeNull();
  });
  it('insists less every time, and then no more', () => {
    const DAY = 864e5,
      a = later(0, 0),
      b = later(a.no, 0),
      c = later(b.no, 0);
    expect([a.until / DAY, b.until / DAY]).toEqual([7, 30]);
    expect(c.until).toBeGreaterThan(1e6 * DAY);
  });
});
