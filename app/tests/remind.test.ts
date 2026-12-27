import { describe, expect, it } from 'vitest';
import { ahead, begins, calendarFile, googleLink, type Classes } from '../src/core/remind';

const c: Classes = {
  days: [0, 2, 6],
  at: '18:30',
  minutes: 30,
  title: 'Flauta travesera, con Aurelia',
  notes: 'Tutti Academy · https://tutti-academy.github.io/tutti-academy/',
};
describe('the classes in a calendar', () => {
  it('begin on the first day there is one, and not in the past', () => {
    // A Sunday
    expect(begins(c, new Date(2026, 11, 27, 10)).getDate()).toBe(27);
    expect(begins(c, new Date(2026, 11, 27, 19)).getDate()).toBe(28);
    expect(begins(c, new Date(2026, 11, 29, 9)).toString()).toContain('Dec 30 2026 18:30');
    expect(begins({ ...c, days: [6] }, new Date(2026, 11, 27, 19)).getDate()).toBe(3);
  });
  it('are written as calendars read them', () => {
    const s = calendarFile(c, 'class-aurelia', new Date(2026, 11, 27, 10)),
      l = s.split('\r\n');
    expect(l).toContain('DTSTART:20261227T183000');
    expect(l).toContain('DTEND:20261227T190000');
    expect(l).toContain('RRULE:FREQ=WEEKLY;BYDAY=MO,WE,SU');
    expect(l).toContain('SUMMARY:Flauta travesera\\, con Aurelia');
    expect(l).toContain('TRIGGER:-PT10M');
    expect(l.every((x) => new TextEncoder().encode(x).length <= 75)).toBe(true);
    expect(s.replace(/\r\n /g, '')).toContain(c.notes);
  });
  it('go to the page of Google filled in', () => {
    const q = new URL(googleLink(c, new Date(2026, 11, 27, 10))).searchParams;
    expect(q.get('dates')).toBe('20261227T183000/20261227T190000');
    expect(q.get('recur')).toBe('RRULE:FREQ=WEEKLY;BYDAY=MO,WE,SU');
  });
  it('are known for some weeks, without opening the app', () => {
    expect(ahead([105, 107], [0, 4], 101)).toEqual([105, 107, 108, 112, 115, 119, 122, 126, 129, 133]);
  });
});
