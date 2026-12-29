// Motor: render por acumulação (várias passadas por quadro somadas em luz linear).
// Cada passada desloca câmera, lente, luz e tempo, o que gera antisserrilhado,
// foco de câmera, sombra suave, oclusão e desfoque de movimento de verdade.
import * as T from 'three';
export const W = 1080, H = 1920, FPS = 30;
export const COR = { gelo: '#dfe5e8', tinta: '#10161d', noite: '#050a12', mar: '#0a1a2b', vermelho: '#b5241b', latao: '#c79a4b' };

// ---------- matemática ----------
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const rampa = (t, a, b) => clamp((t - a) / (b - a));
export const suave = k => k * k * (3 - 2 * k);
export const sai = k => 1 - Math.pow(1 - k, 3);            // começa rápido
export const saiF = k => 1 - Math.pow(1 - k, 5);
export const entra = k => k * k * k;                        // termina rápido
export const vaivem = k => k < .5 ? 16 * k ** 5 : 1 - Math.pow(-2 * k + 2, 5) / 2;
export const mola = (k, z = 5.5, f = 2.1) => k <= 0 ? 0 : 1 - Math.exp(-z * k) * Math.cos(f * Math.PI * k);
export const anda = (t, a, b, f = suave) => f(rampa(t, a, b));
// quadros-chave: [[t, v], [t, v, ease], ...]; v número ou vetor
export function chaves(t, ks) {
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (t < ks[i][0]) {
    const k = (ks[i][2] || suave)((t - ks[i - 1][0]) / (ks[i][0] - ks[i - 1][0])), a = ks[i - 1][1], b = ks[i][1];
    return Array.isArray(a) ? a.map((x, j) => lerp(x, b[j], k)) : lerp(a, b, k);
  }
  return ks[ks.length - 1][1];
}
export function sorteio(s = 1) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
export const hash = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };

// ---------- texturas ----------
export function tela(w, h, fn, { srgb = true, repete } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h);
  const t = new T.CanvasTexture(c); t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.anisotropy = 8;
  if (repete) { t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(...repete); }
  return t;
}
export function ruido(w, h, { base = 128, amp = 60, escala = 1, semente = 3, repete, riscos = 0 } = {}) {
  return tela(w, h, (x) => {
    const r = sorteio(semente), id = x.createImageData(w, h);
    for (let i = 0; i < w * h; i++) { const v = base + (r() - .5) * amp; id.data.set([v, v, v, 255], i * 4); }
    if (escala === 1) x.putImageData(id, 0, 0); else {
      const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').putImageData(id, 0, 0);
      x.imageSmoothingQuality = 'high'; x.drawImage(c, 0, 0, w / escala, h / escala, 0, 0, w, h);
      x.globalAlpha = .4; x.drawImage(c, 0, 0, w * 3 / escala, h * 3 / escala, 0, 0, w, h); x.globalAlpha = 1;
    }
    for (let i = 0; i < riscos; i++) { x.strokeStyle = `rgba(${r() > .5 ? 255 : 0},${r() > .5 ? 255 : 0},0,${r() * .12})`; x.strokeStyle = r() > .5 ? `rgba(255,255,255,${r() * .16})` : `rgba(0,0,0,${r() * .16})`; x.lineWidth = r() * 1.6; x.beginPath(); const a = r() * w, b = r() * h, an = r() * 6.28, l = r() * w * .18; x.moveTo(a, b); x.lineTo(a + Math.cos(an) * l, b + Math.sin(an) * l); x.stroke(); }
  }, { srgb: false, repete });
}

// ---------- palco ----------
export let R, ambiente = {}, esc = 1;
let alvo, soma, quad, camQ, cenaQ, matSoma, matFim, borra1, borra2, matBorra;
const VS = `varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`;

