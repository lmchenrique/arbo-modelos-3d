# ArboREAL no Revit

Para especificar os móveis em um projeto, [baixe os 97 IFC4](https://img.arboreal.com.br/arbo-arch/bim-97-v1/arboreal-ifc4-97.zip) e consulte o [guia de escala](IFC.md). Os arquivos representam 39 padrões da fábrica e 58 estudos de forma. Confirme a peça de estoque antes de fechar a proposta.

## Piloto para criar famílias com pyRevit

[Baixar extensão com 97 STL](https://img.arboreal.com.br/arbo-arch/bim-97-v1/arboreal-pyrevit-97.zip) · [Índice com tamanhos e SHA-256 dos pacotes](https://img.arboreal.com.br/arbo-arch/bim-97-v1/catalogo-bim.json) · [Ler o código](script.py)

A extensão ainda precisa ser testada no Revit. O ZIP não contém famílias RFA prontas. O botão foi escrito para Windows, Revit 2026 e pyRevit com IronPython 2.7. Cada referência tem tamanho fixo. Alterar um campo de medida não redimensiona a malha.

1. Confira o SHA-256 do ZIP no índice, extraia para uma pasta local e revise o código. Copie a pasta `ArboREAL.extension` inteira para uma pasta de extensões configurada no pyRevit. Não substitua uma instalação existente. Recarregue o pyRevit.
2. Em ambiente de teste, acione **ArboREAL / Acervo / Famílias ArboREAL**. Escolha só `mj-240` na primeira execução. Selecione um modelo de família vazio, da categoria Mobiliário, com extensão `.rft`, sem tipos nomeados e com uma vista 3D ou planta. Escolha uma pasta local de saída com caminho curto.
3. Leia `relatorio.json` na nova pasta. O botão verifica o STL, importa em milímetros, registra a referência e tenta salvar e reabrir a família. Confere dimensões, cota do piso com tolerância de 1 mm e parâmetros. Apenas os arquivos aprovados passam para `familias`. Não use arquivos de `intermediarios_nao_validados`.
4. Carregue a família aprovada em um projeto de teste. Confira em planta e corte se a mesa mede 2.400 × 1.000 × 760 mm, se os pés tocam o piso e se o código e o link levam à ficha correta. Confira também a visibilidade antes de ampliar o lote. Se a importação falhar, registre a versão, a etapa e o código do modelo e use a referência IFC.

Os STL das cópias de importação foram conferidos com os IFC. No aparador `ap-120`, a cópia omite 32 triângulos de área zero. Arestas curtas podem inviabilizar uma importação. Mantenha o crédito à ArboREAL, o código e o endereço da ficha. Consulte `RIGHTS.md` no ZIP ou na raiz do repositório. O uso para fabricação e a revenda dos arquivos ficam excluídos.

## English

[Download the experimental pyRevit extension](https://img.arboreal.com.br/arbo-arch/bim-97-v1/arboreal-pyrevit-97.zip). No ready-made RFA files are included. This prototype still needs in-app testing. It targets Windows, Revit 2026 and pyRevit with IronPython 2.7. Geometry is fixed. Dimensions are descriptive.

Verify the ZIP against the linked index and review the code. Extract the entire `ArboREAL.extension` into a configured extension directory and reload pyRevit. In a test environment run the ArboREAL button for `mj-240` only. Pick an empty Furniture RFT with no named types, a 3D or plan view, and a short local output path. Check `relatorio.json` and use only files from `familias`. Verify dimensions (2,400 × 1,000 × 760 mm), floor contact, ID, source link and visibility in a test project. Use the [IFC package](IFC.md) if the import fails. Credit ArboREAL and retain the ID and source URL. No manufacturing rights or asset resale.

## Referências técnicas e reprodução

[Importação STL](https://help.autodesk.com/cloudhelp/2026/ENU/Revit-API-MainReference/files/html/3a99879a-efe1-8611-01c3-2de9af62341f.htm) · [Opções de importação](https://help.autodesk.com/cloudhelp/2026/ENU/Revit-API-MainReference/files/html/0e42500a-7595-5a1b-27e5-23ef168d1ebf.htm) · [Parâmetros](https://help.autodesk.com/cloudhelp/2026/ENU/Revit-API-MainReference/files/html/3ac89d60-4b71-694f-002f-125d2e6565fc.htm) · [pyRevit](https://docs.pyrevitlabs.io/7.1/extensions/)

Na pasta `revit` deste repositório, use Python 3 com NumPy e IfcOpenShell e uma cópia do diretório público do site que contenha `modelos/catalogo.json` e os IFC e STL correspondentes. Os testes locais não executam o Revit.

```sh
python3 conferir.py /caminho/public stage
python3 testar.py stage
python3 empacotar.py stage saida
```
