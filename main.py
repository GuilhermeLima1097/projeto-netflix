import logging
from pathlib import Path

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


def main()-> None:
    configurar_logging("logs/projeto.log")
    logger.info("Início da execução do projeto.")

    # Aqui chamas carregamento, organizacao, pesquisa, analise, pessoas, recomendacao...

    logger.info("Fim da execução do projeto.")
    # 2. carregar titulos e creditos
    # 3. organizar os dados
    # 4. exemplos de pesquisa
    # 5. exemplos de analise do catalogo
    # 6. exemplos sobre atores e realizadores
    # 7. exemplo de recomendacao
    # 8. exemplos de analise temporal

logger = logging.getLogger(__name__)


def configurar_logging(
    caminho_log: str = "logs/projeto.log",
    nivel: int = logging.INFO,
) -> None:
    """Configura o logging para escrever num ficheiro e também na consola."""
    ficheiro = Path(caminho_log)
    ficheiro.parent.mkdir(parents=True, exist_ok=True)

    logger_raiz = logging.getLogger()
    logger_raiz.setLevel(nivel)

    if logger_raiz.handlers:
        logger_raiz.handlers.clear()

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(ficheiro, mode="a", encoding="utf-8")
    file_handler.setLevel(nivel)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(nivel)
    console_handler.setFormatter(formatter)

    logger_raiz.addHandler(file_handler)
    logger_raiz.addHandler(console_handler)


if __name__ == "__main__":
    main()