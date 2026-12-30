# Formas do catálogo ArboREAL

Estudos de mobiliário em escala para testar um ambiente. Os 24 desenhos foram modelados no Blender a partir de proporções e contornos vistos nas fotos públicas. A textura é procedural. A borda, os pés, a espécie representada e os detalhes construtivos são ilustrativos. As medidas dos arquivos descrevem os estudos. A ficha do produto informa as medidas disponíveis da peça à venda.

Consulte a [biblioteca](https://www.arboreal.com.br/modelos/#formas) ou o [catálogo para assistentes](https://www.arboreal.com.br/modelos/catalogo.json). Para encontrar o estudo em uma ficha comercial, use o código em `modelo_id` e confira se `colecao_modelo` é `referencia_visual`. Para preços e disponibilidade, consulte a ficha por SKU em [consultarPeca](https://www.arboreal.com.br/catalogo-ia/openapi.json). Não preencha medidas ausentes com as do estudo.

O [manifesto](manifest.json) reúne os arquivos e dimensões em centímetros. Os formatos GLB, BLEND, OBJ e USDZ usam metros. STL, DXF e IFC4 usam milímetros. Para levar a textura ao OBJ, baixe o MTL e o JPG na mesma pasta. O modelo pode ser aberto no Blender com o arquivo BLEND. O DXF contém planta, frente e lateral. O [relatório IFC4](catalogo-ifc-formas.json) registra a leitura independente de cada malha e o erro dimensional após reconstrução. A validação pelo IfcOpenShell não inclui abrir no Revit. Os arquivos desta pasta são separados do conversor de SketchUp da primeira coleção.

Use para estudos de projeto, apresentação e render com crédito à ArboREAL. Consulte as [condições de uso](RIGHTS.md). O desenho não é executivo nem autoriza fabricação comercial.

## Como gerar os arquivos

Com a raiz do repositório como diretório de trabalho, use Blender 5.3 e Python 3.12. O processo usa as texturas da pasta models e o exportador IFC da pasta bim. Execute em cópia de trabalho, pois os arquivos desta coleção serão substituídos. Os metadados e identificadores de exportação podem variar entre execuções.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -r bim/requirements.txt
BLENDER="$(command -v blender)" PYTHON="$PWD/.venv/bin/python" bash formas/construir.sh
cd formas
shasum -a 256 -c SHA256SUMS
```

## Arquivos por referência

| Estudo | Medidas em cm | Arquivos |
|---|---|---|
| [Banco Arboreal em tora](images/tora-40-ambient.jpg) | 40 × 40 × 45 | [GLB](models/tora-40.glb) · [OBJ](models/tora-40.obj) · [STL](models/tora-40.stl) · [BLEND](models/tora-40.blend) · [DXF](models/tora-40.dxf) · [IFC](ifc/tora-40.ifc) · [USDZ](models/tora-40.usdz) |
| [Banco Arboreal com laterais inteiras](images/ponte-275-ambient.jpg) | 275 × 70 × 46 | [GLB](models/ponte-275.glb) · [OBJ](models/ponte-275.obj) · [STL](models/ponte-275.stl) · [BLEND](models/ponte-275.blend) · [DXF](models/ponte-275.dxf) · [IFC](ifc/ponte-275.ifc) · [USDZ](models/ponte-275.usdz) |
| [Mesa de centro Arboreal em meia esfera](images/semente-29-ambient.jpg) | 29 × 29 × 23 | [GLB](models/semente-29.glb) · [OBJ](models/semente-29.obj) · [STL](models/semente-29.stl) · [BLEND](models/semente-29.blend) · [DXF](models/semente-29.dxf) · [IFC](ifc/semente-29.ifc) · [USDZ](models/semente-29.usdz) |
| [Mesa de centro Arboreal em meia esfera baixa](images/semente-43-ambient.jpg) | 43 × 43 × 22 | [GLB](models/semente-43.glb) · [OBJ](models/semente-43.obj) · [STL](models/semente-43.stl) · [BLEND](models/semente-43.blend) · [DXF](models/semente-43.dxf) · [IFC](ifc/semente-43.ifc) · [USDZ](models/semente-43.usdz) |
| [Mesa de centro Arboreal de topo ovalado](images/semente-49-ambient.jpg) | 49,5 × 48,5 × 30 | [GLB](models/semente-49.glb) · [OBJ](models/semente-49.obj) · [STL](models/semente-49.stl) · [BLEND](models/semente-49.blend) · [DXF](models/semente-49.dxf) · [IFC](ifc/semente-49.ifc) · [USDZ](models/semente-49.usdz) |
| [Mesa redonda Arboreal de madeira maciça](images/disco-180-ambient.jpg) | 180 × 180 × 75 | [GLB](models/disco-180.glb) · [OBJ](models/disco-180.obj) · [STL](models/disco-180.stl) · [BLEND](models/disco-180.blend) · [DXF](models/disco-180.dxf) · [IFC](ifc/disco-180.ifc) · [USDZ](models/disco-180.usdz) |
| [Mesa de jantar redonda Arboreal](images/disco-160-ambient.jpg) | 160 × 160 × 75 | [GLB](models/disco-160.glb) · [OBJ](models/disco-160.obj) · [STL](models/disco-160.stl) · [BLEND](models/disco-160.blend) · [DXF](models/disco-160.dxf) · [IFC](ifc/disco-160.ifc) · [USDZ](models/disco-160.usdz) |
| [Mesa de jantar Arboreal em fatia de tora](images/fatia-130-ambient.jpg) | 130 × 126 × 75 | [GLB](models/fatia-130.glb) · [OBJ](models/fatia-130.obj) · [STL](models/fatia-130.stl) · [BLEND](models/fatia-130.blend) · [DXF](models/fatia-130.dxf) · [IFC](ifc/fatia-130.ifc) · [USDZ](models/fatia-130.usdz) |
| [Mesa de jantar Arboreal de contorno natural](images/fatia-122-ambient.jpg) | 122 × 120 × 75 | [GLB](models/fatia-122.glb) · [OBJ](models/fatia-122.obj) · [STL](models/fatia-122.stl) · [BLEND](models/fatia-122.blend) · [DXF](models/fatia-122.dxf) · [IFC](ifc/fatia-122.ifc) · [USDZ](models/fatia-122.usdz) |
| [Mesa orgânica Arboreal de cantos arredondados](images/triangulo-175-ambient.jpg) | 175 × 147 × 75 | [GLB](models/triangulo-175.glb) · [OBJ](models/triangulo-175.obj) · [STL](models/triangulo-175.stl) · [BLEND](models/triangulo-175.blend) · [DXF](models/triangulo-175.dxf) · [IFC](ifc/triangulo-175.ifc) · [USDZ](models/triangulo-175.usdz) |
| [Mesa de centro Arboreal em gota](images/gota-70-ambient.jpg) | 70 × 30 × 31 | [GLB](models/gota-70.glb) · [OBJ](models/gota-70.obj) · [STL](models/gota-70.stl) · [BLEND](models/gota-70.blend) · [DXF](models/gota-70.dxf) · [IFC](ifc/gota-70.ifc) · [USDZ](models/gota-70.usdz) |
| [Mesa de centro Arboreal em grão](images/grao-70-ambient.jpg) | 70 × 35 × 23,5 | [GLB](models/grao-70.glb) · [OBJ](models/grao-70.obj) · [STL](models/grao-70.stl) · [BLEND](models/grao-70.blend) · [DXF](models/grao-70.dxf) · [IFC](ifc/grao-70.ifc) · [USDZ](models/grao-70.usdz) |
| [Mesa de centro Arboreal de prancha baixa](images/prancha-80-ambient.jpg) | 80 × 40 × 31 | [GLB](models/prancha-80.glb) · [OBJ](models/prancha-80.obj) · [STL](models/prancha-80.stl) · [BLEND](models/prancha-80.blend) · [DXF](models/prancha-80.dxf) · [IFC](ifc/prancha-80.ifc) · [USDZ](models/prancha-80.usdz) |
| [Aparador Arboreal de tampo amplo](images/amplo-145-ambient.jpg) | 145 × 66 × 75 | [GLB](models/amplo-145.glb) · [OBJ](models/amplo-145.obj) · [STL](models/amplo-145.stl) · [BLEND](models/amplo-145.blend) · [DXF](models/amplo-145.dxf) · [IFC](ifc/amplo-145.ifc) · [USDZ](models/amplo-145.usdz) |
| [Aparador longo Arboreal de bordas naturais](images/amplo-280-ambient.jpg) | 280 × 73 × 75 | [GLB](models/amplo-280.glb) · [OBJ](models/amplo-280.obj) · [STL](models/amplo-280.stl) · [BLEND](models/amplo-280.blend) · [DXF](models/amplo-280.dxf) · [IFC](ifc/amplo-280.ifc) · [USDZ](models/amplo-280.usdz) |
| [Mesa de centro Arboreal com pés em grampo](images/fatia-44-ambient.jpg) | 44 × 38 × 38 | [GLB](models/fatia-44.glb) · [OBJ](models/fatia-44.obj) · [STL](models/fatia-44.stl) · [BLEND](models/fatia-44.blend) · [DXF](models/fatia-44.dxf) · [IFC](ifc/fatia-44.ifc) · [USDZ](models/fatia-44.usdz) |
| [Mesa de centro Arboreal em bloco orgânico](images/trevo-125-ambient.jpg) | 125 × 125 × 34 | [GLB](models/trevo-125.glb) · [OBJ](models/trevo-125.obj) · [STL](models/trevo-125.stl) · [BLEND](models/trevo-125.blend) · [DXF](models/trevo-125.dxf) · [IFC](ifc/trevo-125.ifc) · [USDZ](models/trevo-125.usdz) |
| [Mesa de jantar compacta Arboreal](images/natural-120-ambient.jpg) | 120 × 107 × 75 | [GLB](models/natural-120.glb) · [OBJ](models/natural-120.obj) · [STL](models/natural-120.stl) · [BLEND](models/natural-120.blend) · [DXF](models/natural-120.dxf) · [IFC](ifc/natural-120.ifc) · [USDZ](models/natural-120.usdz) |
| [Banco Curva Arboreal em madeira maciça](images/dobra-445-ambient.jpg) | 445 × 45 × 45 | [GLB](models/dobra-445.glb) · [OBJ](models/dobra-445.obj) · [STL](models/dobra-445.stl) · [BLEND](models/dobra-445.blend) · [DXF](models/dobra-445.dxf) · [IFC](ifc/dobra-445.ifc) · [USDZ](models/dobra-445.usdz) |
| [Aparador Arboreal em dois níveis](images/degrau-355-ambient.jpg) | 355 × 47 × 90 | [GLB](models/degrau-355.glb) · [OBJ](models/degrau-355.obj) · [STL](models/degrau-355.stl) · [BLEND](models/degrau-355.blend) · [DXF](models/degrau-355.dxf) · [IFC](ifc/degrau-355.ifc) · [USDZ](models/degrau-355.usdz) |
| [Mesa de centro Arboreal em arco](images/arco-120-ambient.jpg) | 120 × 36 × 46 | [GLB](models/arco-120.glb) · [OBJ](models/arco-120.obj) · [STL](models/arco-120.stl) · [BLEND](models/arco-120.blend) · [DXF](models/arco-120.dxf) · [IFC](ifc/arco-120.ifc) · [USDZ](models/arco-120.usdz) |
| [Poltrona Arboreal com encosto suspenso](images/poltrona-61-ambient.jpg) | 61 × 56 × 72 | [GLB](models/poltrona-61.glb) · [OBJ](models/poltrona-61.obj) · [STL](models/poltrona-61.stl) · [BLEND](models/poltrona-61.blend) · [DXF](models/poltrona-61.dxf) · [IFC](ifc/poltrona-61.ifc) · [USDZ](models/poltrona-61.usdz) |
| [Poltrona Arboreal com braços inteiros](images/poltrona-75-ambient.jpg) | 75 × 73 × 68 | [GLB](models/poltrona-75.glb) · [OBJ](models/poltrona-75.obj) · [STL](models/poltrona-75.stl) · [BLEND](models/poltrona-75.blend) · [DXF](models/poltrona-75.dxf) · [IFC](ifc/poltrona-75.ifc) · [USDZ](models/poltrona-75.usdz) |
| [Sofá de canto Arboreal em madeira maciça](images/canto-300-ambient.jpg) | 300 × 260 × 77 | [GLB](models/canto-300.glb) · [OBJ](models/canto-300.obj) · [STL](models/canto-300.stl) · [BLEND](models/canto-300.blend) · [DXF](models/canto-300.dxf) · [IFC](ifc/canto-300.ifc) · [USDZ](models/canto-300.usdz) |
