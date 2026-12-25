import type { PieceCard } from './types'
import { LEVELS } from './practice'

/** Ways of going through the whole catalogue: each one sorts it and splits it under headings */
export const SORTS = { level: 'Nivel', author: 'Autor', title: 'Título', time: 'Duración', key: 'Tonalidad', kind: 'Colección', recent: 'Lo último que toqué' } as const
export type Sort = keyof typeof SORTS
export interface Group { name: string; level?: number; list: PieceCard[] }

const words = new Intl.Collator('es', { numeric: true, sensitivity: 'base', ignorePunctuation: true }).compare

/** «Ludwig van Beethoven» -> «Beethoven, Ludwig van»: people look composers up by their surname */
export function byline(composer: string): string {
  const c = composer.trim().replace(/^atribuid[ao] a /i, ''); if (!c) return 'Sin autor'
  if (/^(tradicional|popular|an[oó]nimo)/i.test(c)) return 'Tradicional'
  const [first, ...more] = c.split(/ y (?=\S)/), one = first.includes(' ') || !more.length, name = one ? first : c, rest = one && more.length ? ' y ' + more.join(' y ') : ''
  const i = name.lastIndexOf(' '); return i < 0 ? name + rest : `${name.slice(i + 1)}, ${name.slice(0, i)}${rest}`
}
/** «Bach, J. S.» and «Bach, Johann Sebastian» are the same person; «Bach, C. P. E.» is not */
const person = (b: string) => { const [last, names = ''] = b.split(', '); return last + '/' + (names.match(/(?<![\p{L}])\p{Lu}/gu) ?? []).slice(0, 2).join('') }

const NOTES = ['Do', 'Re', 'Mi', 'Fa', 'Sol', 'La', 'Si']
const pitch = (k: string) => { const m = /^(Do|Re|Mi|Fa|Sol|La|Si)([♭♯]?) ?(menor)?/.exec(k); return m ? NOTES.indexOf(m[1]) * 10 + (m[2] === '♭' ? -2 : m[2] ? 2 : 0) + (m[3] ? 1 : 0) : 999 }
const spell = (n: number) => (n < 120 ? 'Hasta 2 minutos' : n < 240 ? 'De 2 a 4 minutos' : 'Más de 4 minutos')
const ago = (last: number, now: number) => { const d = (now - last) / 864e5; return !last ? 'Sin tocar todavía' : d < 7 ? 'Últimos 7 días' : d < 31 ? 'Último mes' : 'Hace más de un mes' }

export function arrange(pieces: PieceCard[], sort: Sort, reverse = false, last: (id: string) => number = () => 0, now = Date.now()): Group[] {
  const kinds: string[] = [], kind = (p: PieceCard) => (p.imported ? 'Las mías' : p.collection); for (const p of pieces) if (!kinds.includes(kind(p))) kinds.push(kind(p))
  const names = new Map<string, string>(); if (sort === 'author') for (const p of pieces) { const b = byline(p.composer), k = person(b); if (b.length > (names.get(k)?.length ?? 0)) names.set(k, b) }
  const author = (p: PieceCard) => names.get(person(byline(p.composer)))!, letter = (t: string) => { const c = t.normalize('NFD').replace(/[^\p{L}\p{N}]/gu, '')[0]?.toUpperCase() ?? ''; return /\p{L}/u.test(c) ? c : '0–9' }
  const by: Record<Sort, [(a: PieceCard, b: PieceCard) => number, (p: PieceCard) => string]> = {
    level: [(a, b) => a.level - b.level, p => LEVELS[p.level] || 'Sin nivel'],
    author: [(a, b) => words(author(a), author(b)), author],
    title: [(a, b) => words(a.title, b.title), p => letter(p.title)],
    time: [(a, b) => a.duration - b.duration, p => spell(p.duration)],
    key: [(a, b) => pitch(a.keyName) - pitch(b.keyName), p => p.keyName || 'Sin tonalidad'],
    kind: [(a, b) => kinds.indexOf(kind(a)) - kinds.indexOf(kind(b)), kind],
    recent: [(a, b) => last(b.id) - last(a.id), p => ago(last(p.id), now)],
  }
  const [order, head] = by[sort], s = reverse ? -1 : 1, out: Group[] = []
  for (const p of [...pieces].sort((a, b) => s * order(a, b) || words(a.title, b.title))) {
    const name = head(p), g = out.at(-1); if (g?.name === name) g.list.push(p); else out.push({ name, list: [p], ...(sort === 'level' ? { level: p.level } : {}) })
  }
  return out
}
