# preferencias do publico
# - o que e mais bem avaliado (imdb_score) e mais visto (imdb_votes)
# - por genero, por pais e por periodo, e os melhores titulos de cada um
# - so entram titulos com um minimo de votos: uma nota dada por 20 pessoas
#   nao diz o mesmo que uma nota dada por 100 mil

import logging
import statistics

from netflix.temporal import agrupar_por_periodo

logger = logging.getLogger(__name__)

MINIMO_VOTOS = 1000


def _titulos(catalogo):
    """Devolve a lista de titulos, quer o catalogo seja um dict {id: titulo} ou uma lista."""
    if isinstance(catalogo, dict):
        return list(catalogo.values())
    if isinstance(catalogo, list):
        return catalogo
    logger.warning("Tipo de catalogo inesperado em preferencias: %s", type(catalogo).__name__)
    return []


def _avaliados(titulos, minimo_votos=MINIMO_VOTOS):
    """So os titulos com rating IMDb e pelo menos `minimo_votos` votos."""
    return [
        t for t in titulos
        if t.get("imdb_score") is not None and (t.get("imdb_votes") or 0) >= minimo_votos
    ]


def _media_por(titulos, campo, minimo_titulos):
    """
    Rating medio de cada valor de um campo-lista (genres ou production_countries):
    lista de (valor, media, n_titulos), da melhor media para a pior.
    Valores com menos de `minimo_titulos` titulos ficam de fora.
    """
    notas = {}
    for t in titulos:
        for valor in t.get(campo) or []:
            notas.setdefault(valor, []).append(t["imdb_score"])
    resultado = [
        (valor, round(sum(n) / len(n), 2), len(n))
        for valor, n in notas.items() if len(n) >= minimo_titulos
    ]
    return sorted(resultado, key=lambda x: x[1], reverse=True)


def rating_medio_por_genero(catalogo, minimo_votos=MINIMO_VOTOS, minimo_titulos=20):
    """Que generos sao mais bem avaliados: [(genero, media, n_titulos), ...]."""
    return _media_por(_avaliados(_titulos(catalogo), minimo_votos), "genres", minimo_titulos)


def rating_medio_por_pais(catalogo, minimo_votos=MINIMO_VOTOS, minimo_titulos=20):
    """Que paises de producao sao mais bem avaliados: [(pais, media, n_titulos), ...]."""
    return _media_por(_avaliados(_titulos(catalogo), minimo_votos), "production_countries", minimo_titulos)


