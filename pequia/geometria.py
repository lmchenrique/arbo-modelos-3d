"""Geometria de três mesas de pequiá em Blender 5.3, escala 1:1 em metros.

Uso: build("mj-240", 2.40, 1.00, 0.76, 0.06, wood, steel) -> lista de objetos.

Atlas da madeira (UVMap):
  tampo e inferior  u = arco externo 0..1, v = 0.20 (frente, -Y) .. 1 (fundo, +Y)
  bordas            u = mesmo arco,        v = 0.20 (junto ao tampo) .. 0.10
  pontas            u = 0 (frente) .. 1,   v = 0.10 (face externa) .. 0
O v do tampo acompanha o contorno local: o brancal do atlas segue a borda.
Na curva, o arco começa no piso, à esquerda, e termina na ponta direita.

Só cria geometria. A chapa da base entra 1 mm na madeira, sem recortar o tampo.
"""

from collections import defaultdict
from math import ceil, cos, pi, sin, sqrt

import bpy

MODELOS = {
    "mj-220": {"natural": False, "curva": False},
    "mj-240": {"natural": True, "curva": False},
    "curva-270": {"natural": True, "curva": True},
}

PASSO = 0.0125  # distância entre estações ao longo do arco
DIVISOES = 16  # divisões do tampo na largura
SEGMENTOS = 4  # segmentos de cada arredondamento
RAIO_PONTA = 0.0025
ALCANCE_DOBRA = 0.23  # recuo em X e Z ocupado pela dobra
RAMPA_DOBRA = 0.2  # fração da dobra em que a curvatura cresce e decresce
COS_SUAVE = cos(35 * pi / 180)


# ---------------------------------------------------------------- malha


class Solido:
    """Casca fechada: vértices, faces e um UV por canto de face."""

    def __init__(self):
        self.v = []
        self.f = []
        self.uv = []

    def face(self, indices, uvs):
        self.f.append(tuple(indices))
        self.uv.append(list(uvs))

    def orientar(self):
        """Volume positivo significa normais para fora."""
        total = 0.0
        for f in self.f:
            a = self.v[f[0]]
            for i in range(1, len(f) - 1):
                b, c = self.v[f[i]], self.v[f[i + 1]]
                total += (
                    a[0] * (b[1] * c[2] - b[2] * c[1])
                    + a[1] * (b[2] * c[0] - b[0] * c[2])
                    + a[2] * (b[0] * c[1] - b[1] * c[0])
                )
        if total < 0:
            self.f = [tuple(reversed(f)) for f in self.f]
            self.uv = [list(reversed(u)) for u in self.uv]
        return self


def vetor_area(v, f):
    """Normal da face com módulo igual ao dobro da área (Newell)."""
    ox, oy, oz = v[f[0]]
    x = y = z = 0.0
    for i in range(len(f)):
        ax, ay, az = v[f[i]]
        bx, by, bz = v[f[(i + 1) % len(f)]]
        ax, ay, az = ax - ox, ay - oy, az - oz
        bx, by, bz = bx - ox, by - oy, bz - oz
        x += ay * bz - az * by
        y += az * bx - ax * bz
        z += ax * by - ay * bx
    return x, y, z


def conferir(nome, s):
    """Recusa casca aberta, orientação incoerente ou face degenerada."""
    arestas = defaultdict(int)
    for f in s.f:
        n = vetor_area(s.v, f)
        if len(set(f)) != len(f) or sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) < 1e-10:
            raise ValueError(f"{nome}: face degenerada")
        for i in range(len(f)):
            arestas[(f[i], f[(i + 1) % len(f)])] += 1
    for (a, b), n in arestas.items():
        if n != 1 or arestas.get((b, a), 0) != 1:
            raise ValueError(f"{nome}: malha aberta ou mal orientada")


def normais_de_canto(v, faces):
    """Suaviza até 35 graus, com peso por área, para manter planos limpos."""
    areas = [vetor_area(v, f) for f in faces]
    unit = []
    for a in areas:
        m = sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2)
        unit.append((a[0] / m, a[1] / m, a[2] / m))
    vizinhas = defaultdict(list)
    for i, f in enumerate(faces):
        for k in f:
            vizinhas[k].append(i)
    saida = []
    for i, f in enumerate(faces):
        n = unit[i]
        for k in f:
            x = y = z = 0.0
            for j in vizinhas[k]:
                o = unit[j]
                if n[0] * o[0] + n[1] * o[1] + n[2] * o[2] >= COS_SUAVE:
                    x += areas[j][0]
                    y += areas[j][1]
                    z += areas[j][2]
            m = sqrt(x * x + y * y + z * z)
            saida.append((x / m, y / m, z / m))
    return saida


