# analise temporal do catalogo
# - quantos titulos (filmes e series) por ano
# - como mudam os generos, os ratings, a duracao e os paises ao longo do tempo
# - nas evolucoes os anos sao agrupados em periodos (ex: de 5 em 5 anos),
#   porque antes de 2000 ha muito poucos titulos por ano

import logging

logger = logging.getLogger(__name__)


def _titulos(catalogo):
    """Devolve a lista de titulos, quer o catalogo seja um dict {id: titulo} ou uma lista."""
    if isinstance(catalogo, dict):
        return list(catalogo.values())
    if isinstance(catalogo, list):
        return catalogo
    logger.warning("Tipo de catalogo inesperado em temporal: %s", type(catalogo).__name__)
    return []


def _inicio_periodo(ano, tamanho_periodo):
    """Ano em que comeca o periodo do `ano` (ex: 2017 com periodos de 5 -> 2015)."""
    return ano - ano % tamanho_periodo


def agrupar_por_periodo(catalogo, tamanho_periodo=5, tipo=None, ano_minimo=None):
    """
    Junta os titulos por periodo de lancamento: {inicio_do_periodo: [titulos]}.
    Com `tipo` ('MOVIE' ou 'SHOW') so guarda esse tipo; com `ano_minimo`
    ignora os titulos mais antigos. Titulos sem ano ficam de fora.
    """
    if tamanho_periodo <= 0:
        raise ValueError("tamanho_periodo tem de ser maior que zero")

    grupos = {}
    sem_ano = 0
    for titulo in _titulos(catalogo):
        ano = titulo.get("release_year")
        if ano is None:
            sem_ano += 1
            continue
        if tipo and titulo.get("type") != tipo:
            continue
        if ano_minimo is not None and ano < ano_minimo:
            continue
        grupos.setdefault(_inicio_periodo(ano, tamanho_periodo), []).append(titulo)

    if sem_ano:
        logger.warning("%d titulos sem ano de lancamento ignorados", sem_ano)
    return dict(sorted(grupos.items()))


def titulos_por_ano(catalogo, tipo=None):
    """
    Conta os titulos lancados em cada ano: {ano: quantidade}, por ordem de ano.
    Com `tipo` ('MOVIE' ou 'SHOW') conta so esse tipo.
    """
    contagem = {}
    for titulo in _titulos(catalogo):
        ano = titulo.get("release_year")
        if ano is None:
            continue
        if tipo and titulo.get("type") != tipo:
            continue
        contagem[ano] = contagem.get(ano, 0) + 1
    return dict(sorted(contagem.items()))


def filmes_por_ano(catalogo):
    """Numero de filmes por ano de lancamento."""
    return titulos_por_ano(catalogo, tipo="MOVIE")


def series_por_ano(catalogo):
    """Numero de series por ano de lancamento."""
    return titulos_por_ano(catalogo, tipo="SHOW")


def evolucao_generos(catalogo, generos=None, tamanho_periodo=5, ano_minimo=1990):
    """
    Percentagem de titulos de cada periodo que tem cada genero:
    {periodo: {genero: percentagem}}.
    Usa percentagens e nao contagens porque o numero de titulos cresce
    muito com os anos; assim ve-se se um genero ganhou peso ou nao.
    Com `generos` (lista) so calcula esses.
    """
    resultado = {}
    for periodo, titulos in agrupar_por_periodo(catalogo, tamanho_periodo, ano_minimo=ano_minimo).items():
        contagem = {}
        for titulo in titulos:
            for genero in titulo.get("genres") or []:
                if generos is None or genero in generos:
                    contagem[genero] = contagem.get(genero, 0) + 1
        resultado[periodo] = {
            genero: round(100 * n / len(titulos), 1)
            for genero, n in sorted(contagem.items(), key=lambda par: par[1], reverse=True)
        }
    return resultado


def _media(valores):
    """Media de uma lista de numeros, ou None se a lista estiver vazia."""
    if not valores:
        return None
    return round(sum(valores) / len(valores), 2)


def evolucao_ratings(catalogo, tamanho_periodo=5, ano_minimo=1990):
    """
    Rating IMDb medio de cada periodo: {periodo: {"media": x, "titulos": n}}.
    `titulos` diz quantos titulos tinham rating (os que nao tem sao ignorados),
    para se perceber se a media e de muitos ou de poucos titulos.
    """
    resultado = {}
    for periodo, titulos in agrupar_por_periodo(catalogo, tamanho_periodo, ano_minimo=ano_minimo).items():
        scores = [t["imdb_score"] for t in titulos if t.get("imdb_score") is not None]
        resultado[periodo] = {"media": _media(scores), "titulos": len(scores)}
    return resultado


def evolucao_duracao(catalogo, tipo="MOVIE", tamanho_periodo=5, ano_minimo=1990):
    """
    Duracao media (minutos) de cada periodo: {periodo: {"media": x, "titulos": n}}.
    Por defeito so filmes: nas series o runtime e a duracao de um episodio,
    por isso nao faz sentido misturar os dois tipos.
    Duracoes de 0 minutos sao tratadas como valor em falta.
    """
    resultado = {}
    grupos = agrupar_por_periodo(catalogo, tamanho_periodo, tipo=tipo, ano_minimo=ano_minimo)
    for periodo, titulos in grupos.items():
        duracoes = [t["runtime"] for t in titulos if t.get("runtime")]
        resultado[periodo] = {"media": _media(duracoes), "titulos": len(duracoes)}
    return resultado


def evolucao_paises(catalogo, n=5, tamanho_periodo=5, ano_minimo=1990):
    """
    Para cada periodo, os `n` paises com mais producoes e a percentagem de
    titulos do periodo em que participam: {periodo: [(pais, percentagem), ...]}.
    Um titulo com varios paises conta para todos eles.
    """
    resultado = {}
    for periodo, titulos in agrupar_por_periodo(catalogo, tamanho_periodo, ano_minimo=ano_minimo).items():
        contagem = {}
        for titulo in titulos:
            for pais in titulo.get("production_countries") or []:
                contagem[pais] = contagem.get(pais, 0) + 1
        mais_frequentes = sorted(contagem.items(), key=lambda par: par[1], reverse=True)[:n]
        resultado[periodo] = [(pais, round(100 * q / len(titulos), 1)) for pais, q in mais_frequentes]
    return resultado
