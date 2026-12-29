// Cenas 0–23 s. Cada função monta a cena e devolve anima(t), com t = tempo da narração.
import * as T from 'three'; import * as D from './modelos.js';
import { Cena, COR, clamp, lerp, rampa, suave, sai, saiF, entra, vaivem, mola, anda, chaves, sorteio, tela, ruido } from './kit.js';
export const V3 = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), PI = Math.PI;
export const cor = c => new T.Color(c);
export const tremor = (t, t0, a = .05, d = .5) => { const k = t - t0; if (k < 0 || k > d) return [0, 0]; const e = a * (1 - k / d) ** 2; return [Math.sin(k * 71) * e, Math.cos(k * 93) * e]; };
export const std = o => new T.MeshStandardMaterial(o);
// estúdio sem linha do horizonte: chão que sobe em curva e vira parede
export function ciclorama(c, { cor = 0xd9e0e3, y = 0, z = -4, raio = 3, larg = 60, frente = 30, rug = .92 } = {}) {
  const pts = [[frente, 0], [z + raio, 0]]; for (let i = 1; i <= 24; i++) { const a = i / 24 * PI / 2; pts.push([z + raio - Math.sin(a) * raio, raio - Math.cos(a) * raio]); } pts.push([z, 40]);
  const pos = [], idx = []; pts.forEach(([a, b]) => pos.push(-larg / 2, b, a, larg / 2, b, a)); for (let i = 0; i < pts.length - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 3, a, a + 3, a + 2); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); const m = new T.Mesh(g, std({ color: cor, roughness: rug, envMapIntensity: .5 })); m.position.y = y; m.receiveShadow = true; return c.add(m);
}
export function parede(c, col, z = -1.6, env = .5) { const m = new T.Mesh(new T.PlaneGeometry(60, 60), std({ color: col, roughness: .93, envMapIntensity: env })); m.position.z = z; m.receiveShadow = true; return c.add(m); }
// letreiro ajustado pela largura
export const palavra = (s, larg, o = {}) => { const m = D.letreiro(s, { alt: 1, ...o }); const k = larg / m.larg; m.geometry.scale(k, k, 1); m.larg = larg; m.alt = k; return m; };
export const estudio = (c, k = 1, pos = [-4, 7, 7], area = 5) => { c.luz(0xfff4e6, 2.1 * k, pos, { raio: 1.3, area }); c.ceu(0xe8f0f6, 1.35 * k, { area: area * 1.2, dist: 16 }); };
export const opaco = (o, v) => { o.visible = v > .003; if (o.material) o.material.opacity = v; };

