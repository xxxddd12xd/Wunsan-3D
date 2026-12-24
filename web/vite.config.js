import { defineConfig } from 'vite';
import { writeFileSync } from 'node:fs';
// 開發伺服器限定：tools/bake.html 烘焙完把結果寫回 public/models/vis.bin
const saveVis = { name: 'save-vis', apply: 'serve', configureServer(s) {
  s.middlewares.use('/__save-vis', (req, res) => {
    const from = req.socket.remoteAddress ?? ''; if (req.method !== 'POST' || !/^(::1|127\.|::ffff:127\.)/.test(from) || req.headers['sec-fetch-site'] !== 'same-origin') { res.statusCode = 403; return res.end(); }
    const b = []; let n = 0; req.on('data', c => { n += c.length; if (n > 8e6) req.destroy(); else b.push(c); }); req.on('end', () => { writeFileSync(new URL('./public/models/vis.bin', import.meta.url), Buffer.concat(b)); res.end('ok'); });
  });
} };
export default defineConfig({ base: './', build: { chunkSizeWarningLimit: 1500, target: 'es2022' }, plugins: [saveVis] });
