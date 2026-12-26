// 資產壓縮：貼圖 -> KTX2 (hi/lo 兩級)、模型 -> Meshopt。天空 -> KTX2。用法: node tools/assets.mjs [tex|glb]
import { readdirSync, mkdirSync, statSync, existsSync, readFileSync, writeFileSync } from 'node:fs';
import { fork } from 'node:child_process';
import { cpus } from 'node:os';
import { fileURLToPath } from 'node:url';
const ROOT = fileURLToPath(new URL('..', import.meta.url)), SRC = ROOT + '../blender/textures/', OUT = ROOT + 'public/tex/', MODELS = ROOT + 'public/models/';
const what = process.argv[2];

if (process.send) {                                                    // 子行程：壓一張圖
  const { encodeToKTX2 } = await import('ktx2-encoder'); const sharp = (await import('sharp')).default;
  process.on('message', async j => {
    try {
      let im = sharp(SRC + j.src).ensureAlpha(); if (j.kind === 'sky') im = im.flip();          // 著色器的 v 由地平線往天頂，壓縮貼圖不能在載入時翻轉，所以先翻好
      const m = await im.metadata(), w = Math.min(j.size, m.width), h = Math.round(m.height * w / m.width), P = v => j.size === 3456 ? Math.round(v / 4) * 4 : Math.max(4, 2 ** Math.round(Math.log2(v)));      // 編碼器上限 12 Mpix，公車塗裝用 3456²
      const png = await im.resize(P(w), P(h), { kernel: 'lanczos3', fit: 'fill' }).png({ compressionLevel: 1 }).toBuffer();
      const decode = async b => { const { data, info } = await sharp(b).ensureAlpha().raw().toBuffer({ resolveWithObject: true }); return { data: new Uint8Array(data), width: info.width, height: info.height }; };
      const srgb = j.kind === 'color';
      const o = j.kind === 'sky' ? { isUASTC: true, enableRDO: true, rdoQualityLevel: 1, needSupercompression: true, uastcLDRQualityLevel: 2 } : j.kind === 'normal' && j.tier === 'hi' ? { isUASTC: true, enableRDO: true, rdoQualityLevel: 2.5, needSupercompression: true, uastcLDRQualityLevel: 1, isNormalMap: true } : { isUASTC: false, qualityLevel: j.tier === 'hi' ? (srgb ? 200 : 170) : 110, compressionLevel: 2, isNormalMap: j.kind === 'normal' };
      const out = await encodeToKTX2(new Uint8Array(png), { ...o, generateMipmap: j.kind !== 'sky', isPerceptual: srgb, isSetKTX2SRGBTransferFunc: srgb, imageDecoder: decode });
      writeFileSync(j.out, out); process.send({ ok: true, n: out.length, j });
    } catch (e) { process.send({ ok: false, e: String(e?.stack || e), j }); }
  });
  process.send({ ready: true });
} else {
  if (what !== 'glb') await textures();
  if (what !== 'tex') await models();
}

