# registo (log) da execucao
# - criar a pasta do ficheiro de log se nao existir
# - escrever o log num ficheiro
# - registar inicio e fim da execucao
# - registar eventos relevantes (ex: numero de titulos e creditos carregados)
# - registar os erros encontrados

import logging
import os
from datetime import datetime

CAMINHO_LOG = "logs/netflix.log"
FORMATO = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
FORMATO_DATA = "%Y-%m-%d %H:%M:%S"

logger = logging.getLogger(__name__)


def configurar_log(caminho=CAMINHO_LOG, nivel=logging.INFO, consola=True):
    """
    Prepara o logging do projeto: todas as mensagens dos modulos (que usam
    logging.getLogger(__name__)) passam a ser escritas no ficheiro `caminho`
    e, se `consola` for True, tambem no ecra.
    """
    pasta = os.path.dirname(caminho)
    if pasta:
        os.makedirs(pasta, exist_ok=True)

    raiz = logging.getLogger()
    raiz.setLevel(nivel)

    # se a funcao for chamada duas vezes (ex.: no notebook), nao duplica as linhas
    for handler in raiz.handlers[:]:
        raiz.removeHandler(handler)
        handler.close()

    formatador = logging.Formatter(FORMATO, datefmt=FORMATO_DATA)

    ficheiro = logging.FileHandler(caminho, mode="a", encoding="utf-8")
    ficheiro.setFormatter(formatador)
    raiz.addHandler(ficheiro)

    if consola:
        ecra = logging.StreamHandler()
        ecra.setFormatter(formatador)
        raiz.addHandler(ecra)

    return caminho


def registar_inicio():
    """Escreve no log o inicio da execucao e devolve a hora de inicio."""
    inicio = datetime.now()
    logger.info("===== Inicio da execucao =====")
    return inicio


def registar_fim(inicio=None):
    """
    Escreve no log o fim da execucao. Se receber a hora de `inicio`
    (devolvida por registar_inicio), regista tambem quanto tempo demorou.
    """
    if inicio is not None:
        duracao = (datetime.now() - inicio).total_seconds()
        logger.info("Execucao demorou %.2f segundos", duracao)
    logger.info("===== Fim da execucao =====")


def ler_log(caminho=CAMINHO_LOG, ultimas=None):
    """
    Le o ficheiro de log e devolve a lista de linhas (sem o '\\n').
    Com `ultimas`, devolve so as ultimas linhas (as da execucao mais recente).
    """
    try:
        with open(caminho, encoding="utf-8") as f:
            linhas = [linha.rstrip("\n") for linha in f]
    except FileNotFoundError:
        logger.warning("Ficheiro de log '%s' ainda nao existe", caminho)
        return []

    if ultimas:
        return linhas[-ultimas:]
    return linhas


def contar_niveis(linhas):
    """
    Conta quantas mensagens ha de cada nivel (INFO, WARNING, ERROR...)
    numa lista de linhas do log. Devolve um dicionario {nivel: quantidade}.
    """
    contagem = {}
    for linha in linhas:
        partes = linha.split(" | ")
        if len(partes) >= 4:
            nivel = partes[1].strip()
            contagem[nivel] = contagem.get(nivel, 0) + 1
    return contagem