export async function inicia(canvas, escala = 1) {
  esc = escala;
  R = new T.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  R.setPixelRatio(1); R.setSize(W * escala, H * escala, false);
  R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.localClippingEnabled = true; R.toneMapping = T.NoToneMapping;
  const op = { type: T.HalfFloatType, depthBuffer: true, samples: 0 };
  alvo = new T.WebGLRenderTarget(W * escala, H * escala, op);
  soma = new T.WebGLRenderTarget(W * escala, H * escala, { type: T.FloatType, depthBuffer: false });
  borra1 = new T.WebGLRenderTarget(W * escala / 6, H * escala / 6, { type: T.HalfFloatType, depthBuffer: false });
  borra2 = borra1.clone();
  camQ = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); cenaQ = new T.Scene(); quad = new T.Mesh(new T.PlaneGeometry(2, 2)); quad.frustumCulled = false; cenaQ.add(quad);
  matSoma = new T.ShaderMaterial({
    uniforms: { m: { value: alvo.texture }, p: { value: 1 }, iris: { value: new T.Vector4(.5, .5, 0, 0) } },
    vertexShader: VS, depthTest: false, depthWrite: false, transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendEquation: T.AddEquation,
    // iris: xy = centro, z = raio, w: 0 sem máscara, 1 dentro, -1 fora
    fragmentShader: `uniform sampler2D m;uniform float p;uniform vec4 iris;varying vec2 v;void main(){vec4 c=texture2D(m,v);float k=1.;
      if(iris.w!=0.){float d=length((v-iris.xy)*vec2(1.,${(H / W).toFixed(5)}));float a=1.-smoothstep(iris.z-.0012,iris.z+.0012,d);k=iris.w>0.?a:1.-a;
      if(iris.w>0.){float an=smoothstep(iris.z-.022,iris.z-.016,d)*a;c.rgb=mix(c.rgb,vec3(.42,.29,.12)*(1.2+1.4*pow(abs(sin(atan(v.y-iris.y,v.x-iris.x)*1.5+.6)),6.)),an);}}
      gl_FragColor=vec4(min(c.rgb,vec3(6.))*p*k,1.);}` });
  matBorra = new T.ShaderMaterial({
    uniforms: { m: { value: null }, d: { value: new T.Vector2() }, corte: { value: 0 } }, vertexShader: VS, depthTest: false, depthWrite: false,
    fragmentShader: `uniform sampler2D m;uniform vec2 d;uniform float corte;varying vec2 v;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-16;i<=16;i++){float g=exp(-float(i*i)/90.);vec3 c=texture2D(m,v+d*float(i)).rgb;if(corte>0.)c=max(c-corte,0.);s+=c*g;w+=g;}gl_FragColor=vec4(s/w,1.);}` });
  matFim = new T.ShaderMaterial({
    uniforms: { m: { value: soma.texture }, b: { value: borra1.texture }, brilho: { value: .5 }, vin: { value: .3 }, gr: { value: .02 }, s: { value: 0 }, exp: { value: 1 }, preto: { value: 0 } }, vertexShader: VS, depthTest: false, depthWrite: false,
    fragmentShader: `uniform sampler2D m,b;uniform float brilho,vin,gr,s,exp,preto;varying vec2 v;
      vec3 neutro(vec3 c){const float S=.8-.04,D=.15;float x=min(c.r,min(c.g,c.b));float o=x<.08?x-6.25*x*x:.04;c-=o;float p=max(c.r,max(c.g,c.b));if(p<S)return c;float d=1.-S;float n=1.-d*d/(p+d-S);c*=n/p;float g=1.-1./(D*(p-n)+1.);return mix(c,vec3(n),g);}
      float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
      void main(){vec2 q=v-.5;float r2=dot(q*vec2(.8,1.),q*vec2(.8,1.));vec2 ca=q*r2*.004;
      vec3 c=vec3(texture2D(m,v+ca).r,texture2D(m,v).g,texture2D(m,v-ca).b);c+=texture2D(b,v).rgb*brilho;c*=exp*(1.-vin*r2*1.9);c=neutro(max(c,0.));
      c=mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c));
      c=mix(c,c*c*(3.-2.*c),.12);float l=dot(c,vec3(.3,.6,.1));c+=(h(gl_FragCoord.xy+s*vec2(17.,59.))-.5)*gr*(1.2-l*.6);gl_FragColor=vec4(c*(1.-preto),1.);}` });
  const pm = new T.PMREMGenerator(R);
  const caixa = (s, cor, i, pos, tam, olha = [0, 0, 0]) => { const m = new T.Mesh(new T.PlaneGeometry(...tam), new T.MeshBasicMaterial({ color: new T.Color(cor).multiplyScalar(i), side: T.DoubleSide })); m.position.set(...pos); m.lookAt(...olha); s.add(m); };
  const fundoEsf = (s, cima, baixo) => { const g = new T.SphereGeometry(30, 32, 24), p = g.attributes.position, c = []; for (let i = 0; i < p.count; i++) { const k = clamp(p.getY(i) / 60 + .5), a = new T.Color(baixo).lerp(new T.Color(cima), suave(k)); c.push(a.r, a.g, a.b); } g.setAttribute('color', new T.Float32BufferAttribute(c, 3)); s.add(new T.Mesh(g, new T.MeshBasicMaterial({ vertexColors: true, side: T.BackSide }))); };
  { const s = new T.Scene(); fundoEsf(s, '#c5ced4', '#7d868c'); caixa(s, '#ffffff', 7, [6, 7, 6], [5, 7]); caixa(s, '#eaf3ff', 4, [-9, 3, 3], [2.2, 12]); caixa(s, '#fff3e0', 2.5, [0, 11, -3], [12, 3]); caixa(s, '#05070a', 1, [-5, 1, 8], [2.2, 14]); caixa(s, '#05070a', 1, [9, 0, 1], [2.5, 14]); caixa(s, '#0a0d12', 1, [2, -2, 11], [3, 5]); caixa(s, '#05070a', 1, [-3, -9, 2], [14, 5]); ambiente.estudio = pm.fromScene(s, .02).texture; }
  { const s = new T.Scene(); fundoEsf(s, '#0b1a2c', '#010306'); caixa(s, '#9cc4ff', 9, [-9, 5, -3], [1.4, 12]); caixa(s, '#5f8fd0', 5, [9, 6, -5], [1, 12]); caixa(s, '#ffb765', 7, [6, 2, 8], [1.6, 3]); caixa(s, '#cfe2ff', 2.2, [0, 12, 2], [7, 2]); ambiente.noite = pm.fromScene(s, .015).texture; }
  { const s = new T.Scene(); fundoEsf(s, '#16100a', '#020101'); caixa(s, '#ffdca8', 14, [2, 10, 3], [4, 4]); caixa(s, '#ffb35e', 6, [-8, 3, 4], [1, 9]); caixa(s, '#fff1da', 4, [8, 3, 5], [.9, 8]); ambiente.quente = pm.fromScene(s, .015).texture; }
  await fontes();
}
async function fontes() {
  const B = '/node_modules/@fontsource/', f = [['League Gothic', 400, 'league-gothic/files/league-gothic-latin-400-normal.woff2'], ['Libre Franklin', 500, 'libre-franklin/files/libre-franklin-latin-500-normal.woff2'], ['Libre Franklin', 600, 'libre-franklin/files/libre-franklin-latin-600-normal.woff2'], ['Libre Franklin', 700, 'libre-franklin/files/libre-franklin-latin-700-normal.woff2']];
  await Promise.all(f.map(async ([n, w, u]) => { const x = new FontFace(n, `url(${B + u})`, { weight: String(w) }); await x.load(); document.fonts.add(x); }));
}

