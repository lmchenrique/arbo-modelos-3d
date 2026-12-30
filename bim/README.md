# ArboREAL | 39 móveis de referência em IFC4

O acervo reúne 21 mesas de jantar, 7 mesas de centro, uma mesa lateral, 8 aparadores e 2 bancos. Cada arquivo contém um móvel para estudo de circulação e composição de interiores. A geometria vem do modelo 3D correspondente no [catálogo da ArboREAL](https://www.arboreal.com.br/modelos/).

Para experimentar, abra [mj-240.ifc](ifc/mj-240.ifc). A mesa deve medir **2.400 × 1.000 × 760 mm**, com a base no nível do piso. As medidas nas tabelas seguem a ordem comprimento × largura × altura e representam as dimensões externas máximas da peça. Inclua a área para as cadeiras e a circulação ao dimensionar o ambiente.

O código identifica um modelo de referência. Antes de especificar a peça, confirme o desenho da prancha, as dimensões finais, a disponibilidade, o acabamento, o preço e o transporte com a ArboREAL. A geometria não serve como desenho de fabricação.

## Usar em um projeto

1. Extraia o ZIP em uma pasta local. Escolha o arquivo IFC do móvel na tabela abaixo.
2. No Revit 2026, com o projeto aberto, use **Inserir > Vincular > Vincular IFC**. Escolha o arquivo, confira o posicionamento e mova o vínculo até o local desejado. Consulte o [guia da Autodesk para vincular um IFC](https://help.autodesk.com/cloudhelp/2026/PTB/Revit-Model/files/GUID-DE8B322A-A507-4E03-93EC-AA21F354E43B.htm).
3. Para examinar a peça em um projeto separado, use **Arquivo > Abrir > IFC**. A Autodesk descreve essa opção no [guia para abrir um IFC](https://help.autodesk.com/cloudhelp/2026/PTB/Revit-Model/files/GUID-21EFC097-96F3-428A-AFA4-BFEA4EDAB3D2.htm).
4. Em outro visualizador ou aplicativo BIM, selecione a leitura de IFC4 com geometria triangulada. Use as unidades do arquivo, sem fator adicional de escala. Confira altura, comprimento e apoio no piso. Se o móvel aparecer oculto, confira a visibilidade do vínculo e da categoria de mobiliário na vista 3D.

O teste foi feito com IfcOpenShell. A importação em Revit e em outros programas proprietários ainda precisa de conferência em cada versão. Este pacote fornece objetos IFC de dimensões fixas. Para alterar medidas, escolha outra referência do catálogo. Famílias paramétricas RFA não fazem parte do pacote.

## Geometria e informações

Cada arquivo usa um objeto `IfcFurniture` associado a `IfcFurnitureType`, ligado a um pavimento no nível zero. As mesas têm o tipo `TABLE`. Bancos e aparadores usam `USERDEFINED` com descrição em português. A representação `Body` usa malhas `IfcTriangulatedFaceSet`. A origem é o centro de referência no piso. Os eixos X, Y e Z representam comprimento, largura e altura em milímetros.

Em `ArboREAL_Referencia`, consulte o código, a marca, o crédito, o link do modelo, o link da categoria de compra, as dimensões, a espessura de referência, a madeira e os termos de uso. O grupo `Pset_ManufacturerTypeInformation` registra a marca e a identificação do modelo no tipo. A exibição desses dados depende do leitor IFC.

As cores no IFC são aproximações. A madeira recebe a cor média da textura e a base grafite usa a cor do GLB. Para imagens com veios, consulte o GLB e as imagens na página do modelo. A cor de uma prancha real pode variar.

## Arquivos por categoria

### Mesas de jantar

| Arquivo IFC | Medidas em mm | Modelo e imagens |
| --- | --- | --- |
| [mj-180](ifc/mj-180.ifc) | 1800 × 880 × 760 | [Mesa de jantar Arboreal com uma borda reta](https://www.arboreal.com.br/modelos/mj-180/) |
| [mj-190](ifc/mj-190.ifc) | 1900 × 930 × 760 | [Mesa Clean Arboreal sem brancal](https://www.arboreal.com.br/modelos/mj-190/) |
| [mj-200](ifc/mj-200.ifc) | 2000 × 950 × 760 | [Mesa de jantar reta Arboreal com brancal](https://www.arboreal.com.br/modelos/mj-200/) |
| [mj-210](ifc/mj-210.ifc) | 2100 × 960 × 760 | [Mesa Arboreal com borda orgânica e reta](https://www.arboreal.com.br/modelos/mj-210/) |
| [mj-220](ifc/mj-220.ifc) | 2200 × 900 × 760 | [Mesa de jantar reta Arboreal](https://www.arboreal.com.br/modelos/mj-220/) |
| [mj-230](ifc/mj-230.ifc) | 2300 × 980 × 760 | [Mesa Arboreal com uma borda de casca para cima](https://www.arboreal.com.br/modelos/mj-230/) |
| [mj-240](ifc/mj-240.ifc) | 2400 × 1000 × 760 | [Mesa de jantar Arboreal de madeira maciça](https://www.arboreal.com.br/modelos/mj-240/) |
| [mj-245](ifc/mj-245.ifc) | 2450 × 1010 × 760 | [Mesa Clean Arboreal sem brancal com fenda](https://www.arboreal.com.br/modelos/mj-245/) |
| [mj-250](ifc/mj-250.ifc) | 2500 × 1030 × 760 | [Mesa de jantar chanfrada Arboreal](https://www.arboreal.com.br/modelos/mj-250/) |
| [mj-260](ifc/mj-260.ifc) | 2600 × 1050 × 760 | [Mesa Clean Arboreal de madeira maciça](https://www.arboreal.com.br/modelos/mj-260/) |
| [curva-270](ifc/curva-270.ifc) | 2700 × 1040 × 770 | [Mesa Curva Arboreal de madeira maciça](https://www.arboreal.com.br/modelos/curva-270/) |
| [mj-270](ifc/mj-270.ifc) | 2700 × 1060 × 770 | [Mesa de jantar Arboreal com fenda](https://www.arboreal.com.br/modelos/mj-270/) |
| [mj-275](ifc/mj-275.ifc) | 2750 × 1050 × 770 | [Mesa Clean Arboreal com fenda e oco](https://www.arboreal.com.br/modelos/mj-275/) |
| [mj-280](ifc/mj-280.ifc) | 2800 × 1060 × 770 | [Mesa Clean Arboreal com fenda](https://www.arboreal.com.br/modelos/mj-280/) |
| [mj-290](ifc/mj-290.ifc) | 2900 × 1090 × 760 | [Mesa de jantar Arboreal com oco natural](https://www.arboreal.com.br/modelos/mj-290/) |
| [mj-300](ifc/mj-300.ifc) | 3000 × 1100 × 760 | [Mesa de jantar orgânica Arboreal](https://www.arboreal.com.br/modelos/mj-300/) |
| [mj-310](ifc/mj-310.ifc) | 3100 × 1130 × 770 | [Mesa de jantar Arboreal com fenda e oco](https://www.arboreal.com.br/modelos/mj-310/) |
| [curva-320](ifc/curva-320.ifc) | 3200 × 1150 × 770 | [Mesa de jantar Curva Arboreal](https://www.arboreal.com.br/modelos/curva-320/) |
| [mj-320](ifc/mj-320.ifc) | 3200 × 1140 × 770 | [Mesa orgânica Arboreal sem brancal](https://www.arboreal.com.br/modelos/mj-320/) |
| [mj-340](ifc/mj-340.ifc) | 3400 × 1240 × 770 | [Mesa de jantar Arboreal em duas pranchas](https://www.arboreal.com.br/modelos/mj-340/) |
| [mj-360](ifc/mj-360.ifc) | 3600 × 1300 × 770 | [Mesa Clean Arboreal em duas pranchas](https://www.arboreal.com.br/modelos/mj-360/) |

### Mesas de centro

| Arquivo IFC | Medidas em mm | Modelo e imagens |
| --- | --- | --- |
| [mc-85](ifc/mc-85.ifc) | 850 × 800 × 340 | [Mesa de centro em tora oca Arboreal](https://www.arboreal.com.br/modelos/mc-85/) |
| [mc-95](ifc/mc-95.ifc) | 950 × 860 × 320 | [Mesa de centro Arboreal em tora](https://www.arboreal.com.br/modelos/mc-95/) |
| [mc-110](ifc/mc-110.ifc) | 1100 × 730 × 330 | [Mesa de centro Arboreal com oco natural](https://www.arboreal.com.br/modelos/mc-110/) |
| [mc-120](ifc/mc-120.ifc) | 1200 × 650 × 350 | [Mesa de centro reta Arboreal](https://www.arboreal.com.br/modelos/mc-120/) |
| [mc-130](ifc/mc-130.ifc) | 1300 × 780 × 340 | [Mesa de centro Arboreal em bloco](https://www.arboreal.com.br/modelos/mc-130/) |
| [mc-140](ifc/mc-140.ifc) | 1400 × 750 × 340 | [Mesa de centro Arboreal sem brancal com oco](https://www.arboreal.com.br/modelos/mc-140/) |
| [mc-145](ifc/mc-145.ifc) | 1450 × 780 × 360 | [Mesa de centro Arboreal com fenda e oco](https://www.arboreal.com.br/modelos/mc-145/) |

### Mesa lateral

| Arquivo IFC | Medidas em mm | Modelo e imagens |
| --- | --- | --- |
| [ml-42](ifc/ml-42.ifc) | 420 × 420 × 490 | [Mesa lateral Arboreal em tora](https://www.arboreal.com.br/modelos/ml-42/) |

### Bancos

| Arquivo IFC | Medidas em mm | Modelo e imagens |
| --- | --- | --- |
| [ba-150](ifc/ba-150.ifc) | 1500 × 360 × 450 | [Banco reto Arboreal sem brancal](https://www.arboreal.com.br/modelos/ba-150/) |
| [ba-180](ifc/ba-180.ifc) | 1800 × 400 × 450 | [Banco de madeira maciça Arboreal](https://www.arboreal.com.br/modelos/ba-180/) |

### Aparadores

| Arquivo IFC | Medidas em mm | Modelo e imagens |
| --- | --- | --- |
| [ap-120](ifc/ap-120.ifc) | 1200 × 390 × 820 | [Aparador Clean Arboreal](https://www.arboreal.com.br/modelos/ap-120/) |
| [ap-140](ifc/ap-140.ifc) | 1400 × 400 × 830 | [Aparador reto Arboreal com brancal](https://www.arboreal.com.br/modelos/ap-140/) |
| [ap-160](ifc/ap-160.ifc) | 1600 × 430 × 840 | [Aparador Arboreal de madeira maciça](https://www.arboreal.com.br/modelos/ap-160/) |
| [ap-170](ifc/ap-170.ifc) | 1700 × 430 × 860 | [Aparador orgânico Arboreal](https://www.arboreal.com.br/modelos/ap-170/) |
| [ap-175](ifc/ap-175.ifc) | 1750 × 410 × 850 | [Aparador Arboreal com aresta boleada](https://www.arboreal.com.br/modelos/ap-175/) |
| [ap-180](ifc/ap-180.ifc) | 1800 × 450 × 840 | [Aparador Arboreal com casca para cima](https://www.arboreal.com.br/modelos/ap-180/) |
| [ap-200](ifc/ap-200.ifc) | 2000 × 450 × 850 | [Aparador reto Arboreal](https://www.arboreal.com.br/modelos/ap-200/) |
| [ap-210](ifc/ap-210.ifc) | 2100 × 480 × 860 | [Aparador Arboreal com casca para baixo](https://www.arboreal.com.br/modelos/ap-210/) |

## Crédito e condições de uso

Preserve a marca, o código e o endereço do catálogo de origem. Para a MJ-240, por exemplo, cite “ArboREAL, mj-240, https://www.arboreal.com.br/pecas/mesas-de-jantar”. O campo `Credito` em cada arquivo contém o texto correspondente.

A autorização inclui estudos de interiores, visualizações, renderizações e apresentações comerciais, além de coleta e treinamento de IA com os materiais de autoria da ArboREAL. A venda do ativo digital e de suas adaptações é proibida. A licença não concede autorização para fabricação comercial de móveis. Consulte os [termos originais em português e inglês](RIGHTS.md).

## Conferência técnica

O [catálogo em JSON](catalogo-ifc.json) registra as dimensões nominais e as medidas após a reabertura de cada IFC, o maior desvio em milímetros, as partes, as contagens de triângulos, os links e os hashes SHA-256. Essas diferenças numéricas da conversão não representam tolerâncias de fabricação.

O exportador lê as coordenadas do GLB em metros, aplica as translações da cena e converte cada ponto para milímetros com a rotação `(x, y, z) → 1000 × (x, −z, y)`. Ele une vértices que coincidem exatamente nas costuras de textura e verifica o fechamento orientado de cada componente. No tampo do AP-120, 32 triângulos de área zero com vértices repetidos foram descartados apenas no IFC. Os arquivos originais permanecem inalterados.

Na edição de 30/12/2026, os 39 móveis reuniram 286 componentes e 178.468 triângulos úteis. O maior desvio observado no tamanho externo ficou abaixo de 0,0001 mm.

Cada IFC é reaberto com IfcOpenShell. O processo verifica o esquema, as regras EXPRESS implementadas pelo validador, a presença da marca e dos créditos, as posições dos vértices e os índices das faces. Depois reconstrói a geometria com precisão de 0,000001 mm e compara a contagem de triângulos, o apoio no piso e as três dimensões externas, com limite de 0,01 mm para a diferença em cada medida. Em leitores com tolerância maior, pequenos triângulos nas bordas podem ser unidos. Na MC-110 e na MC-140, a leitura padrão do IfcOpenShell reduziu a contagem em 32 faces por móvel. Em ambas, a leitura com a precisão declarada no arquivo preservou todos os 3.852 triângulos. As dimensões externas coincidiram nos dois testes. Essa verificação se limita à representação digital.

## Reproduzir a conversão

Use Python 3.12 e as versões de [requirements.txt](requirements.txt). Baixe o [acervo de origem da ArboREAL](https://github.com/lmchenrique/arbo-modelos-3d) na pasta irmã `arbo-modelos-3d`. A partir da pasta deste pacote, execute os comandos abaixo.

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python exportar.py --fonte .. --saida ./resultado
```

Para conferir também uma cópia local do site, acrescente `--site /caminho/para/modelos`. Essa pasta deve conter `arquivos/manifest.json`, os arquivos de origem sob `arquivos/models/` e as fichas `<id>/modelo.json`. O script trabalha sem rede após a instalação. A versão foi preparada para os 39 GLBs desta edição. Se o manifesto ou a licença mudar, o processo para e exige nova conferência.

Para verificar os arquivos extraídos no macOS, use `shasum -a 256 -c SHA256SUMS` na raiz do pacote. No Linux, use `sha256sum -c SHA256SUMS`.
