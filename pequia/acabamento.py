"""Acabamento das peças de madeira: arestas, UV por componente e normais.

Blender 5.3. Uso: preparar(o, info, seed). Altera somente a malha recebida.

Atlas longitudinal                    Atlas radial (corte transversal, tora)
  V .200 a 1.00  faces, fibra em U      V .200 a 1.00  corte, anéis
  V .103 a .197  laterais longas        V .002 a .198  lateral, fibra em U
  V .003 a .097  seção de topo
"""

import heapq
import math
import random
import unicodedata
import zlib

import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

FACE, LATERAL, TOPO = 0, 1, 2

U_FAIXA = (0.002, 0.998)
V_PRINCIPAL = (0.2025, 0.9975)
V_LATERAL = (0.103, 0.197)
V_TOPO = (0.003, 0.097)
V_CASCA = (0.002, 0.198)

RAIO = 0.0025  # m, só em aresta viva
# Os arredondamentos do legado têm até 45 graus entre faces e não são refeitos.
ANGULO_VIVO = math.radians(50)
TOLERANCIA = 0.0003  # m, desvio aceito na caixa antes da correção exata

EIXOS = np.eye(3)


def preparar(o, info, seed):
    """Aplica arestas suaves, UV e normais no objeto de madeira recebido."""
    if o.type != "MESH" or not o.data.polygons:
        return
    if o.data.users > 1:
        o.data = o.data.copy()
    me = o.data
    antigas = me.attributes.get("custom_normal")
    if antigas is not None:
        me.attributes.remove(antigas)

    _arestas(me)
    d = _dados(me)
    nome = o.name.split(".")[0].strip().lower()
    comp = _componente(d, nome, _radial(info))
    sorte = random.Random(int(seed) * 1000003 + zlib.crc32(o.name.encode("utf-8")))
    _gravar_uv(me, _mapear(d, comp, nome, info, sorte))
    _normais(me)
    me.update()


# ---------------------------------------------------------------- informações


def _texto(v):
    v = unicodedata.normalize("NFKD", str(v or ""))
    return "".join(c for c in v if not unicodedata.combining(c)).strip().lower()


def _radial(info):
    espec = info.get("especificacao") or {}
    cut = espec.get("cut") if isinstance(espec, dict) else None
    return _texto(cut) in ("corte transversal", "tora")


def _medidas(info):
    """Comprimento, largura e altura em m. None no que não for reconhecido."""
    m = info.get("medidas_cm")
    fora = [None, None, None]
    if isinstance(m, dict):
        chaves = (("compr", "length"), ("larg", "width", "prof", "depth"), ("alt", "height"))
        for k, v in m.items():
            for i, nomes in enumerate(chaves):
                if isinstance(v, (int, float)) and any(n in _texto(k) for n in nomes):
                    fora[i] = v / 100
    elif isinstance(m, (list, tuple)):
        for i, v in enumerate(m[:3]):
            if isinstance(v, (int, float)):
                fora[i] = v / 100
    return fora


# ------------------------------------------------------------------ geometria


def _caixa(bm):
    p = np.array([v.co[:] for v in bm.verts], dtype=float)
    return p.min(axis=0), p.max(axis=0)


def _abertas(bm):
    return sum(1 for e in bm.edges if len(e.link_faces) != 2)


def _vivas(bm, raio):
    """Arestas convexas vivas, sem as que ficam em frestas estreitas."""
    vivas = [
        e
        for e in bm.edges
        if len(e.link_faces) == 2
        and e.is_convex
        and e.calc_length() > 1e-5
        and e.calc_face_angle(0.0) > ANGULO_VIVO
    ]
    if not vivas:
        return []
    pontos = []
    for i, e in enumerate(vivas):
        a, b = e.verts[0].co, e.verts[1].co
        n = min(200, max(1, int(e.calc_length() / (2 * raio))))
        pontos.extend((a.lerp(b, (k + 0.5) / n), i) for k in range(n))
    kd = KDTree(len(pontos))
    for j, (p, _) in enumerate(pontos):
        kd.insert(p, j)
    kd.balance()
    pontas = [{v.index for v in e.verts} for e in vivas]
    # Vizinhas de até dois passos são continuação do mesmo contorno.
    perto = []
    for e in vivas:
        perto.append({w.index for v in e.verts for x in v.link_edges for w in x.verts})
    ruins = set()
    for p, i in pontos:
        if i in ruins:
            continue
        for _, j, _ in kd.find_range(p, 2.4 * raio):
            k = pontos[j][1]
            if k != i and not (perto[i] & pontas[k]):
                ruins.add(i)
                break
    return [e for i, e in enumerate(vivas) if i not in ruins]


