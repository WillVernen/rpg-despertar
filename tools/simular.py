"""
Simula N combates sem interação para calibrar o balanceamento.

Uso (na raiz do projeto):
    python tools/simular.py                       # todos os inimigos, herói nível 1 sem equipamento
    python tools/simular.py esqueleto -n 5000 --arma viga_madeira --pocoes 2
    python tools/simular.py lobo_corrompido --level 3 --armadura broquel_madeira --estrategia defensiva

Estratégias:
    atacar     ataca todo turno; bebe poção abaixo de 30% de HP (se tiver).
    defensiva  como "atacar", mas defende quando está abaixo de 50% de HP e sem poção.
"""

import argparse
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.combate import REDUCAO_DEFENDER, defender, golpear  # noqa: E402
from core.dados.inimigos import INIMIGOS, criar_inimigo  # noqa: E402
from core.entidades import Jogador  # noqa: E402

LIMITE_TURNOS = 200


def criar_heroi(level=1, arma=None, armadura=None, pocoes=0):
    heroi = Jogador("Simulado")
    while heroi.level < level:
        heroi.ganhar_xp(heroi.xp_necessario - heroi.xp)
    if arma:
        heroi.equipar_arma(arma)
    if armadura:
        heroi.equipar_armadura(armadura)
    if pocoes:
        heroi.adicionar_item("pocao_cura", pocoes)
    return heroi


def escolher_acao(heroi, estrategia):
    fracao = heroi.vida / heroi.vida_maxima
    if fracao < 0.3 and heroi.pode_usar_item("pocao_cura"):
        return "pocao"
    if estrategia == "defensiva" and fracao < 0.5:
        return "defender"
    return "atacar"


def simular_combate(heroi, inimigo, estrategia="atacar", rng=random):
    """Roda um combate inteiro. Devolve (venceu, turnos)."""
    turnos = 0
    while heroi.esta_vivo() and inimigo.esta_vivo() and turnos < LIMITE_TURNOS:
        turnos += 1
        acao = escolher_acao(heroi, estrategia)
        if acao == "pocao":
            heroi.usar_item("pocao_cura")
        elif acao == "defender":
            defender(heroi)
        else:
            golpear(heroi, inimigo, rng=rng)

        if inimigo.esta_vivo():
            reducao = REDUCAO_DEFENDER if acao == "defender" else 0.0
            golpear(inimigo, heroi, reducao=reducao, rng=rng)
    return heroi.esta_vivo() and not inimigo.esta_vivo(), turnos


def rodar(inimigo_id, n, args, rng):
    vitorias = 0
    hp_restante = 0
    turnos_total = 0
    for _ in range(n):
        heroi = criar_heroi(args.level, args.arma, args.armadura, args.pocoes)
        venceu, turnos = simular_combate(heroi, criar_inimigo(inimigo_id), args.estrategia, rng)
        turnos_total += turnos
        if venceu:
            vitorias += 1
            hp_restante += heroi.vida / heroi.vida_maxima

    taxa = 100 * vitorias / n
    hp_medio = 100 * hp_restante / vitorias if vitorias else 0
    print(
        f"{INIMIGOS[inimigo_id]['nome']:<20} vitória {taxa:5.1f}% | "
        f"HP médio restante (vitórias) {hp_medio:5.1f}% | turnos médios {turnos_total / n:4.1f}"
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description="Simulador de combate do Despertar.")
    parser.add_argument("inimigo", nargs="?", choices=sorted(INIMIGOS), help="padrão: todos")
    parser.add_argument("-n", type=int, default=1000, help="combates por inimigo (padrão 1000)")
    parser.add_argument("--level", type=int, default=1)
    parser.add_argument("--arma")
    parser.add_argument("--armadura")
    parser.add_argument("--pocoes", type=int, default=0)
    parser.add_argument("--estrategia", choices=["atacar", "defensiva"], default="atacar")
    parser.add_argument("--seed", type=int, help="semente para resultados reproduzíveis")
    args = parser.parse_args(argv)

    rng = random.Random(args.seed)
    equip = ", ".join(filter(None, [args.arma, args.armadura])) or "sem equipamento"
    print(
        f"Herói nível {args.level} ({equip}, {args.pocoes} poção(ões)), "
        f"estratégia '{args.estrategia}', {args.n} combates por inimigo\n"
    )
    for inimigo_id in [args.inimigo] if args.inimigo else sorted(INIMIGOS):
        rodar(inimigo_id, args.n, args, rng)


if __name__ == "__main__":
    main()
