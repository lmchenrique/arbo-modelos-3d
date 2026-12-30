# -*- coding: utf-8 -*-
u"""Cria familias RFA de referencia, com dimensoes fixas, a partir dos STL da ArboREAL.

Botao pyRevit (IronPython 2.7) para o Revit 2026. Le apenas a subpasta "dados"
ao lado deste arquivo, nao usa rede e nao altera o documento ativo.

As funcoes que nao recebem DB, app ou forms podem ser testadas fora do Revit.
"""
from __future__ import print_function

import datetime
import hashlib
import io
import json
import numbers
import os
import re
import traceback
import uuid

__title__ = u'Famílias\nArboREAL'
__doc__ = (u'Cria famílias RFA de referência, com dimensões fixas, a partir dos '
           u'STL da ArboREAL. Não servem para fabricação.')
__context__ = 'zero-doc'

try:
    TEXTO = unicode
except NameError:  # Python 3, usado somente nos testes fora do Revit
    TEXTO = str

VERSAO_SCRIPT = u'0.1.0'
VERSAO_REVIT = u'2026'
MODELOS_ESPERADOS = 97
MM_POR_PE = 304.8
TOLERANCIA_MM = 1.0
LIMITE_MM = 100000.0

MARCA = u'ArboREAL'
URL_MODELO = u'https://www.arboreal.com.br/modelos/{0}/'
COLECOES = {
    u'fabrica': u'Fábrica',
    u'referencia_visual': u'Referência visual',
}
RESTRICAO_USO = (
    u'Referência de dimensões fixas para estudo de interiores e visualização. '
    u'Não usar para fabricação. Proibida a venda do arquivo digital e de suas '
    u'adaptações. Preserve marca, código e URL. '
    u'Consulte os termos de uso da coleção.')

RE_ID = re.compile(r'^[a-z0-9-]+\Z')
RE_SHA256 = re.compile(r'^[0-9a-f]{64}\Z')

PASTA_INTERMEDIARIOS = u'intermediarios_nao_validados'
PASTA_FAMILIAS = u'familias'
ARQUIVO_RELATORIO = u'relatorio.json'


class ErroArbo(Exception):
    u"""Falha prevista, com mensagem para a pessoa que usa o botao."""


# ---------------------------------------------------------------------------
# Funcoes sem Revit
# ---------------------------------------------------------------------------

def texto_erro(erro):
    try:
        mensagem = TEXTO(erro)
    except Exception:
        mensagem = TEXTO(repr(erro))
    return u'{0}: {1}'.format(type(erro).__name__, mensagem)


