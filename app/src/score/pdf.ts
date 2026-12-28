import type { Grey, Ink, Op } from './flat';

/** Writes a PDF: pages of lines and ink in black and white, in points from the upper left corner. Nothing is asked of anybody: a score of three pages takes some 100 KB. */
export interface Page {
  wide: number;
  high: number;
  ops: Op[];
}
const n = (x: number) => String(+x.toFixed(2)),
  latin = (s: string) => Uint8Array.from(s, (c) => c.charCodeAt(0)),
  /** any alphabet */ text = (s: string) =>
    `<FEFF${[...Array(s.length).keys()].map((i) => s.charCodeAt(i).toString(16).padStart(4, '0')).join('')}>`,
  tint = (c: Grey, how: 'g' | 'G') => `${n(c / 255)} ${how}\n`;

async function pack(b: Uint8Array): Promise<{ b: Uint8Array; how: string }> {
  if (typeof CompressionStream === 'undefined') return { b, how: '' };
  const s = new Blob([b as BlobPart]).stream().pipeThrough(new CompressionStream('deflate'));
  return { b: new Uint8Array(await new Response(s).arrayBuffer()), how: '/Filter/FlateDecode' };
}
function strokes(p: Page, name: (i: Ink) => string): string {
  let out = '',
    fill = '',
    stroke = '',
    pen = '';
  for (const o of p.ops) {
    if (o.kind === 'ink') {
      out += `q ${n(o.w)} 0 0 ${n(o.h)} ${n(o.x)} ${n(p.high - o.y - o.h)} cm /${name(o)} Do Q\n`;
      continue;
    }
    if (o.fill !== null && fill !== (fill = tint(o.fill, 'g'))) out += fill;
    if (o.stroke !== null) {
      if (stroke !== (stroke = tint(o.stroke, 'G'))) out += stroke;
      const now = `${n(o.w)} w ${o.round ? 1 : 0} J ${o.round ? 1 : 0} j [${o.dash.map(n).join(' ')}] 0 d\n`;
      if (pen !== (pen = now)) out += pen;
    }
    for (const s of o.d)
      if (s[0] === 'Z') out += 'h ';
      else {
        const v = s.slice(1) as number[];
        out += v.map((x, i) => n(i % 2 ? p.high - x : x)).join(' ') + { M: ' m ', L: ' l ', C: ' c ' }[s[0]];
      }
    out += (o.fill === null ? 'S' : o.stroke === null ? 'f' : 'B') + '\n';
  }
  return out;
}

export async function pdf(pages: Page[], about: { title: string; author: string }): Promise<Blob> {
  const parts: Uint8Array[] = [],
    where: number[] = [];
  let size = 0;
  const put = (b: Uint8Array) => {
    parts.push(b);
    size += b.length;
  };
  /** Objects are numbered as they are written, or before if somebody has to speak of them */
  let last = 0;
  const next = () => ++last;
  const object = (id: number, head: string, body?: Uint8Array) => {
    where[id] = size;
    put(latin(`${id} 0 obj\n${head}\n`));
    if (body) {
      put(latin('stream\n'));
      put(body);
      put(latin('\nendstream\n'));
    }
    put(latin('endobj\n'));
  };
  const stream = async (id: number, head: string, b: Uint8Array) => {
    const z = await pack(b);
    object(id, `<<${head}${z.how}/Length ${z.b.length}>>`, z.b);
  };
  put(latin('%PDF-1.4\n%\xe2\xe3\xcf\xd3\n'));
  const book = next(),
    list = next(),
    info = next(),
    images = new Map<string, number>(),
    ids: number[] = [];
  for (const p of pages)
    for (const o of p.ops)
      if (o.kind === 'ink' && !images.has(o.key)) {
        const id = next(),
          mask = next(),
          dots = o.tones ?? new Uint8Array(o.cols * o.rows).fill(o.grey);
        const same = `/Type/XObject/Subtype/Image/Width ${o.cols}/Height ${o.rows}/BitsPerComponent 8`;
        await stream(id, `${same}/ColorSpace/DeviceGray/SMask ${mask} 0 R`, dots);
        await stream(mask, `${same}/ColorSpace/DeviceGray`, o.alpha);
        images.set(o.key, id);
      }
  for (const p of pages) {
    const id = next(),
      body = next(),
      used = new Set<number>();
    const drawn = strokes(p, (i) => {
      const k = images.get(i.key)!;
      used.add(k);
      return `I${k}`;
    });
    await stream(body, '', latin(drawn));
    object(
      id,
      `<</Type/Page/Parent ${list} 0 R/MediaBox[0 0 ${n(p.wide)} ${n(p.high)}]/Contents ${body} 0 R/Resources<</ProcSet[/PDF/ImageB]/XObject<<${[...used].map((k) => `/I${k} ${k} 0 R`).join('')}>>>>>>`,
    );
    ids.push(id);
  }
  object(book, `<</Type/Catalog/Pages ${list} 0 R/ViewerPreferences<</DisplayDocTitle true>>>>`);
  object(list, `<</Type/Pages/Count ${ids.length}/Kids[${ids.map((i) => `${i} 0 R`).join(' ')}]>>`);
  object(
    info,
    `<</Title ${text(about.title)}/Author ${text(about.author)}/Creator ${text('Tutti Academy')}>>`,
  );
  const xref = size;
  put(
    latin(
      `xref\n0 ${last + 1}\n0000000000 65535 f \n${Array.from({ length: last }, (_, i) => `${String(where[i + 1]).padStart(10, '0')} 00000 n \n`).join('')}trailer\n<</Size ${last + 1}/Root ${book} 0 R/Info ${info} 0 R>>\nstartxref\n${xref}\n%%EOF\n`,
    ),
  );
  return new Blob(parts as BlobPart[], { type: 'application/pdf' });
}
