import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { tela, ruido, sorteio, clamp, lerp, suave, COR } from './kit.js';

const V2 = (x, y) => new T.Vector2(x, y), V3 = (x, y, z) => new T.Vector3(x, y, z);
const S = o => { o.traverse(m => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; } }); return o; };
const M = (g, m, p, r) => { const x = new T.Mesh(g, m); if (p) x.position.set(...p); if (r) x.rotation.set(...r); return x; };
const torno = (pts, n = 72) => new T.LatheGeometry(pts.map(p => V2(...p)), n);
// perfil suavizado para o torno
const curva = (pts, n = 60) => new T.CatmullRomCurve3(pts.map(p => V3(p[0], p[1], 0)), false, 'centripetal').getPoints(n).map(p => [Math.max(0, p.x), p.y]);
export const tubo = (a, b, r, m, n = 8) => { const A = V3(...a), B = V3(...b), g = new T.CylinderGeometry(r, r, A.distanceTo(B), n), x = new T.Mesh(g, m); x.position.copy(A).add(B).multiplyScalar(.5); x.quaternion.setFromUnitVectors(V3(0, 1, 0), B.sub(A).normalize()); return x; };

// ---------- materiais ----------
let _m; export function mat() {
  if (_m) return _m; const std = o => new T.MeshStandardMaterial(o);
  const rug = ruido(512, 512, { base: 150, amp: 120, escala: 5, riscos: 260, repete: [1.5, 1.5] }), fino = ruido(256, 256, { base: 128, amp: 90, escala: 2, repete: [3, 3] });
  const pano = tela(128, 128, (x, w, h) => { x.fillStyle = '#808080'; x.fillRect(0, 0, w, h); for (let i = -16; i < 32; i++) { x.strokeStyle = '#b8b8b8'; x.lineWidth = 3.4; x.beginPath(); x.moveTo(i * 8, 0); x.lineTo(i * 8 + 128, 128); x.stroke(); x.strokeStyle = '#4a4a4a'; x.lineWidth = 1.6; x.beginPath(); x.moveTo(i * 8 + 4, 0); x.lineTo(i * 8 + 132, 128); x.stroke(); } const r = sorteio(9); for (let i = 0; i < 700; i++) { x.fillStyle = `rgba(${r() > .5 ? '255,255,255' : '0,0,0'},.16)`; x.fillRect(r() * w, r() * h, 1.6, 1.6); } }, { srgb: false, repete: [26, 26] });
  return _m = {
    ferro: std({ color: 0x74787d, metalness: 1, roughness: .62, roughnessMap: rug, bumpMap: rug, bumpScale: .5, envMapIntensity: 1.15 }),
    latao: std({ color: 0xd2a04a, metalness: 1, roughness: .5, roughnessMap: rug, envMapIntensity: 1.1 }),
    ouro: std({ color: 0xe0ad52, metalness: 1, roughness: .28, envMapIntensity: 1.15 }),
    marinho: new T.MeshPhysicalMaterial({ color: 0x0f2036, roughness: .42, clearcoat: .75, clearcoatRoughness: .16, envMapIntensity: .8 }),
    marfim: new T.MeshPhysicalMaterial({ color: 0xe9d9c2, roughness: .45, clearcoat: .5, clearcoatRoughness: .25, envMapIntensity: .55 }),
    branco: std({ color: 0xf0f1ee, roughness: .5, envMapIntensity: .5 }), preto: std({ color: 0x0b0d10, roughness: .35, envMapIntensity: .8 }),
    couro: std({ color: 0x14161a, roughness: .62, bumpMap: fino, bumpScale: 1.2, envMapIntensity: .7 }),
    la: std({ color: 0x16273f, roughness: .96, bumpMap: pano, bumpScale: 2.2, envMapIntensity: .3 }), la2: std({ color: 0x1a2d49, roughness: .95, bumpMap: pano, bumpScale: 2.2, envMapIntensity: .32 }),
    linha: std({ color: 0x3a5174, roughness: .8, envMapIntensity: .3 }), malha: std({ color: 0x24384f, roughness: .9, bumpMap: fino, bumpScale: 2, envMapIntensity: .35 }),
    madeira: std({ color: 0x6b3f22, roughness: .42, bumpMap: fino, bumpScale: .4, envMapIntensity: .7 }),
    vidro: std({ color: 0x0c1822, metalness: .9, roughness: .06, envMapIntensity: 1.6 }), fibra: rug, fino, pano,
  };
}

