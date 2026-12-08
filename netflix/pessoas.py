# rede de atores e realizadores
# - usa a relacao entre titulos e creditos (campo id)
import logging                      # Regista avisos e informações de diagnóstico no log do projeto
from typing import Any              # Permite indicar tipos genéricos de dicionários e listas

# Logger específico deste módulo ("netflix.pessoas")
logger = logging.getLogger(__name__)


def _iter_creditos(
    creditos: dict[str, list[dict[str, Any]]] | list[dict[str, Any]],
):
    """
    Gera cada registo de crédito individual, aceitando tanto um dicionário
    indexado por `id` de título como uma lista simples de créditos.
    """
    if isinstance(creditos, dict):
        for lista_creditos in creditos.values():
            if isinstance(lista_creditos, list):
                for item in lista_creditos:
                    if isinstance(item, dict):
                        yield item
    elif isinstance(creditos, list):
        for item in creditos:
            if isinstance(item, dict):
                yield item
    else:
        logger.warning("Tipo de estrutura de créditos inesperado: %s", type(creditos).__name__)


def atores_mais_participacoes(
    catalogo: dict[str, dict[str, Any]] | list[dict[str, Any]],
    creditos: dict[str, list[dict[str, Any]]] | list[dict[str, Any]],
    n: int = 10,
) -> list[tuple[str, int]]:
    """
    Devolve os `n` atores (`role == 'ACTOR'`) com mais títulos distintos no catálogo,
    ordenados por número de participações decrescente.
    """
    if n <= 0:
        return []

    # Permite consultar rapidamente se um `id` de título existe no catálogo
    ids_validos = set(catalogo.keys()) if isinstance(catalogo, dict) else {
        str(t.get("id")).strip() for t in catalogo if isinstance(t, dict) and t.get("id")
    }

    # Associa cada nome de ator a um conjunto (`set`) de `id`s de títulos distintos
    titulos_por_ator: dict[str, set[str]] = {}

    for credito in _iter_creditos(creditos):
        papel = str(credito.get("role") or "").strip().upper()
        nome = str(credito.get("name") or "").strip()
        titulo_id = str(credito.get("id") or "").strip()

        if papel == "ACTOR" and nome and titulo_id in ids_validos:
            titulos_por_ator.setdefault(nome, set()).add(titulo_id)

    ranking = [(ator, len(ids)) for ator, ids in titulos_por_ator.items()]
    return sorted(ranking, key=lambda item: item[1], reverse=True)[:n]


def realizadores_mais_titulos(
    catalogo: dict[str, dict[str, Any]] | list[dict[str, Any]],
    creditos: dict[str, list[dict[str, Any]]] | list[dict[str, Any]],
    n: int = 10,
) -> list[tuple[str, int]]:
    """
    Devolve os `n` realizadores (`role == 'DIRECTOR'`) com mais títulos distintos
    no catálogo, ordenados por quantidade decrescente.
    """
    if n <= 0:
        return []

    ids_validos = set(catalogo.keys()) if isinstance(catalogo, dict) else {
        str(t.get("id")).strip() for t in catalogo if isinstance(t, dict) and t.get("id")
    }

    titulos_por_realizador: dict[str, set[str]] = {}

    for credito in _iter_creditos(creditos):
        papel = str(credito.get("role") or "").strip().upper()
        nome = str(credito.get("name") or "").strip()
        titulo_id = str(credito.get("id") or "").strip()

        if papel == "DIRECTOR" and nome and titulo_id in ids_validos:
            titulos_por_realizador.setdefault(nome, set()).add(titulo_id)

    ranking = [(realizador, len(ids)) for realizador, ids in titulos_por_realizador.items()]
    return sorted(ranking, key=lambda item: item[1], reverse=True)[:n]


