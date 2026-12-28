/**
 * A Bluetooth speaker falls asleep when nothing at all comes to it, and wakes up with a crackle, or late: a knock on its own is eaten, and in the
 * count before a piece there is a noise around each one. So there is always something: a tone too low to be heard, and the faintest air.
 * It goes straight to the speaker, and what the app says that it plays (`Engine.output`) does not have it. -> to stop it
 */
export function breath(c: AudioContext): () => void {
  const low = c.createOscillator(),
    air = c.createBufferSource(),
    b = c.createBuffer(1, 2 * c.sampleRate, c.sampleRate),
    x = b.getChannelData(0),
    a = c.createGain(),
    g = c.createGain(),
    out = c.createGain(),
    now = c.currentTime;
  for (let i = 0; i < x.length; i++) x[i] = Math.random() * 2 - 1;
  air.buffer = b;
  air.loop = true;
  low.frequency.value = 28;
  a.gain.value = 0.012;
  g.gain.value = 0.0008;
  out.gain.setValueAtTime(0, now);
  out.gain.linearRampToValueAtTime(1, now + 0.2);
  low.connect(a).connect(out);
  air.connect(g).connect(out);
  out.connect(c.destination);
  low.start();
  air.start();
  return () => {
    const t = c.currentTime;
    out.gain.setTargetAtTime(0, t, 0.05);
    low.stop(t + 0.4);
    air.stop(t + 0.4);
    air.onended = () => out.disconnect();
  };
}