def _arestas(me):
    base = bmesh.new()
    base.from_mesh(me)
    bmesh.ops.remove_doubles(base, verts=list(base.verts), dist=1e-6)
    bmesh.ops.dissolve_degenerate(base, edges=list(base.edges), dist=1e-6)
    if not _abertas(base):
        bmesh.ops.recalc_face_normals(base, faces=list(base.faces))
    base.normal_update()
    lo, hi = _caixa(base)
    abertas = _abertas(base)
    volume = abs(base.calc_volume())
    raio = min(RAIO, 0.06 * float((hi - lo).min()))
    final = base

    for r in (raio, raio / 2, raio / 4):
        if r < 0.0003:
            break
        bm = base.copy()
        bm.verts.index_update()
        bm.normal_update()
        vivas = _vivas(bm, r)
        if not vivas:
            bm.free()
            continue
        bmesh.ops.bevel(
            bm,
            geom=vivas,
            offset=r,
            offset_type="OFFSET",
            segments=2,
            profile=0.5,
            affect="EDGES",
            clamp_overlap=True,
            material=-1,
        )
        bm.normal_update()
        a, b = _caixa(bm)
        desvio = max(np.abs(a - lo).max(), np.abs(b - hi).max())
        novo = abs(bm.calc_volume())
        if (
            np.isfinite(desvio)
            and desvio <= TOLERANCIA
            and _abertas(bm) <= abertas
            and (abertas or abs(novo - volume) <= 0.015 * max(volume, 1e-9))
        ):
            for i in range(3):
                if b[i] - a[i] > 1e-6:
                    k = (hi[i] - lo[i]) / (b[i] - a[i])
                    for v in bm.verts:
                        v.co[i] = lo[i] + (v.co[i] - a[i]) * k
            bm.normal_update()
            final = bm
            break
        bm.free()

    final.to_mesh(me)
    if final is not base:
        final.free()
    base.free()
    me.update()


# --------------------------------------------------------------------- leitura


class _Dados:
    pass


def _dados(me):
    d = _Dados()
    nv, nl, nf, ne = len(me.vertices), len(me.loops), len(me.polygons), len(me.edges)

    def ler(col, campo, n, k=1, tipo=np.float32):
        x = np.empty(n * k, dtype=tipo)
        col.foreach_get(campo, x)
        return x.reshape(n, k) if k > 1 else x

    d.co = ler(me.vertices, "co", nv, 3).astype(float)
    d.lv = ler(me.loops, "vertex_index", nl, tipo=np.int32)
    d.le = ler(me.loops, "edge_index", nl, tipo=np.int32)
    d.ini = ler(me.polygons, "loop_start", nf, tipo=np.int32)
    d.tot = ler(me.polygons, "loop_total", nf, tipo=np.int32)
    d.N = ler(me.polygons, "normal", nf, 3).astype(float)
    d.A = ler(me.polygons, "area", nf).astype(float)
    d.C = ler(me.polygons, "center", nf, 3).astype(float)
    d.ev = ler(me.edges, "vertices", ne, 2, np.int32)
    d.lf = np.empty(nl, dtype=np.int32)
    for f in range(nf):
        d.lf[d.ini[f] : d.ini[f] + d.tot[f]] = f
    d.ef = [[] for _ in range(ne)]
    for l in range(nl):
        d.ef[d.le[l]].append(int(d.lf[l]))
    return d


def _verts_face(d, f):
    return d.lv[d.ini[f] : d.ini[f] + d.tot[f]]