def rating_medio_por_realizador(
    catalogo: dict[str, dict[str, Any]] | list[dict[str, Any]],
    creditos: dict[str, list[dict[str, Any]]] | list[dict[str, Any]],
) -> dict[str, float]:
    """
    Calcula o rating médio IMDb (`imdb_score`) por realizador para os títulos do
    catálogo que tenham rating válido (`None` é ignorado).
    """
    # Garante acesso direto a cada título pelo respetivo `id`
    mapa_titulos: dict[str, dict[str, Any]] = (
        catalogo
        if isinstance(catalogo, dict)
        else {
            str(t.get("id")).strip(): t
            for t in catalogo
            if isinstance(t, dict) and t.get("id")
        }
    )

    scores_por_realizador: dict[str, list[float]] = {}

    for credito in _iter_creditos(creditos):
        papel = str(credito.get("role") or "").strip().upper()
        nome = str(credito.get("name") or "").strip()
        titulo_id = str(credito.get("id") or "").strip()

        if papel == "DIRECTOR" and nome and titulo_id in mapa_titulos:
            score = mapa_titulos[titulo_id].get("imdb_score")
            if score is not None:
                try:
                    scores_por_realizador.setdefault(nome, []).append(float(score))
                except (TypeError, ValueError):
                    logger.warning("Score inválido ignorado para o título %s: %r", titulo_id, score)

    medias: dict[str, float] = {}
    for realizador, valores in scores_por_realizador.items():
        if valores:
            medias[realizador] = round(sum(valores) / len(valores), 2)

    return medias


def atores_varios_generos(
    catalogo: dict[str, dict[str, Any]] | list[dict[str, Any]],
    creditos: dict[str, list[dict[str, Any]]] | list[dict[str, Any]],
    minimo: int = 3,
) -> list[tuple[str, int]]:
    """
    Identifica atores que participaram em títulos que cobrem pelo menos `minimo`
    géneros distintos, devolvendo `(ator, num_generos)` ordenados do maior para o menor.
    """
    if minimo <= 0:
        minimo = 1

    mapa_titulos: dict[str, dict[str, Any]] = (
        catalogo
        if isinstance(catalogo, dict)
        else {
            str(t.get("id")).strip(): t
            for t in catalogo
            if isinstance(t, dict) and t.get("id")
        }
    )

    generos_por_ator: dict[str, set[str]] = {}

    for credito in _iter_creditos(creditos):
        papel = str(credito.get("role") or "").strip().upper()
        nome = str(credito.get("name") or "").strip()
        titulo_id = str(credito.get("id") or "").strip()

        if papel == "ACTOR" and nome and titulo_id in mapa_titulos:
            lista_generos = mapa_titulos[titulo_id].get("genres") or []
            if isinstance(lista_generos, list):
                for genero in lista_generos:
                    genero_limpo = str(genero or "").strip()
                    if genero_limpo:
                        generos_por_ator.setdefault(nome, set()).add(genero_limpo)

    versateis = [
        (ator, len(generos))
        for ator, generos in generos_por_ator.items()
        if len(generos) >= minimo
    ]
    return sorted(versateis, key=lambda item: item[1], reverse=True)


def atores_e_realizadores(
    creditos: dict[str, list[dict[str, Any]]] | list[dict[str, Any]],
) -> list[str]:
    """
    Devolve a lista ordenada alfabeticamente das pessoas que surgem tanto como
    ator (`ACTOR`) como realizador (`DIRECTOR`) ao longo do ficheiro de créditos.
    """
    atores: set[str] = set()
    realizadores: set[str] = set()

    for credito in _iter_creditos(creditos):
        papel = str(credito.get("role") or "").strip().upper()
        nome = str(credito.get("name") or "").strip()
        if not nome:
            continue

        if papel == "ACTOR":
            atores.add(nome)
        elif papel == "DIRECTOR":
            realizadores.add(nome)

    # Interseção de conjuntos: apenas nomes presentes em ambos os papéis
    return sorted(atores & realizadores)