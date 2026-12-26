/** Takes down what the microphone hears and, on the very same samples, what the app is playing */
class Tap extends AudioWorkletProcessor {
  constructor() {
    super();
    this.size = 4096;
    this.fresh();
    this.on = true;
    this.port.onmessage = (e) => {
      if (e.data.to) this.to = e.data.to;
      if (e.data.size) this.size = e.data.size; // from the next one on: whoever follows the player cannot wait
      if (e.data.end) this.on = false;
    };
  }
  fresh() {
    this.mic = new Float32Array(this.size);
    this.ref = new Float32Array(this.size);
    this.n = 0;
  }
  process(inputs) {
    const m = inputs[0][0],
      r = inputs[1],
      len = 128;
    if (!this.n) this.at = currentFrame;
    if (m) this.mic.set(m, this.n);
    for (const c of r) for (let i = 0; i < len; i++) this.ref[this.n + i] += c[i] / r.length;
    this.n += len;
    if (this.n === this.mic.length) {
      this.to?.postMessage({ at: this.at, mic: this.mic, ref: this.ref }, [this.mic.buffer, this.ref.buffer]);
      this.fresh();
    }
    return this.on;
  }
}
registerProcessor('tap', Tap);
