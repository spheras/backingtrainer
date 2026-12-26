/** What browsers from before 2022 lack and this app uses. Old tablets stop receiving updates, and are as good a music stand as any.
 *  Imported before anything else, in the page and in each thread.
 *  The floor is Chrome 95 (what Android 5 can get), Firefox 114 and Safari 15.4: `index.html` says so, and `vite.config.ts` writes for them. */
const add = (on: object, name: string, value: unknown) => {
  if (!(name in on)) Object.defineProperty(on, name, { value, configurable: true, writable: true });
};
function at(this: ArrayLike<unknown>, i: number) {
  const k = Math.trunc(i) || 0;
  return this[k < 0 ? this.length + k : k];
}
function findLastIndex(this: ArrayLike<unknown>, f: (v: unknown, i: number, l: unknown) => unknown) {
  let i = this.length - 1;
  while (i >= 0 && !f(this[i], i, this)) i--;
  return i;
}
function findLast(this: ArrayLike<unknown>, f: (v: unknown, i: number, l: unknown) => unknown) {
  return this[findLastIndex.call(this, f)];
}
/** One by one, and not only when missing, so that the tests can try them where nothing is missing */
export const LACKING = { at, findLast, findLastIndex };
add(String.prototype, 'at', at);
for (const p of [Array.prototype, Object.getPrototypeOf(Int8Array.prototype)])
  for (const [name, f] of Object.entries(LACKING)) add(p, name, f);
add(Object, 'hasOwn', (o: object, k: PropertyKey) => Object.prototype.hasOwnProperty.call(o, k));

/** The engraver is WebAssembly that throws exceptions: without them no score can be drawn, and there is no way round. This is the smallest program with one. */
const THROWS = [
  0, 97, 115, 109, 1, 0, 0, 0, 1, 4, 1, 96, 0, 0, 3, 2, 1, 0, 10, 8, 1, 6, 0, 6, 64, 25, 11, 11,
];
export function able() {
  try {
    return WebAssembly.validate(new Uint8Array(THROWS));
  } catch {
    return false;
  }
}
