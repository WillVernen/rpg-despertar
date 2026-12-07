"""Preferências do jogador (velocidade do texto e cores), gravadas em `opcoes.json`."""

import json
import os

from core import ui, utils
from core.save import PASTA_JOGO

ARQUIVO_OPCOES = os.path.join(PASTA_JOGO, "opcoes.json")


def carregar_opcoes():
    """Aplica as opções gravadas. Arquivo ausente ou ilegível: ficam os padrões."""
    try:
        with open(ARQUIVO_OPCOES, "r", encoding="utf-8") as f:
            dados = json.load(f)
        velocidade = float(dados.get("velocidade", utils.VELOCIDADE_PADRAO))
        cores = bool(dados.get("cores", True))
    except (OSError, ValueError, TypeError, AttributeError):
        return
    utils.definir_velocidade_texto(velocidade)
    ui.definir_cores(cores)


def salvar_opcoes():
    """Grava as opções atuais. Retorna True/False."""
    dados = {"velocidade": utils.VELOCIDADE_TEXTO, "cores": ui.cores_ligadas()}
    try:
        with open(ARQUIVO_OPCOES, "w", encoding="utf-8") as f:
            json.dump(dados, f, indent=4)
    except OSError:
        return False
    return True