// ---------- bolso (abre e fecha o vídeo) ----------
export const CAM0 = { p: [.55, 1.05, 9.7], o: [0, 1.3, 0] }, CH0 = { y: .84, z: .1, e: 1.25, rz: -.1 };
export function bolsoBase() {
  const c = new Cena({ fundo: '#0b1626', fov: 28, envI: .9 }); const b = D.bolso(), k = D.chave(); c.add(b, k); k.scale.setScalar(CH0.e); k.pend.position.z = .2;
  const l = c.luz(0xffe9cf, 3.6, [-6, 7.5, 6], { raio: 1.1, area: 6, alvo: [0, 1, 0] }), a = c.ceu(0xb9d2f0, 1.5, { area: 6, dist: 14, alvo: [0, 1, 0] }), f = c.luz(0x9cc8ff, 1.4, [6, 3, 3], { sombra: false }); c.vin = .55; c.brilho = .4; c.abertura = .05;
  return { c, b, k, l, a, f, luz(v) { l.l.intensity = 3.6 * v; a.l.intensity = 1.5 * v; f.l.intensity = 1.4 * v; c.s.environmentIntensity = .9 * v; } };
}
const poseChave = (k, y = 0) => { k.position.set(.02, CH0.y + y, CH0.z); k.rotation.set(0, 0, CH0.rz); };
export function abre() {
  const m = bolsoBase(), { c, k } = m;
  return { cena: c, anima(t) {
    const pux = entra(rampa(t, 1.42, 1.95)), av = suave(rampa(t, -.2, 1.5)), mexe = .05 * Math.sin(rampa(t, .72, 1.3) * PI);
    poseChave(k, mexe + pux * 5.6); k.rotation.y = pux * 1.2; k.rotation.z += .12 * Math.sin(pux * 9) * pux;
    k.pend.rotation.set(-.06 + pux * .5, 0, -CH0.rz + .1 * Math.sin(t * 4.2 + .8) * Math.exp(-(t + .2) * .8) + .25 * Math.sin(rampa(t, .72, 1.5) * PI * 3) * Math.exp(-rampa(t, .72, 1.5) * 3));
    c.cam.position.set(lerp(CAM0.p[0], .15, av), CAM0.p[1] + pux * 5, lerp(CAM0.p[2], 8.9, av)); c.olha.set(0, CAM0.o[1] + pux * 5, 0); c.foco = V3(0, 1.3, .25 + 0); c.foco.y += pux * 5;
  } };
}
// balanço da chave afundando; o mesmo cálculo serve às duas cenas para a mescla casar
export const bal = t => { const q = t - 63.04; return { x: .05 * Math.sin(q * 2), y: lerp(4.2, -.35, saiF(rampa(q, 0, .9))) - q * .06, r: [.18 * Math.sin(q * 1.6 + 1), .42 * Math.sin(q * 1.1 - .9), .42 * Math.sin(q * 1.35 + .4)], p: [-.12 + .1 * Math.sin(q * 2.6), -.8 * .42 * Math.sin(q * 1.35 + .4) + .3 * Math.sin(q * 2.1)] }; };
export function fecha() {
  const m = bolsoBase(), { c, k } = m;
  return { cena: c, anima(t) {
    const d = 1 - suave(rampa(t, 65.3, 67.45)), q = 1 - sai(rampa(t, 67.2, 67.75)), as = t > 67.75 ? .05 * Math.exp(-(t - 67.75) * 9) * Math.sin((t - 67.75) * 26) : 0;
    poseChave(k, d * 5.4 + q * 1.75 + as);
    const s = t - 67.62; k.pend.rotation.set(-.06, 0, -CH0.rz + (s > 0 ? .34 * Math.exp(-s * 3.6) * Math.cos(s * 9) : .3 * Math.sin(t * 3))); if (s > .4) k.pend.rotation.z += .1 * Math.sin(-.2 * 4.2 + .8) * rampa(s, .4, .75);
    k.position.z += .55 * (1 - suave(rampa(t, 65.75, 66.6))); const m0 = 1 - suave(rampa(t, 65.75, 66.6)), oy = CAM0.o[1] + d * 6.2, cam = [CAM0.p[0] - d * .5, CAM0.p[1] + d * 6.2, CAM0.p[2]], alvo = [.4 * Math.sin((t - 63.04) * .5), oy, 9.8 + k.position.z]; if (m0 > 0) { const B = bal(t); k.position.x = lerp(k.position.x, B.x, m0); k.position.y = lerp(k.position.y, B.y - .1 + CAM0.o[1] + d * 6.2, m0); k.rotation.set(B.r[0] * m0, B.r[1] * m0, lerp(CH0.rz, B.r[2], m0)); k.pend.rotation.x = lerp(-.06, B.p[0], m0); k.pend.rotation.z = lerp(k.pend.rotation.z, B.p[1], m0); k.scale.setScalar(lerp(CH0.e, 1.3, m0)); } { const z = 1 - suave(rampa(t, 65.75, 66.6)), p0 = k.pend.position.p0 ??= k.pend.position.clone(); k.pend.position.set(lerp(p0.x, 0, z), lerp(p0.y, .62, z), lerp(p0.z, .06, z)); }
    c.cam.position.set(...cam.map((v, i) => lerp(v, alvo[i], m0)));   // durante a mescla, câmera e chave repetem as da cena do mar
    c.olha.set(0, oy, 0); c.foco = V3(0, 1.3 + d * 6, .25); m.luz(lerp(.12, 1, suave(rampa(t, 65.4, 67.1))));
  } };
}

