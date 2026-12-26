/** Why something of a library could not be brought */
export type Why = 'offline' | 'silent' | 'missing' | 'broken' | 'newer' | 'other' | 'moved';
export class Trouble extends Error {
  constructor(
    readonly why: Why,
    readonly detail = '',
  ) {
    super(SAID[why]);
  }
}
/** What the person is told */
export const SAID: Record<Why, string> = {
  offline: 'There is no connection.',
  silent: 'It does not answer. It may be down, or its site does not let other pages read it.',
  missing: 'There is no library at that address.',
  broken: 'It is not well made, and cannot be opened.',
  newer: 'It needs a newer version of this app.',
  other: 'At its address there is now a different library.',
  moved: 'It has moved to another address.',
};

interface Asked {
  /** exactly how long it has to be */ bytes?: number;
  progress?: (f: number) => void;
  /** ms for the whole of it */ whole?: number;
}
const FIRST = 12_000,
  IDLE = 20_000;
/** The only way in for what other people publish: it says nothing about who asks, follows nobody, and counts what arrives */
export async function pull(url: string, max: number, o: Asked = {}): Promise<ArrayBuffer> {
  const stop = new AbortController(),
    all = setTimeout(() => stop.abort(), o.whole ?? 60_000);
  let wait = setTimeout(() => stop.abort(), FIRST);
  try {
    const r = await fetch(url, {
      mode: 'cors',
      credentials: 'omit',
      referrerPolicy: 'no-referrer',
      redirect: 'error',
      cache: 'no-cache',
      signal: stop.signal,
    });
    if (!r.ok) throw new Trouble(r.status === 404 || r.status === 410 ? 'missing' : 'silent');
    const parts: Uint8Array<ArrayBuffer>[] = [],
      rd = r.body?.getReader();
    let n = 0;
    for (;;) {
      clearTimeout(wait);
      wait = setTimeout(() => stop.abort(), IDLE);
      const { done, value } = (await rd?.read()) ?? { done: true, value: undefined };
      if (done) break;
      n += value.length;
      if (n > (o.bytes ?? max) || n > max) throw new Trouble('broken', 'longer than it says');
      parts.push(value as Uint8Array<ArrayBuffer>);
      o.progress?.(Math.min(1, n / (o.bytes ?? max)));
    }
    if (o.bytes !== undefined && n !== o.bytes) throw new Trouble('broken', 'shorter than it says');
    o.progress?.(1);
    return new Blob(parts).arrayBuffer();
  } catch (e) {
    if (e instanceof Trouble) throw e;
    throw new Trouble(navigator.onLine === false ? 'offline' : 'silent');
  } finally {
    clearTimeout(all);
    clearTimeout(wait);
    stop.abort(); // whatever was still to come is not wanted
  }
}
