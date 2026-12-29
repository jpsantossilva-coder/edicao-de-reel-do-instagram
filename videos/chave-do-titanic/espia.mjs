// quadros soltos para conferir: node espia.mjs <saida.jpg> <escala> <passes> <colunas> <t da narração>...
import { abre } from './navegador.mjs'; import fs from 'fs'; import os from 'os'; import path from 'path'; import { execFileSync } from 'child_process';
const [, , saida, escala, passes, col, ...ts] = process.argv, d = fs.mkdtempSync(path.join(os.tmpdir(), 'espia-')), { b, p } = await abre(escala), t0 = Date.now();
for (const [i, t] of ts.entries()) { const u = await p.evaluate(([n, q]) => quadro(n, q, .93), [Math.round((+t + .15) * 30), +passes]); fs.writeFileSync(`${d}/${String(i).padStart(3, '0')}.jpg`, Buffer.from(u.split(',')[1], 'base64')); }
await b.close(); const n = ts.length, li = Math.ceil(n / col); execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', `${d}/%03d.jpg`, '-vf', `tile=${col}x${li}:padding=6`, '-frames:v', '1', '-q:v', '3', saida]); fs.rmSync(d, { recursive: true }); console.log(n, 'quadros', ((Date.now() - t0) / n | 0), 'ms cada');