// ---------- chave vira navio: TITANIC ----------
export function titanic() {
  const c = new Cena({ fov: 28 }), k = D.chave(), n = D.navio(), pr = parede(c, 0xdce3e6, -1.7); c.add(k, n); estudio(c, 1, [-4, 6, 7], 4.4); c.brilho = .4;
  const s = 2.02, e = .183 * s / 3.6, xk = -.5205 * s, yk = -.55, buff = cor(0xc58a43), fe = cor(0x74787d), mt = D.mat().ferro.clone(), topo = []; k.dentes.forEach(d => { d.material = mt; d.geometry = d.geometry.clone(); const b = new T.Mesh(d.geometry, std({ color: 0x0d0e10, roughness: .5 })); b.scale.set(.27, 1.05, 1.05); b.position.x = .102; d.add(b); topo.push(b); });
  n.scale.setScalar(e); const N = V3(-.75 * e, yk + .14 * s - e * 2.29, 0);
  const g = new T.Group(); g.position.set(0, 0, -1.55); c.add(g); const linhas = []; const W0 = 2.98; for (let i = -3; i <= 3; i++) { const w = palavra('TITANIC', W0, { cor: i ? '#8e170f' : '#f8f4ec' }); w.position.y = .92 + i * w.alt * 1.12; w.i = i; g.add(w); linhas.push(w); }
  return { cena: c, anima(t) {
    const hit = t >= 3.98, ent = saiF(rampa(t, 1.95, 2.55)), g1 = vaivem(rampa(t, 2.62, 3.42)), mo = suave(rampa(t, 3.3, 3.86)); k.visible = !hit; n.visible = g.visible = hit; pr.material.color.set(hit ? 0xb5241b : 0xdce3e6); pr.material.envMapIntensity = hit ? .3 : .5;
    const [tx, ty] = tremor(t, 3.98, .09, .55);
    if (!hit) {
      const es = lerp(1.46, s, g1); k.scale.setScalar(es); k.position.set(lerp(0, xk, g1), lerp(-.62, yk, g1) - (1 - ent) * 6, lerp(0, 0, g1)); k.rotation.set(0, (1 - g1) * (lerp(-2.6, .32, ent) - .5 * rampa(t, 2.2, 3.2)), g1 * PI / 2);
      k.pend.rotation.set(0, 0, -k.rotation.z + .2 * Math.sin(t * 7) * Math.exp(-(t - 2) * 1.6)); k.pend.position.z = .06 + .1 * g1;
      mt.color.copy(fe).lerp(buff, mo); mt.metalness = 1 - mo; mt.roughness = lerp(.62, .5, mo);
      const comp = lerp(1, .41, mo); k.dentes.forEach((d, i) => { d.scale.set(comp, lerp(1, .56, mo), lerp(1, .62, mo)); d.position.x = .14 + .135 * comp; d.rotation.z = .15 * mo; d.position.y = -.795 + i * .183 + .02 * mo; topo[i].visible = mo > .25; topo[i].scale.set(.27 * rampa(mo, .25, .8) + .01, 1.05, 1.05); });
      c.cam.position.set(0, .1, lerp(10, 9.4, g1)); c.olha.set(0, .1, 0); c.exp = 1;
    } else {
      const q = t - 3.98, p = saiF(rampa(t, 3.98, 4.5)), gi = sai(rampa(t, 4.06, 5.6)); n.position.copy(N); n.rotation.set(0, -1.02 * gi, 0); const es = e * lerp(1, 2.15, gi); n.scale.setScalar(es); n.position.set(-.75 * es * (1 - gi) - .32 * gi, N.y - .34 * gi, .1 * gi);
      linhas.forEach(w => { if (!w.i) { w.scale.setScalar(lerp(1.28, 1, p)); } else { const h = saiF(rampa(t, 4.02 + Math.abs(w.i) * .05, 4.62 + Math.abs(w.i) * .05)); w.position.x = (1 - h) * 3.4 * (w.i % 2 ? 1 : -1); w.material.opacity = h; } });
      c.cam.position.set(tx, .1 + ty, lerp(9.0, 9.4, p) - .35 * gi); c.olha.set(tx * .6, .1 + ty * .6, 0); c.exp = 1 + .9 * Math.exp(-q * 14);
    }
  } };
}

