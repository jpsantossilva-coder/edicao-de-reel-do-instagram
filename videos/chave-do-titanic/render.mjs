// Renderiza em blocos que podem ser retomados: node render.mjs <pasta> [escala] [passadas, 0 = automático] [navegadores] [quadro inicial] [quadro final]
import { abre } from './navegador.mjs'; import fs from 'fs'; import { spawn } from 'child_process';
const [, , dir, escala = '1', passes = '0', nav = '2', de = '0', ate = '2058'] = process.argv, B = 30; fs.mkdirSync(dir, { recursive: true });
const fila = []; for (let i = +de; i < +ate; i += B) { const f = `${dir}/b_${String(i).padStart(5, '0')}.mp4`; if (!fs.existsSync(f)) fila.push([i, Math.min(i + B, +ate), f]); }
const total = fila.length, t0 = Date.now(); let ok = 0;
async function bloco([a, b, f]) {
  const { b: nv, p } = await abre(escala), tmp = f + '.parte', ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', +escala < 1 ? '20' : '9', '-pix_fmt', 'yuv420p', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-f', 'mp4', tmp], { stdio: ['pipe', 'inherit', 'inherit'] }), fim = new Promise(r => ff.on('close', r));
  for (let n = a; n < b; n++) { const u = await p.evaluate(([n, q]) => quadro(n, q, .97), [n, +passes]); if (!ff.stdin.write(Buffer.from(u.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r)); }
  ff.stdin.end(); const c = await fim; await nv.close(); if (c) throw new Error('ffmpeg ' + c); fs.renameSync(tmp, f); ok++; const min = (Date.now() - t0) / 6e4; console.log(`${new Date().toISOString().slice(11, 19)} ${f.slice(-11, -4)} ok ${ok}/${total}, ${min.toFixed(1)} min, faltam ~${(min / ok * (total - ok)).toFixed(0)} min`);
}
await Promise.all([...Array(+nav)].map(async () => { for (let x; (x = fila.shift());) for (let k = 0; ; k++) { try { await bloco(x); break; } catch (e) { console.log('falhou', x[0], e.message.slice(0, 200)); if (k > 1) break; } } })); console.log('fim', ok, 'de', total);