def objeto(nome, solidos, material):
    v, faces, uvs = [], [], []
    for s in solidos:
        s.orientar()
        conferir(nome, s)
        base = len(v)
        v.extend(s.v)
        faces.extend(tuple(base + i for i in f) for f in s.f)
        for u in s.uv:
            uvs.extend(u)
    malha = bpy.data.meshes.new(nome)
    malha.from_pydata(v, [], faces)
    malha.polygons.foreach_set("use_smooth", [True] * len(faces))
    mapa = malha.uv_layers.new(name="UVMap")
    mapa.data.foreach_set("uv", [c for uv in uvs for c in uv])
    malha.materials.append(material)
    malha.update()
    malha.normals_split_custom_set(normais_de_canto(v, faces))
    malha.update()
    o = bpy.data.objects.new(nome, malha)
    bpy.context.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- madeira


class Percurso:
    """Linha externa da prancha: ponto e normal para cada comprimento de arco."""

    def __init__(self, L, H, curva):
        self.L, self.H, self.curva = L, H, curva
        if not curva:
            self.total = L
            return
        # A curvatura entra e sai em rampa, sem quebra de reflexo na dobra.
        n = 1600
        tabela = [(0.0, 0.0)]
        for i in range(n):
            t = self.angulo((i + 0.5) / n)
            x, z = tabela[-1]
            tabela.append((x + sin(t) / n, z + cos(t) / n))
        E = ALCANCE_DOBRA
        fx, fz = E / tabela[-1][0], E / tabela[-1][1]
        self.tabela = [(x * fx, z * fz) for x, z in tabela]
        self.subida = H - E
        self.dobra = (fx + fz) / 2
        self.total = self.subida + self.dobra + L - E

    @staticmethod
    def angulo(q):
        w = RAMPA_DOBRA
        if q < w:
            a = q * q / (2 * w)
        elif q <= 1 - w:
            a = q - w / 2
        else:
            a = 1 - w - (1 - q) ** 2 / (2 * w)
        return a / (1 - w) * pi / 2

    def em(self, s):
        """Retorna x, z, nx, nz."""
        L, H = self.L, self.H
        if not self.curva:
            return s - L / 2, H, 0.0, 1.0
        if s <= self.subida:
            return -L / 2, s, -1.0, 0.0
        if s < self.subida + self.dobra:
            q = (s - self.subida) / self.dobra
            k = q * (len(self.tabela) - 1)
            i = min(int(k), len(self.tabela) - 2)
            a, b = self.tabela[i], self.tabela[i + 1]
            t = self.angulo(q)
            return (
                -L / 2 + a[0] + (b[0] - a[0]) * (k - i),
                self.subida + a[1] + (b[1] - a[1]) * (k - i),
                -cos(t),
                sin(t),
            )
        return L / 2 - (self.total - s), H, 0.0, 1.0

    def estacoes(self):
        """Pares (arco, recuo). O recuo arredonda as arestas das pontas."""
        r = RAIO_PONTA
        inicio = [
            (r * (1 - cos(k * pi / 2 / SEGMENTOS)), r * (1 - sin(k * pi / 2 / SEGMENTOS)))
            for k in range(SEGMENTOS)
        ]
        marcos = [r]
        if self.curva:
            marcos += [self.subida, self.subida + self.dobra]
        marcos.append(self.total - r)
        meio = []
        for a, b in zip(marcos, marcos[1:]):
            n = max(1, ceil((b - a) / PASSO))
            meio += [(a + (b - a) * i / n, 0.0) for i in range(n)]
        meio.append((marcos[-1], 0.0))
        fim = [(self.total - s, e) for s, e in reversed(inicio)]
        return inicio + meio + fim


def niveis(T, natural):
    """Pares (profundidade, recuo do arredondamento), da face externa à inferior."""
    cima = 0.0025 if natural else 0.003
    baixo = 0.004 if natural else 0.003
    n = 10 if natural else 4
    saida = []
    for k in range(SEGMENTOS + 1):
        a = k * pi / 2 / SEGMENTOS
        saida.append((cima * (1 - cos(a)), cima * (1 - sin(a))))
    for k in range(1, n):
        saida.append((cima + (T - cima - baixo) * k / n, 0.0))
    for k in range(SEGMENTOS + 1):
        a = k * pi / 2 / SEGMENTOS
        saida.append((T - baixo + baixo * sin(a), baixo * (1 - cos(a))))
    saida[-1] = (T, baixo)
    return saida