// ---------- Blair e a equipe ----------
const madeiraConves = () => tela(1024, 1024, (x, w, h) => { const r = sorteio(21); for (let i = 0; i < 8; i++) { const v = r(); x.fillStyle = `hsl(${30 + v * 4},${34 + v * 8}%,${62 + v * 7}%)`; x.fillRect(i * 128, 0, 128, h); for (let j = 0; j < 90; j++) { x.strokeStyle = `rgba(92,56,24,${r() * .16})`; x.lineWidth = .6 + r() * 1.8; const a = i * 128 + r() * 128; x.beginPath(); x.moveTo(a, 0); x.bezierCurveTo(a + r() * 10 - 5, h * .3, a + r() * 10 - 5, h * .6, a, h); x.stroke(); } x.fillStyle = '#2a1c12'; x.fillRect(i * 128, 0, 5, h); const y = r() * h; x.fillRect(i * 128, y, 128, 4); x.fillStyle = 'rgba(40,25,12,.7)'; for (const q of [30, 100]) for (const d of [-14, 14]) { x.beginPath(); x.arc(i * 128 + q, y + d, 3.4, 0, 7); x.fill(); } } });
export function blair() {
  const c = new Cena({ fov: 28 }); parede(c, 0xdbe2e5, -3.4); c.abertura = .07; estudio(c, 1, [-4, 8, 7], 4.6);
  const tx = madeiraConves(); tx.wrapS = tx.wrapT = T.RepeatWrapping; tx.repeat.set(.36, .36); const mm = std({ map: tx, roughness: .55, bumpMap: tx, bumpScale: .5, envMapIntensity: .55 });
  const Z = .5, L = .56, s = new T.Shape([[-6, -6], [6, -6], [6, 3.4], [-6, 3.4]].map(a => new T.Vector2(...a))), f = new T.Path([[-L, -Z - L], [-L, -Z + L], [L, -Z + L], [L, -Z - L]].map(a => new T.Vector2(...a))); s.holes.push(f);
  const ch = new T.Mesh(new T.ShapeGeometry(s), mm); ch.rotation.x = -PI / 2; ch.receiveShadow = true; c.add(ch);
  const alc = new T.Group(); alc.position.set(0, 0, Z - L); c.add(alc); const tg = new T.BoxGeometry(L * 2 - .02, .07, L * 2 - .02); { const p = tg.attributes.position, u = tg.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i), -(p.getZ(i) + Z)); } const tp = new T.Mesh(tg, mm); tp.position.set(0, -.036, L); tp.castShadow = tp.receiveShadow = true; alc.add(tp);
  const poco = new T.Mesh(new T.BoxGeometry(L * 2, 5, L * 2), std({ color: 0x0c1118, roughness: .9, side: T.BackSide, envMapIntensity: .1 })); poco.position.set(0, -2.51, Z); c.add(poco); const fio = new T.Mesh(new T.RingGeometry(L * 1.414, L * 1.414 + .05, 4, 1, PI / 4), D.mat().latao); fio.rotation.x = -PI / 2; fio.position.set(0, .004, Z); fio.receiveShadow = true; c.add(fio);
  const b = D.oficial(); c.add(b); const eq = [[-.98, -.15], [.98, -.15], [-1.62, -1.15], [-.56, -1.25], [.56, -1.25], [1.62, -1.15]].map(([x, z], i) => { const o = D.oficial(); o.position.set(x, 0, z); o.x = x; o.z = z; o.i = i; c.add(o); return o; });
  const w = palavra('BLAIR', 2.42, { cor: '#10161d' }), d = palavra('9 ABR 1912', 3.5, { cor: '#10161d' }); w.position.set(0, 2.02, -1.7); d.position.set(0, 2.2, -2.9); c.add(w, d);
  return { cena: c, anima(t) {
    const pu = mola(rampa(t, 5.12, 5.92), 5, 1.7), ab = vaivem(rampa(t, 7.72, 8.55)), q = t - 9.46;
    b.position.set(0, (1 - clamp(pu, 0, 1)) * .8 * (t < 5.36 ? 1 : 0) - (q > 0 ? 9 * q * q : 0), Z); b.rotation.y = lerp(-.55, .12, suave(rampa(t, 5.4, 6.6))) - .12 * ab; b.cab.rotation.set(q > 0 ? -.3 : .05 * Math.sin(t * 2), lerp(0, .35, Math.sin(rampa(t, 6.7, 7.5) * PI)), 0); b.visible = q < 1.1;
    alc.rotation.x = q > -.04 ? 1.65 * (mola(rampa(q, -.04, .75), 5, 2.4)) : 0;
    eq.forEach(o => { const a = 8.05 + o.i * .075, k = rampa(t, a, a + .34); o.visible = k > 0; o.position.y = (1 - entra(k)) * 4.5 * (k < 1 ? 1 : 0) + (k >= 1 ? .07 * Math.abs(Math.sin((t - a - .34) * 13)) * Math.exp(-(t - a - .34) * 7) : 0); const v = suave(rampa(t, 9.78 + o.i * .05, 10.15 + o.i * .05)); o.cab.rotation.y = Math.atan2(-o.x, Z - o.z) * v * .95; o.cab.rotation.x = .3 * v; o.rotation.y = -o.x * .12; });
    const e = saiF(rampa(t, 6.14, 6.6)), so = entra(rampa(t, 7.72, 8.0)); w.position.y = 2.02 - (1 - e) * 1.7 + so * 2.4; w.visible = t > 6.13 && t < 8.02; const da = saiF(rampa(t, 8.12, 8.6)); d.visible = t > 8.12; d.rotation.x = (1 - da) * 1.5; d.material.opacity = clamp(da * 2);
    const me = suave(rampa(t, 10.6, 11.0)), [sx, sy] = tremor(t, 9.55, .05, .35);
    const p0 = [lerp(.75, -.3, suave(rampa(t, 5.1, 7.8))), 1.75, lerp(7.9, 7.4, suave(rampa(t, 5.1, 7.8)))], o0 = [0, 1.42, 0], p1 = [lerp(-.6, .35, rampa(t, 8, 10.6)), 3.5, 11.4], o1 = [0, 1.5, -.4];
    const mi = (a, b, k) => a.map((x, i) => lerp(x, b[i], k)), p = chaves(t, [[10.6, mi(p0, p1, ab)], [10.98, [0, 3.5, Z + .1]], [11.26, [0, -1.6, Z + .02], k => k * k]]), o = chaves(t, [[10.6, mi(o0, o1, ab)], [10.98, [0, -3, Z - .02]], [11.26, [0, -8, Z]]]);
    c.cam.position.set(p[0] + sx, p[1] + sy, p[2]); c.olha.set(...o); c.foco = V3(0, 1, Z); c.abertura = .07 * (1 - me); c.exp = 1 - .85 * entra(rampa(t, 11.0, 11.28));
  } };
}

