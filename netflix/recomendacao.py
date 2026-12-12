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

def caracteristicas(titulo):
    pass


def similaridade(titulo_a, titulo_b):
    pass


def recommend(catalogo, title, n=5):
    pass