def _por_face(d, valor):
    """Média de um valor de vértice em cada face."""
    s = np.zeros(len(d.A))
    np.add.at(s, d.lf, valor[d.lv])
    return s / np.maximum(d.tot, 1)


def _unit(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


def _positivo(v):
    """Sentido fixo: o maior componente aponta para o lado positivo."""
    return v if v[np.argmax(np.abs(v))] >= 0 else -v


def _transversais(a):
    """Dois eixos perpendiculares a a. Para Z, devolve X e Y."""
    ref = EIXOS[0] if abs(a[0]) < 0.8 else EIXOS[1]
    e1 = _positivo(_unit(ref - a * (ref @ a)))
    return e1, _positivo(_unit(np.cross(a, e1)))


def _ext(co, e):
    p = co @ e
    return float(p.max() - p.min())


def _normalizar(p):
    lo, hi = p.min(), p.max()
    return (p - lo) / max(hi - lo, 1e-9)


# ----------------------------------------------------------- forma da peça


def _plano_dominante(d):
    melhor, area = None, -1.0
    for f in np.argsort(-d.A)[:64]:
        c = d.N @ d.N[f]
        m = np.abs(c) > 0.9985
        s = d.A[m].sum()
        if s > area * 1.0001:
            area = s
            melhor = _unit((d.N[m] * (np.sign(c[m]) * d.A[m])[:, None]).sum(axis=0))
    return melhor, area / max(d.A.sum(), 1e-12)


def _eixo_corte(d):
    """Eixo do tronco: direção com seções planas nas duas pontas."""
    candidatos = [EIXOS[2], EIXOS[0], EIXOS[1]]
    for f in np.argsort(-d.A)[:24]:
        if all(abs(d.N[f] @ c) < 0.995 for c in candidatos):
            candidatos.append(d.N[f])
    notas = []
    for c in candidatos:
        p = d.C @ c
        q = d.co @ c
        folga = 0.0005 + 0.01 * (q.max() - q.min())
        ponta = (p > q.max() - folga) | (p < q.min() + folga)
        area = d.A[(np.abs(d.N @ c) > 0.97) & ponta].sum()
        e1, e2 = _transversais(c)
        notas.append(area / max(_ext(d.co, e1) * _ext(d.co, e2), 1e-9))
    i = int(np.argmax(notas))
    if notas[0] >= 0.85 * notas[i] or notas[i] < 0.15:
        i = 0
    return _positivo(_unit(candidatos[i]))


def _quadro_tabua(d):
    """Eixos da prancha: fibra, largura e espessura."""
    t, parte = _plano_dominante(d)
    if parte < 0.08:
        ordem = np.argsort([-_ext(d.co, e) for e in EIXOS], kind="stable")
        return EIXOS[ordem[0]], EIXOS[ordem[1]], EIXOS[ordem[2]]
    t = _positivo(t)
    e1, e2 = _transversais(t)
    x, y = d.co @ e1, d.co @ e2
    ang = np.radians(np.arange(90))
    c, s = np.cos(ang)[:, None], np.sin(ang)[:, None]
    p, q = c * x + s * y, c * y - s * x
    ep, eq = np.ptp(p, axis=1), np.ptp(q, axis=1)
    i = int(np.argmin(ep * eq))
    if ep[0] * eq[0] <= 1.08 * ep[i] * eq[i]:
        i = 0
    a = math.cos(ang[i]) * e1 + math.sin(ang[i]) * e2
    w = math.cos(ang[i]) * e2 - math.sin(ang[i]) * e1
    if eq[i] > 1.12 * ep[i]:
        a, w = w, a
    return _positivo(a), _positivo(w), t


def _linha(co, s, reserva):
    """Linha de centro suave e tangente ao longo de s, de 0 a 1."""
    g = np.linspace(0, 1, 41)
    saltos = np.diff(np.unique(np.round(s, 4)))
    sigma = max(0.025, 0.6 * float(saltos.max()) if len(saltos) else 0.1)
    peso = np.exp(-0.5 * ((g[:, None] - s[None, :]) / sigma) ** 2) + 1e-12
    c = peso @ co / peso.sum(axis=1)[:, None]
    t = np.gradient(c, g, axis=0)
    n = np.linalg.norm(t, axis=1)
    t = np.where(n[:, None] > 1e-6, t / np.maximum(n, 1e-6)[:, None], reserva)
    return g, c, t


def _em(g, c, s):
    return np.stack([np.interp(s, g, c[:, i]) for i in range(3)], axis=1)


def _tangentes(g, t, s):
    v = _em(g, t, s)
    return v / np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]