// ---------- chave de ferro com plaquinha de latão ----------
// eixo Y: argola em cima, 4 dentes embaixo apontando para +X
const _f = {};
export function chave() {
  const m = mat(), g = new T.Group(), k = new T.Group(); g.add(k);
  const arg = new T.TorusGeometry(.37, .062, 28, 96); arg.scale(1.12, .92, .95); k.add(M(arg, m.ferro, [0, .96, 0]));
  k.add(M(torno(curva([[.055, -.86], [.066, -.6], [.066, .2], [.07, .36], [.1, .42], [.115, .46], [.1, .5], [.078, .53], [.12, .57], [.125, .6], [.1, .64], [.07, .67], [.05, .7]], 90), 48), m.ferro));
  k.add(M(torno([...[...Array(17)].map((_, i) => [.0555 * Math.sin(i / 32 * Math.PI), -.9 - .08 * Math.cos(i / 32 * Math.PI)]), [.0555, -.8]], 64), m.ferro));
  const dentes = []; const base = new RoundedBoxGeometry(.12, .66, .085, 4, .018); k.add(M(base, m.ferro, [.1, -.52, 0]));
  for (let i = 0; i < 4; i++) { const alt = .27, d = M(new RoundedBoxGeometry(alt, .098, .08, 4, .016), m.ferro, [.14 + alt / 2, -.795 + i * .183, 0]); k.add(d); dentes.push(d); }
  // argolinha + plaquinha (pivô no ponto em que pendura na argola)
  const pend = new T.Group(); pend.position.set(0, .62, .06); g.add(pend);
  pend.add(M(new T.TorusGeometry(.125, .015, 14, 48), m.ouro, [0, -.02, .02], [.25, Math.PI / 2.15, 0]));
  const plaq = new T.Group(); plaq.position.set(0, -.08, .115); pend.add(plaq);
  const f = new T.Shape(); f.absellipse(0, 0, .43, .29, 0, Math.PI * 2); const furo = new T.Path(); furo.absellipse(0, .225, .032, .032, 0, Math.PI * 2, true); f.holes.push(furo);
  const eg = new T.ExtrudeGeometry(f, { depth: .022, bevelEnabled: true, bevelSize: .012, bevelThickness: .01, bevelSegments: 4, curveSegments: 72 }); eg.translate(0, 0, -.011);
  { const p = eg.attributes.position, u = eg.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getZ(i) >= 0 ? (p.getX(i) + .45) / .9 : (-p.getX(i) + .45) / .9, (p.getY(i) + .31) / .62); }
  const face = (linhas) => { if (_f[linhas[0][0]]) return _f[linhas[0][0]]; const des = (cor, fundo, srgb) => tela(1440, 992, (x, w, h) => {
      x.fillStyle = fundo; x.fillRect(0, 0, w, h);
      if (srgb) { const r = sorteio(5); for (let i = 0; i < 900; i++) { x.strokeStyle = r() > .5 ? `rgba(255,236,190,${r() * .1})` : `rgba(70,40,5,${r() * .12})`; x.lineWidth = 1 + r() * 2; const a = r() * w, b = r() * h; x.beginPath(); x.moveTo(a, b); x.lineTo(a + (r() - .5) * 260, b + (r() - .5) * 60); x.stroke(); } }
      x.strokeStyle = cor; x.lineWidth = 7; x.beginPath(); x.ellipse(w / 2, h / 2, w * .425, h * .41, 0, 0, 7); x.stroke();
      x.fillStyle = cor; x.textAlign = 'center'; x.textBaseline = 'middle';
      linhas.forEach(([s, y, tam]) => { x.font = `600 ${tam}px "Libre Franklin"`; x.letterSpacing = tam * .07 + 'px'; x.fillText(s, w / 2, h * y); });
    }, { srgb }); const o = m.latao.clone(); o.map = des('#3a2508', '#d2a04a', true); o.color.set(0xffffff); o.bumpMap = des('#000', '#fff', false); o.bumpScale = 3; return _f[linhas[0][0]] = o; };
  const frente = face([['R.M.S.', .37, 150], ['TITANIC', .6, 236]]), verso = face([['CROWS NEST', .34, 142], ['TELEPHONE', .54, 168], ['KEY', .74, 130]]);
  // separa frente e verso pela normal
  const ng = eg.index ? eg.toNonIndexed() : eg, nm = ng.attributes.normal, a = [], b = []; for (let i = 0; i < nm.count; i += 3) (ng.attributes.position.getZ(i) + ng.attributes.position.getZ(i + 1) + ng.attributes.position.getZ(i + 2) >= 0 ? a : b).push(i, i + 1, i + 2);
  const peg = ids => { const q = new T.BufferGeometry(); for (const n of ['position', 'normal', 'uv']) { const s = ng.attributes[n], z = s.itemSize, arr = new Float32Array(ids.length * z); ids.forEach((id, j) => { for (let c = 0; c < z; c++) arr[j * z + c] = s.array[id * z + c]; }); q.setAttribute(n, new T.BufferAttribute(arr, z)); } return q; };
  const corpo = new T.Group(); corpo.position.y = -.25; corpo.add(M(peg(a), frente), M(peg(b), verso)); plaq.add(corpo);
  S(g); return Object.assign(g, { k, pend, plaq, dentes });
}

// ---------- bonecos (pinos esmaltados) ----------
export function oficial({ quepe = true, cor } = {}) {
  const m = mat(), g = new T.Group(), azul = cor || m.marinho;
  const perfil = curva([[0, 0], [.33, 0], [.36, .025], [.352, .07], [.3, .13], [.28, .28], [.3, .6], [.328, .86], [.312, 1.04], [.235, 1.17], [.155, 1.235], [.135, 1.3]], 120), raio = y => { for (let i = 1; i < perfil.length; i++) if (perfil[i][1] >= y && perfil[i][1] > .2) { const [r0, y0] = perfil[i - 1], [r1, y1] = perfil[i]; return lerp(r0, r1, clamp((y - y0) / Math.max(1e-5, y1 - y0))); } return .14; };
  // recorte colado na superfície do corpo: pts = [[ângulo, y], ...] em faixas
  const colado = (mt, y0, y1, meia, d) => { const pos = [], idx = [], n = 24, q = 10; for (let j = 0; j <= n; j++) { const y = lerp(y0, y1, j / n), w = meia(j / n) / Math.max(.12, raio(y)); for (let i = 0; i <= q; i++) { const a = (i / q * 2 - 1) * w, r = raio(y) + d; pos.push(Math.sin(a) * r, y, Math.cos(a) * r); } } for (let j = 0; j < n; j++) for (let i = 0; i < q; i++) { const a = j * (q + 1) + i; idx.push(a, a + q + 1, a + 1, a + 1, a + q + 1, a + q + 2); } const b = new T.BufferGeometry(); b.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); b.setIndex(idx); b.computeVertexNormals(); const mm = mt.clone(); mm.side = T.DoubleSide; g.add(M(b, mm)); };
  g.add(M(torno(perfil, 80), azul));
  g.add(M(torno(curva([[.355, .01], [.375, .03], [.352, .052]], 12), 80), m.ouro));
  const cab = new T.Group(); cab.position.y = 1.28; g.add(cab);
  cab.add(M(torno(curva([[0, -.04], [.13, -.03], [.15, .02], [.12, .06]], 24), 60), quepe ? m.branco : m.malha));
  cab.add(M(new T.SphereGeometry(.275, 56, 40), m.marfim, [0, .26, 0]));
  if (quepe) {
    const q = new T.Group(); q.position.set(0, .4, 0); q.rotation.x = -.06; cab.add(q);
    q.add(M(torno([[.262, 0], [.268, .005], [.268, .085], [.262, .09]], 64), m.preto));
    q.add(M(torno(curva([[.262, .088], [.31, .125], [.375, .16], [.38, .185], [.33, .205], [.18, .215], [0, .215]], 50), 72), m.branco));
    const vis = new T.SphereGeometry(.31, 48, 16, 0, Math.PI, 0, Math.PI / 2.1); vis.scale(1, .32, 1.12); const vm = m.preto.clone(); vm.side = T.DoubleSide; vm.roughness = .16; q.add(M(vis, vm, [0, -.055, .035], [.16, 0, 0]));
    q.add(M(new T.TorusGeometry(.272, .012, 10, 60, Math.PI), m.ouro, [0, .018, .002], [Math.PI / 2, 0, 0]));
    q.add(M(new T.SphereGeometry(.036, 20, 14), m.ouro, [0, .09, .272])); const co = new T.TorusGeometry(.052, .012, 8, 28); q.add(M(co, m.ouro, [0, .09, .268]));
    for (let l = -1; l <= 1; l += 2) for (let i = 0; i < 4; i++) { const y = .4 + i * .16, r = raio(y) + .006, an = l * .3; g.add(M(new T.SphereGeometry(.024, 18, 12), m.ouro, [Math.sin(an) * r, y, Math.cos(an) * r])); }
    colado(m.branco, 1.235, .98, k => .085 * (1 - k) + .004, .012); colado(m.preto, 1.235, 1.0, k => k < .12 ? .034 : .018 + .012 * k * (k < .85 ? 1 : (1 - k) * 6.6), .021);
  } else {
    // vigia: gorro e gola de lã
    cab.add(M(torno(curva([[.13, -.05], [.2, -.02], [.21, .04], [.16, .08]], 30), 60), m.malha));
    cab.add(M(torno(curva([[.285, .3], [.297, .33], [.29, .39], [.25, .5], [.15, .575], [0, .59]], 40), 64), m.malha)); cab.add(M(new T.TorusGeometry(.283, .035, 14, 60), m.malha, [0, .33, 0], [Math.PI / 2, 0, 0]));
  }
  S(g); return Object.assign(g, { cab });
}

