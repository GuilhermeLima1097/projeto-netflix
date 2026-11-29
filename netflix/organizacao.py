import ast          # Permite transformar texto com aspeto de lista (ex.: "['drama']") numa lista real em segurança
import logging      # Permite registar avisos, erros e informações no log do projeto
from typing import Any  # Permite indicar nas anotações de tipo que um valor pode ser de qualquer tipo

# Cria um logger associado a este módulo ("netflix.organizacao") para saber onde ocorreu cada mensagem
logger = logging.getLogger(__name__)


def converter_lista_texto(texto: Any) -> list[str]:
    """
    Converte uma coluna que vem como texto em formato de lista (ex.: "['drama', 'sport']")
    numa verdadeira lista de strings limpas (ex.: ["drama", "sport"]).
    """
    # Se não houver valor nenhum, devolve lista vazia
    if texto is None:
        return []

    # Caso já venha como lista (por exemplo, se outra função já converteu antes), limpa cada item
    if isinstance(texto, list):
        return [str(item).strip() for item in texto if str(item).strip()]

    # Converte para string e remove espaços nas pontas
    raw = str(texto).strip()

    # Se estiver vazio ou for "[]", não há elementos para extrair
    if not raw or raw == "[]":
        return []

    try:
        # Avalia a string como estrutura Python (muito mais seguro que eval())
        avaliado = ast.literal_eval(raw)

        # Garante que o resultado é mesmo uma lista e limpa espaços / elementos vazios
        if isinstance(avaliado, list):
            return [str(item).strip() for item in avaliado if str(item).strip()]
    except (ValueError, SyntaxError) as exc:
        # Se o texto estiver mal formatado, regista o aviso no log em vez de rebentar o programa
        logger.warning("Lista mal formatada em %r: %s", raw, exc)

    return []

def converter_titulo(registo: dict[str, Any]) -> dict[str, Any]:
    """
    Recebe um dicionário com uma linha bruta de titles.csv e devolve um novo dicionário
    com os tipos convertidos (int, float, list[str], str) e valores em falta como None.
    """
    # O 'id' é fundamental para identificar o título e ligar a credits.csv; sem ele, não faz sentido guardar
    titulo_id = str(registo.get("id") or "").strip()
    if not titulo_id:
        raise ValueError("Registo de título sem 'id' válido.")

    # Limpa campos de texto: se ficarem vazios após .strip(), guardam None em vez de ""
    titulo_nome = str(registo.get("title") or "").strip() or None

    # No CSV real a coluna chama-se 'type' ('MOVIE' ou 'SHOW'), mas aceita 'show_type' por segurança
    tipo = str(registo.get("type") or registo.get("show_type") or "").strip() or None

    descricao = str(registo.get("description") or "").strip() or None

    # Aceita tanto 'age_certification' (nome no CSV) como 'age_certifications' (nome referido no enunciado)
    classificacao = (
        str(registo.get("age_certification") or registo.get("age_certifications") or "").strip()
        or None
    )

    # Aceita 'imdb_id' ou 'imdb id'
    imdb_id = str(registo.get("imdb_id") or registo.get("imdb id") or "").strip() or None

    def _int_ou_none(chave: str) -> int | None:
        bruto = registo.get(chave)
        if bruto is None:
            return None

        s = str(bruto).strip()
        # No CSV, valores em falta vêm vazios (""); se vier "nan", também tratamos como ausência de dado[cite: 2, 10]
        if not s or s.lower() == "nan":
            return None

        try:
            # float(s) antes de int(...) permite converter strings como "1.0" (ex.: em 'seasons') sem erro[cite: 2, 10]
            return int(float(s))
        except ValueError:
            logger.warning("Valor inteiro inválido em %s (%s): %r", titulo_id, chave, bruto)
            return None

    # Função interna para converter campos decimais (imdb_score, imdb_votes, tmdb_popularity, tmdb_score)[cite: 2, 10]
    def _float_ou_none(chave: str) -> float | None:
        bruto = registo.get(chave)
        if bruto is None:
            return None

        s = str(bruto).strip()
        if not s or s.lower() == "nan":
            return None

        try:
            valor = float(s)
            # Em Python, NaN é o único valor diferente de si próprio (valor != valor); devolve None se for NaN[cite: 10]
            return None if valor != valor else valor
        except ValueError:
            logger.warning("Valor float inválido em %s (%s): %r", titulo_id, chave, bruto)
            return None

    # Devolve o registo já estruturado e pronto para pesquisa, análise, gráficos temporais e recomendações[cite: 3, 4, 10]
    return {
        "id": titulo_id,
        "title": titulo_nome,
        "type": tipo,
        "show_type": tipo,  # Mantém também esta chave caso outro módulo use 'show_type'[cite: 2, 10]
        "description": descricao,
        "release_year": _int_ou_none("release_year"),
        "age_certification": classificacao,
        "runtime": _int_ou_none("runtime"),
        "genres": converter_lista_texto(registo.get("genres")),
        "production_countries": converter_lista_texto(registo.get("production_countries")),
        "seasons": _int_ou_none("seasons"),
        "imdb_id": imdb_id,
        "imdb_score": _float_ou_none("imdb_score"),
        "imdb_votes": _float_ou_none("imdb_votes"),
        "tmdb_popularity": _float_ou_none("tmdb_popularity"),
        "tmdb_score": _float_ou_none("tmdb_score"),
    }

