import { beforeEach, describe, expect, it, vi } from 'vitest';
import FORMAT from './format.json';

/** The sites of the world: address -> what is there */
const web = new Map<string, unknown>();
const asked: { url: string; init: RequestInit }[] = [];
const drawers = new Map<string, Map<string, Response>>();
const caches = {
  open: async (n: string) => {
    if (!drawers.has(n)) drawers.set(n, new Map());
    const m = drawers.get(n)!,
      url = (r: string | Request) => (typeof r === 'string' ? r : r.url);
    return {
      match: async (r: string | Request) => m.get(url(r))?.clone(),
      put: async (r: string | Request, x: Response) => void m.set(url(r), x),
      delete: async (r: string | Request) => m.delete(url(r)),
      keys: async () => [...m.keys()].map((u) => ({ url: u })),
    };
  },
  delete: async (n: string) => drawers.delete(n),
};
vi.stubGlobal('caches', caches);
vi.stubGlobal('self', { caches });
vi.stubGlobal('document', {
  baseURI: 'https://app.example/',
  documentElement: {},
  createElement: () => ({}),
});
vi.stubGlobal('fetch', async (url: string, init: RequestInit = {}) => {
  asked.push({ url, init });
  const x = web.get(url.replace(/\?.*/, ''));
  if (x === undefined) return new Response('', { status: 404 });
  if (x === 'down') throw new TypeError('Failed to fetch');
  return new Response(typeof x === 'string' ? x : JSON.stringify(x));
});
vi.spyOn(console, 'warn').mockImplementation(() => {}); // there is no database here, and it says so

const { HOMES, OURS } = await import('../src/core/homes');
const L = await import('../src/core/libraries');
const { download, pieceFiles, stored, tidy } = await import('../src/core/content');
const A = 'https://ana.github.io/duets/',
  ID = FORMAT.library.id,
  OTHER = 'a7m2q3xw4t3a';
const page = JSON.stringify(FORMAT.piece),
  score = '<score-partwise/>';
function publish(url: string, id = ID, x: object = {}, card: object = {}) {
  web.set(url + 'library.json', { ...FORMAT.library, id, ...x });
  web.set(url + 'index.json', {
    pieces: [
      {
        ...FORMAT.card,
        files: { 'piece.json': new TextEncoder().encode(page).length, 'score.musicxml': score.length },
        ...card,
      },
    ],
    works: {},
  });
  web.set(url + 'es.json', FORMAT.texts);
  web.set(url + 'study-1/piece.json', page);
  web.set(url + 'study-1/score.musicxml', score);
}
const why = (p: Promise<unknown>) =>
  p.then(
    () => 'fine',
    (e) => e.why ?? e.message,
  );
beforeEach(async () => {
  for (const l of [...L.libraries.value]) await L.drop(l.id);
  web.clear();
  drawers.clear();
  asked.length = 0;
});

