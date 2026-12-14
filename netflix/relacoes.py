# relacoes entre pessoas e generos
# - em que generos trabalha cada pessoa
# - que realizadores e que atores dominam cada genero
# - que atores e realizadores trabalham juntos mais vezes
# - quanto da nota se explica por quem fez o titulo, e onde o IMDb e o TMDB discordam
# - usa o person_id para nao juntar pessoas diferentes com o mesmo nome

import logging
import random
import statistics

from netflix.preferencias import MINIMO_VOTOS

logger = logging.getLogger(__name__)


def _participacoes(catalogo, indice_creditos, papel):
    """
    Gera (person_id, nome, titulo) para cada participacao com o papel pedido
    ('ACTOR' ou 'DIRECTOR') num titulo que existe no catalogo.
    """
    for titulo_id, creditos in (indice_creditos or {}).items():
        titulo = catalogo.get(titulo_id) if isinstance(catalogo, dict) else None
        if titulo is None:
            continue
        for c in creditos:
            if c.get("role") == papel and c.get("person_id"):
                yield c["person_id"], c.get("name"), titulo


def genero_principal(catalogo, indice_creditos, papel="ACTOR", n=10):
    """
    Para as `n` pessoas com mais titulos, o genero em que mais trabalham:
    [(nome, n_titulos, genero, titulos_nesse_genero), ...].
    """
    titulos = {}
    nomes = {}
    for pessoa, nome, titulo in _participacoes(catalogo, indice_creditos, papel):
        titulos.setdefault(pessoa, {})[titulo["id"]] = titulo
        nomes[pessoa] = nome
    mais_ativos = sorted(titulos, key=lambda p: len(titulos[p]), reverse=True)[:n]
    resultado = []
    for pessoa in mais_ativos:
        contagem = {}
        for titulo in titulos[pessoa].values():
            for genero in titulo.get("genres") or []:
                contagem[genero] = contagem.get(genero, 0) + 1
        if contagem:
            genero, quantos = max(contagem.items(), key=lambda par: par[1])
            resultado.append((nomes[pessoa], len(titulos[pessoa]), genero, quantos))
    return resultado


def pessoas_por_genero(catalogo, indice_creditos, genero, papel="DIRECTOR", n=5):
    """Quem tem mais titulos num genero: [(nome, n_titulos), ...]."""
    titulos = {}
    nomes = {}
    for pessoa, nome, titulo in _participacoes(catalogo, indice_creditos, papel):
        if genero in (titulo.get("genres") or []):
            titulos.setdefault(pessoa, set()).add(titulo["id"])
            nomes[pessoa] = nome
    ranking = sorted(titulos.items(), key=lambda par: len(par[1]), reverse=True)[:n]
    return [(nomes[p], len(ids)) for p, ids in ranking]


def favoritos_por_genero(catalogo, indice_creditos, genero, papel="ACTOR", n=5,
                         minimo_titulos=3, minimo_votos=MINIMO_VOTOS):
    """
    Quem tem o melhor rating IMDb medio dentro de um genero:
    [(nome, media, n_titulos), ...], so com titulos com votos suficientes.
    """
    notas = {}
    nomes = {}
    vistos = set()
    for pessoa, nome, titulo in _participacoes(catalogo, indice_creditos, papel):
        if genero not in (titulo.get("genres") or []):
            continue
        if titulo.get("imdb_score") is None or (titulo.get("imdb_votes") or 0) < minimo_votos:
            continue
        if (pessoa, titulo["id"]) in vistos:
            continue
        vistos.add((pessoa, titulo["id"]))
        notas.setdefault(pessoa, []).append(titulo["imdb_score"])
        nomes[pessoa] = nome
    resultado = [
        (nomes[p], round(sum(v) / len(v), 2), len(v))
        for p, v in notas.items() if len(v) >= minimo_titulos
    ]
    return sorted(resultado, key=lambda x: (x[1], x[2]), reverse=True)[:n]


def parcerias(catalogo, indice_creditos, n=10, minimo_titulos=3):
    """
    Pares ator + realizador que trabalharam juntos mais vezes:
    [(ator, realizador, n_titulos, rating_medio), ...].
    rating_medio e None quando nenhum dos titulos tem rating.
    """
    juntos = {}
    nomes = {}
    for titulo_id, creditos in (indice_creditos or {}).items():
        titulo = catalogo.get(titulo_id) if isinstance(catalogo, dict) else None
        if titulo is None:
            continue
        atores = {c["person_id"] for c in creditos if c.get("role") == "ACTOR" and c.get("person_id")}
        realizadores = {c["person_id"] for c in creditos if c.get("role") == "DIRECTOR" and c.get("person_id")}
        for c in creditos:
            if c.get("person_id"):
                nomes[c["person_id"]] = c.get("name")
        for a in atores:
            for r in realizadores:
                if a != r:
                    juntos.setdefault((a, r), []).append(titulo)
    resultado = []
    for (a, r), titulos in juntos.items():
        if len(titulos) < minimo_titulos:
            continue
        notas = [t["imdb_score"] for t in titulos if t.get("imdb_score") is not None]
        media = round(sum(notas) / len(notas), 2) if notas else None
        resultado.append((nomes[a], nomes[r], len(titulos), media))
    resultado.sort(key=lambda x: (x[2], x[3] or 0), reverse=True)
    return resultado[:n]


