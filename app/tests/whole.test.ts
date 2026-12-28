import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { whole } from '../src/core/guard';

const of = (s: string) => new TextEncoder().encode(s).buffer as ArrayBuffer;
describe('a file that has come in halves', () => {
  it('is known by its end, if it is text', () => {
    const score = '<score-partwise><part/></score-partwise>\n';
    expect(whole('score.musicxml', of(score), 9)).toBe(true);
    expect(whole('score2.musicxml', of(score.slice(0, -5)), 9)).toBe(false);
    expect(whole('piece.json', of('{"a":{"b":1}}\n'), 9)).toBe(true);
    expect(whole('piece.json', of('{"a":{"b":1'), 9)).toBe(false);
    expect(whole('piece.json', of(''), 9)).toBe(false);
  });
  it('is known by what it lasts, if it is music', () => {
    const b = readFileSync(new URL('../src/assets/rain/end-3.mp3', import.meta.url)),
      mp3 = new Uint8Array(b).buffer;
    let s = 0;
    while (whole('backing.mp3', mp3, s + 1)) s++;
    expect(s).toBeGreaterThan(3);
    expect(whole('backing.mp3', mp3.slice(0, mp3.byteLength / 2), s)).toBe(false);
    expect(whole('backing.mp3', new ArrayBuffer(0), s)).toBe(false);
    expect(whole('backing.mp3', of('<!doctype html><p>Not found'), s)).toBe(false);
  });
});
