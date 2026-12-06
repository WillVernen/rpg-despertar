import json
import os
from core.entidades import Jogador

ARQUIVO_SAVE = "savegame.json"


class SaveCorrompidoError(Exception):
    """O arquivo de save existe, mas não pôde ser lido."""


def salvar_jogo(heroi, sala_atual):
    """Salva os dados do herói e a sala em que ele estava. Retorna True/False."""
    dados = {"heroi": heroi.to_dict(), "sala_atual": sala_atual}

    try:
        with open(ARQUIVO_SAVE, "w", encoding="utf-8") as f:
            json.dump(dados, f, indent=4, ensure_ascii=False)
    except OSError:
        return False

    return True


def carregar_jogo():
    """
    Lê o arquivo JSON e recria o herói e a sala.

    Retorna (None, None) se não houver save; levanta SaveCorrompidoError se o
    arquivo existir mas estiver ilegível ou incompleto.
    """
    if not os.path.exists(ARQUIVO_SAVE):
        return None, None

    try:
        with open(ARQUIVO_SAVE, "r", encoding="utf-8") as f:
            dados = json.load(f)
        heroi = Jogador.from_dict(dados["heroi"])
        sala_atual = dados.get("sala_atual", "bifurcacao")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as erro:
        raise SaveCorrompidoError(str(erro)) from erro

    return heroi, sala_atual