async function textures() {
  const jobs = []; for (const t of ['hi', 'lo']) mkdirSync(OUT + t, { recursive: true });
  const detail = /^(led|bus|banner|flag|nosmoke|posters|sign|solar)/;
  for (const f of readdirSync(SRC)) {
    const m = /^(.+)\.(jpg|png)$/.exec(f); if (!m) continue; const n = m[1], kind = n.endsWith('_n') ? 'normal' : n.endsWith('_arm') || /^grunge/.test(n) || n === 'wear' ? 'data' : 'color';
    const hi = kind === 'color' ? (/^(concrete|white|beige|granite|aggregate|wash_|bark|ph_|solar|roof)/.test(n) ? 1024 : n === 'bus' ? 3456 : 2048) : n === 'bus_n' ? 2048 : /^(wear|grunge_road)/.test(n) ? 1024 : /^(tile_|brick_|slate|paver|leaf_t|leaf_r|leaf_s|asphalt|paving)/.test(n) && kind === 'normal' ? 1024 : 512;
    for (const [tier, size] of [['hi', hi], ['lo', kind === 'color' ? (/^leaf_(t|r|s|p|b)|decals/.test(n) ? 1024 : detail.test(n) ? 1024 : 512) : 256]]) {
      const out = `${OUT}${tier}/${n}.ktx2`; if (existsSync(out) && statSync(out).mtimeMs > statSync(SRC + f).mtimeMs) continue; jobs.push({ src: f, size, kind, tier, out });
    }
  }
  if (existsSync(SRC + 'sky')) for (const f of readdirSync(SRC + 'sky')) { const out = `${ROOT}public/sky/${f.replace('.png', '.ktx2')}`; if (!existsSync(out) || statSync(out).mtimeMs <= statSync(`${SRC}sky/${f}`).mtimeMs) jobs.push({ src: 'sky/' + f, size: 4096, kind: 'sky', out }); }      // UASTC：漸層才不會有色塊
  jobs.sort((a, b) => b.size - a.size); const total = jobs.length; let done = 0;
  await new Promise(res => {
    if (!total) return res(); let live = Math.min(8, cpus().length - 2, total);
    for (let i = live; i--;) { const c = fork(fileURLToPath(import.meta.url), [], { stdio: ['ignore', 'ignore', 'inherit', 'ipc'] }); c.on('message', r => { if (r.e) console.log('失敗', r.j.src, r.e.slice(0, 300)); if (r.j) done++; const j = jobs.shift(); if (j) c.send(j); else { c.kill(); if (!--live) res(); } }); }
  });
  writeFileSync(OUT + 'index.json', JSON.stringify(Object.fromEntries(['lo', 'hi'].map(t => [t, readdirSync(OUT + t).map(f => f.replace('.ktx2', ''))]))));
  for (const t of ['hi', 'lo']) console.log(t, (readdirSync(OUT + t).reduce((s, f) => s + statSync(`${OUT}${t}/${f}`).size, 0) / 1e6).toFixed(1), 'MB', readdirSync(OUT + t).length, '張', `(本次 ${done}/${total})`);
}

async function models() {
  const { NodeIO, Logger } = await import('@gltf-transform/core'), { ALL_EXTENSIONS, EXTMeshoptCompression } = await import('@gltf-transform/extensions'), F = await import('@gltf-transform/functions'), { MeshoptEncoder, MeshoptDecoder } = await import('meshoptimizer');
  await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
  await Promise.all(['base', 'base2', 'detail', 'detail2', 'detail3', 'vehicles', 'props', 'birds'].map(async n => {
    const doc = await io.read(ROOT + `../blender/build/${n}.glb`); doc.setLogger(new Logger(Logger.Verbosity.ERROR));
    await doc.transform(F.dedup({ keepUniqueNames: true }), F.weld(), F.join({ keepNamed: true }));
    // 位置用 16 位元：30~100m 的校舍以 14 位元量化誤差達 2~6mm，窗戶與窗簾會打架。超過 100m 的網格維持浮點座標，標線才不會與路面打架；props、birds 也是，著色器要以公尺座標轉動
    const big = new Set(); for (const m of doc.getRoot().listMeshes()) { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const p of m.listPrimitives()) { const a = p.getAttribute('POSITION'), x = a.getMin([]), y = a.getMax([]); for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], x[i]); hi[i] = Math.max(hi[i], y[i]); } } if (n === 'props' || n === 'birds' || Math.max(...hi.map((v, i) => v - lo[i])) > 100) big.add(m); }
    const keep = [...big].map(m => [m.listPrimitives().map(p => [p, p.getAttribute('POSITION').clone()]), m.listParents().filter(n => n.propertyType === 'Node').map(n => [n, n.getMatrix()])]);
    await doc.transform(F.quantize({ quantizePosition: 16, quantizeNormal: 10, quantizeTexcoord: 13, quantizeColor: 8 })); for (const [ps, ns] of keep) { for (const [p, a] of ps) p.setAttribute('POSITION', a.setBuffer(doc.getRoot().listBuffers()[0])); for (const [n, m] of ns) n.setMatrix(m); }
    await doc.transform(F.reorder({ encoder: MeshoptEncoder, target: 'size' }), F.prune({ keepAttributes: true, keepLeaves: true }));
    doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
    await io.write(`${MODELS}${n}.glb`, doc); console.log(n + '.glb', (statSync(ROOT + `../blender/build/${n}.glb`).size / 1e6).toFixed(1), '->', (statSync(`${MODELS}${n}.glb`).size / 1e6).toFixed(1), 'MB');
  }));
}