// ---------- Blair desce do navio com a chave ----------
const costado = (acesas) => { const des = lz => tela(2048, 2048, (x, w, h) => { const r = sorteio(8); x.fillStyle = lz ? '#000' : '#0c1016'; x.fillRect(0, 0, w, h); if (!lz) { for (let j = 0; j < 6; j++) for (let i = -1; i < 5; i++) { const a = i * 460 + (j % 2) * 230, b = j * 342, v = 11 + r() * 8; x.fillStyle = `rgb(${v * 1.5},${v * 2.2 + 6},${v * 3.1 + 14})`; x.fillRect(a, b, 456, 338); x.fillStyle = 'rgba(120,150,190,.16)'; x.fillRect(a, b, 456, 3); x.fillStyle = 'rgba(150,180,215,.3)'; for (let q = 14; q < 456; q += 26) { x.beginPath(); x.arc(a + q, b + 14, 3.4, 0, 7); x.fill(); x.beginPath(); x.arc(a + q, b + 324, 3.4, 0, 7); x.fill(); } } }
      for (let j = 0; j < 3; j++) for (let i = 0; i < 6; i++) { const a = 170 + i * 341, b = 330 + j * 560; if (!lz) { x.fillStyle = '#8a6a34'; x.beginPath(); x.arc(a, b, 62, 0, 7); x.fill(); x.fillStyle = '#1a140c'; x.beginPath(); x.arc(a, b, 48, 0, 7); x.fill(); } else if (r() < .72) { const g = x.createRadialGradient(a, b - 10, 4, a, b, 46); g.addColorStop(0, '#ffe6b0'); g.addColorStop(1, '#c9812c'); x.fillStyle = g; x.beginPath(); x.arc(a, b, 46, 0, 7); x.fill(); } } }); return std({ map: des(false), emissiveMap: des(true), emissive: 0xffffff, emissiveIntensity: 2.0, roughness: .5, metalness: .1, envMapIntensity: 1.1 }); };
