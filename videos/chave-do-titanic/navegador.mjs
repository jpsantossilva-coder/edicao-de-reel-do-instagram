import { createRequire } from 'module';
const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright');
export async function abre(escala = 1, extra = '') {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage();
  p.on('console', m => { if (!/GPU stall|GL Driver|Automatic fallback/.test(m.text())) console.log('[página]', m.text().slice(0, 500)); }); p.on('pageerror', e => { console.log('ERRO', e.message, e.stack?.split('\n').slice(1, 3).join(' ')); process.exit(1); });
  await p.goto(`http://localhost:8123/palco.html?escala=${escala}${extra}`); await p.waitForFunction('window.pronto', null, { timeout: 60000 }); return { b, p };
}
