import logging

from netflix import (
    analise,
    carregamento,
    organizacao,
    pessoas,
    pesquisa,
    preferencias,
    recomendacao,
    registo,
    relacoes,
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

        # 4. exemplos de pesquisa (criterios combinados: so passam os titulos que cumprem todos)
        resultado = pesquisa.pesquisar(catalogo, [
            pesquisa.criterio_tipo("MOVIE"),
            pesquisa.criterio_genero("action"),
            pesquisa.criterio_anos(minimo=2016),
            pesquisa.criterio_rating(minimo=7.5),
        ])
        print(f"\nFilmes de acao desde 2016 com rating IMDb >= 7.5: {len(resultado)}")
        for t in sorted(resultado, key=lambda t: t["imdb_score"], reverse=True)[:3]:
            print(f"  {t['imdb_score']}  {t['title']} ({t['release_year']})")

        # 5. exemplos de analise do catalogo
        print("\nTitulos por tipo:", analise.contar_por_tipo(catalogo))
        print("Generos mais frequentes:", analise.generos_mais_frequentes(catalogo, 5))
        print("Paises com mais producoes:", analise.paises_mais_frequentes(catalogo, 5))

        # 6. exemplos sobre atores e realizadores
        print("\nAtores com mais participacoes:", pessoas.atores_mais_participacoes(catalogo, indice_creditos, 3))
        print("Realizadores com mais titulos:", pessoas.realizadores_mais_titulos(catalogo, indice_creditos, 3))

        # 7. exemplo de recomendacao
        print("\nRecomendacoes para Rocky:")
        recomendados = recomendacao.recommend(catalogo, "Rocky", 5)
        assert all(t["title"] != "Rocky" for t in recomendados), "a recomendacao nao pode devolver o proprio titulo"
        for t in recomendados:
            print(f"  {t['similaridade']:.3f}  {t['title']} ({t['release_year']})")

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

        # 9. exemplos das preferencias do publico
        print("\nGeneros com melhor rating IMDb medio:")
        for genero, media, n in preferencias.rating_medio_por_genero(catalogo)[:3]:
            print(f"  {media}  {genero} ({n} titulos)")
        print("Top 3 filmes (10 000 ou mais votos):")
        for t in preferencias.melhores_titulos(catalogo, 3, tipo="MOVIE"):
            print(f"  {t['imdb_score']}  {t['title']}")
        imdb_tmdb = preferencias.comparar_imdb_tmdb(catalogo)
        print(f"IMDb contra TMDB: correlacao {imdb_tmdb['correlacao']}, {imdb_tmdb['longe']}% diferem mais de 1 ponto")

        # 10. exemplos das relacoes entre pessoas e generos
        print("\nParcerias ator + realizador mais frequentes:")
        for par in relacoes.parcerias(catalogo, indice_creditos, 3):
            print(" ", par)
        peso = relacoes.peso_da_pessoa(catalogo, indice_creditos, "DIRECTOR")
        print(f"Variacao das notas explicada pelo realizador: {peso['explicado']}% (ao acaso: {peso['ao_acaso']}%)")

    except Exception:
        # qualquer erro inesperado fica registado no log com o traceback completo
        logger.exception("Erro inesperado durante a execucao")
        raise

    finally:
        # 11. registar o fim (corre sempre, mesmo que haja erro)
        registo.registar_fim(inicio)


if __name__ == "__main__":
    main()
