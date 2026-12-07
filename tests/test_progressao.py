import pytest

from core import habilidades, loja
from core.cenas.comum import usar_ou_equipar
from core.combate import usar_habilidade
from core.dados import itens
from core.dados.habilidades import HABILIDADES
from core.dados.inimigos import criar_inimigo
from core.entidades import Jogador


@pytest.fixture
def heroi():
    return Jogador("Teste")


# --- árvore de habilidades ---


def test_aprender_nivel_1_custa_1_ph(heroi):
    heroi.pontos_habilidade = 1
    assert habilidades.aprender(heroi, "golpe_pesado")
    assert heroi.habilidades == ["golpe_pesado"]
    assert heroi.pontos_habilidade == 0


def test_nivel_2_exige_o_requisito(heroi):
    heroi.pontos_habilidade = 5
    assert "Golpe Pesado" in habilidades.motivo_bloqueio(heroi, "corte_profundo")
    assert not habilidades.aprender(heroi, "corte_profundo")
    assert heroi.pontos_habilidade == 5


def test_custo_em_ph_e_o_nivel(heroi):
    heroi.habilidades = ["chama_sombria", "lanca_sombra"]
    heroi.pontos_habilidade = 2
    assert "3 PH" in habilidades.motivo_bloqueio(heroi, "inferno")
    heroi.pontos_habilidade = 3
    assert habilidades.aprender(heroi, "inferno")
    assert heroi.pontos_habilidade == 0


def test_nao_aprende_duas_vezes(heroi):
    heroi.habilidades = ["golpe_pesado"]
    heroi.pontos_habilidade = 3
    assert not habilidades.aprender(heroi, "golpe_pesado")
    assert heroi.habilidades == ["golpe_pesado"]


def test_purificar_limpa_status_e_cura(heroi):
    heroi.status = {"sangramento": 2}
    heroi.receber_dano(60)
    resultado = usar_habilidade(heroi, criar_inimigo("esqueleto"), HABILIDADES["purificar"])
    assert heroi.status == {}
    assert resultado["cura"] == round(heroi.calcular_poder() * 0.8)


# --- inventário / equipamento no acampamento ---


def test_usar_ou_equipar(heroi):
    heroi.adicionar_item("broquel_madeira")
    heroi.adicionar_item("pocao_cura")
    assert "equipa" in usar_ou_equipar(heroi, "broquel_madeira")
    assert heroi.equipado("armadura") == "broquel_madeira"
    heroi.receber_dano(30)
    assert "HP" in usar_ou_equipar(heroi, "pocao_cura")


# --- loja ---


def test_comprar_pocao_de_mana(heroi):
    heroi.adicionar_dinheiro(30)
    assert loja.comprar(heroi, "pocao_mana") == "ok"
    assert heroi.dinheiro == 30 - itens.ITENS["pocao_mana"]["preco"]
    assert loja.comprar(heroi, "pocao_mana") == "sem_dinheiro"


def test_comprar_respeita_pilha_e_nao_cobra(heroi):
    heroi.adicionar_dinheiro(1000)
    heroi.adicionar_item("pocao_cura", itens.PILHA_PADRAO)
    assert loja.comprar(heroi, "pocao_cura") == "sem_espaco"
    assert heroi.dinheiro == 1000


def test_vender_anel_equipado(heroi):
    heroi.adicionar_item("anel_emblema_apagado")
    heroi.equipar("anel_emblema_apagado")
    loja.vender_anel(heroi)
    assert not heroi.possui("anel_emblema_apagado")
    assert heroi.dinheiro == itens.ITENS["anel_emblema_apagado"]["preco_venda"]
