import pytest

from core import historia, loja, ui
from core.cenas import floresta, masmorra
from core.entidades import Jogador
from core.narrativa import tem_fragmento


@pytest.fixture(autouse=True)
def sem_espera(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda _: None)
    yield
    ui.configurar_io()


def roteiro(*respostas):
    """Injeta as respostas do jogador (pausas respondem vazio) e devolve a saída."""
    fila = list(respostas)
    saida = []

    def entrada(prompt=""):
        saida.append(prompt)
        return "" if "ENTER" in prompt else fila.pop(0)

    ui.configurar_io(entrada, saida.append)
    return saida


@pytest.mark.parametrize("pular", [True, False])
def test_introducao_escolhe_genero(pular):
    roteiro("2", "Ana")
    assert historia.introducao(pular=pular) == ("Ana", "feminino")


def test_estatua_da_anel_e_fragmento():
    heroi = Jogador("Ana", "feminino")
    roteiro("3", "1")
    masmorra.cena_bifurcacao(heroi)
    assert heroi.progresso["anel_obtido"]
    assert tem_fragmento(heroi, "anel_estatua")


def test_diario_no_feminino_e_fragmento_uma_vez():
    heroi = Jogador("Ana", "feminino")
    saida = roteiro("2", "2", "3")
    masmorra.cena_porta_madeira(heroi)
    assert any("a tornam perigosa" in str(linha) for linha in saida)
    assert any("Se ela tentar" in str(linha) for linha in saida)
    assert heroi.progresso["fragmentos"] == ["diario_guardas"]


def test_superficie_abre_o_capitulo_1():
    heroi = Jogador("Ana")
    roteiro()
    assert floresta.cena_superficie(heroi) == "floresta_inicio"
    assert heroi.progresso["capitulo"] == 1


def test_colecionador_some_depois_da_cabana():
    heroi = Jogador("Ana")
    heroi.progresso["cabana_concluida"] = True
    saida = roteiro("1", "3")
    assert floresta.cena_floresta_inicio(heroi) == "trilha_lobos"
    assert any("pena de corvo" in str(linha) for linha in saida)
    assert not any("Mercador Errante" in str(linha) for linha in saida)


def test_estoque_limitado():
    heroi = Jogador("Ana")
    heroi.adicionar_dinheiro(1000)
    for _ in range(4):
        assert loja.comprar(heroi, "pocao_cura") == "ok"
    heroi.remover_item("pocao_cura", 4)
    assert loja.comprar(heroi, "pocao_cura") == "sem_estoque"


def test_armadura_comprada_so_equipa_se_for_melhor():
    heroi = Jogador("Ana")
    heroi.adicionar_dinheiro(1000)
    assert loja.comprar(heroi, "gibao_couro") == "ok"
    assert loja.comprar(heroi, "broquel_madeira") == "ok"
    assert heroi.equipado("armadura") == "gibao_couro"
    assert heroi.tem_item("broquel_madeira")
    assert loja.comprar(heroi, "broquel_madeira") == "sem_estoque"


def test_vender_anel_entrega_ficha_e_alerta_as_sombras():
    heroi = Jogador("Ana")
    heroi.adicionar_item("anel_emblema_apagado")
    loja.vender_anel(heroi)
    assert heroi.tem_item("ficha_cobre")
    assert heroi.progresso["anel_vendido"] and heroi.progresso["sombras_alertadas"]