def _distancias(d, viz, fontes):
    dist = np.full(len(d.co), np.inf)
    fila = []
    for v in fontes:
        dist[v] = 0.0
        fila.append((0.0, int(v)))
    heapq.heapify(fila)
    while fila:
        x, v = heapq.heappop(fila)
        if x > dist[v]:
            continue
        for w, c in viz[v]:
            if x + c < dist[w]:
                dist[w] = x + c
                heapq.heappush(fila, (x + c, w))
    return dist


def _curva(d):
    """Prancha dobrada: comprimento desenvolvido, largura e espessura."""
    notas = []
    for e in EIXOS:
        m = np.abs(d.N @ e)
        notas.append(d.A[(m < 0.12) | (m > 0.8)].sum())
    b = EIXOS[int(np.argmax(notas))]

    # Distâncias medidas no plano da dobra, sem contar o eixo da extrusão.
    delta = d.co[d.ev[:, 1]] - d.co[d.ev[:, 0]]
    peso = np.sqrt(np.maximum((delta**2).sum(axis=1) - (delta @ b) ** 2, 0)) + 1e-7
    viz = [[] for _ in d.co]
    for (i, j), c in zip(d.ev.tolist(), peso.tolist()):
        viz[i].append((j, c))
        viz[j].append((i, c))
    d0 = _distancias(d, viz, [int(np.argmin(d.co[:, 0]))])
    if not np.isfinite(d0).all():
        return None
    ia = int(np.argmax(d0))
    da = _distancias(d, viz, [ia])
    db = _distancias(d, viz, [int(np.argmax(da))])
    f = da / np.maximum(da + db, 1e-9)
    g, c, _ = _linha(d.co, f, EIXOS[0])
    ff = _por_face(d, f)
    folga = max(0.02, 0.02 * float(da.max()))

    pontas = []
    for perto, longe, zona in ((1, 6, ff < 0.25), (39, 34, ff > 0.75)):
        fora = _unit(c[perto] - c[longe])
        m = np.flatnonzero(zona & (d.N @ fora > 0.7))
        if not len(m):
            return None
        p = d.C[m] @ fora
        pontas.append(m[p > p.max() - folga])
    if d.C[pontas[0], 0].mean() > d.C[pontas[1], 0].mean():
        pontas.reverse()
    fontes = [np.unique(np.concatenate([_verts_face(d, x) for x in m])) for m in pontas]
    da, db = (_distancias(d, viz, v) for v in fontes)
    s = da / np.maximum(da + db, 1e-9)
    g, c, t = _linha(d.co, s, EIXOS[0])
    tf = _tangentes(g, t, _por_face(d, s))

    topo = np.zeros(len(d.A), dtype=bool)
    topo[np.concatenate(pontas)] = True
    plano = ~topo & (np.abs(d.N @ b) < 0.6)
    lado = np.einsum("ij,ij->i", d.N, np.cross(b, tf))
    verts = [Vector(v) for v in d.co]

    def arvore(m):
        fs = [_verts_face(d, x).tolist() for x in np.flatnonzero(m)]
        return BVHTree.FromPolygons(verts, fs) if fs else None

    cima, baixo = arvore(plano & (lado > 0.4)), arvore(plano & (lado < -0.4))
    if cima is None or baixo is None:
        return None
    dc = np.array([cima.find_nearest(v)[3] for v in verts])
    dx = np.array([baixo.find_nearest(v)[3] for v in verts])
    q = dx / np.maximum(dc + dx, 1e-9)
    esp = float(np.median(dc + dx))
    ao_longo = _normalizar(d.co @ b)
    larg = _ext(d.co, b)

    r = dict(redondo=False, s=s, comprimento=float(np.median(da + db)))
    if larg >= esp:
        r.update(w=ao_longo, largura=larg, t=q, cls=np.where(plano, FACE, LATERAL))
    else:
        r.update(w=q, largura=esp, t=ao_longo, cls=np.where(plano, LATERAL, FACE))
    r["cls"][topo] = TOPO
    return r


