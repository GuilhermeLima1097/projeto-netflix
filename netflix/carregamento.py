# carregamento dos dados
# - ler os ficheiros a partir de um caminho relativo (modulo csv da biblioteca standard)
# - tratar ficheiro nao encontrado
# - tratar linhas mal formadas
# - confirmar que as colunas esperadas existem
import csv
import logging
logger = logging.getLogger(__name__)
from typing import Any


CAMINHO_TITULOS = "data/titles.csv"
CAMINHO_CREDITOS = "data/credits.csv"


COLUNAS_TITULOS = [
    "id", "title", "type", "description", "release_year", "age_certification",
    "runtime", "genres", "production_countries", "seasons", "imdb_id",
    "imdb_score", "imdb_votes", "tmdb_popularity", "tmdb_score",
]

COLUNAS_CREDITOS = ["person_id", "id", "name", "character", "role"]

def _ler_registos_brutos(caminho: str) -> list[dict[Any, Any]]:
    """
    Função auxiliar interna: abre o ficheiro CSV em `caminho` com `csv.DictReader`
    e devolve a lista bruta de dicionários. Se o ficheiro não existir, regista o
    erro e devolve uma lista vazia.
    """
    try:
        with open(caminho, mode="r", newline="", encoding="utf-8") as ficheiro:
            leitor = csv.DictReader(ficheiro)
            return list(leitor)
    except FileNotFoundError:
        logger.error(
            "Ficheiro '%s' não encontrado. Verifique se os dados estão no caminho relativo correto.",
            caminho,
        )
        return []
    except OSError as erro:
        logger.error("Erro ao abrir o ficheiro '%s': %s", caminho, erro)
        return []


def dic_mal_formulado(caminho):
    """
    Lê o CSV em `caminho` e devolve apenas os registos mal formados — ou seja,
    linhas que têm colunas a mais (chave `None`) ou colunas em falta (valor `None`).
    """
    registos = _ler_registos_brutos(caminho)
    if not registos:
        return []

    mal_formados = [
        registo for registo in registos
        if None in registo.keys() or None in registo.values()
    ]

    if not mal_formados:
        logger.info("%s: nenhum registo mal formado detetado.", caminho)
    else:
        logger.warning("%s: %d registo(s) mal formado(s) encontrado(s).", caminho, len(mal_formados))

    return mal_formados
    

def ler_csv(caminho):
    """
    Lê um ficheiro CSV e devolve a lista de registos bem formados (sem chaves
    nem valores `None` introduzidos por linhas com número incorreto de colunas).
    """
    registos = _ler_registos_brutos(caminho)
    if not registos:
        return []

    registos_validos: list[dict[str, str]] = [
        {str(chave): str(valor) for chave, valor in registo.items()}
        for registo in registos
        if None not in registo.keys() and None not in registo.values()
    ]

    retirados = len(registos) - len(registos_validos)
    if retirados > 0:
        logger.warning(
            "%s: %d linha(s) mal formada(s) removida(s). Use dic_mal_formulado() para inspecionar.",
            caminho,
            retirados,
        )

    return registos_validos


def verificar_colunas(registos, colunas_esperadas):
    if not registos:
        print("Não há registos para verificar as colunas")
        return False
    em_falta = []
    for coluna in colunas_esperadas:
        if coluna not in registos[0].keys():
            em_falta.append(coluna)
    if em_falta:
        print(f"Faltam as colunas: {em_falta}")
        return False
    return True


def carregar_titulos(caminho: str = CAMINHO_TITULOS) -> list[dict[str, str]]:
    """
    Carrega e valida os registos do ficheiro de títulos (`titles.csv`).
    Devolve a lista de dicionários se as colunas esperadas existirem, ou `[]` caso contrário.
    """
    titulos = ler_csv(caminho)
    if not verificar_colunas(titulos, COLUNAS_TITULOS):
        return []
    return titulos


def carregar_creditos(caminho: str = CAMINHO_CREDITOS) -> list[dict[str, str]]:
    """
    Carrega e valida os registos do ficheiro de créditos (`credits.csv`).
    Devolve a lista de dicionários se as colunas esperadas existirem, ou `[]` caso contrário.
    """
    creditos = ler_csv(caminho)
    if not verificar_colunas(creditos, COLUNAS_CREDITOS):
        return []
    return creditos
