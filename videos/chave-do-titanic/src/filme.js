// Linha do tempo: junta cenas, transições e legendas. Tempo do vídeo = narração + ATRASO.
import * as K from './kit.js'; import { legendas, conferir } from './legendas.js';
import * as A from './cenas1.js';
let B = {}; try { B = await import('./cenas2.js'); } catch (e) { console.log('cenas2:', e.message); }
export const ATRASO = .15, DUR = 68.6;
// [função, início, fim, transição de entrada]: iris = {t0, t1, x, y (px), r0}; mescla = segundos
const L = [
  [A.abre, -1, 1.93], [A.titanic, 1.93, 5.34], [A.blair, 4.86, 11.24, { iris: [4.86, 5.3, 560, 1120] }], [A.desce, 11.24, 14.95], [A.trancaChave, 14.95, 17.24],
  [A.fotoCesto, 17.24, 18.5], [A.cesto, 18.08, 19.68, { iris: [18.08, 18.48, 540, 960, .11] }], [A.zarpou, 19.68, 23.45],
  [B.noite, 22.93, 27.3, { iris: [22.93, 23.42, 540, 1150] }], [B.fleet, 27.3, 29.3], [B.mancha, 28.9, 30.56, { iris: [28.9, 29.28, 540, 960, .01] }], [B.gelo, 30.56, 31.72], [B.luzes, 31.72, 34.08], [B.interroga, 34.08, 41.3],
  [B.carta, 40.82, 46.3, { iris: [40.82, 41.28, 540, 1240] }], [B.armarioAberto, 46.3, 50.46], [B.escuro, 50.46, 54.95], [B.culpa, 54.52, 58.5, { iris: [54.52, 54.95, 540, 1060] }], [B.leilao, 58.5, 63.04], [B.afunda, 63.04, 65.75], [A.fecha, 65.3, 99, { mescla: .45 }],
].filter(x => x[0]).map(([f, de, ate, tr]) => ({ f, de, ate, tr }));
const q = new URLSearchParams(location.search), esc = +(q.get('escala') || 1), cv = document.getElementById('gl');
await K.inicia(cv, esc);
async function garante(t) { for (const c of L) if (t >= c.de - .05 && t < c.ate + .05) c.o ??= await c.f(); else if (c.o && !q.get('guarda')) { solta(c.o.cena.s); c.o = null; } }
function solta(s) { s.traverse(o => { if (o.isMesh || o.isPoints) o.geometry.dispose(); if (o.isLight) o.shadow?.map?.dispose(); }); }
function camadas(t) {
  const r = []; for (const c of L) { if (t < c.de || t >= c.ate || !c.o) continue; c.o.anima(t); const m = { cena: c.o.cena };
    if (c.tr?.iris) { const [a, b, x, y, r0 = 0] = c.tr.iris; if (t < b) { const k = K.rampa(t, a, b), ra = r0 + (1.12 - r0) * (r0 ? K.entra(k) * .6 + k * .4 : k * k * (1.6 - .6 * k)); m.iris = [x / 1080, 1 - y / 1920, ra, 1]; for (const p of r) if (!p.iris) p.iris = [x / 1080, 1 - y / 1920, ra, -1]; } else r.length = 0; }
    if (c.tr?.mescla) { const k = K.rampa(t, c.de, c.de + c.tr.mescla); if (k < 1) { m.peso = k; for (const p of r) p.peso = 1 - k; } else r.length = 0; }
    r.push(m); }
  // a última camada manda no brilho e na vinheta; no começo da transição ainda vale a anterior
  if (r.length > 1 && r[1].iris && r[1].iris[2] < .4) r.reverse();
  return r;
}
const cx = document.createElement('canvas'); cx.width = K.W * esc; cx.height = K.H * esc; const x2 = cx.getContext('2d');
// trechos rápidos ou com muito desfoque de lente pedem mais passadas
const RAPIDO = [[1.45, 2.6], [2.7, 3.4], [3.95, 4.6], [4.86, 5.3], [7.7, 8.7], [9.4, 10], [10.6, 11.4], [13.6, 14.95], [15.1, 16.1], [16.95, 18.2], [19.45, 20.5], [21.03, 21.6], [22.4, 23.44], [26.95, 27.8], [28.45, 29.3], [30.2, 31.1], [36.5, 41.3], [45.4, 46.7], [48.9, 49.9], [50.2, 51], [52.3, 53.3], [54.5, 56.6], [58.2, 59.3], [60.2, 61.2], [61.38, 62.5], [62.8, 63.9], [66.2, 67.8]];
window.quadro = async (n, passes = 0, q = .96) => { const t = n / K.FPS - ATRASO; passes ||= t > 36.5 && t < 41.3 ? 48 : RAPIDO.some(([a, b]) => t >= a && t <= b) ? 36 : 20; await garante(t); await garante(t + .5 / K.FPS); K.quadro(t, camadas, { n: passes }); x2.drawImage(cv, 0, 0); legendas(x2, t, esc); return cx.toDataURL('image/jpeg', q); };
window.info = { quadros: Math.round(DUR * K.FPS), conferir };
if (q.get('vitrine')) { const { vitrine } = await import('./vitrine.js'); window.trocar = async n => { window.F = await vitrine(n); }; window.tirar = (t, n) => { K.quadro(t, window.F.camadas, { n }); return cv.toDataURL('image/jpeg', .93); }; }
window.pronto = true;
