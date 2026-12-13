# sistema de recomendacao
# - sem bibliotecas de machine learning, a metrica e feita de raiz
# - decidir que caracteristicas usar (generos, pais, tipo, descricao, ...)
# - decidir como se comparam e como se calcula a similaridade
# - decidir como se ordenam os resultados

import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

# Palavras comuns em português e inglês sem grande valor temático
STOPWORDS = {
    "a", "o", "as", "os", "um", "uma", "de", "da", "do", "das", "dos",
    "e", "em", "no", "na", "para", "por", "com", "sem", "que",
    "the", "and", "or", "of", "to", "in", "on", "for", "with", "is", "are",
}


def _palavras_chave(texto: Any) -> set[str]:
    """Extrai palavras (UTF-8 / Unicode) com 3+ letras sem stopwords."""
    if not texto:
        return set()
    # Em Python 3, \w apanha letras Unicode (incluindo acentos) e dígitos
    palavras = re.findall(r"\w{3,}", str(texto).lower())
    return {p for p in palavras if p not in STOPWORDS}


def _jaccard(a: set[str], b: set[str]) -> float:
    """Calcula a similaridade de Jaccard entre dois conjuntos."""
    if not a and not b:
        return 0.0
    return len(a & b) / len(a | b)


def caracteristicas(titulo: dict[str, Any]) -> dict[str, Any]:
    """Extrai do título as características usadas para comparar com outros títulos."""
    return {
        "generos": set(titulo.get("genres") or []),
        "paises": set(titulo.get("production_countries") or []),
        "tipo": titulo.get("type"),
        "ano": titulo.get("release_year"),
        "descricao": _palavras_chave(titulo.get("description")),
    }


def similaridade(titulo_a: dict[str, Any], titulo_b: dict[str, Any]) -> float:
    """Calcula a similaridade entre dois títulos (de 0.0 a 1.0) sem ML."""
    a = caracteristicas(titulo_a)
    b = caracteristicas(titulo_b)

    pontos = 0.0
    total_peso = 0.0

    # Géneros (peso 0.45)
    pontos += 0.45 * _jaccard(a["generos"], b["generos"])
    total_peso += 0.45

    # Tipo MOVIE / SHOW (peso 0.20)
    if a["tipo"] and b["tipo"]:
        pontos += 0.20 if a["tipo"] == b["tipo"] else 0.0
        total_peso += 0.20

    # Países (peso 0.15)
    pontos += 0.15 * _jaccard(a["paises"], b["paises"])
    total_peso += 0.15

    # Proximidade do ano (até 15 anos de diferença, peso 0.10)
    if a["ano"] is not None and b["ano"] is not None:
        diff = abs(a["ano"] - b["ano"])
        if diff <= 15:
            pontos += 0.10 * (1.0 - diff / 15.0)
        total_peso += 0.10

    # Descrição (peso 0.10)
    if a["descricao"] and b["descricao"]:
        pontos += 0.10 * _jaccard(a["descricao"], b["descricao"])
        total_peso += 0.10

    return round(pontos / total_peso, 4) if total_peso else 0.0
    


def recommend(
    catalogo: dict[str, dict[str, Any]] | list[dict[str, Any]],
    title: str,
    n: int = 5,
) -> list[dict[str, Any]]:
    """Devolve até n títulos mais parecidos com `title`."""
    if n <= 0:
        return []

    titulos = list(catalogo.values()) if isinstance(catalogo, dict) else list(catalogo)
    if not titulos:
        logger.warning("Catálogo vazio na recomendação para %r.", title)
        return []

    termo = str(title or "").strip().lower()
    if not termo:
        return []

    # Procura o título base por id ou por nome (exato primeiro, depois parcial)
    base = None
    if isinstance(catalogo, dict) and title in catalogo:
        base = catalogo[title]
    else:
        for item in titulos:
            nome = str(item.get("title") or "").strip().lower()
            if str(item.get("id") or "").strip().lower() == termo or nome == termo:
                base = item
                break
        if base is None:
            for item in titulos:
                nome = str(item.get("title") or "").strip().lower()
                if nome and termo in nome:
                    base = item
                    break

    if base is None:
        logger.warning("Título não encontrado para recomendação: %r.", title)
        return []

    id_base = base.get("id")
    candidatos: list[tuple[float, dict[str, Any]]] = []

    for item in titulos:
        if id_base is not None and item.get("id") == id_base:
            continue
        score = similaridade(base, item)
        if score > 0:
            candidatos.append((score, item))

    candidatos.sort(
        key=lambda par: (-par[0], str(par[1].get("title") or "").lower())
    )

    resultados = []
    for score, item in candidatos[:n]:
        copia = dict(item)
        copia["similaridade"] = score
        resultados.append(copia)

    logger.info("Recomendados %d título(s) para %r.", len(resultados), base.get("title") or id_base)
    return resultados