// ---------- binóculo ----------
export function binoculo() {
  const m = mat(), g = new T.Group();
  for (const l of [-1, 1]) {
    const b = new T.Group(); b.position.x = l * .43; g.add(b);
    b.add(M(torno([[0, -.98], [.37, -.98], [.385, -.96], [.385, -.8], [.37, -.78]], 64), m.latao, null, [Math.PI / 2, 0, 0]));
    b.add(M(torno(curva([[.365, -.8], [.36, -.45], [.3, -.05], [.24, .3], [.225, .5]], 40), 64), m.couro, null, [Math.PI / 2, 0, 0]));
    b.add(M(torno([[.235, .48], [.245, .5], [.245, .56], [.2, .58], [.2, .8], [.25, .83], [.27, .87], [.27, .93], [.21, .95], [.14, .9], [0, .9]], 64), m.latao, null, [Math.PI / 2, 0, 0]));
    b.add(M(new T.SphereGeometry(.7, 40, 20, 0, Math.PI * 2, 0, .54), m.vidro, [0, 0, -.39], [-Math.PI / 2, 0, 0]));
  }
  for (const z of [-.35, .42]) { const h = M(new RoundedBoxGeometry(.52, .1, .12, 4, .04), m.latao, [0, .03, z]); g.add(h); }
  g.add(M(new T.CylinderGeometry(.045, .045, 1, 24), m.latao, [0, .03, .1], [Math.PI / 2, 0, 0])); g.add(M(new T.CylinderGeometry(.13, .13, .16, 40), m.latao, [0, .03, .1], [Math.PI / 2, 0, 0]));
  return S(g);
}

// ---------- telefone de bordo ----------
export function telefone() {
  const m = mat(), g = new T.Group();
  g.add(M(new RoundedBoxGeometry(1.15, 1.7, .16, 5, .06), m.madeira)); g.add(M(new RoundedBoxGeometry(.78, .8, .36, 6, .08), m.latao, [0, -.3, .2]));
  const corneta = torno(curva([[.07, 0], [.075, .16], [.1, .3], [.17, .42], [.31, .5], [.33, .515], [.31, .52], [.16, .44], [.08, .3]], 60), 64); g.add(M(corneta, m.latao, [0, -.22, .36], [Math.PI / 2, 0, 0]));
  g.add(M(new T.CircleGeometry(.09, 32), m.preto, [0, -.22, .62]));
  for (const x of [-.24, .24]) { g.add(M(new T.SphereGeometry(.17, 40, 24, 0, Math.PI * 2, 0, Math.PI / 2), m.latao, [x, .55, .09], [Math.PI / 2, 0, 0])); g.add(M(new T.TorusGeometry(.165, .012, 10, 48), m.ouro, [x, .55, .1])); }
  g.add(M(new RoundedBoxGeometry(.05, .3, .06, 3, .02), m.ouro, [0, .5, .12]));
  // fone lateral com fio
  const f = new T.Group(); f.position.set(.76, -.1, .16); g.add(f); f.add(M(torno(curva([[.05, -.34], [.055, 0], [.06, .26], [.1, .34], [.17, .42], [.18, .47], [.15, .5], [0, .5]], 50), 48), m.preto)); f.add(M(new T.TorusGeometry(.17, .02, 12, 48), m.latao, [0, .45, 0], [Math.PI / 2, 0, 0]));
  g.add(M(new T.TubeGeometry(new T.CatmullRomCurve3([V3(.76, -.45, .16), V3(.78, -.85, .2), V3(.45, -1.08, .22), V3(.14, -.85, .2), V3(.12, -.66, .2)]), 60, .024, 10), m.couro));
  for (const [x, y] of [[-.48, .76], [.48, .76], [-.48, -.76], [.48, -.76]]) g.add(M(new T.SphereGeometry(.035, 16, 10), m.ouro, [x, y, .08]));
  return S(g);
}

