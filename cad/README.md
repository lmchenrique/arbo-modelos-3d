# ArboREAL em CAD

[Baixar os 97 pares DWG](https://www.arboreal.com.br/modelos/arquivos/dwg/arboreal-dwg-97.zip) · [Índice com medidas em mm e SHA-256 dos arquivos](https://www.arboreal.com.br/modelos/arquivos/dwg/catalogo.json) · [Biblioteca e dimensões](https://www.arboreal.com.br/modelos/)

## Inserção

Abra o desenho ou insira o DWG como bloco no projeto. O arquivo usa milímetros. Para uma sala desenhada em metros, confira se o programa converte as unidades. Na mesa MJ-240, o lado maior deve medir 2,40 m. Se o programa não converter, aplique fator 0,001 uma única vez. Enquadre todas as entidades se a vista inicial estiver distante.

* Em 2D, os contornos fechados de planta, frente e lateral ficam em camadas separadas. Mantenha apenas PLANTA para distribuir os móveis. A origem fica no centro do retângulo de referência da planta. A camada LEGENDA identifica o modelo.
* Em 3D, a malha de faces triangulares começa em Z igual a zero, sem texturas. Use uma vista isométrica. Nas bases avulsas, confira o tampo separadamente. Nos tampos, Z igual a zero corresponde à face inferior, a altura é a espessura e o arquivo não inclui os pés. Para renderizar com materiais, prefira GLB ou BLEND na página do modelo.
* Para circular ao redor da mesa, desenhe o espaço necessário para as cadeiras, marque a abertura das portas e confira o trecho mais estreito da passagem. As três projeções são estudos de implantação. O móvel entregue pode ter bordas, medidas, apoios e veios diferentes. Confira a oferta e peça a validação do projeto antes da compra.

Há 39 padrões e 58 estudos de forma. O código do modelo identifica o desenho de referência. Para selecionar uma peça à venda consulte modelo_id no [catálogo da loja](https://www.arboreal.com.br/catalogo-ia/catalogo.json) e valide SKU, medidas, preço e disponibilidade. Em arquivos, dwg traz as vistas e dwg_3d a malha. Registre o crédito ArboREAL, o identificador e a URL de origem. Sem autorização de fabricação ou revenda dos arquivos. Veja RIGHTS.md.

## English

Insert the DWG as a block or open it directly. Both folders use millimeters. Check the long side of MJ-240 against 2.40 m in your room. If the host does not convert units, scale by 0.001 once for a meter-based project. In the 2D file, keep PLANTA for the top view, FRENTE for the front, LATERAL for the side. Hide LEGENDA to remove labels. The 3D file is an untextured triangular mesh with its bottom at Z = 0. Tabletops exclude supports. Use GLB or BLEND from the model page for materials. Check clearances and the actual SKU dimensions separately. Credit ArboREAL with the model ID and source URL. For design reference only. No fabrication or asset resale.

## Reprodução e testes

Na raiz do repositório use Python 3.12, requirements.txt, ezdxf 1.4.5 e os executáveis dxf2dwg e dwg2dxf do GNU LibreDWG 0.15. Para a segunda conferência, indique o caminho do dwg2dxf do LibreCAD/libdxfrw, revisão 6cedeb517e184abb63012b7691575e94ee586cad. Trabalhe em uma pasta de saída nova.

```sh
python3 cad/gerar.py saida
python3 cad/auditar.py saida --saida leitura-gnu.json
python3 cad/auditar.py saida --libdxfrw /caminho/libdxfrw/dwg2dxf --saida leitura-independente.json
```

O conversor pode avisar sobre o identificador 0x1F na importação do DXF intermediário. Confira a saída com ambos os leitores. Nos 194 arquivos publicados, ambos preservaram unidade, coordenadas, legendas e contornos. ACadSharp 3.8.67 também abriu os 194 DWG. Foram omitidos 32 triângulos sem área útil do AP-120. O teste não incluiu uma sessão do AutoCAD. A validação trata de posicionamento e escala, sem certificar uso executivo.