def contorno(a):
    """Silhueta natural da biblioteca original, agora por arco e não por índice."""
    frente = 0.025 * sin(7 * a + 0.2) + 0.016 * sin(17 * a - 0.4) + 0.003 * cos(46 * a)
    fundo = 0.027 * cos(6 * a - 0.1) - 0.014 * sin(23 * a) + 0.005 * sin(55 * a)
    return frente, fundo


def irregular(s, t, fase):
    """Marcas da borda natural, sempre para dentro, de 0 a 2,6 mm."""
    onda = (
        1
        + 0.6 * sin(2 * pi * s / 0.19 + fase + 2.1 * t)
        + 0.4 * sin(2 * pi * s / 0.083 + 1.7 * fase - 3.4 * t)
    )
    return 0.0013 * onda * (0.3 + 0.7 * sin(pi * t))


def prancha(L, W, H, T, natural, curva):
    linha = Percurso(L, H, curva)
    estacoes = linha.estacoes()
    camadas = niveis(T, natural)
    N, K, M = len(estacoes) - 1, len(camadas) - 1, DIVISOES
    # Casca para baixo: a face superior é a mais larga e a inferior recua.
    queda = min(0.033, T * 0.42) if natural else 0.0

    limites = []
    for s, e in estacoes:
        cf, cb = contorno(s / linha.total) if natural else (0.0, 0.0)
        linhas = []
        for d, r in camadas:
            t = d / T
            f = b = r + e
            if natural:
                perfil = queda * t**1.7
                f += perfil * (0.86 + 0.14 * sin(2 * pi * s / 0.61 + 0.7)) + irregular(s, t, 0.4)
                b += perfil * (0.86 + 0.14 * sin(2 * pi * s / 0.53 + 2.6)) + irregular(s, t, 3.1)
            linhas.append((-W / 2 + cf + f, W / 2 + cb - b))
        limites.append(linhas)
    menor = min(y[0] for linhas in limites for y in linhas)
    maior = max(y[1] for linhas in limites for y in linhas)

    def ajustar(y):
        return W * ((y - menor) / (maior - menor) - 0.5)

    limites = [[(ajustar(f), ajustar(b)) for f, b in linhas] for linhas in limites]

    s = Solido()
    indice = {}

    def ponto(i, j, m):
        chave = (i, j, m)
        if chave not in indice:
            arco, e = estacoes[i]
            x, z, nx, nz = linha.em(arco)
            d = e + camadas[j][0] * (T - 2 * e) / T
            f, b = limites[i][j]
            indice[chave] = len(s.v)
            s.v.append((x - d * nx, f + (b - f) * m / M, z - d * nz))
        return indice[chave]

    us = [arco / linha.total for arco, _ in estacoes]
    us[0], us[-1] = 0.0, 1.0

    # v da borda pelo comprimento do perfil nominal, para não esticar o raio.
    percorrido = [0.0]
    recuos = [r + queda * (d / T) ** 1.7 for d, r in camadas]
    for j in range(K):
        dd = camadas[j + 1][0] - camadas[j][0]
        dr = recuos[j + 1] - recuos[j]
        percorrido.append(percorrido[-1] + sqrt(dd * dd + dr * dr))
    vb = [0.20 - 0.10 * p / percorrido[-1] for p in percorrido]
    vt = [0.20 + 0.80 * m / M for m in range(M + 1)]

    # O sentido das quatro faixas é o mesmo; orientar() decide o lado de fora.
    for i in range(N):
        a, b = us[i], us[i + 1]
        for m in range(M):
            s.face(
                (ponto(i, 0, m), ponto(i + 1, 0, m), ponto(i + 1, 0, m + 1), ponto(i, 0, m + 1)),
                ((a, vt[m]), (b, vt[m]), (b, vt[m + 1]), (a, vt[m + 1])),
            )
            s.face(
                (ponto(i, K, m), ponto(i, K, m + 1), ponto(i + 1, K, m + 1), ponto(i + 1, K, m)),
                ((a, vt[m]), (a, vt[m + 1]), (b, vt[m + 1]), (b, vt[m])),
            )
        for j in range(K):
            s.face(
                (ponto(i, j, 0), ponto(i, j + 1, 0), ponto(i + 1, j + 1, 0), ponto(i + 1, j, 0)),
                ((a, vb[j]), (a, vb[j + 1]), (b, vb[j + 1]), (b, vb[j])),
            )
            s.face(
                (ponto(i, j, M), ponto(i + 1, j, M), ponto(i + 1, j + 1, M), ponto(i, j + 1, M)),
                ((a, vb[j]), (b, vb[j]), (b, vb[j + 1]), (a, vb[j + 1])),
            )

    for i in (0, N):
        esquerda = min(y[0] for y in limites[i])
        direita = max(y[1] for y in limites[i])

        def uv_ponta(j, m):
            f, b = limites[i][j]
            y = f + (b - f) * m / M
            return (y - esquerda) / (direita - esquerda), 0.10 * (1 - camadas[j][0] / T)

        for j in range(K):
            for m in range(M):
                cantos = [(j, m), (j, m + 1), (j + 1, m + 1), (j + 1, m)]
                if i == N:
                    cantos.reverse()
                s.face([ponto(i, *c) for c in cantos], [uv_ponta(*c) for c in cantos])
    return s


