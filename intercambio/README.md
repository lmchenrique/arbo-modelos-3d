# Móveis ArboREAL para SketchUp

[63 componentes SKP](https://www.arboreal.com.br/modelos/arquivos/sketchup/arboreal-skp-63.zip) · [63 modelos COLLADA](https://www.arboreal.com.br/modelos/arquivos/collada/arboreal-dae-63.zip) · [Catálogo de medidas e arquivos](https://www.arboreal.com.br/modelos/arquivos/sketchup/catalogo.json)

Escolha o SKP para trabalhar no SketchUp. Extraia o ZIP e importe um componente no projeto. As texturas já estão no arquivo. A coleção foi salva e reaberta no SketchUp Pro 2021 para Mac, versão 21.1.331. A confirmação de leitura se refere a essa versão. Para conferir a escala, a mesa MJ-240 deve ocupar 240 × 100 cm e ter 76 cm de altura. A origem fica no piso.

Se preferir COLLADA, extraia também os JPG. Mantenha as imagens ao lado dos arquivos DAE. No SketchUp, abra Arquivo > Importar e escolha COLLADA. A unidade no DAE é o metro. Os modelos MC-110, MC-140 e AP-120 têm arestas menores que 0,0254 mm. O importador 2021 simplificou alguns desses detalhes na escala original. Prefira os SKP fornecidos para esses três modelos. Neles, as partes foram importadas ampliadas e reduzidas no componente para preservar as faces. Insira o componente inteiro em escala 1:1.

A coleção reúne 39 padrões da fábrica e 24 estudos de contorno. Consulte a página do modelo para comparar as ofertas de estoque. Use as dimensões da peça real para calcular passagens e acesso. A referência MJ-245, por exemplo, tem largura de 101 cm. Um tampo de 120 cm de largura ocupa mais 9,5 cm de cada lado quando centralizado no mesmo lugar.

Ao apresentar um projeto, cite ArboREAL, o identificador e o link do modelo. Exemplo para a mesa MJ-240, [ArboREAL, MJ-240](https://www.arboreal.com.br/modelos/mj-240/). O arquivo RIGHTS.md explica as permissões para projetos, renderizações e IA. Não há cessão de exclusividade nem autorização para fabricar os móveis ou vender os ativos digitais.

## SketchUp and COLLADA

Extract the archive. Import the SKP component directly at 1:1. Textures are embedded. Each component was reopened in SketchUp Pro 2021 for Mac. For COLLADA, keep the DAE and JPEG files together. DAE uses metres with Z up. Prefer SKP for MC-110, MC-140 and AP-120 to retain the smallest edges. Check MJ-240 against its 240 × 100 × 76 cm reference dimensions. Always confirm the dimensions of the actual furniture before specifying clearances, access or delivery.

Credit ArboREAL, the model ID and the URL. These are design references. No manufacturing rights or exclusive rights are granted. See RIGHTS.md.

## Dados de integração

O catálogo JSON identifica a coleção, o código, o crédito, o endereço da ficha, as dimensões em centímetros, o número de faces reabertas e o SHA-256 dos arquivos. O link dae_zip aponta para um ZIP com a imagem local. A textura está incorporada no SKP. Para saber preço e estoque, leia o [catálogo de ofertas](https://www.arboreal.com.br/catalogo-ia/catalogo.json) e confira o SKU e o vínculo modelo_id.

O código na pasta intercambio do [repositório público](https://github.com/lmchenrique/arbo-modelos-3d) gera o COLLADA a partir dos OBJ e valida os arquivos com o esquema COLLADA 1.4.1, PyCollada e Assimp. Dentro do repositório, com as dependências de requirements.txt dessa pasta, execute os comandos abaixo. Os arquivos SKP foram gravados pelo SketchUp e são distribuídos separadamente.

```sh
python intercambio/gerar.py saida/dae
python intercambio/verificar.py saida/dae
```
