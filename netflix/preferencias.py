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


def _quartis(valores):
    """Limites dos quartis (Q1, mediana, Q3) de uma lista de numeros."""
    v = sorted(valores)
    return v[len(v) // 4], statistics.median(v), v[(3 * len(v)) // 4]


def _do_tipo(catalogo, tipo):
    """Titulos do catalogo, so filmes ("MOVIE") ou so series ("SHOW") se `tipo` for dado."""
    return [t for t in _titulos(catalogo) if tipo is None or t.get("type") == tipo]


def comparar_imdb_tmdb(catalogo, tipo=None):
    """
    Compara as notas dos dois sites nos titulos que tem as duas:
    {"n", "media_imdb", "media_tmdb", "mediana_imdb", "mediana_tmdb",
     "diferenca_media", "longe", "correlacao"}.
    `longe` e a percentagem de titulos em que as notas diferem mais de 1 ponto;
    `correlacao` vai de -1 a 1 (1 = os dois sites ordenam os titulos da mesma forma).
    """
    pares = [(t["imdb_score"], t["tmdb_score"]) for t in _do_tipo(catalogo, tipo)
             if t.get("imdb_score") is not None and t.get("tmdb_score")]
    if len(pares) < 2:
        logger.warning("Poucos titulos com as duas notas (tipo=%s)", tipo)
        return None
    imdb = [a for a, _ in pares]
    tmdb = [b for _, b in pares]
    return {
        "n": len(pares),
        "media_imdb": round(statistics.mean(imdb), 2),
        "media_tmdb": round(statistics.mean(tmdb), 2),
        "mediana_imdb": statistics.median(imdb),
        "mediana_tmdb": round(statistics.median(tmdb), 2),
        "diferenca_media": round(statistics.mean(b - a for a, b in pares), 2),
        "longe": round(100 * sum(1 for a, b in pares if abs(a - b) > 1) / len(pares), 1),
        "correlacao": round(statistics.correlation(imdb, tmdb), 2),
    }


def rating_por_popularidade(catalogo, tipo=None, nota="imdb_score"):
    """
    Divide os titulos em 4 grupos de popularidade TMDB (quartis) e da a nota
    media e mediana de cada grupo: [(grupo, n, media, mediana, acima), ...].
    `acima` e a percentagem do grupo com nota acima da mediana de todos.
    Usa quartis porque a popularidade tem valores extremos (poucos titulos
    muito populares), que estragariam uma media ou uma correlacao simples.
    `nota` pode ser "imdb_score" ou "tmdb_score".
    """
    titulos = [t for t in _do_tipo(catalogo, tipo)
               if t.get("tmdb_popularity") is not None and t.get(nota) is not None]
    if len(titulos) < 4:
        return []
    q1, q2, q3 = _quartis([t["tmdb_popularity"] for t in titulos])
    mediana_geral = statistics.median(t[nota] for t in titulos)
    grupos = {"1. menos populares": [], "2.": [], "3.": [], "4. mais populares": []}
    nomes = list(grupos)
    for t in titulos:
        p = t["tmdb_popularity"]
        i = 0 if p <= q1 else 1 if p <= q2 else 2 if p <= q3 else 3
        grupos[nomes[i]].append(t[nota])
    return [
        (g, len(v), round(statistics.mean(v), 2), round(statistics.median(v), 2),
         round(100 * sum(1 for x in v if x > mediana_geral) / len(v), 1))
        for g, v in grupos.items() if v
    ]


def _resumo_grupos(grupos, campo_votos=True):
    """[(grupo, n, media, mediana, votos_medios), ...] a partir de {grupo: [titulos]}."""
    resultado = []
    for g, ts in grupos.items():
        if ts:
            notas = [t["imdb_score"] for t in ts]
            votos = statistics.mean(int(t.get("imdb_votes") or 0) for t in ts)
            resultado.append((g, len(ts), round(statistics.mean(notas), 2),
                              statistics.median(notas), int(votos)))
    return resultado


def rating_por_temporadas(catalogo, genero=None):
    """
    Nas series: rating IMDb medio, mediano e votos medios por numero de temporadas:
    [(grupo, n, media, mediana, votos_medios), ...]. Com `genero`, so as series desse genero.
    """
    grupos = {"1 temporada": [], "2 temporadas": [], "3 temporadas": [], "4 a 5": [], "6 ou mais": []}
    nomes = list(grupos)
    for t in _do_tipo(catalogo, "SHOW"):
        s = t.get("seasons")
        if not s or t.get("imdb_score") is None:
            continue
        if genero and genero not in (t.get("genres") or []):
            continue
        i = 0 if s == 1 else 1 if s == 2 else 2 if s == 3 else 3 if s <= 5 else 4
        grupos[nomes[i]].append(t)
    return _resumo_grupos(grupos)


def rating_por_duracao(catalogo, tipo="MOVIE"):
    """
    Rating IMDb por duracao (runtime, em minutos): [(grupo, n, media, mediana, votos_medios), ...].
    Duracao 0 conta como em falta.
    """
    if tipo == "SHOW":
        limites = [(0, 20, "ate 20 min"), (20, 30, "21-30"), (30, 45, "31-45"), (45, 60, "46-60"), (60, 10**6, "mais de 60")]
    else:
        limites = [(0, 80, "ate 80 min"), (80, 100, "81-100"), (100, 120, "101-120"), (120, 150, "121-150"), (150, 10**6, "mais de 150")]
    grupos = {nome: [] for _, _, nome in limites}
    for t in _do_tipo(catalogo, tipo):
        d = t.get("runtime")
        if not d or t.get("imdb_score") is None:
            continue
        for a, b, nome in limites:
            if a < d <= b:
                grupos[nome].append(t)
                break
    return _resumo_grupos(grupos)


def rating_por_classificacao(catalogo, minimo_titulos=30):
    """
    Rating IMDb por classificacao etaria (age_certification, ex: TV-MA, PG-13):
    [(classificacao, n, media, mediana, votos_medios), ...], da melhor media para a pior.
    Titulos sem classificacao ficam de fora.
    """
    grupos = {}
    for t in _titulos(catalogo):
        c = t.get("age_certification")
        if c and t.get("imdb_score") is not None:
            grupos.setdefault(c, []).append(t)
    grupos = {c: ts for c, ts in grupos.items() if len(ts) >= minimo_titulos}
    return sorted(_resumo_grupos(grupos), key=lambda x: x[2], reverse=True)