def _tabua(d):
    a, w, t = _quadro_tabua(d)
    cls = np.where(np.abs(d.N @ t) >= 0.6, FACE, LATERAL)
    cls[np.abs(d.N @ a) > 0.7] = TOPO
    return dict(
        redondo=False,
        s=_normalizar(d.co @ a),
        comprimento=_ext(d.co, a),
        w=_normalizar(d.co @ w),
        largura=_ext(d.co, w),
        t=_normalizar(d.co @ t),
        cls=cls,
    )


def _tronco(d, a, limite):
    e1, e2 = _transversais(a)
    return dict(
        redondo=True,
        s=_normalizar(d.co @ a),
        comprimento=_ext(d.co, a),
        x=d.co @ e1,
        y=d.co @ e2,
        cls=np.where(np.abs(d.N @ a) >= limite, TOPO, LATERAL),
    )


def _ramo(d):
    """Ramo orgânico: segue a linha de centro, mesmo curvo e afunilado."""
    meio = d.co - d.co.mean(axis=0)
    _, vet = np.linalg.eigh(meio.T @ meio)
    a = _positivo(vet[:, -1])
    s0 = _normalizar(d.co @ a)
    g, c, t = _linha(d.co, s0, a)
    passo = np.linalg.norm(np.diff(c, axis=0), axis=1) + 1e-9
    arco = np.concatenate([[0], np.cumsum(passo)])
    corda = max(float(np.linalg.norm(c[-1] - c[0])), 1e-9)
    tv = _tangentes(g, t, s0)
    tf = _tangentes(g, t, _por_face(d, s0))
    e1, _ = _transversais(a)
    u = e1 - tv * (tv @ e1)[:, None]
    u /= np.maximum(np.linalg.norm(u, axis=1), 1e-9)[:, None]
    v = np.cross(tv, u)
    r = d.co - _em(g, c, s0)
    return dict(
        redondo=True,
        s=np.interp(s0, g, arco / arco[-1]),
        comprimento=_ext(d.co, a) * max(1.0, float(arco[-1]) / corda),
        x=np.einsum("ij,ij->i", r, u),
        y=np.einsum("ij,ij->i", r, v),
        cls=np.where(np.abs(np.einsum("ij,ij->i", d.N, tf)) > 0.7, TOPO, LATERAL),
    )


def _componente(d, nome, radial):
    if nome.startswith("ramo"):
        return _ramo(d)
    if nome.startswith("curva") and not radial:
        r = _curva(d)
        if r is not None:
            return r
    if radial:
        e = np.array([_ext(d.co, x) for x in EIXOS])
        o = np.argsort(-e)
        barra = e[o[0]] > 1.8 * e[o[1]] and e[o[1]] < 2.5 * e[o[2]]
        return _tronco(d, EIXOS[o[0]] if barra else _eixo_corte(d), 0.6)
    if nome.startswith(("tronco", "tora")):
        a = _eixo_corte(d)
        e1, e2 = _transversais(a)
        if _ext(d.co, a) >= 0.75 * max(_ext(d.co, e1), _ext(d.co, e2)):
            return _tronco(d, a, 0.7)
    return _tabua(d)


# ------------------------------------------------------------------------- UV


def _faixa(f, limites):
    return limites[0] + (limites[1] - limites[0]) * np.clip(f, 0, 1)