// ---------- armário esmaltado ----------
export function armario() {
  const m = mat(), g = new T.Group(), esm = new T.MeshPhysicalMaterial({ color: 0xe8eae6, roughness: .5, clearcoat: .6, clearcoatRoughness: .2, bumpMap: m.fino, bumpScale: .25, envMapIntensity: .5 }), dentro = new T.MeshStandardMaterial({ color: 0x1a2028, roughness: .85, envMapIntensity: .3 });
  const L = 2.7, A = 3.5, P = 1.3, e = .12;
  g.add(M(new RoundedBoxGeometry(L, A, e, 4, .03), dentro, [0, 0, -P / 2])); for (const s of [-1, 1]) { g.add(M(new RoundedBoxGeometry(e, A, P, 4, .04), esm, [s * (L / 2 - e / 2), 0, 0])); g.add(M(new RoundedBoxGeometry(L, e, P, 4, .04), esm, [0, s * (A / 2 - e / 2), 0])); }
  const porta = new T.Group(); porta.position.set(-L / 2 + .02, 0, P / 2 + .05); g.add(porta);
  const pp = new T.Group(); pp.position.x = L / 2 - .02; porta.add(pp); pp.add(M(new RoundedBoxGeometry(L - .04, A - .04, .13, 5, .05), esm)); pp.add(M(new RoundedBoxGeometry(L - .5, A - .5, .06, 4, .03), esm, [0, 0, .06]));
  // placa
  const placaT = (cor, f, srgb) => tela(1024, 256, (x, w, h) => { x.fillStyle = f; x.fillRect(0, 0, w, h); x.fillStyle = cor; x.font = '600 122px "Libre Franklin"'; x.letterSpacing = '10px'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText("CROW'S NEST", w / 2, h / 2 + 6); x.strokeStyle = cor; x.lineWidth = 6; x.strokeRect(22, 22, w - 44, h - 44); }, { srgb });
  const pm = m.latao.clone(); pm.map = placaT('#33210a', '#cf9e4a', true); pm.color.set(0xffffff); pm.bumpMap = placaT('#000', '#fff', false); pm.bumpScale = 2; const pl = new T.Group(); pl.position.set(0, .95, .1); pp.add(pl); pl.add(M(new RoundedBoxGeometry(1.56, .43, .04, 3, .015), m.latao)); pl.add(M(new T.PlaneGeometry(1.5, .375), pm, [0, 0, .0215]));
  for (const x of [-.72, .72]) pl.add(M(new T.SphereGeometry(.02, 12, 8), m.ouro, [x, 0, .025]));
  // fechadura
  const fe = new T.Group(); fe.position.set(.62, -.35, .1); pp.add(fe); fe.add(M(new T.CylinderGeometry(.3, .32, .05, 64), m.latao, null, [Math.PI / 2, 0, 0])); fe.add(M(new T.TorusGeometry(.29, .018, 12, 64), m.ouro, [0, 0, .025]));
  const bur = new T.Shape(); bur.absarc(0, .06, .07, -.9, Math.PI + .9, false); bur.lineTo(-.075, -.15); bur.lineTo(.075, -.15); bur.closePath(); fe.add(M(new T.ShapeGeometry(bur, 24), m.preto, [0, 0, .0262]));
  for (const y of [-1.15, 1.15]) g.add(M(new T.CylinderGeometry(.06, .06, .5, 24), m.latao, [-L / 2 + .02, y, P / 2 + .1]));
  S(g); return Object.assign(g, { porta, fechadura: fe, L, A, P });
}

// ---------- iceberg ----------
export function iceberg(sem = 4, det = 12) {
  let g = new T.IcosahedronGeometry(1, det); const p = g.attributes.position, r = sorteio(sem), pl = [];
  // corta uma esfera por planos aleatórios: gera faces grandes de gelo
  for (let i = 0; i < 46; i++) { const a = r() * 6.283, y = r() * 1.5 - .45, q = Math.sqrt(Math.max(.05, 1 - y * y * .6)); pl.push([V3(Math.cos(a) * q, y, Math.sin(a) * q).normalize(), .56 + r() * .36]); }
  const v = V3(), n3 = (x, y, z) => Math.sin(x * 2.1 + Math.sin(y * 1.7)) * Math.sin(y * 2.3 + Math.sin(z * 1.9)) * Math.sin(z * 2.2 + Math.sin(x * 1.3));
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i); let k = 1.05; for (const [n, d] of pl) { const c = v.dot(n); if (c > .01) k = Math.min(k, d / c); }
    k += .16 * n3(v.x * 2.3 + 1, v.y * 2.3, v.z * 2.3) + .07 * n3(v.x * 6, v.y * 6, v.z * 6 + 2);
    const x = v.x * k, y = v.y * k, z = v.z * k, pico = Math.max(0, y); const af = 1 - .5 * suave(clamp(pico));
    const p1 = Math.max(0, 1 - Math.hypot(x + .12, z * 1.1) / .62), p2 = Math.max(0, 1 - Math.hypot(x - .62, z * 1.2) / .42), p3 = Math.max(0, 1 - Math.hypot(x + .8, z) / .36);
    p.setXYZ(i, x * af * 1.4 + pico * .1, y > 0 ? y * 1.05 + 1.35 * p1 ** 1.15 * clamp(y * 1.6) + .75 * p2 * clamp(y * 2) + .4 * p3 * clamp(y * 2) + .16 * n3(x * 5, y * 5, z * 5 + 1) : y * .55, z * af * 1.05);
  }
  g.computeVertexNormals(); const rug = ruido(512, 512, { base: 140, amp: 130, escala: 7, repete: [3, 3] });
  const cor = []; const q = g.attributes.position, nn = g.attributes.normal; for (let i = 0; i < q.count; i++) { const k = clamp(q.getY(i) / 1.6), s = clamp(nn.getY(i) * .5 + .5); const c = new T.Color('#2f7aa3').lerp(new T.Color('#eef7fb'), clamp(k * .55 + s * .62 - .08)); cor.push(c.r, c.g, c.b); } g.setAttribute('color', new T.Float32BufferAttribute(cor, 3));
  return S(M(g, new T.MeshPhysicalMaterial({ vertexColors: true, roughness: .55, bumpMap: rug, bumpScale: 2.5, clearcoat: .35, clearcoatRoughness: .35, envMapIntensity: .45, flatShading: true })));
}