def construir_catalogo(titulos: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """
    Recebe a lista de títulos lidos do CSV e constrói um dicionário onde a chave é o `id`
    do título e o valor é o dicionário já limpo e convertido[cite: 2, 3, 10].
    """
    catalogo: dict[str, dict[str, Any]] = {}
    ignorados = 0

    for registo in titulos:
        try:
            titulo = converter_titulo(registo)

            # Avisa no log se houver dois títulos com o mesmo id, mas continua a executar[cite: 4]
            if titulo["id"] in catalogo:
                logger.warning("ID duplicado encontrado no catálogo: %s", titulo["id"])

            # Guarda o título no dicionário usando o seu id como chave (acesso rápido O(1))[cite: 10]
            catalogo[titulo["id"]] = titulo
        except ValueError as exc:
            # Se um registo não tiver id, ignora essa linha e regista o erro em vez de parar o programa[cite: 4]
            ignorados += 1
            logger.error("Erro ao converter título: %s", exc)

    # Regista um resumo no log sobre quantos títulos ficaram disponíveis[cite: 4]
    logger.info("Catálogo construído: %d títulos válidos (%d ignorados).", len(catalogo), ignorados)
    return catalogo


def construir_indice_creditos(
    creditos: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    """
    Organiza os dados de credits.csv num dicionário que liga cada `id` de título
    à lista de pessoas (atores e realizadores) que participaram nele[cite: 2, 3, 10].
    """
    indice: dict[str, list[dict[str, Any]]] = {}
    total_validos = 0

    for registo in creditos:
        # Extrai id do título e nome da pessoa; ambos são necessários para relacionar créditos[cite: 2, 3, 10]
        titulo_id = str(registo.get("id") or "").strip()
        nome = str(registo.get("name") or "").strip()

        if not titulo_id or not nome:
            logger.warning("Registo de crédito incompleto ignorado: %r", registo)
            continue

        person_id = str(registo.get("person_id") or "").strip() or None

        # No CSV real a coluna é 'character', mas o enunciado refere 'character_name'; guardamos ambos[cite: 2, 10]
        personagem = (
            str(registo.get("character") or registo.get("character_name") or "").strip()
            or None
        )

        # Papel no título (ex.: 'ACTOR' ou 'DIRECTOR')[cite: 2, 10]
        role = str(registo.get("role") or "").strip() or None

        credito_limpo = {
            "person_id": person_id,
            "id": titulo_id,
            "name": nome,
            "character": personagem,
            "character_name": personagem,
            "role": role,
        }

        # Se ainda não existe entrada para este título no índice, cria uma lista vazia e acrescenta o crédito[cite: 10]
        indice.setdefault(titulo_id, []).append(credito_limpo)
        total_validos += 1

    logger.info(
        "Índice de créditos construído: %d registos válidos em %d títulos.",
        total_validos,
        len(indice),
    )
    return indice



