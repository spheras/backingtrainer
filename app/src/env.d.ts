/// <reference types="vite/client" />
declare module '*.vue' {
  import type { DefineComponent } from 'vue';
  const c: DefineComponent<object, object, any>;
  export default c;
}
declare module 'signalsmith-stretch' {
  export interface StretchNode extends AudioWorkletNode {
    addBuffers(b: Float32Array[], transfer?: ArrayBufferLike[]): Promise<number>;
    dropBuffers(): Promise<unknown>;
    schedule(o: { output: number; active?: boolean; input?: number; rate?: number }): Promise<unknown>;
    configure(o: Record<string, unknown>): Promise<unknown>;
    latency(): Promise<number>;
  }
  const create: ((ctx: BaseAudioContext, o?: AudioWorkletNodeOptions) => Promise<StretchNode>) & {
    moduleUrl?: string;
  };
  export default create;
}
/** When this version was built (vite.config.ts) */
declare const __BUILT__: string;
/** The course of theory, in parts (scripts/academy.ts) */
declare module 'virtual:academy/theory' {
  const contents: { units: unknown[]; lessons: unknown[]; es: Record<string, string> };
  export default contents;
}
declare module 'virtual:academy/theory-*' {
  const year: {
    steps: Record<string, unknown[]>;
    questions: Record<string, unknown[]>;
    es: Record<string, string>;
  };
  export default year;
}
