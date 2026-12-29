// folha de teste dos modelos
import * as T from 'three'; import * as K from './kit.js'; import * as D from './modelos.js';
export async function vitrine(nome) {
  const noite = nome.includes('noite'), c = new K.Cena({ fundo: noite ? K.COR.noite : K.COR.gelo, env: noite ? 'noite' : 'estudio', fov: 26 }); c.cam.position.set(1.2, 1.2, 11);
  const chao = y => { const f = new T.Mesh(new T.PlaneGeometry(80, 80), new T.MeshStandardMaterial({ color: noite ? 0x0a1018 : 0xdfe5e8, roughness: noite ? .25 : .9, envMapIntensity: noite ? 1 : .55 })); f.rotation.x = -Math.PI / 2; f.position.y = y; f.receiveShadow = true; c.add(f); };
  c.luz(noite ? 0x9cc4ff : 0xfff4e6, noite ? 1.2 : 2.2, [4, 7, 6], { raio: 1.4, area: 8 }); c.ceu(0xe8f0f6, noite ? .3 : 1.5, { area: 8 });
  if (nome === 'chave') { const k = D.chave(); k.scale.setScalar(1.7); k.rotation.y = -.35; k.pend.rotation.z = .12; c.add(k); const p = new T.Mesh(new T.PlaneGeometry(40, 40), new T.MeshStandardMaterial({ color: 0xdfe5e8, roughness: .9, envMapIntensity: .55 })); p.position.z = -1.2; p.receiveShadow = true; c.add(p); }
  if (nome === 'bonecos') { const a = D.oficial(), b = D.oficial({ quepe: false }); a.position.x = -.6; b.position.x = .6; b.rotation.y = -.4; c.add(a, b); chao(0); c.cam.position.set(0, 1.6, 7.5); c.olha.set(0, .95, 0); }
  if (nome.startsWith('navio')) { const n = D.navio({ noite }); c.add(n); if (!noite) chao(-1.05); c.cam.position.set(26, 5, 28); c.olha.set(0, 1.5, 0); c.cam.fov = 40; c.luzes.forEach(o => { const s = o.l.shadow.camera; s.left = s.bottom = -16; s.right = s.top = 16; }); c.luzes[0].base.set(10, 18, 16); c.luzes[1].ceu = 40; c.cam.position.set(18, 5, 34); }
  if (nome === 'bino') { const b = D.binoculo(); b.rotation.set(.5, 2.5, 0); b.scale.setScalar(1.3); c.add(b); chao(-1.6); }
  if (nome === 'fone') { const b = D.telefone(); b.rotation.set(0, -.4, 0); b.scale.setScalar(1.3); c.add(b); chao(-1.8); }
  if (nome === 'armario') { const b = D.armario(); b.porta.rotation.y = -1.5; const f = D.telefone(); f.scale.setScalar(.95); f.position.z = -.4; b.add(f); c.add(b); b.rotation.y = -.2; chao(-1.76); }
  if (nome.startsWith('ice')) { const b = D.iceberg(+nome.slice(3) || 4); b.scale.setScalar(1.7); c.add(b); chao(0); c.cam.position.set(0, 1.4, 11); c.olha.set(0, 1, 0); }
  if (nome === 'bolso') { const b = D.bolso(), k = D.chave(); k.position.set(.1, 1.15, .14); k.rotation.z = -.16; k.scale.setScalar(1.05); k.pend.rotation.set(.1, 0, .16); b.add(k); c.add(b); c.cam.position.set(.4, .6, 11); c.olha.set(0, .4, 0); c.luzes[0].base.set(-6, 7, 6); }
  if (nome === 'leilao') { const p = D.pedestal(), g = D.martelo(); g.position.set(0, 1.6, 0); c.add(p, g); c.olha.set(0, .4, 0); }
  return { camadas: () => [{ cena: c }] };
}
