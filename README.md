# edicao-de-reel-do-instagram

Reels do canal Peça Chave: histórias de um objeto que mudou tudo, em animação 3D feita por código.

- `roteiros/`: textos prontos para narração
- `docs/`: referência de estilo e notas de cada vídeo
- `scripts/transcrever.py`: marca o tempo de cada palavra da narração
- `videos/`: código, narração e fotos de cada vídeo

Primeiro vídeo: **A chave do Titanic**, em [`videos/chave-do-titanic`](videos/chave-do-titanic), 1080x1920 a 30 quadros por segundo, para Reels e Shorts.

## Como gerar o vídeo

Precisa de Node, Playwright com Chromium, ffmpeg e Python com numpy e scipy.

```bash
cd videos/chave-do-titanic
npm install
python3 -m http.server 8123 &              # serve a página das cenas

node espia.mjs folha.jpg .4 6 5 4.2 21.4   # folha de contato: escala, passadas, colunas e instantes
node render.mjs render/previa .4 5 4       # prévia rápida
node render.mjs render/final 1 0 2         # qualidade final, demora horas e pode ser retomada
python3 som.py render/mix.wav              # trilha, efeitos e narração
bash monta.sh render/final render/mix.wav render/chave-do-titanic.mp4
```

| Arquivo | O que faz |
|---|---|
| `src/kit.js` | motor: luz, foco, desfoque de movimento e acabamento |
| `src/modelos.js` | objetos 3D: chave, navio, oficiais, iceberg, armário |
| `src/cenas1.js`, `src/cenas2.js` | as cenas, no tempo da narração |
| `src/legendas.js` | legenda palavra por palavra |
| `src/filme.js` | ordem das cenas e transições |
| `som.py` | trilha e efeitos sintetizados, sem amostras de terceiros |
