import random

import pytest

from core import combate, ui
from core.dados.inimigos import ACAO_PADRAO, criar_inimigo
from core.entidades import Inimigo, Jogador


class RngFixo:
    """Gerador falso: uniform devolve `fator`, random devolve `sorte`."""

    def __init__(self, fator=1.0, sorte=0.99):
        self.fator = fator
        self.sorte = sorte

    def uniform(self, a, b):
        return self.fator

    def random(self):
        return self.sorte


def alvo(defesa=0, vida=1000):
    return Inimigo("Alvo", 1, vida, 5, defesa)


def test_rolar_dano_fica_dentro_da_variacao():
    rng = random.Random(1)
    for _ in range(500):
        dano, critico = combate.rolar_dano(100, 0.0, rng)
        assert not critico
        assert 85 <= dano <= 115


def test_rolar_dano_critico_multiplica():
    assert combate.rolar_dano(10, 1.0, RngFixo(sorte=0.0)) == (15, True)


def test_rolar_dano_minimo_de_1():
    assert combate.rolar_dano(0, 0.0, RngFixo()) == (1, False)


@pytest.mark.parametrize("chance", [0.05, 0.10])
def test_taxa_de_critico_aproximada(chance):
    rng = random.Random(42)
    n = 20000
    criticos = sum(combate.rolar_dano(10, chance, rng)[1] for _ in range(n))
    assert abs(criticos / n - chance) < 0.01


def test_chances_de_critico_por_tipo():
    assert Jogador("H").chance_critico == 0.10
    assert alvo().chance_critico == 0.05


def test_golpear_usa_ataque_e_defesa():
    heroi = Jogador("H")
    heroi.equipar("viga_madeira")  # 5 + 10 = 15
    dano, critico = combate.golpear(heroi, alvo(defesa=10), rng=RngFixo())
    assert (dano, critico) == (8, False)  # 15 * 10/20 = 7,5 → 8


def test_golpear_ignorando_defesa():
    dano, _ = combate.golpear(Jogador("H"), alvo(defesa=10), 20, ignorar_defesa=True, rng=RngFixo())
    assert dano == 20


def test_golpe_contra_quem_defende_cai_pela_metade():
    inimigo = Inimigo("Bruto", 1, 50, 20, 0)
    heroi = Jogador("H")
    dano, _ = combate.golpear(inimigo, heroi, reducao=combate.REDUCAO_DEFENDER, rng=RngFixo())
    assert dano == 10
    assert heroi.vida == 90


def test_defender_recupera_mana_sem_passar_do_maximo():
    heroi = Jogador("H")
    heroi.mana = 10
    assert combate.defender(heroi) == 5
    assert heroi.mana == 15
    heroi.mana = heroi.mana_maxima - 2
    assert combate.defender(heroi) == 2
    assert heroi.mana == heroi.mana_maxima


def test_inimigo_sem_acoes_usa_ataque_padrao():
    assert combate.escolher_acao_inimigo(alvo(), RngFixo()) is ACAO_PADRAO


@pytest.mark.parametrize("inimigo_id", ["lobo_corrompido", "esqueleto", "aberracao_lodo"])
def test_inimigos_do_roteiro_tem_duas_acoes_completas(inimigo_id):
    acoes = criar_inimigo(inimigo_id).acoes
    assert len(acoes) == 2
    for acao in acoes:
        assert acao["peso"] > 0
        assert acao["intencao"] and acao["golpe"]


def test_escolha_de_acao_segue_os_pesos():
    lobo = criar_inimigo("lobo_corrompido")
    assert combate.escolher_acao_inimigo(lobo, RngFixo(sorte=0.0))["id"] == "mordida"
    assert combate.escolher_acao_inimigo(lobo, RngFixo(sorte=0.99))["id"] == "salto"

    rng = random.Random(7)
    n = 8000
    saltos = sum(combate.escolher_acao_inimigo(lobo, rng)["id"] == "salto" for _ in range(n))
    assert abs(saltos / n - 0.20) < 0.02


def test_acao_aplica_multiplicador_e_reducao():
    inimigo = Inimigo("Bruto", 1, 50, 20, 0)
    acao = {"peso": 1, "multiplicador": 1.5}
    dano, _ = combate.executar_acao_inimigo(inimigo, Jogador("H"), acao, rng=RngFixo())
    assert dano == 30
    dano, _ = combate.executar_acao_inimigo(
        inimigo, Jogador("H"), acao, reducao=combate.REDUCAO_DEFENDER, rng=RngFixo()
    )
    assert dano == 15