def _ilhas(d, m):
    """Grupos de faces laterais ligadas: contorno externo e cada oco."""
    pai = {int(f): int(f) for f in np.flatnonzero(m)}

    def raiz(f):
        while pai[f] != f:
            pai[f] = pai[pai[f]]
            f = pai[f]
        return f

    for fs in d.ef:
        if len(fs) == 2 and fs[0] in pai and fs[1] in pai:
            pai[raiz(fs[0])] = raiz(fs[1])
    grupos = {}
    for f in pai:
        grupos.setdefault(raiz(f), []).append(f)
    return list(grupos.values())


def _volta(x, y):
    """Perímetro em ida e volta, sem costura. Devolve 0 a 1 e meia volta em m.

    As duas dobras ficam em vértices, para nenhuma face grande perder a textura.
    """
    x = x - (x.min() + x.max()) / 2
    y = y - (y.min() + y.max()) / 2
    ang, raio = np.arctan2(y, x), np.hypot(x, y)
    n = 96
    casa = np.floor((ang + math.pi) / (2 * math.pi) * n).astype(int) % n
    maior = np.zeros(n)
    np.maximum.at(maior, casa, raio)
    cheias = np.flatnonzero(maior > 0)
    if not len(cheias):
        return np.zeros_like(x), 1e-6
    centro = (np.arange(n) + 0.5) / n
    maior = np.interp(centro, centro[cheias], maior[cheias], period=1)
    a = centro * 2 * math.pi
    p = np.stack([maior * np.cos(a), maior * np.sin(a)], axis=1)
    p = np.vstack([p, p[:1]])
    ac = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    total = max(float(ac[-1]), 1e-9)
    pos = ((ang + math.pi) / (2 * math.pi) - 0.5 / n) % 1.0
    f = np.interp(pos, np.linspace(0, 1, n + 1), ac / total)
    f = (f - f[int(np.argmax(raio))]) % 1.0
    f[f > 1 - 1e-4] = 0.0
    meio = float(f[int(np.argmin(np.abs(f - 0.5)))])
    if not 0.2 < meio < 0.8:
        meio = 0.5
    return np.where(f <= meio, f / meio, (1 - f) / (1 - meio)), total / 2


def _mapear(d, c, nome, info, sorte):
    L, W, _ = _medidas(info)
    maior = max([m for m in _medidas(info) if m] or [0])
    uv = np.zeros((len(d.lv), 2))
    cl = c["cls"][d.lf]
    s = c["s"][d.lv]
    comp = c["comprimento"]
    vira = False

    def trecho(tamanho, referencia):
        """Início e extensão no atlas, na escala do modelo."""
        k = min(1.0, tamanho / max(referencia, tamanho, 1e-9))
        k = 1.0 if k >= 0.85 else k
        return sorte.random() * (1 - k), k

    if not c["redondo"]:
        ref_l = max(comp, maior)
        ref_w = max(c["largura"], W or 0)
        u0, ku = trecho(comp, ref_l)
        v0, kv = trecho(c["largura"], ref_w)
        # Duas pranchas: brancal nas bordas de fora, desenho trocado na junta.
        if "frontal" in nome:
            v0 = 0.0
        elif "posterior" in nome:
            v0, vira = 1.0 - kv, True
        elif ku < 1:
            vira = sorte.random() < 0.5
        fu = u0 + ku * ((1 - s) if vira else s)
        fw = v0 + kv * c["w"][d.lv]
        t = c["t"][d.lv]
        uv[:, 0] = _faixa(np.where(cl == TOPO, fw, fu), U_FAIXA)
        uv[:, 1] = np.select(
            [cl == FACE, cl == LATERAL],
            [_faixa(fw, V_PRINCIPAL), _faixa(t, V_LATERAL)],
            _faixa(t, V_TOPO),
        )
        # Nos tampos orgânicos, a transição entre topo e lateral percorre
        # uma curva. Desenvolver a espessura em uma faixa evita um corte de cor.
        if nome == "corpo" and info.get("especificacao", {}).get("cut") == "prancha":
            faixa = cl != FACE
            volta, _ = _volta(c["s"] * comp, c["w"] * c["largura"])
            uv[faixa, 0] = _faixa(volta[d.lv[faixa]], U_FAIXA)
            uv[faixa, 1] = _faixa(t[faixa], V_LATERAL)
        return uv

    radial = _radial(info)
    m = cl == TOPO
    if m.any():
        # O corte é projetado inteiro: o centro nunca passa por uma costura.
        uv[m, 0] = _faixa(_normalizar(c["x"])[d.lv[m]], U_FAIXA)
        uv[m, 1] = _faixa(_normalizar(c["y"])[d.lv[m]], V_PRINCIPAL if radial else V_TOPO)

    diam = max(np.ptp(c["x"]), np.ptp(c["y"]))
    if radial:
        ku = min(1.0, max(0.2, comp / max(diam, comp, 1e-9)))
        u0 = sorte.random() * (1 - ku)
    else:
        u0, ku = trecho(comp, max(comp, maior))
    por_face = {}
    for l, f in enumerate(d.lf.tolist()):
        por_face.setdefault(f, []).append(l)
    for ilha in _ilhas(d, c["cls"] == LATERAL):
        ls = np.array([l for f in ilha for l in por_face[f]])
        vs, volta = np.unique(d.lv[ls], return_inverse=True)
        fv, meia = _volta(c["x"][vs], c["y"][vs])
        fv = fv[volta.ravel()]
        uv[ls, 0] = _faixa(u0 + ku * s[ls], U_FAIXA)
        if radial:
            uv[ls, 1] = _faixa(fv, V_CASCA)
        else:
            v0, kv = trecho(meia, max(W or 0, meia))
            uv[ls, 1] = _faixa(v0 + kv * fv, V_PRINCIPAL)
    return uv