def agora():
    return TEXTO(datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S'))


def sha256_arquivo(caminho):
    resumo = hashlib.sha256()
    with open(caminho, 'rb') as arquivo:
        while True:
            bloco = arquivo.read(1024 * 1024)
            if not bloco:
                break
            resumo.update(bloco)
    return TEXTO(resumo.hexdigest()).lower()


def eh_texto(valor):
    return isinstance(valor, (str, TEXTO)) and bool(valor.strip())


def eh_medida(valor):
    return (isinstance(valor, numbers.Real) and not isinstance(valor, bool)
            and 0 < valor < LIMITE_MM)


def erros_do_modelo(item):
    u"""Lista os problemas de um registro do catalogo. Lista vazia = valido."""
    if not isinstance(item, dict):
        return [u'registro não é um objeto JSON']
    erros = []
    codigo = item.get('id')
    if not eh_texto(codigo) or not RE_ID.match(codigo):
        erros.append(u'id inválido')
    elif item.get('url') != URL_MODELO.format(codigo):
        erros.append(u'URL diferente de ' + URL_MODELO.format(codigo))
    if not eh_texto(item.get('nome')):
        erros.append(u'nome ausente')
    medidas = item.get('mm')
    if (not isinstance(medidas, list) or len(medidas) != 3
            or not all(eh_medida(valor) for valor in medidas)):
        erros.append(u'mm deve ter três medidas positivas')
    resumo = item.get('sha256_stl')
    if not eh_texto(resumo) or not RE_SHA256.match(resumo.lower()):
        erros.append(u'sha256_stl inválido')
    colecao = item.get('colecao')
    if not eh_texto(colecao) or colecao not in COLECOES:
        erros.append(u'coleção desconhecida')
    return erros


def separar_modelos(dados):
    u"""Devolve (validos, rejeitados). Ids repetidos sao todos rejeitados."""
    if not isinstance(dados, dict) or not isinstance(dados.get('modelos'), list):
        raise ErroArbo(u'catalogo.json não tem a lista "modelos".')
    itens = dados['modelos']
    vezes = {}
    for item in itens:
        codigo = item.get('id') if isinstance(item, dict) else None
        if eh_texto(codigo):
            vezes[codigo] = vezes.get(codigo, 0) + 1
    validos = []
    rejeitados = []
    for posicao, item in enumerate(itens):
        erros = erros_do_modelo(item)
        codigo = item.get('id') if isinstance(item, dict) else None
        if eh_texto(codigo) and vezes[codigo] > 1:
            erros.append(u'id repetido')
        if erros:
            rejeitados.append({
                'posicao': posicao,
                'id': codigo if eh_texto(codigo) else None,
                'erros': erros,
            })
        else:
            modelo = dict(item)
            modelo['sha256_stl'] = item['sha256_stl'].lower()
            validos.append(modelo)
    return validos, rejeitados


def ler_catalogo(pasta_dados):
    caminho = os.path.join(pasta_dados, 'catalogo.json')
    if not os.path.isfile(caminho):
        raise ErroArbo(u'Arquivo não encontrado: ' + caminho)
    try:
        with io.open(caminho, 'r', encoding='utf-8-sig') as arquivo:
            dados = json.loads(arquivo.read())
    except ValueError as erro:
        raise ErroArbo(u'catalogo.json inválido. ' + texto_erro(erro))
    if not isinstance(dados, dict) or dados.get('unidade') != 'mm':
        raise ErroArbo(u'O catálogo deve estar em milímetros.')
    return separar_modelos(dados)


def caminho_stl(pasta_dados, modelo):
    return os.path.join(pasta_dados, 'stl', modelo['id'] + '.stl')


def conferir_stl(pasta_dados, modelo):
    caminho = caminho_stl(pasta_dados, modelo)
    if not os.path.isfile(caminho):
        raise ErroArbo(u'STL não encontrado: ' + os.path.basename(caminho))
    if sha256_arquivo(caminho) != modelo['sha256_stl']:
        raise ErroArbo(u'SHA-256 do STL diferente do catálogo.')
    return caminho


def erros_de_medida(medicao, esperado_mm):
    u"""Compara a caixa medida com o catalogo. O centro XY nao e exigido."""
    erros = []
    for eixo, medido, esperado in zip(u'XYZ', medicao['dimensoes_mm'], esperado_mm):
        # A comparacao negada tambem reprova NaN.
        if not abs(medido - esperado) <= TOLERANCIA_MM:
            erros.append(u'{0}: medido {1:.3f} mm, esperado {2:.3f} mm'.format(
                eixo, medido, float(esperado)))
    if not abs(medicao['min_mm'][2]) <= TOLERANCIA_MM:
        erros.append(u'Z mínimo: medido {0:.3f} mm, esperado 0 mm'.format(
            medicao['min_mm'][2]))
    return erros


def exigir_medidas(medicao, esperado_mm, etapa):
    erros = erros_de_medida(medicao, esperado_mm)
    if erros:
        raise ErroArbo(u'Medidas reprovadas {0}. {1}'.format(etapa, u'; '.join(erros)))


def textos_da_familia(modelo):
    return [
        (u'ArboREAL_Marca', MARCA),
        (u'ArboREAL_Codigo', TEXTO(modelo['id'])),
        (u'ArboREAL_Titulo', TEXTO(modelo['nome'])),
        (u'ArboREAL_URL', TEXTO(modelo['url'])),
        (u'ArboREAL_Colecao', COLECOES[modelo['colecao']]),
        (u'ArboREAL_Restricao_de_uso', RESTRICAO_USO),
    ]


def medidas_da_familia(modelo):
    nomes = (u'ArboREAL_Comprimento_ref_fixo',
             u'ArboREAL_Largura_ref_fixo',
             u'ArboREAL_Altura_ref_fixo')
    return [(nome, float(valor)) for nome, valor in zip(nomes, modelo['mm'])]


def criar_pasta_execucao(pasta_saida):
    u"""Cria uma pasta nova. os.mkdir falha se o nome ja existir."""
    if not os.path.isdir(pasta_saida):
        raise ErroArbo(u'Pasta de saída não encontrada.')
    nome = u'arboreal-rfa-{0}-{1}'.format(
        datetime.datetime.now().strftime('%Y%m%d-%H%M%S'), uuid.uuid4().hex[:8])
    pasta = os.path.join(pasta_saida, nome)
    os.mkdir(pasta)
    os.mkdir(os.path.join(pasta, PASTA_INTERMEDIARIOS))
    os.mkdir(os.path.join(pasta, PASTA_FAMILIAS))
    return pasta


def mover_sem_sobrescrever(origem, destino):
    # No Windows, os.rename tambem falha se o destino surgir depois do teste.
    if os.path.exists(destino):
        raise ErroArbo(u'O destino já existe: ' + os.path.basename(destino))
    os.rename(origem, destino)


def gravar_relatorio(pasta, relatorio):
    caminho = os.path.join(pasta, ARQUIVO_RELATORIO)
    if os.path.exists(caminho):
        raise ErroArbo(u'O relatório já existe nesta pasta.')
    conteudo = json.dumps(relatorio, indent=2, sort_keys=True, ensure_ascii=True)
    with io.open(caminho, 'w', encoding='utf-8') as arquivo:
        arquivo.write(TEXTO(conteudo))
    return caminho


def contar(resultados, rejeitados):
    def quantos(situacao):
        return len([r for r in resultados if r['situacao'] == situacao])
    return {
        'selecionados': len(resultados),
        'aprovados': quantos('aprovado'),
        'falhas': quantos('falha'),
        'nao_processados': quantos('nao_processado'),
        'rejeitados_no_catalogo': len(rejeitados),
    }


def rotulo(modelo):
    medidas = u' x '.join(u'{0:g}'.format(valor) for valor in modelo['mm'])
    return u'{0} | {1} | {2} mm | {3}'.format(
        modelo['id'], modelo['nome'], medidas, COLECOES[modelo['colecao']])


# ---------------------------------------------------------------------------
# Funcoes do Revit
# ---------------------------------------------------------------------------

def carregar_api():
    import clr
    clr.AddReference('RevitAPI')
    from Autodesk.Revit import DB
    return DB


class DocumentoTemporario(object):
    u"""Fecha sem salvar o documento aberto por este script."""

    def __init__(self, documento):
        if documento is None:
            raise ErroArbo(u'O Revit não abriu o documento da família.')
        self.documento = documento

    def __enter__(self):
        return self.documento

    def __exit__(self, tipo, valor, rastro):
        try:
            if not self.documento.Close(False):
                raise ErroArbo(u'O Revit não fechou o documento da família.')
        except Exception:
            # Uma falha ao fechar nao pode esconder o erro original.
            if tipo is None:
                raise
        return False


def exigir_mobiliario(DB, documento):
    if not documento.IsFamilyDocument:
        raise ErroArbo(u'O arquivo escolhido não é um template de família.')
    categoria = documento.OwnerFamily.FamilyCategory
    if (categoria is None
            or categoria.BuiltInCategory != DB.BuiltInCategory.OST_Furniture):
        raise ErroArbo(u'O template não é da categoria Mobiliário (OST_Furniture).')


def validar_template(DB, app, caminho):
    if not os.path.isfile(caminho) or not caminho.lower().endswith('.rft'):
        raise ErroArbo(u'Escolha um arquivo .rft.')
    with DocumentoTemporario(app.NewFamilyDocument(caminho)) as documento:
        exigir_mobiliario(DB, documento)


def vista_para_importar(DB, documento):
    for classe in (DB.View3D, DB.ViewPlan):
        for vista in DB.FilteredElementCollector(documento).OfClass(classe):
            if not vista.IsTemplate:
                return vista
    raise ErroArbo(u'O template não tem vista 3D nem planta para a importação.')


def opcoes_stl(DB):
    opcoes = DB.STLImportOptions()
    opcoes.Placement = DB.ImportPlacement.Origin
    opcoes.Unit = DB.ImportUnit.Millimeter
    return opcoes


def importar_stl(DB, documento, caminho):
    id_elemento = documento.Import(
        caminho, opcoes_stl(DB), vista_para_importar(DB, documento))
    if id_elemento is None or id_elemento == DB.ElementId.InvalidElementId:
        raise ErroArbo(u'O Revit não importou o STL.')
    elemento = documento.GetElement(id_elemento)
    if elemento is None:
        raise ErroArbo(u'O elemento importado não foi encontrado.')
    return elemento


def gravar_parametros(DB, documento, modelo):
    gerente = documento.FamilyManager
    gerente.NewType(modelo['id'])
    nomeados = [tipo.Name for tipo in gerente.Types
                if tipo.Name and tipo.Name.strip()]
    if len(nomeados) != 1:
        raise ErroArbo(u'O template já contém tipos. Use um template sem tipos.')
    for nome, valor in textos_da_familia(modelo):
        parametro = gerente.AddParameter(
            nome, DB.GroupTypeId.IdentityData, DB.SpecTypeId.String.Text, False)
        gerente.Set(parametro, valor)
    for nome, valor_mm in medidas_da_familia(modelo):
        parametro = gerente.AddParameter(
            nome, DB.GroupTypeId.Geometry, DB.SpecTypeId.Length, False)
        gerente.Set(parametro, valor_mm / MM_POR_PE)


def conferir_parametros(documento, modelo):
    gerente = documento.FamilyManager
    tipo = gerente.CurrentType
    if tipo is None or tipo.Name != modelo['id']:
        raise ErroArbo(u'O tipo da família não foi mantido após reabrir.')
    for nome, esperado in textos_da_familia(modelo):
        parametro = gerente.get_Parameter(nome)
        if parametro is None or tipo.AsString(parametro) != esperado:
            raise ErroArbo(u'Parâmetro não mantido após reabrir: ' + nome)
    for nome, esperado_mm in medidas_da_familia(modelo):
        parametro = gerente.get_Parameter(nome)
        valor = None if parametro is None else tipo.AsDouble(parametro)
        if valor is None or abs(valor * MM_POR_PE - esperado_mm) > 0.01:
            raise ErroArbo(u'Parâmetro não mantido após reabrir: ' + nome)


def medir_elemento(DB, elemento):
    u"""Mede a caixa nos eixos do documento, em milimetros."""
    caixa = elemento.get_BoundingBox(None)
    if caixa is None:
        raise ErroArbo(u'O elemento importado não tem caixa delimitadora.')
    pontos = []
    for x in (caixa.Min.X, caixa.Max.X):
        for y in (caixa.Min.Y, caixa.Max.Y):
            for z in (caixa.Min.Z, caixa.Max.Z):
                ponto = caixa.Transform.OfPoint(DB.XYZ(x, y, z))
                pontos.append((ponto.X, ponto.Y, ponto.Z))
    minimo = [min(p[i] for p in pontos) * MM_POR_PE for i in range(3)]
    maximo = [max(p[i] for p in pontos) * MM_POR_PE for i in range(3)]
    return {
        'min_mm': minimo,
        'max_mm': maximo,
        'dimensoes_mm': [maximo[i] - minimo[i] for i in range(3)],
    }


def montar_familia(DB, documento, stl, modelo):
    u"""Importa o STL e grava os parametros em uma unica transacao."""
    transacao = DB.Transaction(documento, u'ArboREAL: criar referência')
    try:
        if transacao.Start() != DB.TransactionStatus.Started:
            raise ErroArbo(u'O Revit não iniciou a transação.')
        elemento = importar_stl(DB, documento, stl)
        gravar_parametros(DB, documento, modelo)
        opcoes = transacao.GetFailureHandlingOptions()
        # Evita o retorno Pending: o Revit resolve as falhas antes de continuar.
        opcoes.SetForcedModalHandling(True)
        opcoes.SetClearAfterRollback(True)
        situacao = transacao.Commit(opcoes)
        if situacao != DB.TransactionStatus.Committed:
            raise ErroArbo(u'Transação não confirmada: {0}'.format(situacao))
        return elemento
    finally:
        if transacao.HasStarted() and not transacao.HasEnded():
            transacao.RollBack()
        transacao.Dispose()


def salvar_novo(DB, documento, caminho):
    opcoes = DB.SaveAsOptions()
    opcoes.OverwriteExistingFile = False
    documento.SaveAs(caminho, opcoes)


def criar_intermediario(DB, app, template, stl, modelo, caminho, resultado):
    with DocumentoTemporario(app.NewFamilyDocument(template)) as documento:
        exigir_mobiliario(DB, documento)
        elemento = montar_familia(DB, documento, stl, modelo)
        id_unico = elemento.UniqueId
        resultado['unique_id'] = TEXTO(id_unico)
        resultado['classe_do_elemento'] = TEXTO(elemento.GetType().Name)
        resultado['medicao_antes'] = medir_elemento(DB, elemento)
        exigir_medidas(resultado['medicao_antes'], modelo['mm'], u'antes de salvar')
        salvar_novo(DB, documento, caminho)
    return id_unico


def validar_reaberta(DB, app, caminho, id_unico, modelo, resultado):
    with DocumentoTemporario(app.OpenDocumentFile(caminho)) as documento:
        exigir_mobiliario(DB, documento)
        elemento = documento.GetElement(id_unico)
        if elemento is None:
            raise ErroArbo(u'O elemento importado não existe após reabrir.')
        resultado['medicao_depois'] = medir_elemento(DB, elemento)
        exigir_medidas(resultado['medicao_depois'], modelo['mm'], u'após reabrir')
        conferir_parametros(documento, modelo)


def novo_resultado(modelo):
    return {
        'id': modelo['id'],
        'colecao': modelo['colecao'],
        'url': modelo['url'],
        'sha256_stl': modelo['sha256_stl'],
        'esperado_mm': modelo['mm'],
        'situacao': 'nao_processado',
        'etapa': None,
        'erro': None,
        'arquivo': None,
    }


def processar_modelo(DB, app, template, pasta_dados, pasta, modelo, resultado):
    u"""Preenche o resultado. Uma falha fica registrada e nao interrompe o lote."""
    nome = modelo['id'] + u'.rfa'
    intermediario = os.path.join(pasta, PASTA_INTERMEDIARIOS, nome)
    destino = os.path.join(pasta, PASTA_FAMILIAS, nome)
    try:
        resultado['etapa'] = 'conferir_stl'
        stl = conferir_stl(pasta_dados, modelo)
        resultado['etapa'] = 'criar_intermediario'
        id_unico = criar_intermediario(
            DB, app, template, stl, modelo, intermediario, resultado)
        resultado['etapa'] = 'validar_reaberta'
        validar_reaberta(DB, app, intermediario, id_unico, modelo, resultado)
        resultado['etapa'] = 'mover'
        resultado['sha256_rfa'] = sha256_arquivo(intermediario)
        mover_sem_sobrescrever(intermediario, destino)
        resultado['arquivo'] = PASTA_FAMILIAS + u'/' + nome
        resultado['etapa'] = 'concluido'
        resultado['situacao'] = 'aprovado'
    except Exception as erro:
        resultado['situacao'] = 'falha'
        resultado['erro'] = texto_erro(erro)
        if not isinstance(erro, ErroArbo):
            resultado['detalhe_tecnico'] = TEXTO(traceback.format_exc())
        if os.path.exists(intermediario):
            resultado['intermediario_reprovado'] = (
                PASTA_INTERMEDIARIOS + u'/' + nome)


# ---------------------------------------------------------------------------
# Interface e lote
# ---------------------------------------------------------------------------

def escolher_modelos(forms, modelos):
    por_rotulo = dict((rotulo(modelo), modelo) for modelo in modelos)
    escolhidos = forms.SelectFromList.show(
        sorted(por_rotulo), title=u'Referências ArboREAL', multiselect=True,
        button_name=u'Usar selecionadas')
    return [por_rotulo[item] for item in (escolhidos or [])]


def executar_lote(DB, app, forms, template, pasta_dados, pasta_saida,
                  modelos, rejeitados, total_catalogo):
    pasta = criar_pasta_execucao(pasta_saida)
    resultados = [novo_resultado(modelo) for modelo in modelos]
    relatorio = {
        'versao_script': VERSAO_SCRIPT,
        'revit': TEXTO(app.VersionNumber),
        'revit_build': TEXTO(app.VersionBuild),
        'inicio': agora(),
        'template': os.path.basename(template),
        'tolerancia_mm': TOLERANCIA_MM,
        'modelos_no_catalogo': total_catalogo,
        'modelos_esperados': MODELOS_ESPERADOS,
        'catalogo_completo': (total_catalogo == MODELOS_ESPERADOS
                              and not rejeitados),
        'rejeitados_no_catalogo': rejeitados,
        'modelos': resultados,
        'cancelado': False,
        'aviso': u'Referências de dimensões fixas, sem uso para fabricação.',
    }
    try:
        relatorio['sha256_template'] = sha256_arquivo(template)
        with forms.ProgressBar(title=u'ArboREAL: {value} de {max_value}',
                               cancellable=True) as barra:
            for indice, modelo in enumerate(modelos):
                if barra.cancelled:
                    relatorio['cancelado'] = True
                    break
                processar_modelo(DB, app, template, pasta_dados, pasta,
                                 modelo, resultados[indice])
                barra.update_progress(indice + 1, len(modelos))
    except Exception as erro:
        relatorio['erro_do_lote'] = texto_erro(erro)
        raise
    finally:
        relatorio['fim'] = agora()
        relatorio['contagens'] = contar(resultados, rejeitados)
        gravar_relatorio(pasta, relatorio)
    return pasta, relatorio


def mostrar_resumo(forms, pasta, relatorio):
    contagens = relatorio['contagens']
    linhas = [
        u'Aprovadas: {0} de {1}'.format(
            contagens['aprovados'], contagens['selecionados']),
        u'Falhas: {0}'.format(contagens['falhas']),
        u'Não processadas: {0}'.format(contagens['nao_processados']),
        u'',
        u'Pasta: ' + pasta,
        u'Os erros por modelo estão em ' + ARQUIVO_RELATORIO + u'.',
        u'',
        relatorio['aviso'],
    ]
    forms.alert(u'\n'.join(linhas), title=u'ArboREAL')


def executar(DB, app, forms, pasta_dados):
    if TEXTO(app.VersionNumber) != VERSAO_REVIT:
        raise ErroArbo(u'Este botão foi preparado para o Revit 2026.')
    modelos, rejeitados = ler_catalogo(pasta_dados)
    total = len(modelos) + len(rejeitados)
    if not modelos:
        raise ErroArbo(u'O catálogo não tem modelos válidos.')
    if rejeitados or total != MODELOS_ESPERADOS:
        forms.alert(
            u'O catálogo tem {0} modelos, com {1} rejeitados. O esperado são {2} '
            u'válidos. Você ainda pode usar os modelos válidos.'.format(
                total, len(rejeitados), MODELOS_ESPERADOS),
            title=u'ArboREAL')

    escolhidos = escolher_modelos(forms, modelos)
    if not escolhidos:
        return
    template = forms.pick_file(
        file_ext='rft', init_dir=getattr(app, 'FamilyTemplatePath', None) or '')
    if not template:
        return
    validar_template(DB, app, template)
    pasta_saida = forms.pick_folder(title=u'Pasta de saída das famílias')
    if not pasta_saida:
        return

    pasta, relatorio = executar_lote(
        DB, app, forms, template, pasta_dados, pasta_saida,
        escolhidos, rejeitados, total)
    mostrar_resumo(forms, pasta, relatorio)


def main():
    from pyrevit import HOST_APP, forms
    pasta_dados = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dados')
    try:
        executar(carregar_api(), HOST_APP.app, forms, pasta_dados)
    except ErroArbo as erro:
        forms.alert(TEXTO(erro), title=u'ArboREAL')


if __name__ == '__main__':
    main()
