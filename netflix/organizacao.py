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
        # Avalia a string como estrutura Python (muito mais seguro que eval())[cite: 1, 2, 10]
        avaliado = ast.literal_eval(raw)

        # Garante que o resultado é mesmo uma lista e limpa espaços / elementos vazios
        if isinstance(avaliado, list):
            return [str(item).strip() for item in avaliado if str(item).strip()]
    except (ValueError, SyntaxError) as exc:
        # Se o texto estiver mal formatado, regista o aviso no log em vez de rebentar o programa[cite: 4, 10]
        logger.warning("Lista mal formatada em %r: %s", raw, exc)

    return []