// ---------- Titanic ----------
// comprimento 26,9 (escala 1:10 m); proa em +X; linha d'água em y=0
export const CH = [6.15, 2.55, -1.05, -4.65];           // posição x das 4 chaminés
export function navio({ noite = false } = {}) {
  const m = mat(), g = new T.Group(), L = 26.9, B = 1.4, r = sorteio(12);
  const cal = 1.05, borda = 1.75;                                     // calado, altura do costado
  const boca = u => { const a = Math.abs(u), ex = u > 0 ? 2.6 : 3.4; return B * Math.pow(Math.max(0, 1 - Math.pow(a, ex)), u > 0 ? .8 : .62); };
  const tosam = u => borda + (u > 0 ? .55 * u ** 3 : .32 * Math.abs(u) ** 2.6);
  const NX = 150, NY = 26, pos = [], uv = [], idx = [];
  for (let lado of [1, -1]) { const b0 = pos.length / 3; for (let i = 0; i <= NX; i++) { const u = -1 + 2 * i / NX, x0 = u * L / 2; for (let j = 0; j <= NY; j++) { const k = j / NY, y = lerp(-cal, tosam(u), k), ab = clamp((y + cal) / .95), fina = u > .55 ? suave((u - .55) / .45) : 0, popa = u < -.72 ? suave((-u - .72) / .28) : 0;
        let b = boca(u) * Math.pow(Math.sin(ab * Math.PI / 2), .42 + fina * .5 + popa * 1.5); if (y > .5 && u > .7) b += .07 * (y - .5) * (1 - u) * 3; let x = x0; if (u > .985) x += (y - .3) * .02; if (popa) x -= popa * .55 * Math.max(0, y) * .6;
        pos.push(x, y, lado * b); uv.push(i / NX, (y + cal) / 3.4); } }
    for (let i = 0; i < NX; i++) for (let j = 0; j < NY; j++) { const a = b0 + i * (NY + 1) + j, b = a + NY + 1; lado > 0 ? idx.push(a, b, b + 1, a, b + 1, a + 1) : idx.push(a, b + 1, b, a, a + 1, b + 1); } }
  const cg = new T.BufferGeometry(); cg.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); cg.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); cg.setIndex(idx); cg.computeVertexNormals();
  const w = 8192, h = 1024, Y = y => h - (y + cal) / 3.4 * h, X = x => (x / L + .5) * w, acesas = [];
  const casco = tela(w, h, x => { x.fillStyle = '#0c0d0f'; x.fillRect(0, 0, w, h); x.fillStyle = '#7d231a'; x.fillRect(0, Y(-.02), w, h); x.fillStyle = '#d8d4c8'; x.fillRect(0, Y(.02), w, 6);
    const topo = u => Y(tosam(u)); for (let i = 0; i < w; i += 2) { const u = i / w * 2 - 1, y = topo(u); x.fillStyle = '#eceae3'; x.fillRect(i, y - 4, 2, h * .098); x.fillStyle = '#c08a34'; x.fillRect(i, y + h * .096, 2, 9); }
    x.globalAlpha = .5; for (let i = 0; i < 90; i++) { x.fillStyle = i % 2 ? '#15171a' : '#070809'; x.fillRect(i * w / 90, Y(1.35), 1.6, Y(0) - Y(1.35)); } for (let y = .25; y < 1.4; y += .22) { x.fillStyle = '#17191d'; x.fillRect(0, Y(y), w, 1.5); } x.globalAlpha = 1;
    for (const [y, pas, x0, x1] of [[.5, .3, -11.4, 11.6], [.82, .27, -11.9, 12.1], [1.14, .25, -12.2, 12.4]]) for (let q = x0; q < x1; q += pas) { if (r() < .12) continue; const cx = X(q), cy = Y(y); x.fillStyle = '#5b4a2a'; x.beginPath(); x.arc(cx, cy, 6.6, 0, 7); x.fill(); x.fillStyle = '#11161c'; x.beginPath(); x.arc(cx, cy, 4.7, 0, 7); x.fill(); if (r() < .66) acesas.push([cx, cy, 5.2]); }
    for (let q = -12; q < 12.6; q += .26) { const u = q / L * 2, cy = topo(u) + h * .05; x.fillStyle = '#1b222a'; x.beginPath(); x.arc(X(q), cy, 5, 0, 7); x.fill(); if (r() < .6) acesas.push([X(q), cy, 5]); }
    x.fillStyle = '#d6b063'; x.font = '600 38px "Libre Franklin"'; x.letterSpacing = '7px'; x.textAlign = 'center'; x.fillText('TITANIC', X(11.45), topo(.86) + h * .147); });
  const luzT = tela(w, h, x => { x.fillStyle = '#000'; x.fillRect(0, 0, w, h); for (const [a, b, q] of acesas) { x.fillStyle = '#ffd28a'; x.beginPath(); x.arc(a, b, q, 0, 7); x.fill(); } });
  const cm = new T.MeshStandardMaterial({ map: casco, roughness: .4, side: T.DoubleSide, envMapIntensity: .75, emissive: noite ? 0xffffff : 0, emissiveMap: noite ? luzT : null, emissiveIntensity: noite ? 5 : 0 }); g.add(M(cg, cm));
  // convés principal
  const cv = new T.Shape(); for (let i = 0; i <= 80; i++) { const u = -1 + 2 * i / 80; cv[i ? 'lineTo' : 'moveTo'](u * L / 2 * .998, boca(u) * .985); } for (let i = 80; i >= 0; i--) { const u = -1 + 2 * i / 80; cv.lineTo(u * L / 2 * .998, -boca(u) * .985); }
  const cvg = new T.ShapeGeometry(cv, 1); cvg.rotateX(-Math.PI / 2); { const p = cvg.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, tosam(p.getX(i) / L * 2) - .1); cvg.computeVertexNormals(); }
  const tabua = tela(1024, 64, (x, w, h) => { x.fillStyle = '#b08d62'; x.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) { x.fillStyle = `rgba(60,35,15,${.15 + r() * .15})`; x.fillRect(0, i * 4, w, 1); } }, { repete: [.12, 1.4] }); g.add(M(cvg, new T.MeshStandardMaterial({ map: tabua, roughness: .8, side: T.DoubleSide, envMapIntensity: .4 })));
  // casarias com janelas
  const jan = (nx, tipo) => { const des = (f, j, lz) => tela(2048, 128, (x, w, h) => { const q = sorteio(nx * 7 + tipo.length); x.fillStyle = f; x.fillRect(0, 0, w, h); const p = w / nx; for (let i = 0; i < nx; i++) { const on = q() < .72; if (lz && !on) continue; x.fillStyle = j; if (tipo === 'aberta') x.fillRect(i * p + p * .07, h * .16, p * .86, h * .56); else x.fillRect(i * p + p * .24, h * .26, p * .52, h * .46); } if (!lz) { x.fillStyle = 'rgba(90,95,100,.35)'; x.fillRect(0, h - 7, w, 7); x.fillRect(0, 0, w, 4); } }); return new T.MeshStandardMaterial({ map: des('#ecebe5', tipo === 'aberta' ? '#2b3036' : '#1c232b', false), roughness: .6, envMapIntensity: .5, emissive: noite ? 0xffffff : 0, emissiveMap: noite ? des('#000', '#ffcf85', true) : null, emissiveIntensity: noite ? 3.4 : 0 }); };
  const teto = new T.MeshStandardMaterial({ color: 0xcdb892, roughness: .85, envMapIntensity: .4 });
  const casa = (x0, x1, y, alt, larg, nx, tipo = 'janela', fr = .5) => { const s = new T.Shape(), l = larg / 2, R = Math.min(l * fr, .6); s.moveTo(x0, -l); s.lineTo(x1 - R, -l); s.quadraticCurveTo(x1, -l, x1, -l + R); s.lineTo(x1, l - R); s.quadraticCurveTo(x1, l, x1 - R, l); s.lineTo(x0, l); s.closePath(); const e = new T.ExtrudeGeometry(s, { depth: alt, bevelEnabled: false, curveSegments: 10 }); e.rotateX(-Math.PI / 2); e.translate(0, y, 0);
    const p = e.attributes.position, u = e.attributes.uv, n = e.attributes.normal; for (let i = 0; i < p.count; i++) if (Math.abs(n.getY(i)) < .5) u.setXY(i, Math.abs(n.getZ(i)) > .5 ? (p.getX(i) - x0) / (x1 - x0) : p.getZ(i) / (x1 - x0) + .5, (p.getY(i) - y) / alt); const o = new T.Mesh(e, [teto, jan(nx, tipo)]); g.add(o); return o; };
  const bs = tosam(0) - .08;
  casa(-8.2, 8.0, bs, .3, 2.72, 92); casa(-7.6, 7.75, bs + .3, .3, 2.72, 74, 'aberta'); casa(-7.1, 7.5, bs + .6, .06, 2.86, 10, 'aberta', .5);
  casa(4.9, 7.2, bs + .66, .3, 1.7, 16); casa(6.35, 7.35, bs + .96, .2, 1.2, 9, 'aberta'); casa(-.4, 3.6, bs + .66, .2, 1.5, 22); casa(-6.4, -2.6, bs + .66, .2, 1.4, 20); casa(-11.6, -9.4, tosam(-.78) - .06, .3, 1.9, 16);
  g.add(M(new RoundedBoxGeometry(.14, .06, 3.05, 2, .02), m.branco, [7.25, bs + .97, 0]));
  // chaminés
  const cha = new T.MeshStandardMaterial({ color: 0xc58a43, roughness: .55, envMapIntensity: .55 }), cp = new T.MeshStandardMaterial({ color: 0x0d0e10, roughness: .5, envMapIntensity: .7, side: T.DoubleSide }); const chams = [];
  for (const x of CH) { const f = new T.Group(); f.position.set(x, bs + .62, 0); f.rotation.z = .15; const a = new T.CylinderGeometry(.4, .4, 1.55, 48, 1, true); a.translate(0, .775, 0); const b = new T.CylinderGeometry(.402, .402, .5, 48, 1, true); b.translate(0, 1.8, 0); f.add(M(a, cha), M(b, cp)); f.add(M(new T.TorusGeometry(.402, .018, 8, 48), cp, [0, 2.05, 0], [Math.PI / 2, 0, 0])); for (const y of [.45, 1.0, 1.54]) f.add(M(new T.TorusGeometry(.403, .008, 6, 48), cha, [0, y, 0], [Math.PI / 2, 0, 0])); f.add(M(new T.CircleGeometry(.39, 32), m.preto, [0, 1.9, 0], [-Math.PI / 2, 0, 0])); const t = tubo([.43, 0, 0], [.43, 2.16, 0], .028, cha); f.add(t); f.scale.set(1.25, 1, .92); g.add(f); chams.push(f); }
  // mastros, cesto da gávea e cabos
  const mad = new T.MeshStandardMaterial({ color: 0xb98a52, roughness: .6 }), cabo = new T.MeshStandardMaterial({ color: 0x23262a, roughness: .8 });
  const px = 8.75, ty = 6.4, incl = -.42; g.add(tubo([px, 1.6, 0], [px + incl, ty, 0], .06, mad, 14)); g.add(tubo([-8.95, 1.6, 0], [-8.95 + incl, ty - .1, 0], .055, mad, 14));
  const cy = 3.85, cx = px + incl * (cy - 1.6) / (ty - 1.6) + .16; const cesto = M(new T.CylinderGeometry(.2, .15, .24, 28, 1, true), new T.MeshStandardMaterial({ color: 0xf0efea, roughness: .6, side: T.DoubleSide }), [cx, cy, 0]); g.add(cesto, M(new T.CircleGeometry(.16, 24), mad, [cx, cy - .1, 0], [-Math.PI / 2, 0, 0]));
  const top = [px + incl * .97, ty - .15, 0]; for (const [q, z] of [[7.6, 1.2], [7.6, -1.2], [8.3, 1.15], [8.3, -1.15], [13.1, 0]]) g.add(tubo(top, [q, tosam(q / L * 2), z], .008, cabo, 5)); for (const [q, z] of [[-9.8, 1.1], [-9.8, -1.1], [-10.4, 1], [-10.4, -1], [-13.1, 0]]) g.add(tubo([-8.95 + incl * .97, ty - .25, 0], [q, tosam(q / L * 2), z], .008, cabo, 5));
  for (const z of [-.25, .25]) g.add(tubo([top[0], top[1], z], [-8.95 + incl * .97, ty - .25, z], .005, cabo, 5));
  // botes, ventiladores, guinchos
  const bo = new T.CapsuleGeometry(.12, .62, 6, 14); bo.rotateZ(Math.PI / 2); bo.scale(1, .8, 1); const bx = [6.3, 5.45, 4.6, 3.75, -3.3, -4.15, -5.0, -5.85]; for (const x of bx) for (const z of [-1.32, 1.32]) { g.add(M(bo, m.branco, [x, bs + .84, z])); for (const d of [-.3, .3]) g.add(tubo([x + d, bs + .66, z * .93], [x + d, bs + 1.02, z], .014, m.branco, 6)); }
  const ve = mergeGeometries([new T.CylinderGeometry(.05, .05, .4, 12).translate(0, .2, 0), new T.SphereGeometry(.09, 14, 10).translate(.02, .42, 0)]); for (const [x, z] of [[4.3, .5], [4.3, -.5], [.8, .55], [.8, -.55], [-2.6, .5], [-2.6, -.5], [-6, .45], [-6, -.45], [10, .4], [10, -.4], [9.4, .5], [-10.9, .5]]) g.add(M(ve, m.branco, [x, x > 9 ? tosam(x / L * 2) - .05 : x < -9 ? tosam(x / L * 2) + .2 : bs + .84, z]));
  for (const z of [-1, 1]) for (let i = 0; i < 46; i++) { const u0 = .56 + i * .0094, u1 = u0 + .0094; for (const dy of [.09, .17]) { const a = [u0 * L / 2, tosam(u0) + dy, z * boca(u0) * .97], b = [u1 * L / 2, tosam(u1) + dy, z * boca(u1) * .97]; if (u1 < .995) g.add(tubo(a, b, .006, m.branco, 4)); } }
  S(g); for (const o of g.children) if (o.geometry?.type === 'CylinderGeometry' && o.geometry.parameters.radiusTop < .01) o.castShadow = false;
  return Object.assign(g, { chams, cesto: V3(cx, cy, 0), proa: V3(L / 2, 0, 0), L, tosam, boca });
}

