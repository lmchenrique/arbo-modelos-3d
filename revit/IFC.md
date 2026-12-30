# ArboREAL | 97 referências para BIM

[Catálogo 3D](https://www.arboreal.com.br/modelos/) · [Índice para integração](https://img.arboreal.com.br/arbo-arch/bim-97-v1/catalogo-bim.json) · [Direitos de uso](RIGHTS.md)

Extraia o ZIP e abra a pasta `ifc`. Cada arquivo traz uma referência de mobiliário em IFC4 e milímetros. Os 39 itens de `fabrica` representam padrões de produção. Os 58 de `referencia_visual` aproximam a forma de outras peças. Os códigos de modelo permanecem mesmo quando muda o estoque.

Para conferir a escala, comece por `mj-240.ifc`. A mesa mede 2.400 × 1.000 × 760 mm. O eixo Z é vertical e o piso está na cota zero. No Revit, confira como [vincular o IFC](https://help.autodesk.com/cloudhelp/2026/PTB/Revit-Model/files/GUID-DE8B322A-A507-4E03-93EC-AA21F354E43B.htm). Verificamos os objetos com IfcOpenShell. Teste o resultado no programa e na versão usados no escritório.

No arquivo `catalogo.json`, encontre a referência por `id`. O campo `mm` contém comprimento, largura máxima e altura do bloco. Em `url` você encontra a ficha, os estudos de pequiá e o acesso às peças correspondentes. Para concluir a compra, confirme preço, medidas, pés e disponibilidade do SKU. Os modelos têm dimensões fixas. Confirme a área de circulação com as cadeiras ocupadas. Preserve o crédito à ArboREAL, o código e o endereço da ficha. O pacote não autoriza a venda dos arquivos ou a fabricação comercial dos móveis.

## English

Extract the ZIP and open an individual file under `ifc`. All 97 IFC4 references use millimetres, with Z up and the floor at zero. Check `mj-240.ifc` at 2,400 × 1,000 × 760 mm. There are 39 factory standards and 58 approximate visual studies. We tested the geometry in IfcOpenShell. Verify each reference in your own BIM software.

Use the model ID and URL in `catalogo.json` to look up current stock. Confirm the actual product dimensions, supports, clearances, price and availability. Retain ArboREAL attribution, ID and source URL. The license excludes resale of the assets and commercial manufacture of furniture.
