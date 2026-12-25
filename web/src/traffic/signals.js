// 號控：每個路口一具控制器，依「時制計畫」循環時相。狀態只由時間決定，車輛與燈泡都來這裡查詢
//
// 時相 phase：{ green: 哪些燈組通行, g: 綠燈秒數, y: 黃燈, r: 全紅 }；一個週期 = 各時相 g+y+r 的總和。
// 擴充方式：增加時相（左轉專用）、燈組、計畫，或在 schedule 換上不同時段的計畫，都只需要改資料。

const CYCLE = (...phases) => phases.map(([green, g, y = 3, r = 2]) => ({ green, g, y, r }));

export const JUNCTIONS = {
  // 校門口：公園路 (EW) × 長庚兩棟之間的道路 (S)。PE = 橫越公園路的行人，PN = 橫越側向道路的行人
  gate: {
    offset: 0,
    plans: {
      normal: CYCLE([['EW', 'PN'], 28], [['S', 'PE'], 18]),
      peak: CYCLE([['EW', 'PN'], 40], [['S', 'PE'], 22]),
    },
    schedule: [[7, 9, 'peak'], [16, 18.5, 'peak']],                    // [起, 迄, 計畫]，其餘時間用 normal
  },
  // 大埤路口：大埤路 (EW) × 同一條道路 (N)
  dapi: { offset: 50, plans: { normal: CYCLE([['EW'], 32], [['N'], 14]) }, schedule: [] },
  // 公園路尾段：公園路 (EW) × 濱山街 (N)。目前沒有車流行經，只有燈號運轉
  zheng: { offset: 22, plans: { normal: CYCLE([['EW'], 30], [['N'], 24]) }, schedule: [] },
};
const PED_FLASH = 6;                                                    // 行人綠燈結束前閃爍的秒數

export class SignalController {
  constructor(id, def) { Object.assign(this, { id, def, t: def.offset, plan: null, state: {} }); this.groups = [...new Set(Object.values(def.plans).flat().flatMap(p => p.green))]; this.setPlan('normal'); }

  setPlan(name) { this.plan = name; this.phases = this.def.plans[name]; this.cycle = this.phases.reduce((s, p) => s + p.g + p.y + p.r, 0); }

  /** hour：場景時刻，只用來選計畫；計畫在週期交界才切換，避免綠燈被切斷 */
  update(dt, hour) {
    this.t += dt;
    if (this.t >= this.cycle) { this.t %= this.cycle; const want = this.def.schedule.find(([a, b]) => hour >= a && hour < b)?.[2] ?? 'normal'; if (want !== this.plan) this.setPlan(want); }
    let t = this.t, i = 0; while (t >= this.phases[i].g + this.phases[i].y + this.phases[i].r) { const p = this.phases[i++]; t -= p.g + p.y + p.r; }
    const p = this.phases[i]; this.phase = i;
    for (const g of this.groups) {
      const on = p.green.includes(g), ped = g[0] === 'P';
      if (!on) this.state[g] = 'R';
      else if (ped) this.state[g] = t < p.g - PED_FLASH ? 'G' : t < p.g ? 'GF' : 'R';
      else this.state[g] = t < p.g ? 'G' : t < p.g + p.y ? 'Y' : 'R';
    }
  }
}