// ---------- bolso de casaco ----------
export function bolso() {
  const m = mat(), g = new T.Group(); const on = (x, y) => .05 * Math.sin(x * 1.1 + y * .5) + .035 * Math.sin(y * 1.9 - x * .6 + 1) + .02 * Math.sin(x * 3.1 + y * 2.2);
  const fg = new T.PlaneGeometry(12, 14, 160, 160); { const p = fg.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, on(p.getX(i), p.getY(i)) - .1); fg.computeVertexNormals(); } g.add(M(fg, m.la));
  // aba do casaco (abertura frontal)
  const LW = 2.7, AH = 2.9, NX = 70, NY = 70, pos = [], uv = [], idx = [], bo = (x, y) => { const u = clamp(1 - Math.abs(x) / (LW / 2)), v = clamp((y + AH / 2) / AH); const canto = 1; return .05 + .2 * Math.pow(Math.sin(Math.min(1, u * 1.9) * Math.PI / 2), .8) * Math.pow(Math.sin(Math.min(1, v * 1.6) * Math.PI / 2), .8) * canto + .06 * v * Math.cos(x * 1.1) + .012 * Math.sin(x * 4 + y * 2); };
  const forma = (i, j) => { let x = (i / NX - .5) * LW, y = (j / NY - .5) * AH; const rr = .42, cx = LW / 2 - rr, cyy = -AH / 2 + rr; if (Math.abs(x) > cx && y < cyy) { const dx = Math.abs(x) - cx, dy = cyy - y, d = Math.max(dx, dy), l = Math.hypot(dx, dy); if (l > 0) { x = Math.sign(x) * (cx + dx / l * d); y = cyy - dy / l * d; } } return [x, y + .05 * (x / LW) ** 2 * (j / NY)]; };
  for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) { const [x, y] = forma(i, j); pos.push(x, y, bo(x, y) + on(x, y) * .5); uv.push(x / 12 + .5, y / 14 + .53); } for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) { const a = j * (NX + 1) + i; idx.push(a, a + 1, a + NX + 2, a, a + NX + 2, a + NX + 1); }
  const pg = new T.BufferGeometry(); pg.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); pg.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); pg.setIndex(idx); pg.computeVertexNormals(); const pm = m.la2.clone(); pm.side = T.DoubleSide; g.add(M(pg, pm));
  // debrum da boca do bolso e lados
  const borda = [], pt = (i, j, d = 0) => { const [x, y] = forma(i, j); return V3(x, y, bo(x, y) + on(x, y) * .5 + d); }; for (let i = 0; i <= NX; i += 2) borda.push(pt(i, NY, 0)); g.add(M(new T.TubeGeometry(new T.CatmullRomCurve3(borda), 120, .042, 12), m.la2));
  const lat = []; for (let j = NY; j >= 0; j -= 2) lat.push(pt(0, j, -.02)); for (let i = 2; i <= NX; i += 2) lat.push(pt(i, 0, -.02)); for (let j = 2; j <= NY; j += 2) lat.push(pt(NX, j, -.02)); g.add(M(new T.TubeGeometry(new T.CatmullRomCurve3(lat), 320, .05, 10), m.la2));
  // pespontos
  const ponto = new T.CapsuleGeometry(.0085, .06, 4, 8), pts = []; const caminho = (ls) => { const c = new T.CatmullRomCurve3(ls), n = Math.floor(c.getLength() / .115); for (let i = 0; i < n; i++) pts.push([c.getPointAt((i + .5) / n), c.getTangentAt((i + .5) / n)]); };
  { const a = []; for (let i = 4; i <= NX - 4; i += 3) a.push(pt(i, NY - 4, .012)); caminho(a); } { const a = [], q = 4; for (let j = NY - 4; j >= q; j -= 3) a.push(pt(q, j, .012)); for (let i = q + 2; i <= NX - q; i += 3) a.push(pt(i, q, .012)); for (let j = q + 2; j <= NY - 4; j += 3) a.push(pt(NX - q, j, .012)); caminho(a); }
  const im = new T.InstancedMesh(ponto, m.linha, pts.length), o = new T.Object3D(); pts.forEach(([p, t], i) => { o.position.copy(p); o.quaternion.setFromUnitVectors(V3(0, 1, 0), t); o.updateMatrix(); im.setMatrixAt(i, o.matrix); }); g.add(im);
  // botões
  const bot = () => { const b = new T.Group(); b.add(M(torno(curva([[0, .1], [.1, .098], [.19, .075], [.235, .035], [.25, .03], [.262, .04], [.27, .02], [.26, 0], [0, 0]], 60), 64), m.ouro, null, [Math.PI / 2, 0, 0])); const a = new T.Group(); a.position.z = .1; const f = .013; a.add(tubo([0, -.09, -.01], [0, .08, -.004], f, m.ouro), tubo([-.045, .05, -.004], [.045, .05, -.004], f, m.ouro), M(new T.TorusGeometry(.022, .009, 8, 24), m.ouro, [0, .1, -.008]), M(new T.TorusGeometry(.075, f, 8, 32, Math.PI), m.ouro, [0, -.02, -.012], [0, 0, Math.PI])); b.add(a); return b; };
  for (const [x, y] of [[-2.15, 2.5], [-2.15, .2], [-2.15, -2.1]]) { const b = bot(); b.position.set(x, y, on(x, y) - .08); g.add(b); }
  S(g); return Object.assign(g, { topo: AH / 2, alt: AH });
}

