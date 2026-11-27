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





