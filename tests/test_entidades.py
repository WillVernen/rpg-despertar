import pytest

from core.dados import itens, moedas
from core.entidades import Inimigo, Jogador, Personagem


@pytest.fixture
def heroi():
    return Jogador("Teste")


# --- receber_dano / curar ---


def test_receber_dano_mitiga_percentual_pela_defesa():
    alvo = Personagem("Alvo", 1, 50, 5, 10)
    assert alvo.receber_dano(20) == 10  # defesa 10 corta metade
    assert alvo.vida == 40


def test_receber_dano_ignorando_defesa():
    alvo = Personagem("Alvo", 1, 50, 5, 3)
    assert alvo.receber_dano(10, ignorar_defesa=True) == 10
    assert alvo.vida == 40


def test_receber_dano_tem_minimo_de_1():
    alvo = Personagem("Alvo", 1, 50, 5, 1000)
    assert alvo.receber_dano(1) == 1
    assert alvo.vida == 49


def test_receber_dano_zero_nao_fere():
    alvo = Personagem("Alvo", 1, 50, 5, 0)
    assert alvo.receber_dano(0) == 0
    assert alvo.vida == 50


def test_receber_dano_nao_deixa_vida_negativa():
    alvo = Personagem("Alvo", 1, 10, 5, 0)
    assert alvo.receber_dano(999) == 10
    assert alvo.vida == 0
    assert not alvo.esta_vivo()


def test_receber_dano_considera_armadura(heroi):
    heroi.equipar("broquel_madeira")  # +2 → 10 * 10/12 = 8,3
    assert heroi.receber_dano(10) == 8
    assert heroi.vida == 92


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


# --- dinheiro (inteiro em cobre) ---


def test_adicionar_e_gastar_dinheiro(heroi):
    heroi.adicionar_dinheiro(1 * moedas.PO + 5)
    assert heroi.gastar_dinheiro(3 * moedas.PP)
    assert heroi.dinheiro == 75


def test_gastar_dinheiro_insuficiente_nao_altera(heroi):
    heroi.adicionar_dinheiro(90)
    assert not heroi.gastar_dinheiro(moedas.PO)
    assert heroi.dinheiro == 90


@pytest.mark.parametrize(
    "cobre, texto",
    [(0, "0 PC"), (5, "5 PC"), (40, "4 PP"), (215, "2 PO, 1 PP, 5 PC"), (1200, "12 PO")],
)
def test_formatar_moedas(cobre, texto):
    assert moedas.formatar(cobre) == texto


# --- inventário {id: qtd} ---


def test_adicionar_item_empilha(heroi):
    heroi.adicionar_item("pocao_cura")
    heroi.adicionar_item("pocao_cura", 2)
    assert heroi.inventario == {"pocao_cura": 3}
    assert heroi.listar_inventario() == [("pocao_cura", "Poção de Cura x3 (Cura 50 HP)")]


def test_remover_item_apaga_quando_zera(heroi):
    heroi.adicionar_item("olho_safira")
    assert not heroi.remover_item("olho_safira", 2)
    assert heroi.remover_item("olho_safira")
    assert heroi.inventario == {}
    assert not heroi.tem_item("olho_safira")


def test_usar_item_de_cura_consome_uma_unidade(heroi):
    heroi.receber_dano(70)
    heroi.adicionar_item("pocao_cura", 2)
    assert heroi.pode_usar_item("pocao_cura")
    mensagem = heroi.usar_item("pocao_cura")
    assert "50" in mensagem
    assert heroi.vida == 80
    assert heroi.inventario == {"pocao_cura": 1}


def test_usar_item_que_nao_e_cura_mantem_no_inventario(heroi):
    heroi.adicionar_item("olho_safira")
    assert not heroi.pode_usar_item("olho_safira")
    assert "não pode usar" in heroi.usar_item("olho_safira")
    assert heroi.inventario == {"olho_safira": 1}


def test_usar_item_que_nao_tem(heroi):
    assert not heroi.pode_usar_item("pocao_cura")
    assert heroi.usar_item("pocao_cura") == "Item inválido."


# --- equipamento ---


def test_equipamento_usa_bonus_do_catalogo(heroi):
    heroi.equipar("espada_curta_ferro")
    heroi.equipar("broquel_madeira")
    assert heroi.calcular_ataque() == 5 + 15
    assert heroi.calcular_defesa() == 2


def test_equipar_do_inventario_devolve_o_anterior(heroi):
    heroi.equipar("viga_madeira")  # pega do cenário: não estava no inventário
    heroi.adicionar_item("espada_curta_ferro")
    assert heroi.equipar("espada_curta_ferro") == "viga_madeira"
    assert heroi.equipado("arma") == "espada_curta_ferro"
    assert heroi.inventario == {"viga_madeira": 1}


def test_desequipar_volta_ao_inventario(heroi):
    heroi.equipar("broquel_madeira")
    assert heroi.desequipar("armadura") == "broquel_madeira"
    assert heroi.equipado("armadura") is None
    assert heroi.calcular_defesa() == 0
    assert heroi.tem_item("broquel_madeira")
    assert heroi.desequipar("armadura") is None


