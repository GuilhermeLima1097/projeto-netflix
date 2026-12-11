# motor de pesquisa
# - cada criterio e uma funcao que diz se um titulo cumpre ou nao
# - a pesquisa aplica os criterios recebidos, sem uma funcao por combinacao
# - exemplo a suportar: filmes de acao, depois de 2015, com rating imdb acima de 7.5

import logging
from typing import Any, Callable

logger = logging.getLogger(__name__)

# Tipo que representa uma função que avalia um título e devolve True/False
CriterioFn = Callable[[dict[str, Any]], bool]


def _extrair_titulos(
    catalogo: dict[str, dict[str, Any]] | list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Função auxiliar interna: recebe o catálogo (seja um dicionário {id: título} ou
    uma lista de títulos) e devolve sempre uma lista com os dicionários de cada título.
    """
    if isinstance(catalogo, dict):
        return list(catalogo.values())
    if isinstance(catalogo, list):
        return catalogo

    logger.warning("Tipo de catálogo inesperado: %s", type(catalogo).__name__)
    return []


def _criterio_intervalo(
    campo: str,
    tipo_numerico: type[int] | type[float],
    minimo: int | float | None = None,
    maximo: int | float | None = None,
) -> CriterioFn:
    """
    Função auxiliar interna: cria e devolve uma função de filtro para campos numéricos
    (como `release_year`, `imdb_score` ou `runtime`), verificando limites `minimo` e `maximo`.
    """

    def _predicado(titulo: dict[str, Any]) -> bool:
        """
        Função interna avaliada para cada título: lê o campo numérico pedido,
        converte-o com segurança e devolve True se cumprir os limites mínimo/máximo
        (ou False caso falte valor quando há limite, ou seja inválido).
        """
        valor = titulo.get(campo)

        # Se não há valor e não há limites definidos, não restringe
        if valor is None:
            return minimo is None and maximo is None

        try:
            numero = tipo_numerico(valor)
        except (TypeError, ValueError):
            logger.warning("Valor inválido no campo %r (%r) em %s", campo, valor, titulo.get("id"))
            return False

        if minimo is not None and numero < minimo:
            return False
        if maximo is not None and numero > maximo:
            return False

        return True

    return _predicado


def _criterio_igualdade_texto(
    campo: str, valor_alvo: str, fallback: str | None = None
) -> CriterioFn:
    """
    Função auxiliar interna: cria e devolve uma função de filtro que compara
    um campo de texto do título (com chave alternativa opcional `fallback`) com
    `valor_alvo`, ignorando espaços nas pontas e maiúsculas/minúsculas.
    """
    alvo = str(valor_alvo or "").strip().lower()

    def _predicado(titulo: dict[str, Any]) -> bool:
        """
        Função interna avaliada para cada título: extrai o campo de texto (ou o
        `fallback` se o principal estiver vazio) e devolve True apenas se coincidir
        exatamente com `alvo` de forma normalizada.
        """
        if not alvo:
            return True

        atual = titulo.get(campo) or (titulo.get(fallback) if fallback else None)
        if not atual:
            return False

        return str(atual).strip().lower() == alvo

    return _predicado


def criterio_titulo(texto: str) -> CriterioFn:
    """
    Cria e devolve uma função critério que verifica se `texto` aparece em
    qualquer parte do título (`title`) do registo, ignorando maiúsculas/minúsculas.
    """
    alvo = str(texto or "").strip().lower()

    def _predicado(titulo: dict[str, Any]) -> bool:
        """
        Função interna avaliada para cada título: devolve True se `alvo` estiver
        contido no nome do título (`title`), ou False caso o título não tenha nome.
        """
        if not alvo:
            return True
        nome = titulo.get("title")
        return bool(nome) and alvo in str(nome).strip().lower()

    return _predicado


def criterio_tipo(tipo: str) -> CriterioFn:
    """
    Cria e devolve uma função critério que filtra títulos pelo seu tipo
    (por exemplo `'MOVIE'` ou `'SHOW'`), ignorando maiúsculas/minúsculas.
    """
    return _criterio_igualdade_texto("type", tipo, fallback="show_type")


def criterio_anos(minimo: int | None = None, maximo: int | None = None) -> CriterioFn:
    """
    Cria e devolve uma função critério que filtra títulos pelo ano de lançamento
    (`release_year`), aceitando `minimo`, `maximo`, ambos ou nenhum (limites inclusivos).
    """
    return _criterio_intervalo("release_year", int, minimo=minimo, maximo=maximo)


def criterio_genero(genero: str) -> CriterioFn:
    """
    Cria e devolve uma função critério que verifica se o `genero` indicado
    consta na lista `genres` do título, ignorando maiúsculas/minúsculas e espaços.
    """
    alvo = str(genero or "").strip().lower()

    def _predicado(titulo: dict[str, Any]) -> bool:
        """
        Função interna avaliada para cada título: percorre a lista `genres` do
        título e devolve True se pelo menos um género corresponder a `alvo`.
        """
        if not alvo:
            return True
        generos = titulo.get("genres") or []
        return any(str(g).strip().lower() == alvo for g in generos if g is not None)

    return _predicado


def criterio_certificacao(certificacao: str) -> CriterioFn:
    """
    Cria e devolve uma função critério que filtra títulos pela classificação
    etária (`age_certification`, ex.: `'PG-13'`, `'TV-MA'`), sem distinguir maiúsculas.
    """
    return _criterio_igualdade_texto("age_certification", certificacao, fallback="age_certifications")


def criterio_rating(minimo: float | None = None, maximo: float | None = None) -> CriterioFn:
    """
    Cria e devolve uma função critério que filtra títulos pela pontuação IMDb
    (`imdb_score`) dentro do intervalo `[minimo, maximo]` (limites inclusivos).
    """
    return _criterio_intervalo("imdb_score", float, minimo=minimo, maximo=maximo)


def criterio_pais(pais: str) -> CriterioFn:
    """
    Cria e devolve uma função critério que verifica se o código de `pais`
    aparece na lista `production_countries` do título, ignorando maiúsculas/minúsculas.
    """
    alvo = str(pais or "").strip().lower()

    def _predicado(titulo: dict[str, Any]) -> bool:
        """
        Função interna avaliada para cada título: verifica se algum país em
        `production_countries` corresponde a `alvo` e devolve True ou False.
        """
        if not alvo:
            return True
        paises = titulo.get("production_countries") or []
        return any(str(p).strip().lower() == alvo for p in paises if p is not None)

    return _predicado


def criterio_duracao(minimo: int | None = None, maximo: int | None = None) -> CriterioFn:
    """
    Cria e devolve uma função critério que filtra títulos pela duração (`runtime`,
    em minutos) dentro do intervalo `[minimo, maximo]` (limites inclusivos).
    """
    return _criterio_intervalo("runtime", int, minimo=minimo, maximo=maximo)


def pesquisar(
    catalogo: dict[str, dict[str, Any]] | list[dict[str, Any]],
    criterios: list[CriterioFn] | tuple[CriterioFn, ...] | dict[str, CriterioFn] | None,
) -> list[dict[str, Any]]:
    """
    Função principal de pesquisa: aplica em simultâneo todos os critérios recebidos
    sobre o `catalogo` e devolve a lista de títulos que cumprem todas as condições.
    """
    titulos = _extrair_titulos(catalogo)

    if not criterios:
        lista_criterios: list[CriterioFn] = []
    elif isinstance(criterios, dict):
        lista_criterios = [fn for fn in criterios.values() if callable(fn)]
    else:
        lista_criterios = [fn for fn in criterios if callable(fn)]

    resultados = [
        titulo for titulo in titulos
        if all(criterio(titulo) for criterio in lista_criterios)
    ]

    logger.info(
        "Pesquisa concluída com %d critério(s): %d resultado(s) encontrado(s).",
        len(lista_criterios),
        len(resultados),
    )
    return resultados


def procurar_por_nome(
    catalogo: dict[str, dict[str, Any]] | list[dict[str, Any]],
    nome_procurado: str,
) -> list[dict[str, Any]]:
    """
    Função auxiliar de conveniência: procura no catálogo todos os títulos cujo
    nome contenha `nome_procurado` e devolve-os numa lista (preservando duplicados).
    """
    termo = str(nome_procurado or "").strip()
    if not termo:
        return []
    return pesquisar(catalogo, [criterio_titulo(termo)])