export function desce() {
  const c = new Cena({ fundo: '#070d16', env: 'noite', fov: 28 }); c.vin = .6; c.brilho = .4; c.abertura = .06; const p = new T.Mesh(new T.PlaneGeometry(9, 9), costado()); p.position.set(0, 2.1, -2.2); p.rotation.y = .1; p.receiveShadow = true; c.add(p);
  c.luz(0xffd3a0, 3.6, [3, 6, 6], { raio: .7, area: 4.5 }); c.ceu(0x7fa6d8, 1.9, { area: 5, dist: 14 }); c.luz(0x8fbcff, 2.6, [-6, 4, 3], { sombra: false });
  const cais = new T.Mesh(new T.PlaneGeometry(40, 40), std({ color: 0x141b25, roughness: .35, bumpMap: ruido(512, 512, { base: 128, amp: 120, escala: 5, repete: [9, 9] }), bumpScale: 2, envMapIntensity: .8 })); cais.rotation.x = -PI / 2; cais.position.y = -2.35; cais.receiveShadow = true; c.add(cais);
  const A = .36, ra = new T.Group(); ra.position.set(0, -1.15, .1); ra.rotation.z = -A; c.add(ra); const md = std({ color: 0x8a5c34, roughness: .6, envMapIntensity: .6 });
  for (let i = 0; i < 26; i++) { const m = new T.Mesh(new T.BoxGeometry(.24, .07, 1.35), md); m.position.x = -3.4 + i * .262; m.castShadow = m.receiveShadow = true; ra.add(m); } for (const z of [-.68, .68]) { const v = new T.Mesh(new T.BoxGeometry(7, .16, .08), md); v.position.set(0, -.1, z); v.castShadow = true; ra.add(v); }
  for (let i = 0; i < 6; i++) { const m = new T.Mesh(new T.CylinderGeometry(.028, .028, .95, 12), D.mat().latao); m.position.set(-3 + i * 1.2, .47, -.62); m.castShadow = true; ra.add(m); if (i) { const q = new T.CatmullRomCurve3([V3(-3 + (i - 1) * 1.2, .9, -.62), V3(-3 + (i - .5) * 1.2, .72, -.62), V3(-3 + i * 1.2, .9, -.62)]); const r = new T.Mesh(new T.TubeGeometry(q, 20, .022, 8), std({ color: 0xcdbb98, roughness: .9 })); r.castShadow = true; ra.add(r); } }
  const b = D.oficial(), k = D.chave(), G = .95, E = .3; c.add(b); const ps = V3(Math.sin(-G) * .335, .74, Math.cos(-G) * .335); k.scale.setScalar(E); k.position.copy(ps); b.add(k); k.rotation.y = -G; const kp = V3();
  return { cena: c, anima(t) {
    const x = lerp(-1.75, .32, sai(rampa(t, 11.2, 13.7))), an = 1 - rampa(t, 12.9, 13.6), ps = t * 10.5; b.position.set(x * Math.cos(A), -1.11 - x * Math.sin(A) + .05 * Math.abs(Math.sin(ps)) * an, .1); b.rotation.set(0, G, 0); b.rotation.z = -.05 + .05 * Math.sin(ps) * an; b.cab.rotation.x = lerp(.1, .5, suave(rampa(t, 11.4, 12.7)));
    k.rotation.z = .22 * Math.sin(ps * .5) * lerp(.25, 1, an) * (1 - suave(rampa(t, 14.2, 14.9))); k.pend.rotation.z = -k.rotation.z * 1.6 + .1 * Math.sin(t * 5) * (1 - rampa(t, 14.2, 14.9));
    b.updateMatrixWorld(true); k.getWorldPosition(kp); kp.y -= 0; const z = vaivem(rampa(t, 13.45, 14.95)); c.cam.position.set(lerp(lerp(.5, 0, rampa(t, 11, 13.5)), kp.x, z), lerp(lerp(1.9, .35, sai(rampa(t, 11.1, 12.1))), kp.y + .09, z), lerp(9.3, kp.z + E / .155, z)); c.olha.set(lerp(0, kp.x, z), lerp(.35, kp.y + .09, z), lerp(0, kp.z, z)); c.foco = V3(lerp(b.position.x, kp.x, z), kp.y, kp.z); c.abertura = lerp(.06, .035, z); c.exp = .15 + .85 * suave(rampa(t, 11.2, 11.7)); c.vin = lerp(.6, .35, z);
  } };
}

