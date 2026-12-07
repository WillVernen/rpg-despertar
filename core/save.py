import json
import os
import sys

from core.entidades import (
    Jogador,
    _migrar_dinheiro,
    _migrar_equipamento,
    _migrar_habilidades,
    _migrar_inventario,
    _migrar_slots,
)

VERSAO_SAVE = 3


def pasta_do_jogo():
    """Onde ficam saves e opções: ao lado do `.exe` no executável, na raiz do projeto fora dele."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


PASTA_JOGO = pasta_do_jogo()
ARQUIVO_SAVE = os.path.join(PASTA_JOGO, "savegame.json")
SLOTS = (1, 2, 3)

# Espaço usado pelo autosave e pelo "Salvar Jogo" da partida em andamento.
slot_atual = 1


class SaveCorrompidoError(Exception):
    """O arquivo de save existe, mas não pôde ser lido."""


def migrar_v1_para_v2(dados):
    """
    Converte um save v1 (sem `versao`) para o formato v2.

    v1 guardava inventário como lista de dicts, equipamento como dict, dinheiro
    em quatro moedas e habilidades por nome; v2 usa IDs, cobre e `genero`.
    Saves v1 não tinham gênero: entram como masculino.
    """
    heroi = dict(dados["heroi"])
    heroi["genero"] = heroi.get("genero", "masculino")
    heroi["inventario"] = _migrar_inventario(heroi.get("inventario", {}))
    heroi["arma_equipada"] = _migrar_equipamento(heroi.get("arma_equipada"))
    heroi["armadura_equipada"] = _migrar_equipamento(heroi.get("armadura_equipada"))
    heroi["dinheiro"] = _migrar_dinheiro(heroi.get("dinheiro", 0))
    heroi["habilidades"] = _migrar_habilidades(heroi.get("habilidades", []))
    return {
        "versao": 2,
        "heroi": heroi,
        "sala_atual": dados.get("sala_atual", "bifurcacao"),
    }


def migrar_v2_para_v3(dados):
    """v3 troca `arma_equipada`/`armadura_equipada` pelos slots `equipamento` (com acessório)."""
    heroi = dict(dados["heroi"])
    equipamento = {"arma": None, "armadura": None, "acessorio": None}
    equipamento.update(_migrar_slots(heroi))
    heroi.pop("arma_equipada", None)
    heroi.pop("armadura_equipada", None)
    heroi["equipamento"] = equipamento
    return {**dados, "versao": 3, "heroi": heroi}


_MIGRACOES = {1: migrar_v1_para_v2, 2: migrar_v2_para_v3}


def migrar(dados):
    """Aplica as migrações em sequência até a versão atual."""
    versao = dados.get("versao", 1)
    if not isinstance(versao, int) or versao > VERSAO_SAVE:
        raise ValueError(f"versão de save desconhecida: {versao!r}")
    while versao < VERSAO_SAVE:
        dados = _MIGRACOES[versao](dados)
        versao = dados["versao"]
    return dados


def arquivo_save(slot=None):
    """
    Caminho do arquivo de um espaço (padrão: o atual). O espaço 1 é o
    `savegame.json` de sempre, para os saves antigos aparecerem nele.
    """
    slot = slot or slot_atual
    if slot == 1:
        return ARQUIVO_SAVE
    base, extensao = os.path.splitext(ARQUIVO_SAVE)
    return f"{base}_{slot}{extensao}"


def usar_slot(slot):
    """Define o espaço da partida em andamento."""
    global slot_atual
    if slot not in SLOTS:
        raise ValueError(f"espaço de save inválido: {slot!r}")
    slot_atual = slot


def slot_ocupado(slot):
    return os.path.exists(arquivo_save(slot))


def descrever_slot(slot):
    """Uma linha para o menu: herói, nível e capítulo, "Vazio" ou "Arquivo corrompido"."""
    try:
        heroi, _ = carregar_jogo(slot)
    except SaveCorrompidoError:
        return "Arquivo corrompido"
    if heroi is None:
        return "Vazio"
    capitulo = heroi.progresso.get("capitulo")
    momento = f"Capítulo {capitulo}" if capitulo else "Prólogo"
    if heroi.progresso.get("capitulo_1_concluido") and capitulo == 1:
        momento = "Fim do Capítulo 1"
    return f"{heroi.nome} | Nível {heroi.level} | {momento}"


def salvar_jogo(heroi, sala_atual, slot=None):
    """Salva os dados do herói e a sala em que ele estava. Retorna True/False."""
    dados = {"versao": VERSAO_SAVE, "heroi": heroi.to_dict(), "sala_atual": sala_atual}

    try:
        with open(arquivo_save(slot), "w", encoding="utf-8") as f:
            json.dump(dados, f, indent=4, ensure_ascii=False)
    except OSError:
        return False

    return True


def carregar_jogo(slot=None):
    """
    Lê o arquivo JSON do espaço (padrão: o atual) e recria o herói e a sala.

    Retorna (None, None) se não houver save; levanta SaveCorrompidoError se o
    arquivo existir mas estiver ilegível ou incompleto.
    """
    caminho = arquivo_save(slot)
    if not os.path.exists(caminho):
        return None, None

    try:
        with open(caminho, "r", encoding="utf-8") as f:
            dados = migrar(json.load(f))
        heroi = Jogador.from_dict(dados["heroi"])
        sala_atual = dados.get("sala_atual", "bifurcacao")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as erro:
        raise SaveCorrompidoError(str(erro)) from erro

    return heroi, sala_atual
