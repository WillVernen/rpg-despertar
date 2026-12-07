import pytest

from core.entidades import Inimigo, Jogador, Personagem


@pytest.fixture
def heroi():
    return Jogador("Teste")


# --- receber_dano / curar ---


def test_receber_dano_subtrai_defesa():
    alvo = Personagem("Alvo", 1, 50, 5, 3)
    assert alvo.receber_dano(10) == 7
    assert alvo.vida == 43


def test_receber_dano_ignorando_defesa():
    alvo = Personagem("Alvo", 1, 50, 5, 3)
    assert alvo.receber_dano(10, ignorar_defesa=True) == 10
    assert alvo.vida == 40


def test_receber_dano_menor_que_defesa_nao_cura():
    alvo = Personagem("Alvo", 1, 50, 5, 20)
    assert alvo.receber_dano(10) == 0
    assert alvo.vida == 50


def test_receber_dano_nao_deixa_vida_negativa():
    alvo = Personagem("Alvo", 1, 10, 5, 0)
    assert alvo.receber_dano(999) == 10
    assert alvo.vida == 0
    assert not alvo.esta_vivo()


def test_receber_dano_considera_armadura(heroi):
    heroi.equipar_armadura("Couro", 4)
    assert heroi.receber_dano(10) == 6
    assert heroi.vida == 94


def test_curar_nao_passa_do_maximo(heroi):
    heroi.receber_dano(30)
    assert heroi.curar(50) == 30
    assert heroi.vida == heroi.vida_maxima


# --- ganhar_xp ---


def test_ganhar_xp_sem_subir_de_nivel(heroi):
    mensagens = heroi.ganhar_xp(40)
    assert heroi.level == 1
    assert heroi.xp == 40
    assert len(mensagens) == 1


def test_ganhar_xp_sobe_um_nivel(heroi):
    heroi.receber_dano(50)
    heroi.mana = 0
    heroi.ganhar_xp(120)
    assert heroi.level == 2
    assert heroi.xp == 20
    assert heroi.xp_necessario == 150
    assert heroi.vida_maxima == 120
    assert heroi.vida == 120
    assert heroi.mana == heroi.mana_maxima == 60
    assert heroi.ataque_base == 7
    assert heroi.pontos_habilidade == 1


def test_ganhar_xp_varios_niveis_de_uma_vez(heroi):
    heroi.ganhar_xp(250)  # 100 (nv 2) + 150 (nv 3)
    assert heroi.level == 3
    assert heroi.xp == 0
    assert heroi.xp_necessario == 225
    assert heroi.vida_maxima == 140
    assert heroi.mana_maxima == 70
    assert heroi.ataque_base == 9
    assert heroi.pontos_habilidade == 2


# --- dinheiro ---


def test_adicionar_dinheiro_ignora_moeda_invalida(heroi):
    heroi.adicionar_dinheiro("prata", 3)
    heroi.adicionar_dinheiro("diamante", 5)
    assert heroi.dinheiro == {"cobre": 0, "prata": 3, "ouro": 0, "platina": 0}


def test_gastar_dinheiro_com_a_mesma_moeda(heroi):
    heroi.adicionar_dinheiro("ouro", 5)
    assert heroi.gastar_dinheiro("ouro", 2)
    assert heroi.dinheiro["ouro"] == 3


def test_gastar_dinheiro_converte_e_devolve_troco(heroi):
    heroi.adicionar_dinheiro("ouro", 1)
    heroi.adicionar_dinheiro("cobre", 5)
    assert heroi.gastar_dinheiro("prata", 3)  # 105 PC - 30 PC = 75 PC
    assert heroi.dinheiro == {"cobre": 5, "prata": 7, "ouro": 0, "platina": 0}


def test_gastar_dinheiro_insuficiente_nao_altera(heroi):
    heroi.adicionar_dinheiro("prata", 9)
    assert not heroi.gastar_dinheiro("ouro", 1)
    assert heroi.dinheiro == {"cobre": 0, "prata": 9, "ouro": 0, "platina": 0}


def test_total_em_ouro(heroi):
    heroi.dinheiro = {"cobre": 50, "prata": 5, "ouro": 2, "platina": 1}
    assert heroi.total_em_ouro() == pytest.approx(13.0)


# --- usar_item ---


def test_usar_item_de_cura_remove_do_inventario(heroi):
    heroi.receber_dano(40)
    heroi.inventario = [{"nome": "Poção", "tipo": "cura", "valor": 30}]
    assert heroi.pode_usar_item(0)
    mensagem = heroi.usar_item(0)
    assert "30" in mensagem
    assert heroi.vida == 90
    assert heroi.inventario == []


def test_usar_item_que_nao_e_cura_mantem_no_inventario(heroi):
    chave = {"nome": "Chave", "tipo": "chave", "valor": 0}
    heroi.inventario = [chave]
    assert not heroi.pode_usar_item(0)
    assert "não pode usar" in heroi.usar_item(0)
    assert heroi.inventario == [chave]


@pytest.mark.parametrize("indice", [-1, 0, 5])
def test_usar_item_indice_invalido(heroi, indice):
    assert not heroi.pode_usar_item(indice)
    assert heroi.usar_item(indice) == "Item inválido."


# --- to_dict / from_dict ---


def test_to_dict_from_dict_ida_e_volta(heroi):
    heroi.ganhar_xp(130)
    heroi.receber_dano(15)
    heroi.mana = 12
    heroi.inventario = [{"nome": "Poção", "tipo": "cura", "valor": 30}]
    heroi.equipar_arma("Espada", 3)
    heroi.equipar_armadura("Couro", 2)
    heroi.adicionar_dinheiro("prata", 7)
    heroi.progresso = {"lobo_derrotado": True}
    heroi.habilidades = ["Golpe Pesado"]

    copia = Jogador.from_dict(heroi.to_dict())
    assert copia.to_dict() == heroi.to_dict()


def test_from_dict_save_antigo_sem_campos_opcionais():
    dados = {
        "nome": "Antigo",
        "level": 2,
        "vida_maxima": 120,
        "vida": 80,
        "ataque_base": 7,
        "defesa_base": 0,
    }
    heroi = Jogador.from_dict(dados)
    assert heroi.mana == heroi.mana_maxima == 50
    assert heroi.inventario == []
    assert heroi.dinheiro == {"cobre": 0, "prata": 0, "ouro": 0, "platina": 0}
    assert heroi.xp_necessario == 100
    assert heroi.habilidades == []


def test_inimigo_nome_exibido():
    lobo = Inimigo("Lobo", 1, 30, 4, 0)
    assert lobo.nome_exibido() == "Figura Sombria"
    lobo.analisado = True
    assert lobo.nome_exibido() == "Lobo"
    assert Inimigo("Bastião", 3, 50, 5, 1, nome_conhecido=True).nome_exibido() == "Bastião"
