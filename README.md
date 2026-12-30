---
pretty_name: ArboREAL furniture reference models
language:
  - pt
  - en
license: other
license_name: arboreal-reference
license_link: RIGHTS.md
size_categories:
  - n<1K
tags:
  - 3d
  - gltf
  - furniture
  - architecture
  - brazil
  - synthetic
configs:
  - config_name: default
    data_files:
      - split: train
        path: metadata.jsonl
  - config_name: formas
    data_files:
      - split: train
        path: formas/metadata.jsonl
  - config_name: organicos
    data_files:
      - split: train
        path: organicos/metadata.jsonl
  - config_name: complementos
    data_files:
      - split: train
        path: complementos/metadata.jsonl
---

# ArboREAL | Móveis em escala para projetos de interiores

A biblioteca reúne 97 modelos. [15 estudos de volumes orgânicos](organicos/README.md) incluem mesas de raiz, bancos, bases e objetos. Além dos 39 padrões desta página, há [24 formas observadas no catálogo](formas/README.md), incluindo bancos de tora, mesas de jantar redondas, poltronas e sofá de canto. Cada estudo traz imagens de estúdio e ambiente, arquivos de projeto e dimensões próprias. A série de [16 tampos e três mesas](complementos/README.md) tem [downloads individuais para SketchUp](intercambio/complementos.json). Para consultar os 97 modelos, use o [catálogo JSON](https://www.arboreal.com.br/modelos/catalogo.json).


**BIM** · [97 modelos em IFC4](https://img.arboreal.com.br/arbo-arch/bim-97-v1/arboreal-ifc4-97.zip) · [Índice de medidas e arquivos](https://img.arboreal.com.br/arbo-arch/bim-97-v1/catalogo-bim.json) · [Guia PT e EN](revit/IFC.md) · [Experimento com pyRevit](revit/README.md)

**CAD** · [Como inserir os 97 pares de DWG 2D e 3D](cad/README.md) · [Baixar ZIP](https://www.arboreal.com.br/modelos/arquivos/dwg/arboreal-dwg-97.zip) · [Índice DWG em milímetros](https://www.arboreal.com.br/modelos/arquivos/dwg/catalogo.json)

[Catálogo JSON](manifest.json) · [Metadados JSONL](metadata.jsonl) · [Condições de uso](RIGHTS.md) · [English](#english)

[Estudos de pequiá para 97 modelos](pequia/README.md) · [GLB, Blender, imagens e medidas em JSON](pequia/catalogo.json)

![Mesa Curva Arboreal em ambiente ilustrativo criado com IA](https://img.arboreal.com.br/arbo-arch/pequia-v2/curva-270-ambiente.png)

São 21 mesas de jantar, sete mesas de centro, uma mesa lateral, oito aparadores e dois bancos. Cada bloco representa uma família de peças padrão da ArboREAL. As medidas foram escolhidas para estudos de distribuição dos móveis no ambiente. A forma da borda, a base, a tonalidade, os veios e o brancal são aproximações geradas para visualização. As imagens são renders, inclusive os ambientes e objetos de decoração.

Para especificar uma compra, abra a categoria em `source_url` no [site da ArboREAL](https://www.arboreal.com.br/). Verifique medidas finais, foto da peça, acabamento, estoque, valor, transporte e montagem com o fornecedor. Os arquivos são representações para projeto, sem cálculo estrutural, ferragens executivas ou instruções de fabricação.

## Para projetos BIM

[Baixar os 39 móveis em IFC4](https://github.com/lmchenrique/arbo-modelos-3d/releases/download/v1.1.0/arboreal-ifc-39.zip) · [Guia de importação](bim/README.md) · [Índice IFC4](bim/catalogo-ifc.json)

Os blocos usam milímetros e a entidade IfcFurniture. Use-os para conferir arranjo, dimensões e passagem. Antes de comprar, confirme a peça disponível no site. A validação de geometria foi feita com IfcOpenShell. Não há família RFA nem teste de abertura no Revit nesta versão.

## Para usar no SketchUp

[Baixe os 63 componentes SKP com textura](https://github.com/lmchenrique/arbo-modelos-3d/releases/download/v1.4.0/arboreal-skp-63.zip) ou [importe os modelos em COLLADA](https://github.com/lmchenrique/arbo-modelos-3d/releases/download/v1.4.0/arboreal-dae-63.zip). Os 39 padrões da fábrica e os 24 estudos de contorno foram reabertos no SketchUp Pro 2021 para Mac sem acesso às imagens de origem. O [guia](intercambio/README.md) explica as unidades e a conferência. O [conversor Ruby anterior](sketchup/README.md) continua experimental. O SKP pronto dispensa scripts.

## Escolha uma referência

As medidas seguem a ordem comprimento × largura máxima × altura em centímetros. Selecione o nome para ver a vista de estúdio ou abra o GLB para carregar o modelo com materiais em um visualizador compatível.

| Modelo | Medidas | Arquivos |
| --- | --- | --- |
| [Mesa de jantar Arboreal com uma borda reta](images/mj-180-studio.jpg) | 180 × 88 × 76 | [GLB](models/mj-180.glb) · [USDZ](models/mj-180.usdz) · [BLEND](models/mj-180.blend) · [STL](models/mj-180.stl) · [OBJ](models/mj-180.obj) · [DXF](models/mj-180.dxf) |
| [Mesa Clean Arboreal sem brancal](images/mj-190-studio.jpg) | 190 × 93 × 76 | [GLB](models/mj-190.glb) · [USDZ](models/mj-190.usdz) · [BLEND](models/mj-190.blend) · [STL](models/mj-190.stl) · [OBJ](models/mj-190.obj) · [DXF](models/mj-190.dxf) |
| [Mesa de jantar reta Arboreal com brancal](images/mj-200-studio.jpg) | 200 × 95 × 76 | [GLB](models/mj-200.glb) · [USDZ](models/mj-200.usdz) · [BLEND](models/mj-200.blend) · [STL](models/mj-200.stl) · [OBJ](models/mj-200.obj) · [DXF](models/mj-200.dxf) |
| [Mesa Arboreal com borda orgânica e reta](images/mj-210-studio.jpg) | 210 × 96 × 76 | [GLB](models/mj-210.glb) · [USDZ](models/mj-210.usdz) · [BLEND](models/mj-210.blend) · [STL](models/mj-210.stl) · [OBJ](models/mj-210.obj) · [DXF](models/mj-210.dxf) |
| [Mesa de jantar reta Arboreal](images/mj-220-studio.jpg) | 220 × 90 × 76 | [GLB](models/mj-220.glb) · [USDZ](models/mj-220.usdz) · [BLEND](models/mj-220.blend) · [STL](models/mj-220.stl) · [OBJ](models/mj-220.obj) · [DXF](models/mj-220.dxf) |
| [Mesa Arboreal com uma borda de casca para cima](images/mj-230-studio.jpg) | 230 × 98 × 76 | [GLB](models/mj-230.glb) · [USDZ](models/mj-230.usdz) · [BLEND](models/mj-230.blend) · [STL](models/mj-230.stl) · [OBJ](models/mj-230.obj) · [DXF](models/mj-230.dxf) |
| [Mesa de jantar Arboreal de madeira maciça](images/mj-240-studio.jpg) | 240 × 100 × 76 | [GLB](models/mj-240.glb) · [USDZ](models/mj-240.usdz) · [BLEND](models/mj-240.blend) · [STL](models/mj-240.stl) · [OBJ](models/mj-240.obj) · [DXF](models/mj-240.dxf) |
| [Mesa Clean Arboreal sem brancal com fenda](images/mj-245-studio.jpg) | 245 × 101 × 76 | [GLB](models/mj-245.glb) · [USDZ](models/mj-245.usdz) · [BLEND](models/mj-245.blend) · [STL](models/mj-245.stl) · [OBJ](models/mj-245.obj) · [DXF](models/mj-245.dxf) |
| [Mesa de jantar chanfrada Arboreal](images/mj-250-studio.jpg) | 250 × 103 × 76 | [GLB](models/mj-250.glb) · [USDZ](models/mj-250.usdz) · [BLEND](models/mj-250.blend) · [STL](models/mj-250.stl) · [OBJ](models/mj-250.obj) · [DXF](models/mj-250.dxf) |
| [Mesa Clean Arboreal de madeira maciça](images/mj-260-studio.jpg) | 260 × 105 × 76 | [GLB](models/mj-260.glb) · [USDZ](models/mj-260.usdz) · [BLEND](models/mj-260.blend) · [STL](models/mj-260.stl) · [OBJ](models/mj-260.obj) · [DXF](models/mj-260.dxf) |
| [Mesa Curva Arboreal de madeira maciça](images/curva-270-studio.jpg) | 270 × 104 × 77 | [GLB](models/curva-270.glb) · [USDZ](models/curva-270.usdz) · [BLEND](models/curva-270.blend) · [STL](models/curva-270.stl) · [OBJ](models/curva-270.obj) · [DXF](models/curva-270.dxf) |
| [Mesa de jantar Arboreal com fenda](images/mj-270-studio.jpg) | 270 × 106 × 77 | [GLB](models/mj-270.glb) · [USDZ](models/mj-270.usdz) · [BLEND](models/mj-270.blend) · [STL](models/mj-270.stl) · [OBJ](models/mj-270.obj) · [DXF](models/mj-270.dxf) |
| [Mesa Clean Arboreal com fenda e oco](images/mj-275-studio.jpg) | 275 × 105 × 77 | [GLB](models/mj-275.glb) · [USDZ](models/mj-275.usdz) · [BLEND](models/mj-275.blend) · [STL](models/mj-275.stl) · [OBJ](models/mj-275.obj) · [DXF](models/mj-275.dxf) |
| [Mesa Clean Arboreal com fenda](images/mj-280-studio.jpg) | 280 × 106 × 77 | [GLB](models/mj-280.glb) · [USDZ](models/mj-280.usdz) · [BLEND](models/mj-280.blend) · [STL](models/mj-280.stl) · [OBJ](models/mj-280.obj) · [DXF](models/mj-280.dxf) |
| [Mesa de jantar Arboreal com oco natural](images/mj-290-studio.jpg) | 290 × 109 × 76 | [GLB](models/mj-290.glb) · [USDZ](models/mj-290.usdz) · [BLEND](models/mj-290.blend) · [STL](models/mj-290.stl) · [OBJ](models/mj-290.obj) · [DXF](models/mj-290.dxf) |
| [Mesa de jantar orgânica Arboreal](images/mj-300-studio.jpg) | 300 × 110 × 76 | [GLB](models/mj-300.glb) · [USDZ](models/mj-300.usdz) · [BLEND](models/mj-300.blend) · [STL](models/mj-300.stl) · [OBJ](models/mj-300.obj) · [DXF](models/mj-300.dxf) |
| [Mesa de jantar Arboreal com fenda e oco](images/mj-310-studio.jpg) | 310 × 113 × 77 | [GLB](models/mj-310.glb) · [USDZ](models/mj-310.usdz) · [BLEND](models/mj-310.blend) · [STL](models/mj-310.stl) · [OBJ](models/mj-310.obj) · [DXF](models/mj-310.dxf) |
| [Mesa de jantar Curva Arboreal](images/curva-320-studio.jpg) | 320 × 115 × 77 | [GLB](models/curva-320.glb) · [USDZ](models/curva-320.usdz) · [BLEND](models/curva-320.blend) · [STL](models/curva-320.stl) · [OBJ](models/curva-320.obj) · [DXF](models/curva-320.dxf) |
| [Mesa orgânica Arboreal sem brancal](images/mj-320-studio.jpg) | 320 × 114 × 77 | [GLB](models/mj-320.glb) · [USDZ](models/mj-320.usdz) · [BLEND](models/mj-320.blend) · [STL](models/mj-320.stl) · [OBJ](models/mj-320.obj) · [DXF](models/mj-320.dxf) |
| [Mesa de jantar Arboreal em duas pranchas](images/mj-340-studio.jpg) | 340 × 124 × 77 | [GLB](models/mj-340.glb) · [USDZ](models/mj-340.usdz) · [BLEND](models/mj-340.blend) · [STL](models/mj-340.stl) · [OBJ](models/mj-340.obj) · [DXF](models/mj-340.dxf) |
| [Mesa Clean Arboreal em duas pranchas](images/mj-360-studio.jpg) | 360 × 130 × 77 | [GLB](models/mj-360.glb) · [USDZ](models/mj-360.usdz) · [BLEND](models/mj-360.blend) · [STL](models/mj-360.stl) · [OBJ](models/mj-360.obj) · [DXF](models/mj-360.dxf) |
| [Mesa de centro em tora oca Arboreal](images/mc-85-studio.jpg) | 85 × 80 × 34 | [GLB](models/mc-85.glb) · [USDZ](models/mc-85.usdz) · [BLEND](models/mc-85.blend) · [STL](models/mc-85.stl) · [OBJ](models/mc-85.obj) · [DXF](models/mc-85.dxf) |
| [Mesa de centro Arboreal em tora](images/mc-95-studio.jpg) | 95 × 86 × 32 | [GLB](models/mc-95.glb) · [USDZ](models/mc-95.usdz) · [BLEND](models/mc-95.blend) · [STL](models/mc-95.stl) · [OBJ](models/mc-95.obj) · [DXF](models/mc-95.dxf) |
| [Mesa de centro Arboreal com oco natural](images/mc-110-studio.jpg) | 110 × 73 × 33 | [GLB](models/mc-110.glb) · [USDZ](models/mc-110.usdz) · [BLEND](models/mc-110.blend) · [STL](models/mc-110.stl) · [OBJ](models/mc-110.obj) · [DXF](models/mc-110.dxf) |
| [Mesa de centro reta Arboreal](images/mc-120-studio.jpg) | 120 × 65 × 35 | [GLB](models/mc-120.glb) · [USDZ](models/mc-120.usdz) · [BLEND](models/mc-120.blend) · [STL](models/mc-120.stl) · [OBJ](models/mc-120.obj) · [DXF](models/mc-120.dxf) |
| [Mesa de centro Arboreal em bloco](images/mc-130-studio.jpg) | 130 × 78 × 34 | [GLB](models/mc-130.glb) · [USDZ](models/mc-130.usdz) · [BLEND](models/mc-130.blend) · [STL](models/mc-130.stl) · [OBJ](models/mc-130.obj) · [DXF](models/mc-130.dxf) |
| [Mesa de centro Arboreal sem brancal com oco](images/mc-140-studio.jpg) | 140 × 75 × 34 | [GLB](models/mc-140.glb) · [USDZ](models/mc-140.usdz) · [BLEND](models/mc-140.blend) · [STL](models/mc-140.stl) · [OBJ](models/mc-140.obj) · [DXF](models/mc-140.dxf) |
| [Mesa de centro Arboreal com fenda e oco](images/mc-145-studio.jpg) | 145 × 78 × 36 | [GLB](models/mc-145.glb) · [USDZ](models/mc-145.usdz) · [BLEND](models/mc-145.blend) · [STL](models/mc-145.stl) · [OBJ](models/mc-145.obj) · [DXF](models/mc-145.dxf) |
| [Mesa lateral Arboreal em tora](images/ml-42-studio.jpg) | 42 × 42 × 49 | [GLB](models/ml-42.glb) · [USDZ](models/ml-42.usdz) · [BLEND](models/ml-42.blend) · [STL](models/ml-42.stl) · [OBJ](models/ml-42.obj) · [DXF](models/ml-42.dxf) |
| [Aparador Clean Arboreal](images/ap-120-studio.jpg) | 120 × 39 × 82 | [GLB](models/ap-120.glb) · [USDZ](models/ap-120.usdz) · [BLEND](models/ap-120.blend) · [STL](models/ap-120.stl) · [OBJ](models/ap-120.obj) · [DXF](models/ap-120.dxf) |
| [Aparador reto Arboreal com brancal](images/ap-140-studio.jpg) | 140 × 40 × 83 | [GLB](models/ap-140.glb) · [USDZ](models/ap-140.usdz) · [BLEND](models/ap-140.blend) · [STL](models/ap-140.stl) · [OBJ](models/ap-140.obj) · [DXF](models/ap-140.dxf) |
| [Aparador Arboreal de madeira maciça](images/ap-160-studio.jpg) | 160 × 43 × 84 | [GLB](models/ap-160.glb) · [USDZ](models/ap-160.usdz) · [BLEND](models/ap-160.blend) · [STL](models/ap-160.stl) · [OBJ](models/ap-160.obj) · [DXF](models/ap-160.dxf) |
| [Aparador orgânico Arboreal](images/ap-170-studio.jpg) | 170 × 43 × 86 | [GLB](models/ap-170.glb) · [USDZ](models/ap-170.usdz) · [BLEND](models/ap-170.blend) · [STL](models/ap-170.stl) · [OBJ](models/ap-170.obj) · [DXF](models/ap-170.dxf) |
| [Aparador Arboreal com aresta boleada](images/ap-175-studio.jpg) | 175 × 41 × 85 | [GLB](models/ap-175.glb) · [USDZ](models/ap-175.usdz) · [BLEND](models/ap-175.blend) · [STL](models/ap-175.stl) · [OBJ](models/ap-175.obj) · [DXF](models/ap-175.dxf) |
| [Aparador Arboreal com casca para cima](images/ap-180-studio.jpg) | 180 × 45 × 84 | [GLB](models/ap-180.glb) · [USDZ](models/ap-180.usdz) · [BLEND](models/ap-180.blend) · [STL](models/ap-180.stl) · [OBJ](models/ap-180.obj) · [DXF](models/ap-180.dxf) |
| [Aparador reto Arboreal](images/ap-200-studio.jpg) | 200 × 45 × 85 | [GLB](models/ap-200.glb) · [USDZ](models/ap-200.usdz) · [BLEND](models/ap-200.blend) · [STL](models/ap-200.stl) · [OBJ](models/ap-200.obj) · [DXF](models/ap-200.dxf) |
| [Aparador Arboreal com casca para baixo](images/ap-210-studio.jpg) | 210 × 48 × 86 | [GLB](models/ap-210.glb) · [USDZ](models/ap-210.usdz) · [BLEND](models/ap-210.blend) · [STL](models/ap-210.stl) · [OBJ](models/ap-210.obj) · [DXF](models/ap-210.dxf) |
| [Banco reto Arboreal sem brancal](images/ba-150-studio.jpg) | 150 × 36 × 45 | [GLB](models/ba-150.glb) · [USDZ](models/ba-150.usdz) · [BLEND](models/ba-150.blend) · [STL](models/ba-150.stl) · [OBJ](models/ba-150.obj) · [DXF](models/ba-150.dxf) |
| [Banco de madeira maciça Arboreal](images/ba-180-studio.jpg) | 180 × 40 × 45 | [GLB](models/ba-180.glb) · [USDZ](models/ba-180.usdz) · [BLEND](models/ba-180.blend) · [STL](models/ba-180.stl) · [OBJ](models/ba-180.obj) · [DXF](models/ba-180.dxf) |

Para OBJ, salve também o MTL e o JPG da madeira na mesma pasta. A textura aparece no campo `files.texture`. GLB, USDZ e BLEND já incluem o material. STL contém apenas a geometria. A mesa de 240 cm deve medir 2,40 m ao importar. Se o software pedir unidade, use a tabela.

| Formato | Unidade | Eixo vertical | Uso |
| --- | --- | --- | --- |
| GLB | m | Y | Visualizadores 3D, web e composição de cenas |
| USDZ | m | Y | Visualização em ambientes compatíveis com USD |
| OBJ + MTL + JPG | m | Y | Intercâmbio de malhas com textura |
| STL | mm | Z | Verificação de volume ou maquete, com escala explícita |
| DXF | mm | Z | Planta e silhuetas de frente e de lado para CAD |
| BLEND | m | Z | Edição no Blender 5.3 |

O DXF contém uma planta centralizada na origem e duas vistas em camadas separadas. Para compor uma planta baixa, mantenha apenas a camada `PLANTA`. Os cortes, furos e ferragens executivos dependem da peça selecionada.

A origem da peça fica no centro da projeção da caixa envolvente sobre o piso, com o comprimento no eixo X. Para acompanhar o movimento de uma peça composta, importe todos os objetos em um grupo e mova o grupo inteiro. No STL, confira as uniões e espessuras antes de imprimir uma miniatura.

## Como consultar a biblioteca

O campo `id` identifica o bloco. O campo `standard_key` pertence à classificação de peças padrão usada no catálogo. A associação descreve a família, o formato e o material. Uma mesma chave pode servir a várias peças de estoque. O valor `sku: null` deixa a escolha comercial em aberto.

- `MJ` indica mesa de jantar, `MC` mesa de centro, `ML` mesa lateral, `AP` aparador e `BA` banco.
- Uma mesa Curva tem a continuação da prancha até o piso de um lado. Verifique a posição desse apoio antes de reservar a cabeceira para uma cadeira.
- O brancal é a faixa mais clara próxima à borda da madeira. Na tora, os anéis do corte transversal aparecem no tampo.
- `dimensions_cm` representa o volume máximo. `thickness_cm` mede a espessura da madeira na referência. Em uma tora inteira, essa medida equivale à altura.
- O campo `specification.footprint_m2_max` é a área do retângulo envolvente do móvel. O espaço para cadeiras e circulação deve ser calculado à parte. Os campos `suggested_rooms` e `design_context` são sugestões de uso.
- Resolva `files.*` em relação ao diretório de `manifest.json`. Para confirmar a integridade dos arquivos, confira [SHA256SUMS](SHA256SUMS).

Para encontrar mesas de jantar de até 2,40 m de comprimento e 1 m de largura, execute no diretório da biblioteca com Python 3.

```python
import json
from pathlib import Path

catalogo = json.loads(Path("manifest.json").read_text())
for modelo in catalogo["models"]:
    tamanho = modelo["dimensions_cm"]
    if modelo["type"] == "MJ" and tamanho["length"] <= 240 and tamanho["width"] <= 100:
        print(modelo["id"], modelo["files"]["glb"], modelo["source_url"])
```

Em um projeto real, desconte a área ocupada pelas cadeiras em uso e o espaço necessário para circular, abrir portas e acessar outros móveis antes de definir os limites da busca.

## English

The library contains 97 design references. [CAD setup and scale](cad/README.md#english) · [Download all 97 DWG pairs](https://www.arboreal.com.br/modelos/arquivos/dwg/arboreal-dwg-97.zip). [15 organic furniture and object studies](organicos/README.md) include root tables, benches and bases. The [19 additional models](complementos/README.md) include 16 standalone wood tops and three tables. Download [individual SKP and DAE files](intercambio/complementos.json). The original 63 remain in the two archives below.

[Download 63 textured SKP components](https://github.com/lmchenrique/arbo-modelos-3d/releases/download/v1.4.0/arboreal-skp-63.zip) or [63 COLLADA files with textures](https://github.com/lmchenrique/arbo-modelos-3d/releases/download/v1.4.0/arboreal-dae-63.zip). All SKP components were reopened in SketchUp Pro 2021 for Mac after separating them from the source images. See the [import guide](intercambio/README.md) and [catalogue](intercambio/catalogo.json) for dimensions, attribution and links. No Ruby scripts are required.

[IFC4 for BIM](bim/README.md) includes 39 reference objects in millimetres and a reproducible converter. Verify the scale in your application before placing an item. Credit ArboREAL. The files do not grant manufacturing rights.

These ArboREAL assets are full-scale design references based on standard furniture categories. Dimensions are proposed examples. Grain, sapwood, bases, edges and room images are synthetic. Each object extends along X and sits on the floor, centered on its horizontal bounding box. GLB, OBJ and USDZ use meters with Y up. Blender uses meters with Z up. STL coordinates are in millimeters with Z up. Each DXF includes a plan, front elevation and side elevation in millimeters. Select the PLANTA layer for floor planning. Keep the MTL and texture beside the OBJ.

Read [manifest.json](manifest.json) for asset paths, dimensions in centimeters and category links. Use [metadata.jsonl](metadata.jsonl) for individual records, including a SHA-256 digest for each GLB. A standard key identifies a family, and the reference ID identifies a digital model. Confirm actual stock, price, finish, shipment, access and installation with [ArboREAL](https://www.arboreal.com.br/) before ordering. See [terms of use](RIGHTS.md).

## Reproduzir e conferir

Em uma cópia de trabalho, os comandos abaixo recriam a biblioteca com Blender 5.3 e Python 3. Eles sobrescrevem os arquivos gerados. Para verificar a cópia existente sem regerar os modelos, execute apenas o último comando.

```sh
blender -b --factory-startup --python-exit-code 1 -P gerar.py
blender -b --factory-startup --python-exit-code 1 -P render.py
python3 -m pip install -r requirements.txt
python3 desenhos.py
python3 catalogo.py
blender -b --factory-startup --python-exit-code 1 -P validar.py
```

A verificação reabre os cinco formatos no Blender, compara as dimensões com o manifesto e confere a leitura das imagens e texturas. Cada programa de destino pode interpretar unidades e materiais de forma diferente.
