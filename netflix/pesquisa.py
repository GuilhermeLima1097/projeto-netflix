# motor de pesquisa
# - cada criterio e uma funcao que diz se um titulo cumpre ou nao
# - a pesquisa aplica os criterios recebidos, sem uma funcao por combinacao
# - exemplo a suportar: filmes de acao, depois de 2015, com rating imdb acima de 7.5
import logging                      # Regista eventos/avisos no log do projeto
from typing import Any, Callable      # Permite tipar funções critério e registos do catálogo

# Logger específico deste módulo ("netflix.pesquisa")
logger = logging.getLogger(__name__)

# Tipo que representa uma função que avalia um título e devolve True/False
CriterioFn = Callable[[dict[str, Any]], bool]


def pesquisar(
    catalogo: dict[str, dict[str, Any]] | list[dict[str, Any]],
    criterios: list[CriterioFn] | tuple[CriterioFn, ...] | dict[str, CriterioFn] | None,
) -> list[dict[str, Any]]:
    """
    Aplica todos os critérios recebidos sobre o catálogo (seja dicionário indexado por id
    ou lista de títulos) e devolve a lista de títulos que cumprem todas as condições.
    """
    # Obtém os registos independentemente de `catalogo` ser dict (`id -> titulo`) ou list
    if isinstance(catalogo, dict):
        titulos = list(catalogo.values())
    elif isinstance(catalogo, list):
        titulos = catalogo
    else:
        logger.warning("Tipo de catálogo inesperado em pesquisar(): %s", type(catalogo).__name__)
        return []

    # Normaliza `criterios` para uma lista de funções chamáveis
    if not criterios:
        lista_criterios: list[CriterioFn] = []
    elif isinstance(criterios, dict):
        lista_criterios = [fn for fn in criterios.values() if callable(fn)]
    else:
        lista_criterios = [fn for fn in criterios if callable(fn)]

    resultados: list[dict[str, Any]] = []

    for titulo in titulos:
        # `all(...)` devolve True apenas se o título passar em TODOS os critérios
        if all(criterio(titulo) for criterio in lista_criterios):
            resultados.append(titulo)

    logger.info(
        "Pesquisa concluída com %d critério(s): %d resultado(s) encontrado(s).",
        len(lista_criterios),
        len(resultados),
    )
    return resultados
    

def criterio_titulo(texto):
    """
    Cria um critério que verifica se `texto` aparece dentro do título (`title`)
    do registo, ignorando maiúsculas/minúsculas e espaços nas pontas.
    """
    alvo = str(texto or "").strip().lower()

    def _predicado(titulo: dict[str, Any]) -> bool:
        # Se não foi passado texto útil, não filtra (aceita qualquer título)
        if not alvo:
            return True

        nome = titulo.get("title")
        # Se o título não tiver nome (None ou vazio), não cumpre o critério
        if not nome:
            return False

        return alvo in str(nome).strip().lower()

    return _predicado


def criterio_tipo(tipo):
    """
    Cria um critério que filtra pelo tipo de conteúdo (ex.: 'MOVIE' ou 'SHOW',
    ou equivalentes em texto), ignorando maiúsculas/minúsculas.
    """
    alvo = str(tipo or "").strip().lower()

    def _predicado(titulo: dict[str, Any]) -> bool:
        if not alvo:
            return True

        # Em organizacao.py guardamos 'type' e também 'show_type' por compatibilidade
        tipo_titulo = titulo.get("type") or titulo.get("show_type")
        if not tipo_titulo:
            return False

        return str(tipo_titulo).strip().lower() == alvo

    return _predicado


def criterio_anos(minimo=None, maximo=None):
    """
    Cria um critério que filtra títulos pelo ano de lançamento, aceitando valores
    mínimo e máximo (inclusive). Se não for passado nenhum valor, não filtra.
    """
    def _predicado(titulo: dict[str, Any]) -> bool:
        ano = titulo.get("release_year")
        if ano is None:
            return False

        try:
            ano = int(ano)
        except (ValueError, TypeError):
            logger.warning("Ano de lançamento inválido em %r: %s", titulo, ano)
            return False

        if minimo is not None and ano < minimo:
            return False
        if maximo is not None and ano > maximo:
            return False

        return True

    return _predicado



def criterio_genero(genero):
    """
    Cria um critério que verifica se `genero` aparece na lista de gêneros (`genres`)
    do registo, ignorando maiúsculas/minúsculas e espaços nas pontas
    """
    alvo = str(genero or "").strip().lower()

    def _predicado(titulo: dict[str, Any]) -> bool:
        if not alvo:
            return True

        generos = titulo.get("genres")
        if not generos:
            return False

        # Converte cada gênero para string, remove espaços e ignora maiúsculas/minúsculas
        generos_normalizados = [str(g).strip().lower() for g in generos]
        return alvo in generos_normalizados

    return _predicado


def criterio_certificacao(certificacao: str) -> CriterioFn:
    """
    Cria um critério que filtra pela classificação etária (`age_certification`),
    ex.: 'PG-13', 'TV-MA', 'R', ignorando maiúsculas/minúsculas
    """
    alvo = str(certificacao or "").strip().lower()

    def _predicado(titulo: dict[str, Any]) -> bool:
        if not alvo:
            return True

        cert = titulo.get("age_certification") or titulo.get("age_certifications")
        if not cert:
            return False

        return str(cert).strip().lower() == alvo

    return _predicado


def criterio_rating(minimo: float | None = None, maximo: float | None = None) -> CriterioFn:
    """
    Cria um critério para intervalo de rating IMDb (`imdb_score`), aceitando
    apenas `minimo`, apenas `maximo`, ou ambos
    """
    def _predicado(titulo: dict[str, Any]) -> bool:
        score = titulo.get("imdb_score")
        # Títulos sem classificação IMDb (None) não satisfazem um filtro de rating
        if score is None:
            return minimo is None and maximo is None

        try:
            score_num = float(score)
        except (TypeError, ValueError):
            return False

        if minimo is not None and score_num < minimo:
            return False
        if maximo is not None and score_num > maximo:
            return False

        return True

    return _predicado


def criterio_pais(pais: str) -> CriterioFn:
    """
    Cria um critério que verifica se o título foi produzido no `pais` indicado
    (ex.: 'US', 'JP', 'GB'), ignorando maiúsculas/minúsculas
    """
    alvo = str(pais or "").strip().lower()

    def _predicado(titulo: dict[str, Any]) -> bool:
        if not alvo:
            return True

        paises = titulo.get("production_countries") or []
        if isinstance(paises, list):
            return any(str(p).strip().lower() == alvo for p in paises if p is not None)

        return False

    return _predicado


def criterio_duracao(minimo: int | None = None, maximo: int | None = None) -> CriterioFn:
    """
    Cria um critério para intervalo de duração (`runtime`, em minutos),
    aceitando apenas `minimo`, apenas `maximo`, ou ambos
    """
    def _predicado(titulo: dict[str, Any]) -> bool:
        duracao = titulo.get("runtime")
        if duracao is None:
            return minimo is None and maximo is None

        try:
            duracao_num = int(duracao)
        except (TypeError, ValueError):
            return False

        if minimo is not None and duracao_num < minimo:
            return False
        if maximo is not None and duracao_num > maximo:
            return False

        return True

    return _predicado