// ---------- câmera e luz por passada ----------
const G1 = .7548776662466927, G2 = .5698402909980532;
const disco = (i, r) => { const a = ((i + .5) * G1) % 1, b = ((i + .5) * G2) % 1, q = Math.sqrt(a), th = b * Math.PI * 2; return [Math.cos(th) * q * r, Math.sin(th) * q * r]; };
export class Cena {
  constructor({ fundo = COR.gelo, env = 'estudio', fov = 28, envI = 1 } = {}) {
    this.s = new T.Scene(); this.s.background = new T.Color(fundo); this.s.environment = ambiente[env]; this.s.environmentIntensity = envI;
    this.cam = new T.PerspectiveCamera(fov, W / H, .05, 400); this.cam.position.set(0, 0, 10); this.olha = new T.Vector3(); this.giro = 0;
    this.foco = null; this.abertura = 0; this.luzes = []; this.brilho = .35; this.vin = .3; this.exp = 1; this.amostras = 0;
  }
  add(...o) { this.s.add(...o); return o[0]; }
  // luz com sombra suave; raio = tamanho da fonte
  luz(cor, i, pos, { raio = .6, area = 6, alvo = [0, 0, 0], sombra = true, mapa = 2048, longe = 60, bias = -.0006 } = {}) {
    const l = new T.DirectionalLight(cor, i); l.position.set(...pos); l.target.position.set(...alvo); this.s.add(l, l.target);
    if (sombra) { l.castShadow = true; l.shadow.mapSize.set(mapa, mapa); const c = l.shadow.camera; c.left = -area; c.right = area; c.top = area; c.bottom = -area; c.near = .1; c.far = longe; l.shadow.bias = bias; l.shadow.normalBias = .012; l.shadow.radius = 3; }
    const o = { l, base: new T.Vector3(...pos), alvo: new T.Vector3(...alvo), raio }; this.luzes.push(o); return o;
  }
  // luz do "céu": muda de direção a cada passada e vira oclusão ambiente
  ceu(cor, i, { area = 6, dist = 20, alvo = [0, 0, 0] } = {}) { const o = this.luz(cor, i, [0, dist, 0], { raio: 0, area, alvo, mapa: 1024, bias: -.002 }); o.ceu = dist; return o; }
}
const v1 = new T.Vector3(), v2 = new T.Vector3(), v3 = new T.Vector3();
function passada(c, i, n, alvoRT) {
  const cam = c.cam; cam.up.set(Math.sin(c.giro), Math.cos(c.giro), 0); cam.lookAt(c.olha); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const p0 = cam.position.clone(), e = cam.projectionMatrix.elements, [jx, jy] = [((i + .5) * G1) % 1 - .5, ((i + .5) * G2) % 1 - .5];
  if (n > 1) { e[8] += jx * 2 / (W * esc); e[9] += jy * 2 / (H * esc); }
  if (c.abertura > 0 && n > 1) {
    const [dx, dy] = disco(i, c.abertura), F = c.foco ? v1.copy(c.foco).sub(p0).dot(cam.getWorldDirection(v2)) : p0.distanceTo(c.olha);
    v1.setFromMatrixColumn(cam.matrixWorld, 0); v2.setFromMatrixColumn(cam.matrixWorld, 1); cam.position.addScaledVector(v1, dx).addScaledVector(v2, dy); cam.updateMatrixWorld();
    e[8] -= dx * e[0] / F; e[9] -= dy * e[5] / F;
  }
  cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
  for (const o of c.luzes) {
    if (o.ceu) { const [a, b] = disco(i, .92); const y = Math.sqrt(Math.max(.12, 1 - a * a - b * b)); o.l.position.set(a, y, b * .8 + .25).multiplyScalar(o.ceu).add(o.alvo); }
    else { const [a, b] = disco(i, o.raio); v3.copy(o.alvo).sub(o.base).normalize(); v1.set(0, 1, 0).cross(v3).normalize(); if (v1.lengthSq() < .1) v1.set(1, 0, 0); v2.copy(v3).cross(v1); o.l.position.copy(o.base).addScaledVector(v1, a).addScaledVector(v2, b); }
    o.l.target.position.copy(o.alvo);
  }
  c.antes && c.antes(i, n);
  R.setRenderTarget(alvoRT); R.render(c.s, cam); cam.position.copy(p0);
}
const passaQuad = (mat, rt) => { quad.material = mat; R.setRenderTarget(rt); R.render(cenaQ, camQ); };

