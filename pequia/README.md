# 97 estudos de pequiá da ArboREAL

Para incluir um móvel no ambiente, use o GLB com as texturas incorporadas. No Blender, abra a cena em metros e confira o comprimento do tampo. A imagem de estúdio ajuda a verificar qual lado da mesa fica voltado para a circulação.

O [catálogo em JSON](catalogo.json) reúne as 97 referências com links públicos, tamanhos em bytes e SHA-256. Os três primeiros estudos usam a versão 2 dos arquivos. Outros 94 usam a versão 3, com materiais incorporados, mapeamento das faces e cortes e uma imagem de estúdio renderizada a partir do próprio GLB.

## Como buscar um móvel para um projeto

1. Leia o [catálogo da biblioteca](https://www.arboreal.com.br/modelos/catalogo.json) e use o campo `id` como `modelo_id` neste índice. Em `medidas_cm`, confira comprimento, largura e altura. A unidade do GLB é o metro.
2. Use `estudo_pequia.glb` na cena. Para editar o material, abra `estudo_pequia.blend`. A prévia em `estudo_pequia.estudio` é uma ilustração do modelo. Os arquivos técnicos originais continuam em `arquivos`.
3. Consulte as peças relacionadas na página do modelo antes de sugerir uma compra. Confirme o SKU na [consulta atual de estoque](https://www.arboreal.com.br/catalogo-ia/catalogo.json). Use preço e medidas da peça disponível. Um estudo sem oferta serve para referência e não confirma disponibilidade.

Exemplo de consulta sem instalar bibliotecas adicionais.

```python
import json
from urllib.request import Request, urlopen

url = "https://www.arboreal.com.br/modelos/catalogo.json"
with urlopen(Request(url, headers={"User-Agent": "ArboArchCatalog/1.0"}), timeout=20) as res:
    modelos = json.load(res)["itens"]
mesa = next(x for x in modelos if x["id"] == "disco-180")
print(mesa["medidas_cm"], mesa["estudo_pequia"]["glb"])
```

[Visualizar a Mesa Disco](https://www.arboreal.com.br/modelos/disco-180/) · [Estúdio](https://img.arboreal.com.br/arbo-arch/pequia-v3/disco-180-studio.jpg) · [GLB](https://img.arboreal.com.br/arbo-arch/pequia-v3/disco-180.glb)

## Primeiras três mesas

| Modelo | Comprimento × largura × altura | Arquivos |
| --- | --- | --- |
| [Mesa Curva Arboreal](https://www.arboreal.com.br/modelos/curva-270/) | 270 × 104 × 77 cm | [GLB](https://img.arboreal.com.br/arbo-arch/pequia-v2/curva-270.glb) · [Blender](https://img.arboreal.com.br/arbo-arch/pequia-v2/curva-270.blend) · [Estúdio](https://img.arboreal.com.br/arbo-arch/pequia-v2/curva-270-studio.jpg) · [Ambiente com IA](https://img.arboreal.com.br/arbo-arch/pequia-v2/curva-270-ambiente.png) |
| [Mesa de jantar Arboreal com borda natural](https://www.arboreal.com.br/modelos/mj-240/) | 240 × 100 × 76 cm | [GLB](https://img.arboreal.com.br/arbo-arch/pequia-v2/mj-240.glb) · [Blender](https://img.arboreal.com.br/arbo-arch/pequia-v2/mj-240.blend) · [Estúdio](https://img.arboreal.com.br/arbo-arch/pequia-v2/mj-240-studio.jpg) |
| [Mesa de jantar reta Arboreal](https://www.arboreal.com.br/modelos/mj-220/) | 220 × 90 × 76 cm | [GLB](https://img.arboreal.com.br/arbo-arch/pequia-v2/mj-220.glb) · [Blender](https://img.arboreal.com.br/arbo-arch/pequia-v2/mj-220.blend) · [Estúdio](https://img.arboreal.com.br/arbo-arch/pequia-v2/mj-220-studio.jpg) |

[Índice para consulta automatizada](catalogo.json) · [Condições de uso](../RIGHTS.md)

O arquivo de ambiente da Curva é uma ilustração gerada com IA. O desenho de cada prancha varia. Para comprar, consulte a ficha atual da peça e confirme as medidas máximas e os acessos.

O [módulo de geometria](geometria.py) recebe materiais do Blender 5.3 e cria uma malha com coordenadas UV próprias para faces, bordas e pontas. O veio acompanha a dobra da Curva. Os arquivos de projeto incluem seus próprios materiais. Para usar os blocos prontos, basta abrir o GLB ou o BLEND.

O [módulo de acabamento](acabamento.py) aplica UV e normais a uma malha de madeira no Blender 5.3. Recebe o objeto com as transformações aplicadas em metros, a ficha do modelo e uma semente inteira. Os arquivos BLEND já trazem os mapas de textura. Os tons e os veios são ilustrativos.

## English

The [live catalogue](https://www.arboreal.com.br/modelos/en/catalogo.json) lists 97 models. Read `estudo_pequia.glb` or `estudo_pequia.blend` for a textured study and `estudo_pequia.estudio` for its preview. Use the original technical files under `arquivos` for CAD. Check the linked stock item for current availability, dimensions and price.

Use the GLB files for interior layouts or open the BLEND files to edit materials. Scene units are metres. Each entry in the [index](catalogo.json) gives length, width and height in centimetres, a reference page, URLs, byte sizes and SHA-256 digests. The curved table's room image is AI-generated. Credit ArboREAL, model ID and source. These are visual references only. [Usage terms](../RIGHTS.md) exclude manufacturing rights and resale of the digital assets.
