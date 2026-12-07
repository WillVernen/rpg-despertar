import random

import pytest

from core import combate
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


def test_simulador_roda_sem_interacao():
    from tools import simular

    heroi = simular.criar_heroi(level=2, arma="viga_madeira", pocoes=1)
    assert heroi.level == 2
    venceu, turnos = simular.simular_combate(heroi, alvo(vida=30), rng=random.Random(0))
    assert venceu
    assert turnos >= 1