// ---------- armário dos vigias ----------
export function trancaChave() {
  const c = new Cena({ fov: 28 }); parede(c, 0xdde4e7, -3.2); estudio(c, 1, [-4, 7, 8], 5); c.abertura = .06; const a = D.armario(), k = D.chave(); a.position.set(0, -.5, -2.2); c.add(a, k); const lk = V3(.62, -.85, -1.4), q0 = new T.Quaternion(), q1 = new T.Quaternion().setFromEuler(new T.Euler(PI / 2, 0, 0)).multiply(new T.Quaternion().setFromAxisAngle(V3(0, 1, 0), PI / 2)), qg = new T.Quaternion();
  return { cena: c, anima(t) {
    const v = vaivem(rampa(t, 15.08, 15.98)), en = sai(rampa(t, 15.95, 16.2)), gi = suave(rampa(t, 16.3, 16.62)), so = entra(rampa(t, 16.98, 17.32)), E = lerp(1.62 * .97, .72, v);
    k.scale.setScalar(E); k.position.set(lerp(0, lk.x, v), lerp(-.14, lk.y, v), lerp(0, lk.z + .98 * .72 + .55 - .72 * en, v)); qg.setFromAxisAngle(V3(0, 0, 1), -gi * PI / 2); k.quaternion.slerpQuaternions(q0, q1, v).premultiply(qg); k.pend.quaternion.copy(k.quaternion).invert(); k.pend.rotateZ(.25 * Math.sin((t - 15.9) * 11) * Math.exp(-Math.max(0, t - 15.9) * 3) * rampa(t, 15.6, 15.9)); k.pend.position.z = .06; k.pend.position.x = .1 * v;
    const s = tremor(t, 16.62, .02, .25); c.cam.position.set(lerp(0, 2.9, v) + s[0], lerp(.16, .55, v) + so * 7 + s[1], lerp(10, 9.2, v)); c.olha.set(lerp(0, .05, v), lerp(.16, -.1, v) + so * 8, lerp(0, -1.9, v)); c.foco = k.position.clone(); c.foco.y += so * 8; c.exp = 1 + .8 * Math.exp(-(t - 14.95) * 12) * (t >= 14.95 ? 1 : 0);
  } };
}
export async function fotoCesto() {
  const c = new Cena({ fundo: '#e9ecec', fov: 28 }); const f = await D.foto('/fotos/cesto-da-gavea.jpg', 9.2, { luz: false }); f.material.color.setRGB(.86, .89, .9); c.add(f); c.brilho = .12; const P = (u, v) => [(u - .5) * f.larg, (.5 - v) * f.alt]; const a = P(.45, .66), b = P(.7045, .4335);
  const an = new T.Mesh(new T.TorusGeometry(.62, .028, 16, 90), D.mat().ouro); an.position.set(b[0], b[1], .04); c.add(an); c.luz(0xffffff, 2, [-3, 5, 6], { sombra: false });
  return { cena: c, anima(t) { const k = vaivem(rampa(t, 17.18, 18.12)), z = entra(rampa(t, 18.05, 18.5)); c.cam.position.set(lerp(a[0], b[0], k), lerp(a[1] - .45 * (1 - rampa(t, 17.2, 17.5)), b[1], k), lerp(10, 9.2, k) - z * 5); c.olha.set(c.cam.position.x, c.cam.position.y, 0); const e = saiF(rampa(t, 17.85, 18.15)); an.scale.setScalar(lerp(2.2, 1, e)); an.visible = e > 0; } };
}
export function cesto() {
  const c = new Cena({ fov: 30 }); parede(c, 0xd6dfe4, -7); c.luz(0xfff1de, 2.4, [-5, 7, 6], { raio: 1, area: 4 }); c.ceu(0xdbe9f4, 1.3, { area: 4.5, dist: 14 }); c.abertura = .05; const m = D.mat(), g = new T.Group(); c.add(g); g.rotation.z = .02;
  const mz = std({ color: 0xc99a5e, roughness: .5, envMapIntensity: .6, bumpMap: m.fino, bumpScale: .5 }); const ma = new T.Mesh(new T.CylinderGeometry(.24, .34, 16, 48), mz); ma.position.set(0, 0, -.62); ma.castShadow = ma.receiveShadow = true; g.add(ma);
  const es = new T.MeshPhysicalMaterial({ color: 0xeff1ee, roughness: .45, clearcoat: .6, clearcoatRoughness: .2, envMapIntensity: .5, side: T.DoubleSide }), pf = [[.0, -.62], [.86, -.62], [.96, -.56], [1.06, .3], [1.09, .34], [1.05, .37], [.99, .33], [.9, -.5], [0, -.5]]; const ba = new T.Mesh(new T.LatheGeometry(pf.map(p => new T.Vector2(...p)), 96), es); ba.scale.z = .78; ba.castShadow = ba.receiveShadow = true; g.add(ba); for (const y of [-.4, .12]) { const r = new T.Mesh(new T.TorusGeometry(y < 0 ? .985 : 1.046, .022, 12, 96), m.latao); r.rotation.x = PI / 2; r.scale.y = .78; r.position.y = y; r.castShadow = true; g.add(r); }
  const vs = [-.46, .46].map(x => { const o = D.oficial({ quepe: false }); o.scale.setScalar(.92); o.position.set(x, -.52, .06); g.add(o); return o; });
  for (const [a, b] of [[[-.2, 5, -.6], [-4.5, -8, -2]], [[.2, 5, -.6], [4.5, -8, -2]], [[-.2, 5, -.6], [-3.4, -8, -2.4]], [[.2, 5, -.6], [3.4, -8, -2.4]]]) { const r = D.tubo(a, b, .02, std({ color: 0x2a2f36, roughness: .8 })); r.castShadow = true; g.add(r); }
  const si = new T.Mesh(new T.LatheGeometry([[.0, .3], [.06, .3], [.1, .24], [.12, .08], [.2, 0], [.19, -.01], [0, 0]].map(p => new T.Vector2(...p)), 48), m.ouro); si.position.set(0, 1.62, -.02); si.castShadow = true; g.add(si);
  return { cena: c, anima(t) { const w = Math.sin((t - 18.2) * 4.6); vs[0].cab.rotation.y = -.75 * w; vs[1].cab.rotation.y = .8 * Math.sin((t - 18.2) * 4.6 + .5); vs[0].rotation.z = .05 * w; vs[1].rotation.z = -.05 * w; g.rotation.z = .02 + .025 * Math.sin(t * 1.7); si.rotation.z = .2 * Math.sin(t * 6); const sa = entra(rampa(t, 19.45, 19.78)); c.cam.position.set(lerp(-1.4, .7, suave(rampa(t, 18, 19.8))) + sa * 6, -.9, lerp(9.8, 8.5, suave(rampa(t, 18, 19.6)))); c.olha.set(sa * 7, .52, 0); } };
}