// camadas(t) devolve [{cena, iris?}] já atualizadas para o instante t
export function quadro(t, camadas, { n = 8, obturador = .5 } = {}) {
  R.autoClear = true; R.setRenderTarget(soma); R.setClearColor(0, 0); R.clear();
  let ref;
  for (let i = 0; i < n; i++) {
    const ti = t + (n > 1 ? (i + .5) / n * obturador / FPS : 0);
    for (const c of camadas(ti)) {
      ref = c.cena; passada(c.cena, (i * 7) % n + (n > 1 ? 0 : 0), n, alvo);
      matSoma.uniforms.p.value = (c.peso ?? 1) / n; matSoma.uniforms.iris.value.set(...(c.iris || [0, 0, 0, 0])); R.autoClear = false; passaQuad(matSoma, soma); R.autoClear = true;
    }
  }
  matBorra.uniforms.m.value = soma.texture; matBorra.uniforms.corte.value = ref.corte ?? .85; matBorra.uniforms.d.value.set(1 / borra1.width, 0); passaQuad(matBorra, borra2);
  matBorra.uniforms.m.value = borra2.texture; matBorra.uniforms.corte.value = 0; matBorra.uniforms.d.value.set(0, 1 / borra1.height); passaQuad(matBorra, borra1);
  const u = matFim.uniforms; u.brilho.value = ref.brilho; u.vin.value = ref.vin; u.exp.value = ref.exp; u.s.value = Math.round(t * FPS) % 97; u.preto.value = ref.preto || 0;
  passaQuad(matFim, null);
}
