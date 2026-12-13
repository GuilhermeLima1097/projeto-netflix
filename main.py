import logging

from netflix import (
    analise,
    carregamento,
    organizacao,
    pessoas,
    pesquisa,
    recomendacao,
    registo,
    temporal,
)

logger = logging.getLogger(__name__)


def main() -> None:
    # 1. configurar o log e registar o inicio
    registo.configurar_log()
    inicio = registo.registar_inicio()

    try:
        # 2. carregar titulos e creditos
        titulos = carregamento.carregar_titulos()
        creditos = carregamento.carregar_creditos()
        if not titulos:
            logger.error("Sem titulos carregados: a execucao termina aqui.")
            return

        # 3. organizar os dados
        catalogo = organizacao.construir_catalogo(titulos)
        indice_creditos = organizacao.construir_indice_creditos(creditos)

        # 4. exemplos de pesquisa
        # 5. exemplos de analise do catalogo
        # 6. exemplos sobre atores e realizadores
        # 7. exemplo de recomendacao

        # 8. exemplos de analise temporal
        por_ano = temporal.titulos_por_ano(catalogo)
        assert sum(por_ano.values()) == len(catalogo), "a contagem por ano tem de cobrir todos os titulos"

        print("\nTitulos lancados nos ultimos anos:")
        filmes = temporal.filmes_por_ano(catalogo)
        series = temporal.series_por_ano(catalogo)
        for ano in range(2018, 2024):
            print(f"  {ano}: {por_ano.get(ano, 0):4d} titulos ({filmes.get(ano, 0)} filmes, {series.get(ano, 0)} series)")

        print("\nPeso do drama e da comedia por periodo (% dos titulos):")
        for periodo, generos in temporal.evolucao_generos(catalogo, generos=["drama", "comedy"]).items():
            print(f"  {periodo}-{periodo + 4}: {generos}")

        print("\nRating IMDb medio e duracao media dos filmes por periodo:")
        ratings = temporal.evolucao_ratings(catalogo)
        duracao = temporal.evolucao_duracao(catalogo)
        for periodo in ratings:
            print(f"  {periodo}-{periodo + 4}: rating {ratings[periodo]['media']} | {duracao[periodo]['media']} min")

        print("\nPaises com mais producoes por periodo (% dos titulos):")
        for periodo, paises in temporal.evolucao_paises(catalogo, n=3).items():
            print(f"  {periodo}-{periodo + 4}: {paises}")

    except Exception:
        # qualquer erro inesperado fica registado no log com o traceback completo
        logger.exception("Erro inesperado durante a execucao")
        raise

    finally:
        # 9. registar o fim (corre sempre, mesmo que haja erro)
        registo.registar_fim(inicio)


if __name__ == "__main__":
    main()