// ---------- zarpou SEM binóculo ----------
export async function zarpou() {
  const c = new Cena({ fov: 28 }), pr = parede(c, 0xdbe2e5, -2.4); estudio(c, 1, [-3, 7, 8], 5.5); c.brilho = .3;
  const n = await D.foto('/fotos/navio-recorte.png', 5.2, { luz: false }); n.material.color.setRGB(.93, .95, .97); n.renderOrder = 3; const barco = new T.Group(); barco.add(n); n.position.z = -.5; c.add(barco);
  const ondas = [['#9db1bd', -1.1, -.92, .10], ['#2c4a60', -.1, -1.2, .13], ['#152f45', .35, -1.66, .16], ['#0a1826', .8, -2.16, .18]].map(([co, z, y, a], i) => { const s = new T.Shape(); s.moveTo(-9, -4); for (let x = -9; x <= 9; x += .06) s.lineTo(x, a * (.75 - Math.pow(Math.abs(Math.sin(x * 1.35 + i * 1.7)), .8) * 1.3)); s.lineTo(9, -4); const m = new T.Mesh(new T.ExtrudeGeometry(s, { depth: .05, bevelEnabled: false }), std({ color: co, roughness: .85, envMapIntensity: .4 })); m.position.set(0, y, z); m.y = y; m.i = i; m.castShadow = m.receiveShadow = true; c.add(m); return m; });
  const fu = []; for (let i = 0; i < 120; i++) { const m = new T.Sprite(new T.SpriteMaterial({ map: D.texBrilho(), color: i % 3 ? 0x2b3036 : 0x4b5157, transparent: true, depthWrite: false })); m.renderOrder = 1; m.i = i; c.add(m); fu.push(m); }
  const w = palavra('SEM', 2.62, { cor: '#f8f4ec' }), bi = D.binoculo(); w.position.set(0, .62, -2.2); w.geometry.scale(1.14, 1.14, 1); c.add(w, bi); const BX = [-1.444, -.982, -.416, .26], BY = [.06, .165, .28, .4]; const r = sorteio(4), rr = fu.map(() => [r(), r(), r()]);
  return { cena: c, anima(t) {
    const hit = t >= 21.06; pr.material.color.set(hit ? 0xb5241b : 0xdbe2e5); pr.material.envMapIntensity = hit ? .3 : .5; barco.visible = !hit; ondas.forEach(o => { o.visible = !hit; o.position.x = ((t * (.25 + o.i * .16)) % 2.327) * (o.i % 2 ? -1 : 1); o.position.y = o.y + .035 * Math.sin(t * 2.4 + o.i * 1.6); }); w.visible = bi.visible = hit;
    const x = lerp(-5.6, .35, sai(rampa(t, 19.55, 21.2))) + .15 * (t - 21); barco.position.set(x, -.12 + .03 * Math.sin(t * 2.6), 0); barco.rotation.z = .012 * Math.sin(t * 2.2);
    fu.forEach(m => { const [a, b, d] = rr[m.i], vi = 1.5, id = ((t * .9 + a * vi) % vi), q = m.i % 4; m.visible = !hit; m.position.set(barco.position.x + BX[q] - id * (1.0 + b * .5), barco.position.y + BY[q] + id * (.45 + d * .25), -.75); m.scale.setScalar(.2 + id * .95); m.material.opacity = .3 * clamp(id * 6) * (1 - id / vi) ** 1.4; });
    const [sx, sy] = tremor(t, 21.06, .09, .5), p = saiF(rampa(t, 21.06, 21.5)); w.scale.setScalar(lerp(1.3, 1, p)); const q = t - 22.42, ent = mola(rampa(t, 21.1, 21.9), 5, 1.6); bi.scale.setScalar(.92 * ent + .001); bi.position.set(0, -.62 - (q > 0 ? 7 * q * q : 0), .2); bi.rotation.set(.42 + (q > 0 ? q * 2 : 0), PI - .55 + .5 * suave(rampa(t, 21.1, 22.4)), .12 * Math.sin(t * 3) + (q > 0 ? q * 1.6 : 0));
    const am = 1 - sai(rampa(t, 19.6, 19.95)); c.cam.position.set((hit ? 0 : -am * 5) + sx, .1 + sy, hit ? lerp(9.4, 9.9, p) : 10); c.olha.set((hit ? 0 : -am * 5) + sx * .6, .1 + sy * .6, 0); c.exp = 1 + (hit ? .9 * Math.exp(-(t - 21.06) * 14) : 0);
  } };
}