# ---------------------------------------------------------------- aço


def retangulo(a, b, r, n=SEGMENTOS):
    """Contorno arredondado, centrado na origem."""
    saida = []
    for sx, sy, inicio in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)):
        for k in range(n + 1):
            t = (inicio + k / n) * pi / 2
            saida.append((sx * (a / 2 - r) + r * cos(t), sy * (b / 2 - r) + r * sin(t)))
    return saida


def circulo(r, n=32):
    return [(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n)) for i in range(n)]


def sextavado(r, n=24):
    """Hexágono de apótema r, com o mesmo número de pontos do círculo."""
    saida = []
    for i in range(n):
        t = 2 * pi * i / n
        setor = (t + pi / 6) % (pi / 3) - pi / 6
        saida.append((r / cos(setor) * cos(t), r / cos(setor) * sin(t)))
    return saida


def em_z(contorno_xy, x, y, z):
    return [(x + p, y + q, z) for p, q in contorno_xy]


def casca(aneis):
    """Une anéis de mesmo número de pontos e fecha as duas pontas em leque."""
    s = Solido()
    n = len(aneis[0])
    for anel in aneis:
        s.v.extend(anel)
    faces = []
    for k in range(len(aneis) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    for k, inverso in ((0, True), (len(aneis) - 1, False)):
        centro = len(s.v)
        s.v.append(tuple(sum(p[c] for p in aneis[k]) / n for c in range(3)))
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            faces.append((centro, b, a) if inverso else (centro, a, b))
    # UV em metros pela direção dominante, só para exportação consistente.
    for f in faces:
        nx, ny, nz = (abs(c) for c in vetor_area(s.v, f))
        if nz >= nx and nz >= ny:
            e = (0, 1)
        elif nx >= ny:
            e = (1, 2)
        else:
            e = (0, 2)
        s.face(f, [(s.v[i][e[0]], s.v[i][e[1]]) for i in f])
    return s


def placa(x, y, z0, z1, a, b, canto=0.005, aresta=0.0012):
    passos = [
        (aresta * (1 - cos(k * pi / 2 / SEGMENTOS)), aresta * (1 - sin(k * pi / 2 / SEGMENTOS)))
        for k in range(SEGMENTOS + 1)
    ]
    alturas = [(z0 + dz, e) for dz, e in passos] + [(z1 - dz, e) for dz, e in reversed(passos)]
    return casca(
        [em_z(retangulo(a - 2 * e, b - 2 * e, canto - e), x, y, z) for z, e in alturas]
    )


def quadro(x, z0, z1, a, b, D):
    """Tubo único em U: montantes e travessa, canto externo lixado e solda interna."""
    fora, solda = 0.004, 0.005
    nos = [((-D / 2, z1), (-D / 2 + b, z1))]
    for k in range(SEGMENTOS + 1):
        t = pi + k * pi / 2 / SEGMENTOS
        nos.append(
            (
                (-D / 2 + fora + fora * cos(t), z0 + fora + fora * sin(t)),
                (-D / 2 + b + solda + solda * cos(t), z0 + b + solda + solda * sin(t)),
            )
        )
    nos += [((-o[0], o[1]), (-i[0], i[1])) for o, i in reversed(nos)]
    secao = retangulo(a, b, 0.003)
    aneis = []
    for o, i in nos:
        anel = []
        for p, q in secao:
            w = q / b + 0.5
            anel.append((x + p, o[0] + (i[0] - o[0]) * w, o[1] + (i[1] - o[1]) * w))
        aneis.append(anel)
    return casca(aneis)


def parafuso(x, y, z):
    """Arruela e cabeça com sextavado interno, vistas por baixo da chapa em z."""
    arruela = casca(
        [
            em_z(circulo(0.0110), x, y, z + 0.0005),
            em_z(circulo(0.0110), x, y, z - 0.0011),
            em_z(circulo(0.0106), x, y, z - 0.0015),
        ]
    )
    cabeca = casca(
        [
            em_z(circulo(0.0070, 24), x, y, z - 0.0010),
            em_z(circulo(0.0070, 24), x, y, z - 0.0050),
            em_z(circulo(0.0067, 24), x, y, z - 0.0058),
            em_z(circulo(0.0060, 24), x, y, z - 0.0062),
            em_z(sextavado(0.0030), x, y, z - 0.0062),
            em_z(sextavado(0.0030), x, y, z - 0.0030),
        ]
    )
    return [arruela, cabeca]


def apoio(x, W, h):
    """Base completa, do piso (z = 0) até 1 mm dentro da madeira (z = h)."""
    D = W * 0.69
    a, b = 0.116, 0.045
    pe = 0.004
    topo = h + 0.001
    chapa = topo - 0.009
    partes = [
        quadro(x, pe, chapa + 0.001, a, b, D),
        placa(x, 0.0, chapa, topo, a + 0.010, D + 0.010),
    ]
    for lado in (-1, 1):
        y = lado * (D - b) / 2
        # Cordão de solda entre o montante e a chapa.
        partes.append(
            casca(
                [
                    em_z(retangulo(a + 0.0006, b + 0.0006, 0.0033), x, y, chapa - 0.0040),
                    em_z(retangulo(a + 0.0030, b + 0.0030, 0.0045), x, y, chapa - 0.0022),
                    em_z(retangulo(a + 0.0080, b + 0.0080, 0.0070), x, y, chapa + 0.0005),
                ]
            )
        )
        for sx in (-1, 1):
            partes.append(
                casca(
                    [
                        em_z(circulo(0.0128), x + sx * 0.034, y, 0.0),
                        em_z(circulo(0.0135), x + sx * 0.034, y, 0.0007),
                        em_z(circulo(0.0135), x + sx * 0.034, y, pe + 0.0010),
                    ]
                )
            )
    for fy in (-0.35, 0.0, 0.35):
        for sx in (-1, 1):
            partes.extend(parafuso(x + sx * 0.038, fy * D, chapa))
    return partes


# ---------------------------------------------------------------- entrada


def build(slug, L, W, H, T, wood, steel):
    """Cria a mesa na coleção ativa e devolve [prancha, base, ...]."""
    if slug not in MODELOS:
        raise ValueError(f"Modelo desconhecido: {slug}. Use {', '.join(MODELOS)}")
    ficha = MODELOS[slug]
    if not 0.04 <= T <= 0.10 or W < 0.6 or L < 1.2 or H < 0.5:
        raise ValueError("Medidas em metros, fora da faixa prevista para estas mesas")

    madeira = prancha(L, W, H, T, **ficha)
    lados = (1,) if ficha["curva"] else (-1, 1)
    bases = [(lado, apoio(lado * 0.318 * L, W, H - T)) for lado in lados]

    pontos = list(madeira.v) + [p for _, partes in bases for s in partes for p in s.v]
    esperado = ((-L / 2, L / 2), (-W / 2, W / 2), (0.0, H))
    for eixo, (menor, maior) in enumerate(esperado):
        valores = [p[eixo] for p in pontos]
        if abs(min(valores) - menor) > 1e-6 or abs(max(valores) - maior) > 1e-6:
            raise ValueError(f"{slug}: medida externa incorreta no eixo {'XYZ'[eixo]}")

    objetos = [objeto("Curva" if ficha["curva"] else "Prancha", [madeira], wood)]
    for lado, partes in bases:
        objetos.append(objeto("Base direita" if lado > 0 else "Base esquerda", partes, steel))
    return objetos
