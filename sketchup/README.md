# ArboREAL | Conversor de 39 móveis para o SketchUp Desktop

**Conversor experimental, sem homologação no SketchUp.** A leitura das 39 malhas foi verificada fora do aplicativo. A gravação e a reabertura dos arquivos SKP ainda precisam de teste no SketchUp Desktop.

O [pacote da versão v1.2.0](https://github.com/lmchenrique/arbo-modelos-3d/releases/download/v1.2.0/conversor-arboreal-sketchup-39.zip) reúne o código Ruby e as malhas compactadas. Na cópia do repositório, os arquivos GLB são a fonte para montar esse ZIP localmente. As instruções estão no fim deste guia.

Para experimentar com uma mesa, use a [MJ-240](https://www.arboreal.com.br/modelos/mj-240/). A medida esperada é 2.400 × 1.000 × 760 mm, com a base apoiada no piso. O modelo de referência serve para composição de interiores. Confirme as dimensões da peça física e a disponibilidade antes de especificar a compra.

## Gerar o primeiro componente

1. Extraia todo o conteúdo do ZIP em uma pasta com permissão de escrita. Mantenha `malhas/`, `modelos.json`, `RIGHTS.md` e `arboreal_skp.rb` juntos.
2. No SketchUp Desktop 2021 ou posterior, inicie um modelo novo e deixe-o sem alterações. Mantenha fechados os projetos de trabalho. O conversor recusa arquivos já salvos ou alterados e a edição ativa de grupos.
3. Abra o Console Ruby do SketchUp. Execute a linha abaixo e selecione o arquivo `arboreal_skp.rb` desta pasta. O carregamento apenas define os métodos do conversor.

```ruby
arquivo = UI.openpanel("Selecione arboreal_skp.rb")
```

```ruby
load arquivo if arquivo && File.basename(arquivo) == "arboreal_skp.rb"
```

4. Execute a conversão de uma única peça.

```ruby
ArboREAL::ConversorSKP.exportar('mj-240')
```

5. Confira a pasta `arboreal-skp-...` indicada no console. Procure o arquivo `mj-240.skp` e o relatório `resultado.json`. Um resultado completo precisa ter `validacao` igual a `reaberto_e_conferido`. Teste a inserção do componente em um modelo novo e meça os três eixos.

## Converter o catálogo

Depois do primeiro teste, use um modelo novo sem alterações e o comando abaixo. Se reiniciar o SketchUp, carregue o arquivo Ruby novamente.

```ruby
ArboREAL::ConversorSKP.exportar
```

Cada execução cria sua própria pasta sem substituir arquivos anteriores. Para o lote completo, confira se `resultado.json` contém 39 registros, cada um com código, dimensões em milímetros, posição do piso, contagem de faces, crédito, endereço de origem e hash SHA-256 do arquivo. A gravação usa a versão do SketchUp em execução.

Se houver falha, guarde a mensagem do console e o código do móvel. Uma saída com prefixo `pendente-` ainda não passou pela reabertura e deve ficar fora do catálogo. Se algum item interromper o lote, o relatório anterior fica marcado como parcial. Antes do primeiro sucesso pode não haver relatório.

## Como a conversão foi preparada

O preparador lê os GLBs da ArboREAL, gerados pelo [script de modelagem do acervo](https://github.com/lmchenrique/arbo-modelos-3d/blob/819f77b2fe7b186dc9fb4af49f936ff0aa5dd2b7/gerar.py). Confere a marca, o tipo de referência, a licença de origem, o código, as medidas e os hashes de cada GLB com o manifesto, os metadados e as somas de referência. Aplica as translações da cena, gira os eixos e transforma metros em milímetros com `(x, y, z) → 1000 × (x, −z, y)`. A origem fica no piso, X representa comprimento, Y representa largura e Z representa altura. As superfícies mantêm a orientação das faces. A malha do AP-120 tinha 32 triângulos sem área por coincidência de vértices. Foram omitidos apenas esses triângulos.

O SketchUp trabalha internamente em polegadas. Para preservar arestas muito curtas, o conversor cria cada parte em escala ampliada 100 vezes e aplica a escala inversa ao grupo. A peça inserida deve estar em escala 1:1. Preserve a transformação desses grupos ao editar. Dois materiais de cor aproximada distinguem madeira de acabamento grafite. Para ver a textura de referência, consulte o GLB de origem no [catálogo da ArboREAL](https://www.arboreal.com.br/modelos/). [Unidades internas da API do SketchUp](https://extensions.sketchup.com/developers/sketchup_c_api/sketchup/index.html).

O conversor usa [PolygonMesh](https://ruby.sketchup.com/Geom/PolygonMesh.html) e [fill_from_mesh](https://ruby.sketchup.com/Sketchup/Entities.html#fill_from_mesh-instance_method). O código solicita a [gravação da definição como SKP](https://ruby.sketchup.com/Sketchup/ComponentDefinition.html#save_as-instance_method), desfaz a operação temporária no modelo e verifica se a definição saiu da memória do modelo antes de [recarregar o componente salvo](https://ruby.sketchup.com/Sketchup/DefinitionList.html#load-instance_method). A cada leitura, compara os vértices com os dados de origem, a quantidade de faces, o fechamento, os créditos, as medidas externas e o apoio no nível zero. A tolerância dimensional é de 0,01 mm para o arquivo digital.

## O que já foi verificado

O [relatório das fontes](validacao-fontes.json) registra o teste executado com Ruby 2.6.10. As 39 malhas reúnem 286 partes fechadas, 89.792 vértices e 178.468 triângulos úteis. A ida e a volta de escala preservaram a posição dos pontos, e o maior desvio das dimensões em relação ao manifesto foi de 0,000095 mm. Oito testes negativos verificaram a recusa de dados incorretos ou de execução fora do aplicativo.

O pacote usa a API Ruby do SketchUp Desktop. Não inclui nenhum binário ou SDK da Trimble. Nenhum teste de gravação, reabertura ou apresentação visual foi executado dentro do SketchUp.

## Repetir os testes e preparar as fontes

Para conferir as malhas sem abrir o aplicativo, use `ruby conferir_fontes.rb` no diretório extraído. O comando escreve o resultado no terminal. Para verificar os hashes no macOS, use `shasum -a 256 -c SHA256SUMS`.

Para montar o pacote a partir do [repositório do acervo](https://github.com/lmchenrique/arbo-modelos-3d), use Python 3.10 ou posterior e Ruby 2.6 ou posterior. Execute os comandos abaixo na raiz do repositório. O teste de montagem confere o ZIP numa pasta temporária e repete a leitura das malhas depois da extração. Não abre o SketchUp nem instala dependências.

```sh
python3 -B sketchup/testar.py -v
python3 -B sketchup/montar.py --fonte . --saida ../pacotes
```

O preparador exige os arquivos de origem da edição de 39 móveis. Ao atualizar o catálogo, confira as medidas, a origem e a licença antes de ajustar os hashes da edição no código. O script de montagem recusa a substituição de um ZIP diferente com o mesmo nome.

## Créditos e condições

Mantenha a marca ArboREAL, o código e o endereço de origem nas reproduções. O campo `credito` de `modelos.json` no ZIP fornece o texto de cada referência. O uso em estudos de interiores, renderizações, apresentações comerciais e treinamento de IA é permitido nos termos da [licença do pacote](RIGHTS.md). A licença não autoriza terceiros a redistribuir as malhas ou os arquivos gerados, nem a fabricar móveis a partir deles.

## English

This experimental Ruby converter targets SketchUp Desktop 2021 and later. The 39 source meshes have been checked outside SketchUp. Saving and reopening SKP files in the application remain untested. The package does not include ready-made SKP files, the SketchUp SDK or Trimble binaries.

Extract the full ZIP. In an unchanged new document, use the Ruby Console to load `arboreal_skp.rb` and run `ArboREAL::ConversorSKP.exportar('mj-240')`. Check the returned folder for `resultado.json` and a completed status of `reaberto_e_conferido`. Confirm the component measures 2,400 × 1,000 × 760 mm with Z up and its base on the floor. Only after this check, use `ArboREAL::ConversorSKP.exportar` to convert all 39 references. See the [usage restrictions](RIGHTS.md) before sharing any project outputs.
