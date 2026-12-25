import { makeSynth } from './synth.js';
onmessage = ({ data: sr }) => { for (const [name, make] of Object.entries(makeSynth(sr))) { const { ch, loop = false } = make(); postMessage({ name, ch, loop }, ch.map(c => c.buffer)); } postMessage({ done: true }); };
