# Mesas MJ-240 e MJ-220 com madeira real

Refaz as duas mesas a partir de peças de pequiá fotografadas na fábrica. Os modelos `mj-240` e `mj-220` do catálogo não mudam.

Arquivos em revisão, fora do catálogo:
- https://img.arboreal.com.br/arbo-arch/mj-240-r2/ficha.json
- https://img.arboreal.com.br/arbo-arch/mj-220-r2/ficha.json

## Refazer

1. Copie `cena.py` e `mult.py` de `piloto-curva-270` para uma pasta de trabalho e aponte `PILOTO` para ela. Os arquivos desta pasta vão em `p2/`, dentro dela.
2. As fotos ficam no cadastro das peças e não entram neste repositório. As câmeras já calculadas estão em `cam-mj240.npz` e `cam-mj220.npz`; elas saíram de `plano.py`, `plano2.py`, `liga.py`, `nos.py` e `cam1.py`.
3. Texturas: `placa.py mj240 4096` e `placa.py mj240 8192`, e o mesmo para `mj220`. Converta as de 8192 px para JPG.
4. Compile `skp2.c` com a API C do SketchUp 2021 (x86_64) e chame o binário de `skpbin2`.
5. No Blender 5.3: `exporta.py -- mj240 glb`, `skp` e `blend`. Depois `skp2.py mj240` monta e reabre o SKP.
6. `limpa_blend.py` tira do `.blend` o caminho da pasta pessoal. Rode antes de publicar.
7. Imagens: `rend.py -- mj240 ad|det|erp|giro`. A sala usa uma cadeira de terceiro, que não está aqui. `t2.mjs` testa no motor do Arbo Arch.

## Medidas e limites

- MJ-240: 240 x 100 x 76 cm, casca para baixo. A placa fotografada tem 230 x 100 x 6,5 cm e foi ajustada ao padrão.
- MJ-220: 220 x 90 x 76 cm, borda reta. A mesa fotografada tem as medidas do padrão.
- Pé em U de tubo 70 x 30 mm, 40 cm de largura e 70 cm de altura, pela regra de fábrica para tampos de até 100 cm. O recuo foi medido nas fotos. Confirmar antes de projeto executivo.
- A face de baixo repete a de cima. Metade da casca de um lado da MJ-240 espelha a outra metade. A fixação do pé não foi modelada.
- Referência de projeto com crédito ArboREAL. Sem direito de fabricação.
