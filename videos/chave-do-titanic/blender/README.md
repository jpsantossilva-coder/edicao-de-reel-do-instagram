# Versão em Blender (em prova)

Refaz as cenas com Cycles: metal, tecido, madeira e luz calculados fisicamente, e oficiais de corpo inteiro no lugar dos pinos.

| Arquivo | O que faz |
| --- | --- |
| `base.py` | malhas, materiais, luz, câmera e render |
| `texturas.py` | gera a trama de sarja da farda |
| `chave.py` | chave de ferro, plaquinha gravada e bolso |
| `figura.py` | oficial: esqueleto, farda, sapatos, quepe e caminhada |
| `rampa.py` | cena da rampa (narração, 11 a 15 s) |
| `teste_bolso.py` | quadro da chave no bolso |

## O que baixar (não fica no repositório)

- Blender 5.3.1: https://download.blender.org/release/Blender5.3/
- Corpo humano "Body Male - Stylized", de Julien Kaspar, licença CC0: https://download.blender.org/demo/asset-bundles/human-base-meshes/

## Como rodar

```bash
mkdir -p texturas && python texturas.py texturas      # precisa de numpy e pillow
# copie também a Libre Franklin 600 em TTF para texturas/franklin.ttf
export PC_TEX=$PWD/texturas PC_CORPO=/caminho/human_base_meshes_bundle.blend PYTHONPATH=$PWD
blender -b --factory-startup --python-use-system-env -P rampa.py -- quadro_%.png 24 1 0 12.4
```

Argumentos de `rampa.py`: arquivo de saída (`%` vira o tempo), amostras, escala (1 = 1080x1920), 0 e os tempos da narração.

Medido em 4 núcleos, sem placa de vídeo, 1080x1920 com 24 amostras: 104 s na rampa e 56 s no bolso.