def _titulos_avaliados_por_pessoa(catalogo, indice_creditos, papel, minimo_votos):
    """{person_id: (nome, [titulos avaliados])}, cada titulo uma so vez por pessoa."""
    por_pessoa = {}
    for pessoa, nome, titulo in _participacoes(catalogo, indice_creditos, papel):
        if titulo.get("imdb_score") is None or (titulo.get("imdb_votes") or 0) < minimo_votos:
            continue
        registo = por_pessoa.setdefault(pessoa, (nome, {}))
        registo[1][titulo["id"]] = titulo
    return {p: (nome, list(titulos.values())) for p, (nome, titulos) in por_pessoa.items()}


def perfil_pessoa(catalogo, indice_creditos, nome, papel="ACTOR", minimo_votos=MINIMO_VOTOS):
    """
    Rating de uma pessoa por genero e ao longo do tempo:
    {"nome", "por_genero": [(genero, media, n)], "por_ano": [(ano, titulo, rating)]}.
    Devolve None se a pessoa nao tiver titulos avaliados.
    """
    alvo = nome.strip().lower()
    for pessoa, (nome_pessoa, titulos) in _titulos_avaliados_por_pessoa(catalogo, indice_creditos, papel, minimo_votos).items():
        if (nome_pessoa or "").lower() != alvo:
            continue
        notas = {}
        for t in titulos:
            for genero in t.get("genres") or []:
                notas.setdefault(genero, []).append(t["imdb_score"])
        por_genero = sorted(((g, round(sum(v) / len(v), 2), len(v)) for g, v in notas.items()),
                            key=lambda x: x[2], reverse=True)
        por_ano = sorted((t["release_year"], t["title"], t["imdb_score"]) for t in titulos if t.get("release_year"))
        return {"nome": nome_pessoa, "por_genero": por_genero, "por_ano": por_ano}
    return None


def principal_vs_outros(catalogo, indice_creditos, papel="ACTOR", minimo_titulos=6,
                        minimo_votos=MINIMO_VOTOS):
    """
    Para cada pessoa com pelo menos `minimo_titulos` titulos avaliados, compara o
    rating no seu genero principal (onde tem mais titulos) com o rating nos outros.
    Devolve {"pessoas": n, "melhor_no_principal": n, "melhor_nos_outros": n,
             "exemplos": [(nome, genero, media_principal, media_outros), ...]}.
    """
    melhor_principal = melhor_outros = 0
    exemplos = []
    for pessoa, (nome, titulos) in _titulos_avaliados_por_pessoa(catalogo, indice_creditos, papel, minimo_votos).items():
        if len(titulos) < minimo_titulos:
            continue
        contagem = {}
        for t in titulos:
            for genero in t.get("genres") or []:
                contagem[genero] = contagem.get(genero, 0) + 1
        if not contagem:
            continue
        principal = max(contagem, key=contagem.get)
        no_principal = [t["imdb_score"] for t in titulos if principal in (t.get("genres") or [])]
        fora = [t["imdb_score"] for t in titulos if principal not in (t.get("genres") or [])]
        if not fora:
            continue
        m1, m2 = sum(no_principal) / len(no_principal), sum(fora) / len(fora)
        if m1 >= m2:
            melhor_principal += 1
        else:
            melhor_outros += 1
        exemplos.append((nome, principal, round(m1, 2), round(m2, 2)))
    exemplos.sort(key=lambda x: abs(x[2] - x[3]), reverse=True)
    return {"pessoas": melhor_principal + melhor_outros, "melhor_no_principal": melhor_principal,
            "melhor_nos_outros": melhor_outros, "exemplos": exemplos[:6]}


def evolucao_carreiras(catalogo, indice_creditos, papel="DIRECTOR", minimo_titulos=6,
                       minimo_votos=MINIMO_VOTOS, margem=0.3):
    """
    Divide os titulos de cada pessoa (por ano) em primeira e segunda metade da
    carreira e compara o rating medio das duas. Conta quem melhorou, piorou
    (diferenca maior do que `margem`) ou ficou igual.
    Devolve {"melhorou", "piorou", "igual", "exemplos": [(nome, antes, depois, anos)]}.
    """
    contas = {"melhorou": 0, "piorou": 0, "igual": 0}
    exemplos = []
    for pessoa, (nome, titulos) in _titulos_avaliados_por_pessoa(catalogo, indice_creditos, papel, minimo_votos).items():
        titulos = sorted((t for t in titulos if t.get("release_year")), key=lambda t: t["release_year"])
        if len(titulos) < minimo_titulos:
            continue
        meio = len(titulos) // 2
        antes = sum(t["imdb_score"] for t in titulos[:meio]) / meio
        depois = sum(t["imdb_score"] for t in titulos[meio:]) / (len(titulos) - meio)
        diferenca = depois - antes
        if diferenca > margem:
            contas["melhorou"] += 1
        elif diferenca < -margem:
            contas["piorou"] += 1
        else:
            contas["igual"] += 1
        exemplos.append((nome, round(antes, 2), round(depois, 2),
                         f"{titulos[0]['release_year']}-{titulos[-1]['release_year']}"))
    exemplos.sort(key=lambda x: x[2] - x[1])
    contas["exemplos"] = exemplos[:3] + exemplos[-3:]
    return contas