// ---------- leilão ----------
export function martelo() { const m = mat(), g = new T.Group(); g.add(M(torno(curva([[0, -.5], [.24, -.5], [.27, -.46], [.27, -.38], [.21, -.34], [.2, -.2], [.23, -.06], [.23, .06], [.2, .2], [.21, .34], [.27, .38], [.27, .46], [.24, .5], [0, .5]], 100), 64), m.madeira)); g.add(M(torno([[.236, -.05], [.242, -.04], [.242, .04], [.236, .05]], 64), m.ouro)); g.add(M(torno(curva([[.05, .1], [.055, .5], [.075, 1.1], [.09, 1.5], [.07, 1.75], [0, 1.8]], 60), 40), m.madeira, null, [0, 0, -Math.PI / 2])); return S(g); }
export function pedestal() { const m = mat(), g = new T.Group(), ma = new T.MeshPhysicalMaterial({ color: 0x15181d, roughness: .3, clearcoat: .8, clearcoatRoughness: .1, envMapIntensity: .9 }); g.add(M(torno([[0, 0], [1.05, 0], [1.08, -.03], [1.08, -.14], [1.02, -.18], [.98, -.24], [.98, -4], [0, -4]], 96), ma)); g.add(M(torno([[1.083, -.06], [1.09, -.07], [1.09, -.1], [1.083, -.11]], 96), m.ouro)); return S(g); }

