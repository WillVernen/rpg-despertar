import json

import pytest

from core import menu, opcoes, save, ui, utils
from core.dados import arte
from core.dados.creditos import CREDITOS
from core.entidades import Jogador


@pytest.fixture
def terminal_falso():
    respostas = []
    saida = []

    def entrada(prompt=""):
        saida.append(prompt)
        return respostas.pop(0)

    ui.configurar_io(entrada=entrada, saida=saida.append)
    yield respostas, saida
    ui.configurar_io()


@pytest.fixture
def pasta(tmp_path, monkeypatch):
    monkeypatch.setattr(save, "ARQUIVO_SAVE", str(tmp_path / "savegame.json"))
    monkeypatch.setattr(save, "slot_atual", 1)
    monkeypatch.setattr(opcoes, "ARQUIVO_OPCOES", str(tmp_path / "opcoes.json"))
    monkeypatch.setattr(utils, "VELOCIDADE_TEXTO", utils.VELOCIDADE_TEXTO)
    monkeypatch.setattr(ui, "_cores", True)
    return tmp_path


# --- opções ---


def test_opcoes_ida_e_volta(pasta):
    utils.definir_velocidade_texto(0)
    ui.definir_cores(False)
    assert opcoes.salvar_opcoes()
    utils.definir_velocidade_texto(0.05)
    ui.definir_cores(True)
    opcoes.carregar_opcoes()
    assert utils.VELOCIDADE_TEXTO == 0
    assert not ui.cores_ligadas()


@pytest.mark.parametrize("conteudo", ["{quebrado", "[1, 2]", json.dumps({"velocidade": "x"})])
def test_opcoes_ilegiveis_mantem_padrao(pasta, conteudo):
    (pasta / "opcoes.json").write_text(conteudo, encoding="utf-8")
    opcoes.carregar_opcoes()
    assert utils.VELOCIDADE_TEXTO == utils.VELOCIDADE_PADRAO
    assert ui.cores_ligadas()


def test_menu_opcoes_alterna_cores_e_grava(pasta, terminal_falso):
    respostas, _ = terminal_falso
    respostas.extend(["2", "0"])
    menu.menu_opcoes()
    assert not ui.cores_ligadas()
    assert json.loads((pasta / "opcoes.json").read_text(encoding="utf-8"))["cores"] is False


def test_menu_opcoes_muda_velocidade(pasta, terminal_falso):
    respostas, _ = terminal_falso
    respostas.extend(["1", "4", "", "0"])
    menu.menu_opcoes()
    assert utils.VELOCIDADE_TEXTO == 0


# --- espaços de save ---


def test_escolher_slot_lista_os_tres(pasta, terminal_falso):
    respostas, saida = terminal_falso
    save.salvar_jogo(Jogador("Ana"), "bifurcacao", slot=2)
    respostas.append("2")
    assert menu.escolher_slot("CARREGAR") == 2
    texto = "\n".join(saida)
    assert "Espaço 1: Vazio" in texto and "Espaço 2: Ana" in texto and "Espaço 3: Vazio" in texto


def test_escolher_slot_voltar(pasta, terminal_falso):
    respostas, _ = terminal_falso
    respostas.append("0")
    assert menu.escolher_slot("CARREGAR") is None


def test_novo_jogo_confirma_antes_de_sobrescrever(pasta, terminal_falso):
    respostas, _ = terminal_falso
    save.salvar_jogo(Jogador("Ana"), "bifurcacao", slot=1)
    respostas.extend(["1", "n", "1", "s"])
    assert menu.escolher_slot("NOVO", novo_jogo=True) == 1
    assert respostas == []


def test_novo_jogo_em_espaco_vazio_nao_pergunta(pasta, terminal_falso):
    respostas, _ = terminal_falso
    respostas.append("3")
    assert menu.escolher_slot("NOVO", novo_jogo=True) == 3


# --- telas ---


def test_creditos_mostram_todos_os_blocos(terminal_falso):
    respostas, saida = terminal_falso
    respostas.append("")
    menu.tela_creditos()
    texto = "\n".join(saida)
    for titulo, linhas in CREDITOS:
        assert titulo in texto
        for linha in linhas:
            assert linha in texto


def test_game_over(terminal_falso):
    respostas, saida = terminal_falso
    respostas.append("")
    menu.tela_game_over()
    assert any("G A M E" in linha for linha in saida)


@pytest.mark.parametrize("nome", ["TITULO", "ORNAMENTO", "GAME_OVER", "FAROL_VERMELHO", "FIM"])
def test_artes_cabem_e_sao_ascii(nome):
    for linha in getattr(arte, nome):
        assert len(linha) <= ui.LARGURA
        assert linha.isascii()