def test_acao_pode_ignorar_defesa():
    inimigo = Inimigo("Lodo", 1, 50, 20, 0)
    heroi = Jogador("H")
    heroi.equipar("broquel_madeira")
    comum, _ = combate.executar_acao_inimigo(inimigo, heroi, {"peso": 1}, rng=RngFixo())
    acido, _ = combate.executar_acao_inimigo(
        inimigo, heroi, {"peso": 1, "ignorar_defesa": True}, rng=RngFixo()
    )
    assert comum < acido == 20


def test_combate_mostra_intencao_antes_do_golpe(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda _s: None)
    saida = []
    entradas = iter(["1"] * 50)
    ui.configurar_io(entrada=lambda _p="": next(entradas), saida=saida.append)
    try:
        lobo = criar_inimigo("lobo_corrompido")
        lobo.vida = 1
        assert combate.iniciar_combate(Jogador("H"), lobo) == "vitoria"
    finally:
        ui.configurar_io()
    texto = "\n".join(saida)
    assert any(acao["intencao"] in texto for acao in lobo.acoes)


def test_simulador_estrategia_reativa_defende_na_intencao_perigosa():
    from tools import simular

    heroi = Jogador("H")
    lobo = criar_inimigo("lobo_corrompido")
    mordida, salto = lobo.acoes
    assert simular.escolher_acao(heroi, "reativa", salto) == "defender"
    assert simular.escolher_acao(heroi, "reativa", mordida) == "atacar"


def test_fraqueza_e_resistencia_multiplicam_o_dano():
    lodo = criar_inimigo("aberracao_lodo")
    lodo.defesa_base = 0
    heroi = Jogador("H")
    fogo, _ = combate.golpear(heroi, lodo, 20, elemento="fogo", rng=RngFixo())
    fisico, _ = combate.golpear(heroi, lodo, 20, elemento="fisico", rng=RngFixo())
    sombra, _ = combate.golpear(heroi, lodo, 20, elemento="sombra", rng=RngFixo())
    assert (fogo, fisico, sombra) == (30, 15, 20)


def test_fraquezas_e_resistencias_do_lobo():
    assert combate.fraquezas_e_resistencias(criar_inimigo("lobo_corrompido")) == (
        ["fogo"],
        ["sombra"],
    )
    assert combate.fraquezas_e_resistencias(alvo()) == ([], [])


def test_habilidades_escalam_com_atributo():
    from core.dados.habilidades import HABILIDADES

    chama = HABILIDADES["chama_sombria"]
    pesado = HABILIDADES["golpe_pesado"]
    heroi = Jogador("H")
    assert combate.valor_habilidade(heroi, chama) == 25
    assert combate.valor_habilidade(heroi, pesado) == 8  # 5 × 1,5 = 7,5 → 8
    heroi.ganhar_xp(heroi.xp_necessario)
    assert combate.valor_habilidade(heroi, chama) == 30
    heroi.equipar("viga_madeira")
    assert combate.valor_habilidade(heroi, pesado) == 26  # (7 + 10) × 1,5


def test_habilidade_de_dano_usa_elemento_e_pode_atordoar():
    from core.dados.habilidades import HABILIDADES

    lobo = criar_inimigo("lobo_corrompido")
    resultado = combate.usar_habilidade(Jogador("H"), lobo, HABILIDADES["chama_sombria"], RngFixo())
    assert resultado["dano"] == 38  # 25 × 1,5 (fraqueza a fogo), ignora defesa

    resultado = combate.usar_habilidade(
        Jogador("H"), lobo, HABILIDADES["golpe_pesado"], RngFixo(sorte=0.0)
    )
    assert resultado["status"] == "atordoado"
    assert lobo.status == {"atordoado": 1}


def test_habilidade_de_cura_usa_poder():
    from core.dados.habilidades import HABILIDADES

    heroi = Jogador("H")
    heroi.vida = 10
    resultado = combate.usar_habilidade(heroi, alvo(), HABILIDADES["folego_renovado"], RngFixo())
    assert resultado["cura"] == 35
    assert heroi.vida == 45


def test_aplicar_status_respeita_a_chance_e_nao_acumula():
    heroi = Jogador("H")
    efeito = {"id": "sangramento", "turnos": 3, "chance": 0.5}
    assert not combate.aplicar_status(heroi, efeito, RngFixo(sorte=0.7))
    assert combate.aplicar_status(heroi, efeito, RngFixo(sorte=0.2))
    heroi.status["sangramento"] = 1
    combate.aplicar_status(heroi, efeito, RngFixo(sorte=0.0))
    assert heroi.status == {"sangramento": 3}


def test_sangramento_tira_vida_e_acaba():
    heroi = Jogador("H")
    heroi.equipar("broquel_madeira")
    heroi.status["sangramento"] = 2
    assert combate.sangrar(heroi) == 5  # 5% de 100, ignora defesa
    assert combate.sangrar(heroi) == 5
    assert combate.sangrar(heroi) == 0
    assert heroi.vida == 90
    assert heroi.status == {}


