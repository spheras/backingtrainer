import { lang, t } from './i18n';

/** A sheet to keep: drawn here, without asking anybody for anything. The page is ui/CertificateSheet.vue. */
export interface Certificate {
  /** “Certificate” or “Diploma” */ title: string;
  name: string;
  /** what was done, one or two lines */ says: string[];
  /** the large figure of the seal, and the word over it */ figure: string;
  over: string;
  at: number;
  /** who sign it: picture, name, and what they are; the picture, if there is one */ signs: {
    picture?: string;
    name: string;
    is: string;
  }[];
  /** with a wreath round the seal */ honours: boolean;
}
export const WIDE = 2000,
  HIGH = 1414;
const INK = '#17343d',
  GOLD = '#b4862c',
  PAPER = '#fbf4e2',
  DISPLAY = "'Gabarito Variable', 'Trebuchet MS', sans-serif",
  BODY = "'Figtree Variable', 'Segoe UI', sans-serif",
  HAND = "Georgia, 'Times New Roman', serif";
const load = (src: string) =>
  new Promise<HTMLImageElement | null>((ok) => {
    const i = new Image();
    i.onload = () => ok(i);
    i.onerror = () => ok(null);
    i.src = src;
  });
/** Writes centred, and as large as it fits */
function write(
  c: CanvasRenderingContext2D,
  s: string,
  x: number,
  y: number,
  size: number,
  font: string,
  wide: number,
) {
  let n = size;
  do c.font = font.replace('$', `${n}px`);
  while (c.measureText(s).width > wide && (n -= 2) > 12);
  c.fillText(s, x, y);
}
const ring = (c: CanvasRenderingContext2D, x: number, y: number, r: number, points: number, deep: number) => {
  c.beginPath();
  for (let i = 0; i <= points * 8; i++) {
    const a = (i / (points * 8)) * 2 * Math.PI,
      k = r + deep * Math.cos(a * points);
    c[i ? 'lineTo' : 'moveTo'](x + k * Math.sin(a), y - k * Math.cos(a));
  }
  c.closePath();
};
/** The staff that crosses the page, as a ribbon in the wind, with a few notes on it */
function ribbon(c: CanvasRenderingContext2D, y: number) {
  const at = (x: number, k: number) => y + k * 20 + 34 * Math.sin(x / 260) + 12 * Math.sin(x / 97);
  c.save();
  c.globalAlpha = 0.16;
  c.strokeStyle = c.fillStyle = GOLD;
  c.lineWidth = 3;
  for (let k = 0; k < 5; k++) {
    c.beginPath();
    for (let x = 92; x <= WIDE - 92; x += 12) c[x > 92 ? 'lineTo' : 'moveTo'](x, at(x, k));
    c.stroke();
  }
  [3, 2, 2.5, 1, 1.5, 0.5, 1, 2, 3, 2.5, 1.5, 2].forEach((k, i) => {
    const x = 230 + i * 142,
      h = at(x, k);
    c.save();
    c.translate(x, h);
    c.rotate(-0.35);
    c.beginPath();
    c.ellipse(0, 0, 15, 10.5, 0, 0, 7);
    c.fill();
    c.restore();
    c.fillRect(x + 11, h - 74, 4, 72);
  });
  c.restore();
}
function seal(
  c: CanvasRenderingContext2D,
  x: number,
  y: number,
  figure: string,
  over: string,
  honours: boolean,
) {
  if (honours) {
    c.fillStyle = GOLD;
    for (const s of [-1, 1])
      for (let i = 0; i < 9; i++) {
        const a = Math.PI - 0.24 - i * 0.29,
          r = 158;
        c.save();
        c.translate(x + s * r * Math.sin(a), y - r * Math.cos(a));
        c.rotate(s * (a + 0.55));
        c.beginPath();
        c.ellipse(0, -6, 10, 27, 0, 0, 7);
        c.fill();
        c.restore();
      }
  }
  const g = c.createLinearGradient(x - 110, y - 110, x + 110, y + 110);
  g.addColorStop(0, '#f0cf74');
  g.addColorStop(0.5, '#cf9d38');
  g.addColorStop(1, '#a8741d');
  c.fillStyle = g;
  ring(c, x, y, 112, 28, 5);
  c.fill();
  c.strokeStyle = '#fff6d8';
  c.lineWidth = 4;
  c.beginPath();
  c.arc(x, y, 92, 0, 7);
  c.stroke();
  c.fillStyle = '#3d2706';
  c.textAlign = 'center';
  write(c, figure, x, y + 48, 128, `800 $ ${DISPLAY}`, 150);
  write(c, over, x, y - 54, 24, `700 $ ${BODY}`, 120);
}
export async function paint(x: Certificate): Promise<HTMLCanvasElement> {
  await Promise.all(
    [`800 90px ${DISPLAY}`, `600 40px ${BODY}`, `400 40px ${BODY}`].map((f) =>
      document.fonts.load(f).catch(() => []),
    ),
  );
  const v = document.createElement('canvas'),
    c = v.getContext('2d')!,
    mid = WIDE / 2;
  v.width = WIDE;
  v.height = HIGH;
  c.fillStyle = PAPER;
  c.fillRect(0, 0, WIDE, HIGH);
  const light = c.createRadialGradient(mid, HIGH * 0.42, 200, mid, HIGH / 2, 1250);
  light.addColorStop(0, '#fffdf600');
  light.addColorStop(1, '#d9bd8042');
  c.fillStyle = light;
  c.fillRect(0, 0, WIDE, HIGH);
  ribbon(c, 612);

  c.strokeStyle = INK;
  c.lineWidth = 12;
  c.strokeRect(52, 52, WIDE - 104, HIGH - 104);
  c.strokeStyle = GOLD;
  c.lineWidth = 4;
  // The inner line steps aside at the corners
  const a = 84,
    k = 58;
  c.beginPath();
  for (const [X, Y, sx, sy, first] of [
    [a, a, 1, 1, true],
    [WIDE - a, a, -1, 1, false],
    [WIDE - a, HIGH - a, -1, -1, true],
    [a, HIGH - a, 1, -1, false],
  ] as [number, number, number, number, boolean][]) {
    const l: [number, number][] = [
      [X, Y + sy * k],
      [X + sx * k, Y + sy * k],
      [X + sx * k, Y],
    ];
    for (const [px, py] of first ? l : l.reverse())
      c[X === a && Y === a && px === X ? 'moveTo' : 'lineTo'](px, py);
  }
  c.closePath();
  c.stroke();
  c.fillStyle = GOLD;
  for (const X of [a + k / 2, WIDE - a - k / 2])
    for (const Y of [a + k / 2, HIGH - a - k / 2]) {
      c.save();
      c.translate(X, Y);
      c.rotate(Math.PI / 4);
      c.fillRect(-9, -9, 18, 18);
      c.restore();
    }

  c.textAlign = 'center';
  c.fillStyle = GOLD;
  c.letterSpacing = '14px';
  write(c, 'TUTTI ACADEMY', mid + 7, 208, 40, `700 $ ${BODY}`, 1200);
  c.letterSpacing = '0px';
  c.fillStyle = INK;
  write(c, x.title, mid, 338, 124, `800 $ ${DISPLAY}`, 1500);
  write(c, t('awarded to'), mid, 428, 38, `400 $ ${BODY}`, 1200);
  write(c, x.name, mid, 566, 118, `italic 400 $ ${HAND}`, 1500);
  c.fillStyle = GOLD;
  c.fillRect(mid - 430, 610, 860, 3);
  c.fillStyle = INK;
  x.says.forEach((s, i) => write(c, s, mid, 708 + i * 66, i ? 38 : 50, `${i ? 400 : 700} $ ${BODY}`, 1560));
  write(
    c,
    new Date(x.at).toLocaleDateString(lang.value, { day: 'numeric', month: 'long', year: 'numeric' }),
    mid,
    876,
    36,
    `400 $ ${BODY}`,
    1200,
  );
  seal(c, mid, 1130, x.figure, x.over, x.honours);

  const pictures = await Promise.all(x.signs.map((s) => (s.picture ? load(s.picture) : null)));
  x.signs.forEach((s, i) => {
    const X = x.signs.length === 1 ? 1500 : i ? 1500 : 500,
      R = 112,
      Y = 1046,
      p = pictures[i];
    if (p) {
      c.save();
      c.beginPath();
      c.arc(X, Y, R, 0, 7);
      c.fillStyle = '#cfe3e0';
      c.fill();
      c.clip();
      // Head and shoulders: the upper part of the drawing
      const w = p.naturalWidth,
        side = Math.min(w, p.naturalHeight);
      c.drawImage(p, (w - side) / 2, 0, side, side, X - R, Y - R + 8, 2 * R, 2 * R);
      c.restore();
      c.strokeStyle = GOLD;
      c.lineWidth = 6;
      c.beginPath();
      c.arc(X, Y, R, 0, 7);
      c.stroke();
    }
    c.fillStyle = INK;
    write(c, s.name, X, 1226, 56, `italic 400 $ ${HAND}`, 520);
    c.fillStyle = '#4d6469';
    write(c, s.is, X, 1270, 28, `600 $ ${BODY}`, 560);
  });
  return v;
}