// ---------- plano com texto gigante (fica atrás dos objetos) ----------
export function letreiro(s, { alt = 3, cor = '#f3f1ec', esp = 0, peso = '400', fonte = 'League Gothic' } = {}) {
  const c = document.createElement('canvas'), x = c.getContext('2d'), px = 620; x.font = `${peso} ${px}px "${fonte}"`; x.letterSpacing = esp + 'px'; const me = x.measureText(s), w = Math.ceil(me.width) + 60, h = Math.ceil(me.actualBoundingBoxAscent + me.actualBoundingBoxDescent) + 40; c.width = w; c.height = h; x.font = `${peso} ${px}px "${fonte}"`; x.letterSpacing = esp + 'px'; x.fillStyle = '#fff'; x.fillText(s, 30, me.actualBoundingBoxAscent + 20);
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; const me2 = new T.Mesh(new T.PlaneGeometry(alt * w / h, alt), new T.MeshBasicMaterial({ map: t, transparent: true, color: cor, depthWrite: false })); me2.larg = alt * w / h; return me2;
}
// foto recortada em papel
export async function foto(url, larg, { luz = true, claro = 1 } = {}) { const t = await new T.TextureLoader().loadAsync(url); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; const a = t.image.height / t.image.width, png = url.endsWith('png'); const mt = luz ? new T.MeshStandardMaterial({ map: t, roughness: .75, envMapIntensity: .35, transparent: png, alphaTest: png ? .02 : 0, side: T.DoubleSide }) : new T.MeshBasicMaterial({ map: t, transparent: png, side: T.DoubleSide }); mt.color.multiplyScalar(claro); const x = new T.Mesh(new T.PlaneGeometry(larg, larg * a), mt); x.alt = larg * a; x.larg = larg; if (luz) { x.castShadow = !png; x.receiveShadow = true; } return x; }
// brilho suave (luzes, fumaça)
let _b; export const texBrilho = () => _b ??= tela(256, 256, (x) => { const g = x.createRadialGradient(128, 128, 0, 128, 128, 128); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.25, 'rgba(255,255,255,.55)'); g.addColorStop(.6, 'rgba(255,255,255,.12)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); });
