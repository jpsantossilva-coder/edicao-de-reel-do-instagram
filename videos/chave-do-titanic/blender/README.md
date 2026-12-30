# Versão em Blender

O vídeo inteiro em Cycles: metal, tecido, madeira, água e luz calculados fisicamente, e pessoas de corpo inteiro no lugar dos pinos. A câmera não corta: cada cena começa no enquadramento em que a anterior termina, e o último quadro é igual ao primeiro.

| Cena | Narração | O que acontece |
| --- | --- | --- |
| `cena_bolso.py` | 0 a 5 s | a chave salta do bolso e o TITANIC sai do mar |
| `cena_conves.py` | 5 a 14,9 s | David Blair é tirado da equipe e desce a rampa |
| `cena_mar.py` | 14,9 a 34 s | armário da gávea, navio, noite, iceberg e as 1.500 luzes |
| `cena_sala.py` | 34 a 52 s | interrogatório do Fleet, carta náutica, armário e telefone |
| `cena_binoculo.py` | 52 a 54,5 s | o escuro visto pelo binóculo |
| `cena_leilao.py` | 54,5 a 63,6 s | balança e leilão |
| `cena_fundo.py` | 63,6 a 68,5 s | fundo do mar e volta ao bolso |

Peças usadas pelas cenas: `base.py` (malhas, materiais, luz, câmera, render), `chave.py`, `figura.py` (pessoas), `navio.py`, `rampa.py`, `objetos.py`. `papeis.py` e `texturas.py` geram a carta náutica, as fotos e a sarja.

## O que baixar (não fica no repositório)

- Blender 5.3.1: https://download.blender.org/release/Blender5.3/
- Corpo humano "Body Male - Stylized", de Julien Kaspar, licença CC0: https://download.blender.org/demo/asset-bundles/human-base-meshes/
- Do Poly Haven (CC0): modelo `vintage_binocular`, texturas `wood_floor_deck`, `black_walnut_veneer_01` e `velour_velvet`, céu `belfast_sunset_puresky`. Pastas esperadas em `PC_PH`: `hdr/<nome>.hdr`, `tex/<nome>/` e `<modelo>/<modelo>.blend`.

## Como rodar

```bash
mkdir -p texturas && python texturas.py texturas && python papeis.py texturas ../fotos      # numpy e pillow
# copie a Libre Franklin 600 e a League Gothic em TTF para texturas/franklin.ttf e texturas/gothic.ttf
export PC_TEX=$PWD/texturas PC_PH=/caminho/polyhaven PC_CORPO=/caminho/human_base_meshes_bundle.blend PYTHONPATH=$PWD
for c in bolso conves mar sala binoculo leilao fundo; do
  blender -b --factory-startup --python-use-system-env -P filme.py -- cena_$c quadros/cena_$c 10 .04 .75 0 1
done
(cd .. && python -m http.server 8123 &) ; node legendas.mjs legendas
python pos.py quadros legendas b_0.mp4 0 2058      # precisa de scipy; dá para dividir em blocos
```

- `filme.py` grava um arquivo por quadro e pula os que já existem: dá para parar e continuar. Argumentos: cena, pasta, amostras, limiar de ruído, escala (1 = 1080x1920), resto e divisor (para dividir entre processos) e, se quiser, os tempos de início e fim.
- `pos.py` amplia para 1080x1920 e junta emendas, brilho, máscara do binóculo, vinheta, grão e legendas. Depois, `som.py` e `monta.sh`, na pasta do vídeo, fecham o arquivo final.
- Tempo medido: 2.087 quadros em cerca de 16 horas num computador de 4 núcleos sem placa de vídeo, com dois processos em paralelo (média de 28 s por quadro). Montar os quadros com legendas leva uns 20 minutos a mais.
