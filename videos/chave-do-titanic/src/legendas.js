import { PALAVRAS } from './tempos.js'; import { W, H, clamp, sai, entra } from './kit.js';
// Uma entrada por frase na tela. '_' = palavra dita, mas mostrada em 3D (não vira legenda).
// c: 't' tinta (fundo claro) | 'g' gelo (fundo escuro); y: centro vertical; ate: segura até; apos: só aparece depois desse corte; claro: em gelo até esse instante
const F = [
  ['Um cara esqueceu', { c: 'g', y: 360 }], ['uma chave no bolso.', { c: 'g', y: 360, ate: 1.6 }],
  ['E essa chave pode', { c: 'g', y: 1480 }], ['ter afundado o _', { c: 'g', y: 1480, ate: 3.84 }],
  ['O nome dele era David _', { c: 't', y: 330, ate: 6.62 }], ['oficial do navio.', { c: 't', y: 330, ate: 7.82 }],
  ['Um dia antes da viagem,', { c: 't', y: 360 }], ['tiraram ele da equipe.', { c: 't', y: 360, ate: 10.72 }],
  ['Ele desceu chateado...', { c: 'g', y: 1480 }], ['e levou a chave junto.', { c: 'g', y: 1480 }],
  ['Era a chave do armário dos vigias,', { c: 't', y: 1430 }], ['os caras que ficam', { c: 't', y: 300 }], ['lá no alto', { c: 't', y: 300 }], ['procurando perigo.', { c: 't', y: 300, ate: 19.3 }],
  ['E o Titanic zarpou', { c: 't', y: 220 }], ['_', {}], ['binóculo pra eles.', { c: 't', y: 300, ate: 22.86 }],
  ['Quatro noites depois.', { c: 'g', y: 330 }], ['Sem lua,', { c: 'g', y: 330 }], ['mar parado.', { c: 'g', y: 330 }],
  ['O vigia Frederick Fleet', { c: 'g', y: 330 }], ['vê uma mancha escura.', { c: 'g', y: 380 }], ['_ _', {}],
  ['Morreram cerca de 1.500 pessoas.', { c: 'g', y: 300, ate: 33.72, apos: 31.72 }],
  ['O Fleet sobreviveu', { c: 'g', y: 330 }], ['e foi interrogado.', { c: 'g', y: 380 }],
  ['Com binóculo, você teria visto antes?', { c: 'g', y: 320 }], ['“Um pouco antes.”', { c: 'g', y: 1540, tam: 104, ate: 40.7 }],
  ['Quanto?', { c: 'g', y: 380, tam: 104, ate: 42.1 }], ['“O suficiente pra desviar.”', { c: 't', y: 1480, tam: 96, ate: 44.25 }],
  ['Só que aqui a história', { c: 'g', y: 330 }], ['_', {}],
  ['Tem quem diga que o armário', { c: 't', y: 330, claro: 46.75 }], ['nem guardava binóculo.', { c: 'g', y: 440, ate: 48.56 }], ['Guardava o telefone.', { c: 'g', y: 385, ate: 50.35, apos: 49.34 }],
  ['E tem especialista que garante:', { c: 'g', y: 1480 }], ['naquele escuro,', { c: 'g', y: 370 }], ['binóculo não ia mudar nada.', { c: 'g', y: 370 }],
  ['Então a chave é', { c: 'g', y: 330, ate: 57.2 }], ['_ _ _', {}], ['Ninguém provou.', { c: 'g', y: 330, ate: 58.35 }],
  ['Mas em _', { c: 'g', y: 290 }], ['ela foi a leilão.', { c: 'g', y: 290 }], ['_ _ _', {}],
  ['por uma chave que', { c: 'g', y: 370 }], ['não abre mais nada.', { c: 'g', y: 370, ate: 65.2 }],
  ['Tudo porque um cara', { c: 'g', y: 1540 }], ['esqueceu ela no bolso.', { c: 'g', y: 1540, ate: 68.12 }],
];
const FRASES = []; { let i = 0; for (const [s, o] of F) { const ps = s.split(' ').map(p => ({ p: p === '_' ? '' : p, de: PALAVRAS[i][0], ate: PALAVRAS[i++][1] })); FRASES.push({ ps, o: { tam: 92, ...o }, de: ps[0].de }); } if (i !== PALAVRAS.length) console.log('ERRO legendas:', i, 'de', PALAVRAS.length);
  FRASES.forEach((f, k) => { f.ate = f.o.ate ?? Math.min(f.ps.at(-1).ate + .55, FRASES[k + 1] ? FRASES[k + 1].de - .15 : 99); }); }
export const conferir = () => FRASES.map(f => [f.de, f.ate, f.ps.map(p => p.p || '_').join(' ')]);
const CORES = { t: '#10161d', g: '#f4f6f6' };
function arruma(x, f) {
  if (f.l) return; const t = f.o.tam, ps = f.ps.filter(p => p.p); x.font = `600 ${t}px "Libre Franklin"`; x.letterSpacing = `${-t * .032}px`; const esp = t * .235;
  const lin = max => { const ls = [[]]; let w = 0; for (const p of ps) { p.w = x.measureText(p.p).width; if (w && w + esp + p.w > max) { ls.push([]); w = 0; } w += (w ? esp : 0) + p.w; ls.at(-1).push(p); } return ls; };
  let ls = lin(880); if (ls.length > 1) { const tot = ps.reduce((a, p) => a + p.w + esp, 0); for (let m = tot / ls.length; m < 880; m += 20) { const q = lin(m); if (q.length <= ls.length) { ls = q; break; } } }
  const alt = t * 1.08; ls.forEach((l, j) => { const w = l.reduce((a, p) => a + p.w, 0) + esp * (l.length - 1); let q = W / 2 - w / 2; for (const p of l) { p.x = q; q += p.w + esp; p.y = f.o.y + (j - (ls.length - 1) / 2) * alt; } }); f.l = ps;
}
export function legendas(x, t, e) {
  x.save(); x.scale(e, e); x.textBaseline = 'middle';
  for (const f of FRASES) {
    if (t < f.de - .1 || t > f.ate + .13 || t < f.o.apos) continue; arruma(x, f); const sf = clamp((t - f.ate) / .12), s = entra(sf);
    for (const p of f.l) { const k = sai(clamp((t - p.de + .07) / .24)); if (k <= 0) continue; x.font = `600 ${f.o.tam}px "Libre Franklin"`; x.letterSpacing = `${-f.o.tam * .032}px`; x.globalAlpha = k * (1 - s); const b = (1 - k) * 9 + s * 10; x.filter = b > .4 ? `blur(${b * e}px)` : 'none';
      const cor = t < f.o.claro ? 'g' : f.o.c; if (cor === 'g') { x.shadowColor = 'rgba(0,0,0,.45)'; x.shadowBlur = 26 * e; } x.fillStyle = CORES[cor]; x.fillText(p.p, p.x, p.y + (1 - k) * 22 - s * 26); x.shadowBlur = 0; x.shadowColor = 'transparent'; }
  }
  x.restore(); x.filter = 'none'; x.globalAlpha = 1;
}
