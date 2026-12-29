// node vitrine.mjs <pasta> <modelo> [modelo...]
import { createRequire } from 'module'; import fs from 'fs';
const require = createRequire('/opt/node22/lib/node_modules/'); const { chromium } = require('playwright'); const [, , dir, ...ns] = process.argv;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const p = await b.newPage(); p.on('console', m => { if (!/GPU stall|GL Driver/.test(m.text())) console.log(m.text().slice(0, 400)); }); p.on('pageerror', e => console.log('ERRO', e.message, e.stack?.split('\n')[1]));
await p.goto('http://localhost:8123/palco.html?vitrine=1&escala=.5'); await p.waitForFunction('window.pronto', { timeout: 40000 });
for (const n of ns) { const t = Date.now(); await p.evaluate(n => trocar(n), n); const u = await p.evaluate(() => tirar(0, 10)); fs.writeFileSync(`${dir}/v_${n}.jpg`, Buffer.from(u.split(',')[1], 'base64')); console.log(n, Date.now() - t, 'ms'); }
await b.close();
