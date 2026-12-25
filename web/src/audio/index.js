// 聲音開關：瀏覽器要等使用者操作過才准發聲，音檔與合成波形也到那時才載入，不影響開場
import { Soundscape } from './soundscape.js';

/** 在 Worker 合成全部波形，回傳 名稱 → AudioBuffer */
function synthesize(ctx) {
  return new Promise((ok, fail) => {
    const w = new Worker(new URL('./worker.js', import.meta.url), { type: 'module' }), buf = new Map(); w.onerror = e => { w.terminate(); fail(Error(e.message || '音效合成失敗')); };
    w.onmessage = ({ data: { name, ch, done } }) => { if (done) { w.terminate(); return ok(buf); } const b = ctx.createBuffer(ch.length, ch[0].length, ctx.sampleRate); ch.forEach((c, i) => b.copyToChannel(c, i)); buf.set(name, b); };
    w.postMessage(ctx.sampleRate);
  });
}

/** 下載並解碼錄音，回傳 名稱 → AudioBuffer；循環音附上 region = [起, 迄] 秒 */
async function recordings(ctx, base) {
  const get = async f => { const r = await fetch(base + f); if (!r.ok) throw Error(`${f} ${r.status}`); return r; }, list = await (await get('index.json')).json();
  return Promise.all(Object.entries(list).map(async ([name, { file, loop }]) => { const b = await ctx.decodeAudioData(await (await get(file)).arrayBuffer()); b.region = loop; return [name, b]; }));
}
/** 全部聲音：合成 + 錄音 */
export async function loadSounds(ctx, base = './audio/') { const [made, rec] = await Promise.all([synthesize(ctx), recordings(ctx, base)]); for (const [k, b] of rec) made.set(k, b); return made; }

export class Sound {
  /** state：'off' | 'loading' | 'on' | 'error'，改變時呼叫 onChange */
  constructor({ site, hrtf, store, onChange }) {
    const vol = parseFloat(store.get('volume')); Object.assign(this, { site, hrtf, store, onChange, state: 'off', volume: vol >= 0 && vol <= 1 ? vol : .7 });
    document.addEventListener('visibilitychange', () => this.power());                                      // 切到別的分頁時畫面會停，聲音也要停
  }
  /** 上次有開聲音：等第一次操作再啟動。skip 是聲音按鈕本身，由它的 click 處理 */
  resume(skip) { if (this.store.get('sound') !== '1') return; const go = e => { if (skip.contains(e.target)) return; removeEventListener('pointerup', go); removeEventListener('keydown', go); if (this.state === 'off' && this.store.get('sound') === '1') this.enable(); }; addEventListener('pointerup', go); addEventListener('keydown', go); }
  toggle() { return this.state === 'on' || this.state === 'loading' ? this.disable() : this.enable(); }
  to(s) { this.state = s; this.onChange(); }
  async enable() {
    this.store.set('sound', '1'); this.to('loading');
    try {
      this.ctx ??= new AudioContext({ latencyHint: 'interactive' }); this.ctx.resume();                    // 必須在使用者操作的當下呼叫
      await (this.ready ??= loadSounds(this.ctx).then(b => { this.scape = new Soundscape(this.ctx, b, this.site(), { hrtf: this.hrtf }); }));
      if (this.state !== 'loading') return; this.to('on'); this.power(); this.fade();
    } catch (e) { console.error(e); this.ready = null; this.to('error'); }
  }
  disable() { this.store.set('sound', '0'); this.to('off'); this.fade(); setTimeout(() => this.power(), 300); }
  power() { if (!this.ctx) return; if (this.state === 'on' && !document.hidden) this.ctx.resume(); else if (this.state !== 'loading') this.ctx.suspend(); }
  fade() { const g = this.scape?.master.gain; if (!g) return; g.cancelScheduledValues(this.ctx.currentTime); g.setTargetAtTime(this.state === 'on' ? this.volume ** 2 * 2 : 0, this.ctx.currentTime, this.state === 'on' ? .12 : .05); }
  setVolume(v) { this.volume = v; this.store.set('volume', v); this.fade(); }
  ring() { if (this.state === 'on') this.scape.ring(); }
  update(dt, s) { if (this.state === 'on' && this.ctx.state === 'running') this.scape.update(dt, s); }
}
