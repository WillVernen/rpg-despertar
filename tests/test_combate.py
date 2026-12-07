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
    heroi.equipar_arma("viga_madeira")  # 5 + 10 = 15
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
    heroi.equipar_armadura("broquel_madeira")
    comum, _ = combate.executar_acao_inimigo(inimigo, heroi, {"peso": 1}, rng=RngFixo())
    acido, _ = combate.executar_acao_inimigo(
        inimigo, heroi, {"peso": 1, "ignorar_defesa": True}, rng=RngFixo()
    )
    assert comum < acido == 20


def test_combate_mostra_intencao_antes_do_golpe(monkeypatch):
    monkeypatch.setattr(combate.time, "sleep", lambda _s: None)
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


def test_simulador_roda_sem_interacao():
    from tools import simular

    heroi = simular.criar_heroi(level=2, arma="viga_madeira", pocoes=1)
    assert heroi.level == 2
    venceu, turnos = simular.simular_combate(heroi, alvo(vida=30), rng=random.Random(0))
    assert venceu
    assert turnos >= 1
