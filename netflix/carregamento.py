# carregamento dos dados
# - ler os ficheiros a partir de um caminho relativo (modulo csv da biblioteca standard)
# - tratar ficheiro nao encontrado
# - tratar linhas mal formadas
# - confirmar que as colunas esperadas existem

CAMINHO_TITULOS = "dados/titles.csv"
CAMINHO_CREDITOS = "dados/credits.csv"

COLUNAS_TITULOS = [
    "id", "title", "type", "description", "release_year", "age_certification",
    "runtime", "genres", "production_countries", "seasons", "imdb_id",
    "imdb_score", "imdb_votes", "tmdb_popularity", "tmdb_score",
]

COLUNAS_CREDITOS = ["person_id", "id", "name", "character", "role"]


def ler_csv(caminho):
    pass


def verificar_colunas(registos, colunas_esperadas):
    pass


def carregar_titulos(caminho=CAMINHO_TITULOS):
    pass


def carregar_creditos(caminho=CAMINHO_CREDITOS):
    pass
