/**
 * Scores come from anywhere and their drawing goes into the page. Verovio only draws shapes and text:
 * whatever could run, or fetch something from outside, was put there by somebody else.
 * Some drawings carry the music font inside: that is fine.
 */
const ALIEN = [
  /<\s*(script|foreignObject|iframe|object|embed|image|img|a|animate|set|style\s+[^>]*src)\b/i,
  /<[^>]*\son\w+\s*=/i,
  /<[^>]*\s(?:xlink:)?href\s*=\s*["']?(?!["']?#)/i,
  /javascript:|url\(\s*["']?(?!["']?(?:#|data:font\/))|@import/i,
];
export const harmless = (svg: string) => !ALIEN.some((r) => r.test(svg));
