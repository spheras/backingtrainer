import { ref } from 'vue';
import { EN, PATTERNS } from './en';

/** The app is written in Spanish, and `en.ts` says the same in English. What is not there stays in Spanish; the test `i18n` looks for it. */
export type Lang = 'es' | 'en';
/** The first of the languages of the browser that the app speaks; if none, English */
export const guess = (
  list: readonly string[] = navigator.languages?.length ? navigator.languages : [navigator.language ?? ''],
): Lang => {
  for (const l of list) {
    if (/^es\b/i.test(l)) return 'es';
    if (/^en\b/i.test(l)) return 'en';
  }
  return 'en';
};
export const lang = ref<Lang>(guess());
export function speak(l: 'auto' | Lang) {
  lang.value = l === 'auto' ? guess() : l;
  document.documentElement.lang = lang.value;
}

/** The text in the language in use. {0}, {1}… are replaced by the rest. */
export function t(es: string, ...args: unknown[]): string {
  let s = es;
  if (lang.value === 'en' && es) {
    s = EN[es] ?? es;
    if (s === es && !(es in EN))
      for (const [r, to] of PATTERNS)
        if (r.test(es)) {
          s = es.replace(r, to as string);
          break;
        }
  }
  return args.length ? s.replace(/\{(\d)\}/g, (_, i) => String(args[+i])) : s;
}
export const plural = (n: number, one: string, many: string) => `${n} ${t(n === 1 ? one : many)}`;

const DO = ['Do', 'Re', 'Mi', 'Fa', 'Sol', 'La', 'Si'],
  C = 'CDEFGAB';
/** «Do♯», «Si♭ mayor» or «Mi6», with the letters used in English */
export const tone = (s: string) =>
  lang.value === 'en'
    ? s
        .replace(/\b(Do|Re|Mi|Fa|Sol|La|Si)(?=[♯♭]?(\d| mayor| menor|$|[^\p{L}]))/gu, (m) => C[DO.indexOf(m)])
        .replace(' mayor', ' major')
        .replace(' menor', ' minor')
    : s;