def distribuicao_rating_por_pais(catalogo, paises, minimo_votos=MINIMO_VOTOS):
    """
    Para cada pais pedido, a distribuicao dos ratings dos seus titulos:
    {pais: {"n", "media", "mediana", "q1", "q3", "notas"}}.
    A mediana nao e puxada por titulos extremos (outliers), por isso
    serve para confirmar se a media representa bem o pais.
    """
    avaliados = _avaliados(_titulos(catalogo), minimo_votos)
    resultado = {}
    for pais in paises:
        notas = sorted(t["imdb_score"] for t in avaliados if pais in (t.get("production_countries") or []))
        if not notas:
            continue
        resultado[pais] = {
            "n": len(notas),
            "media": round(sum(notas) / len(notas), 2),
            "mediana": statistics.median(notas),
            "q1": notas[len(notas) // 4],
            "q3": notas[(3 * len(notas)) // 4],
            "notas": notas,
        }
    return resultado


def votos_por_genero(catalogo):
    """
    Total de votos IMDb de cada genero: [(genero, votos), ...], do mais votado.
    Os votos servem de aproximacao a quanto um genero e visto.
    """
    votos = {}
    for t in _titulos(catalogo):
        for genero in t.get("genres") or []:
            votos[genero] = votos.get(genero, 0) + int(t.get("imdb_votes") or 0)
    return sorted(votos.items(), key=lambda x: x[1], reverse=True)


def melhores_titulos(catalogo, n=5, pais=None, genero=None, tipo=None,
                     ano_minimo=None, ano_maximo=None, minimo_votos=10000):
    """
    Os `n` titulos com melhor rating IMDb, opcionalmente so de um pais,
    genero, tipo ou intervalo de anos. Em caso de empate ganha o mais votado.
    """
    escolhidos = []
    for t in _avaliados(_titulos(catalogo), minimo_votos):
        ano = t.get("release_year")
        if pais and pais not in (t.get("production_countries") or []):
            continue
        if genero and genero not in (t.get("genres") or []):
            continue
        if tipo and t.get("type") != tipo:
            continue
        if ano_minimo is not None and (ano is None or ano < ano_minimo):
            continue
        if ano_maximo is not None and (ano is None or ano > ano_maximo):
            continue
        escolhidos.append(t)
    escolhidos.sort(key=lambda t: (t["imdb_score"], t.get("imdb_votes") or 0), reverse=True)
    return escolhidos[:n]


def pessoas_favoritas(catalogo, indice_creditos, papel="ACTOR", n=10, minimo_titulos=5,
                      minimo_votos=MINIMO_VOTOS):
    """
    Atores (papel='ACTOR') ou realizadores (papel='DIRECTOR') com melhor rating
    IMDb medio nos seus titulos: [(nome, media, n_titulos, votos), ...].
    Usa o person_id para nao juntar pessoas diferentes com o mesmo nome e
    so conta quem tem pelo menos `minimo_titulos` titulos avaliados.
    """
    if isinstance(catalogo, dict):
        por_id = catalogo
    else:
        por_id = {t.get("id"): t for t in _titulos(catalogo)}
    avaliados = {t["id"] for t in _avaliados(list(por_id.values()), minimo_votos)}

    titulos_pessoa = {}
    nomes = {}
    for titulo_id, creditos in (indice_creditos or {}).items():
        if titulo_id not in avaliados:
            continue
        for c in creditos:
            if c.get("role") != papel or not c.get("person_id"):
                continue
            titulos_pessoa.setdefault(c["person_id"], set()).add(titulo_id)
            nomes[c["person_id"]] = c.get("name")

    resultado = []
    for pessoa, ids in titulos_pessoa.items():
        if len(ids) < minimo_titulos:
            continue
        notas = [por_id[i]["imdb_score"] for i in ids]
        votos = sum(int(por_id[i].get("imdb_votes") or 0) for i in ids)
        resultado.append((nomes[pessoa], round(sum(notas) / len(notas), 2), len(ids), votos))
    resultado.sort(key=lambda x: (x[1], x[3]), reverse=True)
    return resultado[:n]


def genero_preferido_por_periodo(catalogo, tamanho_periodo=5, ano_minimo=1990,
                                 minimo_votos=MINIMO_VOTOS, minimo_titulos=10):
    """
    Para cada periodo, o genero mais bem avaliado e o mais votado:
    {periodo: {"melhor": (genero, media, n), "mais_votado": (genero, votos)}}.
    """
    resultado = {}
    grupos = agrupar_por_periodo(catalogo, tamanho_periodo, ano_minimo=ano_minimo)
    for periodo, titulos in grupos.items():
        medias = _media_por(_avaliados(titulos, minimo_votos), "genres", minimo_titulos)
        votos = votos_por_genero(titulos)
        resultado[periodo] = {
            "melhor": medias[0] if medias else None,
            "mais_votado": votos[0] if votos else None,
        }
    return resultado


def rating_por_genero_e_periodo(catalogo, generos, tamanho_periodo=5, ano_minimo=1990,
                                minimo_votos=MINIMO_VOTOS, minimo_titulos=5):
    """
    Rating medio de cada genero pedido em cada periodo:
    {periodo: {genero: media}}; fica None quando ha menos de `minimo_titulos`.
    """
    resultado = {}
    grupos = agrupar_por_periodo(catalogo, tamanho_periodo, ano_minimo=ano_minimo)
    for periodo, titulos in grupos.items():
        medias = {g: m for g, m, _ in _media_por(_avaliados(titulos, minimo_votos), "genres", minimo_titulos)}
        resultado[periodo] = {g: medias.get(g) for g in generos}
    return resultado