describe('libraries of other people', () => {
  it('are looked at before they are added, and nobody is told who asks', async () => {
    publish(A);
    const f = await L.look('ana/duets');
    expect([f.manifest.name, f.shelf.cards.length, L.libraries.value.length]).toEqual([
      'Clarinet Corner',
      1,
      0,
    ]);
    expect(f.shelf.texts.es[`${ID}:study-1`].title).toBe('Estudio en Do');
    for (const x of asked)
      expect(x.init).toMatchObject({
        mode: 'cors',
        credentials: 'omit',
        referrerPolicy: 'no-referrer',
        redirect: 'error',
      });
    await L.add(f);
    expect(L.libraries.value[0]).toMatchObject({ url: A, on: true, children: false });
  });
  it('say why not', async () => {
    expect(await why(L.look('ana/duets'))).toBe('missing');
    web.set(A + 'library.json', 'down');
    expect(await why(L.look('ana/duets'))).toBe('silent');
    web.set(A + 'library.json', '<html>');
    expect(await why(L.look('ana/duets'))).toBe('broken');
    publish(A, ID, { schema: 2 });
    expect(await why(L.look('ana/duets'))).toBe('newer');
    publish(A, 'tutti');
    expect(await why(L.look('ana/duets'))).toMatch(/library of the app/);
    publish(A);
    web.set(A + 'library.json', ' '.repeat(70_000));
    expect(await why(L.look('ana/duets'))).toBe('broken');
    expect(await why(L.look('nothing at all'))).toMatch(/not an address/);
  });
  it('an id that is already here asks before changing its address, and keeps what was downloaded', async () => {
    publish(A);
    await L.add(await L.look(A));
    expect(await why(L.look(A))).toMatch(/already here/);
    const c = L.shelves.value[ID].cards[0];
    await download(c);
    publish('https://new.example/');
    const f = await L.look('https://new.example/');
    expect(f.already?.url).toBe(A);
    await L.add(f);
    expect(L.libraries.value.map((l) => l.url)).toEqual(['https://new.example/']);
    expect([...(await stored([c]))]).toEqual([c.id]);
  });
  it('two may have a piece with the same name', async () => {
    publish(A);
    publish('https://b.example/', OTHER);
    await L.add(await L.look(A));
    await L.add(await L.look('https://b.example/'));
    const [a, b] = [ID, OTHER].map((x) => L.shelves.value[x].cards[0]);
    await download(a);
    expect([...(await stored([a, b]))]).toEqual([a.id]);
    await L.drop(OTHER);
    expect([...(await stored([a]))]).toEqual([a.id]);
  });
  it('tidying ours, or another, leaves alone what one that is off or down had brought', async () => {
    publish(A);
    await L.add(await L.look(A));
    const c = L.shelves.value[ID].cards[0];
    await download(c);
    await L.turn(ID, false);
    for (const k of web.keys()) web.set(k, 'down');
    await tidy([{ ...c, id: 'greensleeves', library: undefined }]);
    await tidy([], OTHER);
    await tidy([], ID); // its list came empty: it may be a mistake
    expect(await L.refresh(ID)).toBe(false);
    expect(L.libraries.value[0].trouble).toEqual({ why: 'silent' });
    expect([...(await stored([c]))]).toEqual([c.id]);
    expect(new TextDecoder().decode((await pieceFiles(c)).score)).toBe(score);
    await tidy([], ID, ['study-1']); // withdrawn
    expect((await stored([c])).size).toBe(0);
  });
  it('bring what is new, and lose nothing if what comes is broken', async () => {
    publish(A);
    await L.add(await L.look(A));
    expect(await L.refresh(ID)).toBe(false);
    publish(A, ID, { revision: 'b' }, { title: 'Another title' });
    expect(await L.refresh(ID)).toBe(true);
    expect(L.shelves.value[ID].cards[0].title).toBe('Another title');
    publish(A, ID, { revision: 'c' });
    web.set(A + 'index.json', '{"pieces":');
    expect(await L.refresh(ID)).toBe(false);
    expect(L.libraries.value[0]).toMatchObject({ revision: 'b', trouble: { why: 'broken' } });
    expect(L.shelves.value[ID].cards[0].title).toBe('Another title');
    publish(A, OTHER);
    await L.refresh(ID);
    expect(L.libraries.value[0].trouble).toEqual({ why: 'other' });
    publish(A, ID, { moved: 'https://new.example/x' });
    await L.refresh(ID);
    expect(L.libraries.value[0].trouble).toEqual({ why: 'moved', to: 'https://new.example/x/' });
  });
  it('files that are not as long as they say are not kept', async () => {
    publish(A);
    await L.add(await L.look(A));
    const c = L.shelves.value[ID].cards[0];
    for (const x of [score + 'more', score.slice(1), 'PK' + score.slice(2)]) {
      web.set(A + 'study-1/score.musicxml', x);
      expect(await why(download(c))).toBe('broken');
    }
    expect((await stored([c])).size).toBe(0);
  });
  it('those that are off, or not for children, are not even asked', async () => {
    publish(A);
    await L.add(await L.look(A));
    const later = Date.now() + 2 * 864e5;
    expect(L.due(false).length).toBe(0);
    expect(L.due(false, later).length).toBe(1);
    expect(L.due(true, later).length).toBe(0);
    await L.forChildren(ID, true);
    expect(L.due(true, later).length).toBe(1);
    await L.turn(ID, false);
    expect(L.due(false, later).length).toBe(0);
  });
  it('those of our teachers are asked on opening and on coming back, the others once a day', async () => {
    publish(A);
    await L.add(await L.look(A));
    publish(OURS.url, OURS.id);
    await L.add(await L.look(OURS.url));
    const who = (minutes: number, soon?: number) =>
      L.due(false, Date.now() + minutes * 6e4, undefined, soon).map((l) => l.id);
    expect(who(1)).toEqual([]);
    expect(who(1, 0)).toEqual([OURS.id]);
    expect(who(11)).toEqual([OURS.id]);
    expect(who(25 * 60)).toEqual([ID, OURS.id]);
  });
  it('those of our teachers come by themselves, once, when they can', async () => {
    const mine = () => L.libraries.value.some((l) => l.id === OURS.id),
      rest = HOMES.splice(1);
    await expect(L.settle()).rejects.toThrow(); // there is no connection: it will be another day
    publish(OURS.url, OURS.id);
    expect(await L.settle()).toBe(true);
    expect(mine()).toBe(true);
    await L.drop(OURS.id);
    expect(await L.settle()).toBe(false);
    expect(mine()).toBe(false);
    // A new teacher has come since then: only that one, and it can be asked for again when the site is not ready yet
    const more = { id: OTHER, name: 'Another', url: 'https://other.example/' };
    HOMES.push(more);
    await expect(L.settle()).rejects.toThrow();
    publish(more.url, OTHER);
    expect(await L.settle()).toBe(true);
    expect(L.libraries.value.map((l) => l.id)).toEqual([OTHER]);
    HOMES.splice(1, 1, ...rest);
  });
  it('none passes for ours', () => {
    const l = (id: string, name: string) =>
      ({ ...FORMAT.library, id, name, url: `https://${id}.example/` }) as never;
    expect(
      L.names(
        [l('a', 'Christmas'), l('b', 'My duets'), l('c', 'my duets'), l('d', 'Backing Trainer')],
        ['Christmas'],
      ),
    ).toEqual({
      a: 'Christmas (a.example)',
      b: 'My duets',
      c: 'my duets (c.example)',
      d: 'Backing Trainer (d.example)',
    });
  });
  it('one may take works from another, that are not twice and stay where they are', async () => {
    const { shared } = await import('../src/core/instruments');
    const { mine } = await import('../src/core/teachers');
    const { pieces } = await import('../src/core/state');
    const B = 'https://bea.github.io/reeds/',
      id = `${ID}:study-1`;
    publish(A);
    web.set(B + 'library.json', { ...FORMAT.library, id: OTHER, languages: ['en'], pieces: 0 });
    web.set(B + 'index.json', { pieces: [], also: [id, `${ID}:sonata`] });
    await L.add(await L.look(A));
    await L.add(await L.look(B));
    expect(shared(id)).toBe(false);
    mine.value = { teacher: OTHER };
    expect([shared(id), shared(`${ID}:sonata-2`), shared(`${ID}:other`)]).toEqual([true, true, false]);
    const here = () => pieces.value.filter((p) => p.id === id).length;
    expect(here()).toBe(1);
    // The library where it lives is off: the ones that were taken are still there
    await L.turn(ID, false);
    expect(here()).toBe(1);
    mine.value = null;
    expect(here()).toBe(0);
  });
  it('licences and people are shown as they are written', () => {
    expect(['CC-BY-SA-4.0', 'CC0-1.0', 'GPL-3.0-only', 'MIT'].map(L.licenceName)).toEqual([
      'CC BY-SA 4.0',
      'CC0',
      'GPL-3.0',
      'MIT',
    ]);
    expect(L.writeTo({ contact: 'ana@example.org' })).toBe('mailto:ana@example.org');
    expect(L.writeTo({ contact: 'https://example.org/a' })).toBe('https://example.org/a');
  });
});