def test_inimigo_atordoado_perde_a_vez():
    lobo = criar_inimigo("lobo_corrompido")
    lobo.status["atordoado"] = 1
    heroi = Jogador("H")
    resultado = combate.resolver_turno_inimigo(lobo, heroi, lobo.acoes[1], rng=RngFixo())
    assert resultado["atordoado"]
    assert heroi.vida == heroi.vida_maxima
    assert lobo.status == {}


def test_salto_do_lobo_faz_sangrar_e_defender_evita():
    lobo = criar_inimigo("lobo_corrompido")
    salto = lobo.acoes[1]
    heroi = Jogador("H")
    resultado = combate.resolver_turno_inimigo(lobo, heroi, salto, rng=RngFixo())
    assert resultado["status"] == "sangramento"
    assert heroi.status == {"sangramento": 3}

    heroi = Jogador("H")
    resultado = combate.resolver_turno_inimigo(lobo, heroi, salto, defendendo=True, rng=RngFixo())
    assert resultado["status_bloqueado"]
    assert heroi.status == {}


def _lutar_com_entradas(heroi, inimigo, entradas, monkeypatch):
    monkeypatch.setattr("time.sleep", lambda _s: None)
    saida = []
    fila = iter(entradas)
    ui.configurar_io(entrada=lambda _p="": next(fila), saida=saida.append)
    try:
        resultado = combate.iniciar_combate(heroi, inimigo)
    finally:
        ui.configurar_io()
    return resultado, "\n".join(saida)


def test_analisar_gasta_o_turno_e_revela_fraquezas(monkeypatch):
    heroi = Jogador("H")
    lobo = criar_inimigo("lobo_corrompido")
    lobo.vida = 1
    resultado, texto = _lutar_com_entradas(heroi, lobo, ["7", "1"], monkeypatch)
    assert resultado == "vitoria"
    assert lobo.analisado
    assert "Fraquezas: fogo" in texto and "Resistências: sombra" in texto
    assert heroi.vida < heroi.vida_maxima  # o lobo agiu depois da análise


def test_status_somem_ao_fim_do_combate(monkeypatch):
    heroi = Jogador("H")
    heroi.status["sangramento"] = 3
    lobo = criar_inimigo("lobo_corrompido")
    lobo.vida = 1
    resultado, _ = _lutar_com_entradas(heroi, lobo, ["1"], monkeypatch)
    assert resultado == "vitoria"
    assert heroi.status == {}


def test_simulador_roda_sem_interacao():
    from tools import simular

    heroi = simular.criar_heroi(level=2, arma="viga_madeira", pocoes=1)
    assert heroi.level == 2
    venceu, turnos = simular.simular_combate(heroi, alvo(vida=30), rng=random.Random(0))
    assert venceu
    assert turnos >= 1


# --- nome do inimigo com artigo e gênero ---


def test_inimigo_desconhecido_e_uma_figura_sombria():
    esqueleto = criar_inimigo("esqueleto")
    assert esqueleto.chamado("um", maiuscula=True) == "Uma Figura Sombria"
    assert esqueleto.flexao("atordoado", "atordoada") == "atordoada"
    esqueleto.analisado = True
    assert esqueleto.chamado() == "o Esqueleto"
    assert esqueleto.chamado("no") == "no Esqueleto"
    assert esqueleto.flexao("atordoado", "atordoada") == "atordoado"


def test_artigo_concorda_com_o_genero_do_nome():
    lodo = criar_inimigo("aberracao_lodo")
    lodo.analisado = True
    assert lodo.chamado("o", maiuscula=True) == "A Aberração do Lodo"
    assert lodo.chamado("um") == "uma Aberração do Lodo"
    assert lodo.chamado("no") == "na Aberração do Lodo"


def test_nome_proprio_nao_leva_artigo():
    heitor = criar_inimigo("heitor")
    assert heitor.chamado("um", maiuscula=True) == "Heitor Cinzalume"
    assert heitor.chamado("no") == "em Heitor Cinzalume"


def test_abertura_do_combate_sem_o_a_generico(monkeypatch):
    lobo = criar_inimigo("lobo_corrompido")
    lobo.vida = 1
    _, texto = _lutar_com_entradas(Jogador("H"), lobo, ["1"], monkeypatch)
    assert "Um Lobo Corrompido surge das sombras" in texto
    assert "(A)" not in texto and "(a)" not in texto

    oco = criar_inimigo("bastiao_oco")
    oco.vida = 1
    _, texto = _lutar_com_entradas(Jogador("H"), oco, ["1"], monkeypatch)
    assert texto.count(oco.msg_entrada) == 1
    assert "Um Bastião" not in texto and "(A)" not in texto
