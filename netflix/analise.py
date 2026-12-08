# analise do catalogo
# - quantos filmes (e series) existem
# - generos mais frequentes
# - paises com mais producoes
# - distribuicao dos ratings imdb


import logging
from typing import Any

logger = logging.getLogger(__name__)


def _obter_titulos(
    catalogo: dict[str, dict[str, Any]] | list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Devolve a lista de títulos quer `catalogo` seja um dict (id -> título) ou uma list."""
    if isinstance(catalogo, dict):
        return list(catalogo.values())
    if isinstance(catalogo, list):
        return catalogo
    logger.warning("Tipo de catálogo inesperado em analise: %s", type(catalogo).__name__)
    return []


def contar_por_tipo(
    catalogo: dict[str, dict[str, Any]] | list[dict[str, Any]],
) -> dict[str, int]:
    """
    Conta quantos títulos existem de cada tipo (ex.: 'MOVIE', 'SHOW') no catálogo.
    Retorna um dicionário {tipo: contagem}.
    """
    contagem: dict[str, int] = {}

    for titulo in _obter_titulos(catalogo):
        # Usa 'type' (nome real no CSV) com fallback para 'show_type'
        tipo = titulo.get("type") or titulo.get("show_type")
        if tipo:
            tipo_limpo = str(tipo).strip()
            if tipo_limpo:
                contagem[tipo_limpo] = contagem.get(tipo_limpo, 0) + 1

    return contagem


def generos_mais_frequentes(
    catalogo: dict[str, dict[str, Any]] | list[dict[str, Any]],
    n: int = 10,
) -> list[tuple[str, int]]:
    """
    Retorna os `n` géneros mais frequentes no catálogo sob a forma de lista
    de tuplos `(genero, quantidade)` ordenados da maior para a menor frequência.
    """
    if n <= 0:
        return []

    generos: dict[str, int] = {}

    for titulo in _obter_titulos(catalogo):
        lista_generos = titulo.get("genres") or []
        if isinstance(lista_generos, list):
            for genero in lista_generos:
                if genero:
                    genero_limpo = str(genero).strip()
                    if genero_limpo:
                        generos[genero_limpo] = generos.get(genero_limpo, 0) + 1

    return sorted(generos.items(), key=lambda item: item[1], reverse=True)[:n]


def paises_mais_frequentes(
    catalogo: dict[str, dict[str, Any]] | list[dict[str, Any]],
    n: int = 10,
) -> list[tuple[str, int]]:
    """
    Retorna os `n` países com mais produções no catálogo, percorrendo a lista
    `production_countries` de cada título.
    """
    if n <= 0:
        return []

    paises: dict[str, int] = {}

    for titulo in _obter_titulos(catalogo):
        # No CSV real o campo é 'production_countries' (lista de códigos de país, ex.: ['US', 'GB'])
        lista_paises = titulo.get("production_countries") or []
        if isinstance(lista_paises, list):
            for pais in lista_paises:
                if pais:
                    pais_limpo = str(pais).strip()
                    if pais_limpo:
                        paises[pais_limpo] = paises.get(pais_limpo, 0) + 1

    return sorted(paises.items(), key=lambda item: item[1], reverse=True)[:n]


def distribuicao_ratings(
    catalogo: dict[str, dict[str, Any]] | list[dict[str, Any]],
    tamanho_intervalo: float = 1.0,
) -> list[tuple[float, int]]:
    """
    Retorna a distribuição dos ratings IMDb (`imdb_score`) agrupada em intervalos
    de amplitude `tamanho_intervalo`, ordenada pelo limite inferior do intervalo.
    """
    if tamanho_intervalo <= 0:
        raise ValueError("tamanho_intervalo deve ser maior que zero.")

    ratings: dict[float, int] = {}

    for titulo in _obter_titulos(catalogo):
        # No CSV real o campo chama-se 'imdb_score'
        rating = titulo.get("imdb_score")
        if rating is not None:
            try:
                score = float(rating)
            except (TypeError, ValueError):
                logger.warning("Rating inválido ignorado em distribuicao_ratings: %r", rating)
                continue

            limite_inferior = round((score // tamanho_intervalo) * tamanho_intervalo, 4)
            ratings[limite_inferior] = ratings.get(limite_inferior, 0) + 1

    return sorted(ratings.items(), key=lambda item: item[0])