def _gravar_uv(me, uv):
    while len(me.uv_layers) > 1:
        me.uv_layers.remove(me.uv_layers[-1])
    camada = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="UVMap")
    camada.data.foreach_set("uv", uv.astype(np.float32).ravel())
    camada.active = True
    camada.active_render = True


# -------------------------------------------------------------------- normais


def _normais(me):
    """Normais pesadas por área: faces grandes planas, só a aresta suaviza."""
    d = _dados(me)
    nl = len(d.lv)
    me.polygons.foreach_set("use_smooth", np.ones(len(d.A), dtype=bool))
    limite = math.cos(ANGULO_VIVO)
    viva = np.array(
        [len(fs) != 2 or float(d.N[fs[0]] @ d.N[fs[1]]) < limite for fs in d.ef], dtype=bool
    )
    me.edges.foreach_set("use_edge_sharp", viva)

    canto = {(int(d.lf[l]), int(d.lv[l])): l for l in range(nl)}
    pai = list(range(nl))

    def raiz(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i

    for e in np.flatnonzero(~viva):
        f, g = d.ef[e]
        for v in d.ev[e].tolist():
            i, j = canto.get((f, v)), canto.get((g, v))
            if i is not None and j is not None:
                pai[raiz(i)] = raiz(j)

    prox = np.arange(1, nl + 1)
    ante = np.arange(-1, nl - 1)
    prox[d.ini + d.tot - 1] = d.ini
    ante[d.ini] = d.ini + d.tot - 1
    p = d.co[d.lv]
    a, b = p[prox] - p, p[ante] - p
    cos = np.einsum("ij,ij->i", a, b) / np.maximum(
        np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-12
    )
    peso = d.A[d.lf] * np.arccos(np.clip(cos, -1, 1))

    grupos = {}
    for l in range(nl):
        grupos.setdefault(raiz(l), []).append(l)
    saida = d.N[d.lf].copy()
    for ls in grupos.values():
        if len(ls) < 2:
            continue
        ls = np.array(ls)
        n, area = d.N[d.lf[ls]], d.A[d.lf[ls]]
        junto = n @ n[int(np.argmax(area))] > 0.9994
        if area[junto].sum() >= 3 * area[~junto].sum():
            v = (n[junto] * area[junto, None]).sum(axis=0)
        else:
            v = (n * peso[ls, None]).sum(axis=0)
        if np.linalg.norm(v) > 1e-12:
            saida[ls] = _unit(v)
    me.normals_split_custom_set([tuple(v) for v in saida.tolist()])
