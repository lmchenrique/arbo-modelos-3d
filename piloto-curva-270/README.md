# Piloto realista da Curva 270 (peça E8310)

Reconstrói a mesa a partir de seis fotos da fábrica. O modelo `curva-270` do catálogo não muda.

Piloto aprovado em 30/12/2026. Arquivos: https://img.arboreal.com.br/arbo-arch/curva-270-r1/ficha.json. O catálogo só passa a apontar para eles quando o site integrar a revisão.

## Refazer

1. Copie os scripts e os `.npz` para uma pasta de trabalho e aponte `PILOTO` para ela.
2. Ponha as fotos em `ref/f1.jpeg` a `ref/f6.jpeg` e crie `saida/`. As fotos ficam no cadastro da E8310 e não entram neste repositório.
3. De dentro de `ref/`, nesta ordem: `par.py`, `reforca.py`, `sfm2.py`, `alinha.py`, `perfil.py`, `mosaico.py .001`, `contorno.py`, `atlas.py 4096`, `atlas.py 8192`.
4. Compile `skp.c` com a API C do SketchUp 2021 (x86_64) e chame o binário de `skpbin`. Da pasta de trabalho: `malha.py`, `skp.py` e, no Blender 5.3, `glb.py` e `blend.py`.
5. Imagens: `ad.py`, `det.py`, `erp.py`, `sala.py`, `giro.py`. Conferência: `abre.rb` no SketchUp 2021, `v.html` e `t.mjs` no motor do Arbo Arch.

Os pontos de encaixe entre fotos foram escolhidos à mão para a E8310. Outra peça precisa de fotos e pontos próprios.

## Limites

- Escala pelo comprimento (270 cm) e pela altura (77 cm) do cadastro. Medir com trena antes de projeto executivo.
- Face de baixo do tampo e face interna da perna não aparecem nas fotos: usam a mesma madeira.
- A fixação do pé metálico não foi modelada.
- Referência de projeto com crédito ArboREAL. Sem direito de fabricação.