def test_anel_e_acessorio_com_efeito_oculto(heroi):
    heroi.adicionar_item("anel_emblema_apagado")
    heroi.equipar("anel_emblema_apagado")
    assert heroi.equipado("acessorio") == "anel_emblema_apagado"
    assert not heroi.tem_item("anel_emblema_apagado")
    assert heroi.possui("anel_emblema_apagado")
    assert heroi.calcular_defesa() == 0
    assert "desconhecido" in itens.descricao("anel_emblema_apagado", heroi.progresso)

    heroi.progresso["anel_revelado"] = True
    assert heroi.calcular_defesa() == 3
    assert "Defesa +3" in itens.descricao("anel_emblema_apagado", heroi.progresso)


def test_bonus_de_mana_maxima_do_acessorio(heroi, monkeypatch):
    monkeypatch.setitem(
        itens.ITENS,
        "amuleto_teste",
        {"nome": "Amuleto", "tipo": "equipamento", "slot": "acessorio", "bonus": {"mana_maxima": 10}},
    )
    heroi.equipar("amuleto_teste")
    assert heroi.mana_maxima == 60
    heroi.mana_maxima += 10  # subir de nível mexe só na base
    assert heroi.mana_maxima_base == 60
    heroi.mana = heroi.mana_maxima
    heroi.desequipar("acessorio")
    assert heroi.mana == heroi.mana_maxima == 60
    assert heroi.to_dict()["mana_maxima"] == 60


# --- empilhamento e poção de mana ---


def test_pilha_tem_limite(heroi):
    assert heroi.adicionar_item("pocao_cura", 8) == 8
    assert heroi.adicionar_item("pocao_cura", 5) == itens.PILHA_PADRAO - 8
    assert heroi.inventario["pocao_cura"] == itens.PILHA_PADRAO
    assert heroi.adicionar_item("pocao_cura") == 0
    heroi.adicionar_item("olho_safira", 3)
    assert heroi.inventario["olho_safira"] == 1


def test_pocao_de_mana_recupera_mp(heroi):
    heroi.mana = 10
    heroi.adicionar_item("pocao_mana")
    assert heroi.pode_usar_item("pocao_mana")
    mensagem = heroi.usar_item("pocao_mana")
    assert "30 de MP" in mensagem
    assert heroi.mana == 40
    heroi.adicionar_item("pocao_mana")
    heroi.usar_item("pocao_mana")
    assert heroi.mana == heroi.mana_maxima
    assert not heroi.tem_item("pocao_mana")


# --- to_dict / from_dict ---


def test_to_dict_from_dict_ida_e_volta(heroi):
    heroi.ganhar_xp(130)
    heroi.receber_dano(15)
    heroi.mana = 12
    heroi.adicionar_item("pocao_cura", 2)
    heroi.equipar("viga_madeira")
    heroi.equipar("broquel_madeira")
    heroi.adicionar_dinheiro(70)
    heroi.progresso = {"lobo_derrotado": True}
    heroi.habilidades = ["golpe_pesado"]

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
    assert heroi.inventario == {}
    assert heroi.dinheiro == 0
    assert heroi.xp_necessario == 100
    assert heroi.habilidades == []


def test_from_dict_converte_formato_antigo():
    """Inventário em lista de dicts, moedas separadas, equipamento e habilidades por nome."""
    dados = {
        "nome": "Kevnar",
        "level": 2,
        "vida_maxima": 120,
        "vida": 120,
        "ataque_base": 7,
        "defesa_base": 0,
        "inventario": [
            {"nome": "Anel com Emblema Apagado", "tipo": "misterio", "valor": 0},
            {"nome": "Poção de Cura", "tipo": "cura", "valor": 50},
            {"nome": "Poção de Cura", "tipo": "cura", "valor": 50},
            {"nome": "Item Que Não Existe", "tipo": "material", "valor": 0},
        ],
        "arma_equipada": {"nome": "Espada Curta de Ferro", "bonus": 15},
        "armadura_equipada": {"nome": "Broquel de Madeira", "bonus": 2},
        "dinheiro": {"cobre": 15, "prata": 1, "ouro": 2, "platina": 1},
        "habilidades": ["Golpe Pesado", "Fôlego Renovado"],
    }
    heroi = Jogador.from_dict(dados)
    assert heroi.inventario == {"anel_emblema_apagado": 1, "pocao_cura": 2}
    assert heroi.equipado("arma") == "espada_curta_ferro"
    assert heroi.equipado("armadura") == "broquel_madeira"
    assert heroi.equipado("acessorio") is None
    assert heroi.calcular_ataque() == 7 + 15
    assert heroi.dinheiro == 15 + 10 + 200 + 1000
    assert heroi.habilidades == ["golpe_pesado", "folego_renovado"]


def test_inimigo_nome_exibido():
    lobo = Inimigo("Lobo", 1, 30, 4, 0)
    assert lobo.nome_exibido() == "Figura Sombria"
    lobo.analisado = True
    assert lobo.nome_exibido() == "Lobo"
    assert Inimigo("Bastião", 3, 50, 5, 1, nome_conhecido=True).nome_exibido() == "Bastião"
