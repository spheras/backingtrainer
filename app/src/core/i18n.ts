import { ref } from 'vue';
import { ES, NOTE, PATTERNS } from './es';

/** The app is written in English, and `es.ts` says the same in Spanish. What is not there stays in English; the test `i18n` looks for it. */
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
export function t(en: string, ...args: unknown[]): string {
  let s = en;
  if (lang.value === 'es' && en) {
    const known = Object.hasOwn(ES, en); // “constructor” is no text of ours
    if (known) s = ES[en];
    else
      for (const [r, to] of PATTERNS)
        if (r.test(en)) {
          s = en.replace(r, to as string);
          break;
        }
  }
  return args.length ? s.replace(/\{(\d)\}/g, (_, i) => String(args[+i])) : s;
}
export const plural = (n: number, one: string, many: string) => `${n} ${t(n === 1 ? one : many)}`;

/** The name of a note, “C♯”, as it is called in the language in use: “Do♯” */
export const tone = (s: string) => (s && lang.value === 'es' ? NOTE(s) : s);
