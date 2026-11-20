# carregamento dos dados
# - ler os ficheiros a partir de um caminho relativo (modulo csv da biblioteca standard)
# - tratar ficheiro nao encontrado
# - tratar linhas mal formadas
# - confirmar que as colunas esperadas existem
import csv
CAMINHO_TITULOS = "dados/titles.csv"
CAMINHO_CREDITOS = "dados/credits.csv"


COLUNAS_TITULOS = [
    "id", "title", "type", "description", "release_year", "age_certification",
    "runtime", "genres", "production_countries", "seasons", "imdb_id",
    "imdb_score", "imdb_votes", "tmdb_popularity", "tmdb_score",
]

COLUNAS_CREDITOS = ["person_id", "id", "name", "character", "role"]
def dic_mal_formulado(caminho):
    try:
    
        with open(caminho, newline="", encoding="utf-8") as ficheiro:
            leitor = csv.DictReader(ficheiro)
            registos = list(leitor)
            
    except FileNotFoundError:
        print(f"Ficheiro {caminho} não encontrado\nVerifique se os dados se encontram no caminho certo")
        return []
    dicionario_mal_formulado = [dic for dic in registos if None in dic.keys() or None in dic.values()]
    if not dicionario_mal_formulado:
        print(f"{caminho}: nenhum registo mal formado (sem 'None')")
    return dicionario_mal_formulado
    

def ler_csv(caminho):
    try:

        with open(caminho, newline="", encoding="utf-8") as ficheiro:
            leitor = csv.DictReader(ficheiro)
            registos = list(leitor)
        
    except FileNotFoundError:
        print(f"Ficheiro {caminho} não encontrado\nVerifique se os dados se encontram no caminho certo")
        return []
    bons = [dic for dic in registos if None not in dic.keys() and None not in dic.values()]
    retirados = len(registos) - len(bons)
    if retirados > 0:
        print(f"{retirados} foram retirados da lista de dicionarios\nPara verificar o dicionario que não esta na estrutura bem formulada por favor rode a funçao:\nLista_Mal_Forumlada dentro da funçao csv")
    return bons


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


def carregar_titulos(caminho=CAMINHO_TITULOS):
    pass
"""""
    titulos = ler_csv(caminho)
    if verificar_colunas(caminho, COLUNAS_TITULOS):
        return titulos
    return 
"""""

def carregar_creditos(caminho=CAMINHO_CREDITOS):
    pass



if __name__ == "__main__":
    """
    CAMINHO_TESTE = "dados/testes.csv"

    linhas = [
        ["id", "title", "type"],
        ["tm1", "Rocky", "MOVIE"],
        ["tm2", "Dark"],
        ["tm3", "Up", "MOVIE", "extra"],
        ["tm4", "", "MOVIE"],
    ]

    with open(CAMINHO_TESTE, "w", newline="", encoding = "utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(linhas)
    
    for registo in ler_csv(CAMINHO_TESTE):
        print(registo)
    """
    