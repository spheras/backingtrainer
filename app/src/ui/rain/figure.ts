/** The figure of a length, written on its note as its name would be: head, stem, flags and dot, in the middle of where it is drawn. `size`: how tall it is */
export function figure(
  c: CanvasRenderingContext2D,
  base: number,
  dot: boolean,
  size: number,
  ink: string,
  edge?: string,
) {
  const flags = base < 1 ? Math.round(Math.log2(1 / base)) : 0,
    tall = base < 4 ? 2.9 + Math.max(0, flags - 1) * 0.55 : 0,
    parts: Path2D[] = [],
    part = (draw: (p: Path2D) => void) => {
      const p = new Path2D();
      draw(p);
      parts.push(p);
    };
  part((p) => {
    if (base >= 4) {
      p.ellipse(0, 0, 1.35, 0.92, 0, 0, 7);
      p.closePath();
      p.ellipse(0, 0, 0.62, 0.66, 0.5, 0, 7);
    } else {
      p.ellipse(0, 0, 1.08, 0.78, -0.36, 0, 7);
      p.closePath();
      if (base >= 2) p.ellipse(0, 0, 0.8, 0.36, -0.52, 0, 7);
    }
  });
  if (tall) part((p) => p.rect(0.74, -tall, 0.28, tall - 0.2));
  for (let i = 0; i < flags; i++)
    part((p) => {
      const y = -tall + i * 0.85;
      p.moveTo(0.8, y);
      p.bezierCurveTo(1, y + 0.8, 2.35, y + 1, 1.75, y + 2.3);
      p.bezierCurveTo(1.85, y + 1.5, 1.3, y + 1.1, 0.8, y + 0.95);
      p.closePath();
    });
  if (dot) part((p) => p.arc(1.75, 0.05, 0.3, 0, 7));
  const right = flags ? 1.95 : dot ? 2.05 : base >= 4 ? 1.35 : 1.05,
    k = size / (tall + (base >= 4 ? 2.4 : 0.8));
  c.save();
  c.scale(k, k);
  c.translate((1.05 - right) / 2, tall ? (tall - 0.8) / 2 : 0);
  c.lineJoin = 'round';
  if (edge) {
    c.lineWidth = 0.42;
    c.strokeStyle = edge;
    for (const p of parts) c.stroke(p);
  }
  c.fillStyle = ink;
  for (const p of parts) c.fill(p, 'evenodd');
  c.restore();
}
