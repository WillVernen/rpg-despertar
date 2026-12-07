"""
Simula N combates sem interação para calibrar o balanceamento.

Uso (na raiz do projeto):
    python tools/simular.py                       # todos os inimigos, herói nível 1 sem equipamento
    python tools/simular.py esqueleto -n 5000 --arma viga_madeira --pocoes 2
    python tools/simular.py lobo_corrompido --level 3 --armadura broquel_madeira --estrategia defensiva
    python tools/simular.py lobo_corrompido --item oleo_solar:2 --flag sombras_alertadas
    python tools/simular.py heitor --level 4 --arma espada_curta_ferro --habilidade chama_sombria

Para os cenários completos do Capítulo 1 (anel × Bastião), veja tools/cenarios_cap1.py.

Estratégias:
    atacar     ataca todo turno; bebe poção abaixo de 30% de HP (se tiver) e usa
               item de dano sempre que tiver (`--item`).
    defensiva  como "atacar", mas defende quando está abaixo de 50% de HP e sem poção.
    reativa    como "atacar", mas defende quando a intenção telegrafada é perigosa
               (multiplicador > 1, ignora defesa, aplica status ou rouba).

Com `--habilidade`, todas as estratégias usam a habilidade de dano que rende mais que o
ataque comum (contando fraquezas e defesa) quando há MP, e bebem Poção de Mana se a
melhor habilidade render pelo menos o dobro do ataque e faltar MP.

Eventos por turno, modificadores (flags de `--flag`) e fuga do inimigo seguem as
mesmas regras do jogo. Inimigo que foge conta como vitória.
"""

import argparse
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.combate import (  # noqa: E402
    SANGRAMENTO_FRACAO,
    afinidade,
    aplicar_modificadores,
    defender,
    encerrar_rodada,
    escolher_acao_inimigo,
    golpear,
    iniciar_turno,
    inimigo_foge,
    perde_a_vez,
    resolver_turno_inimigo,
    usar_habilidade,
    usar_item_de_dano,
    valor_habilidade,
)
from core.dados import itens  # noqa: E402
from core.dados.habilidades import HABILIDADES  # noqa: E402
from core.dados.inimigos import INIMIGOS, criar_inimigo  # noqa: E402
from core.entidades import CONSTANTE_DEFESA, Jogador  # noqa: E402

LIMITE_TURNOS = 200


def criar_heroi(
    level=1,
    arma=None,
    armadura=None,
    pocoes=0,
    extras=None,
    flags=None,
    acessorio=None,
    habilidades=None,
):
    """`extras` = {item_id: qtd} adicionados ao inventário; `flags` vão para o progresso."""
    heroi = Jogador("Simulado")
    while heroi.level < level:
        heroi.ganhar_xp(heroi.xp_necessario - heroi.xp)
    for flag in flags or []:
        heroi.progresso[flag] = True
    for item_id in filter(None, [arma, armadura, acessorio]):
        heroi.adicionar_item(item_id)
        heroi.equipar(item_id)
    heroi.mana = heroi.mana_maxima
    heroi.habilidades = list(habilidades or [])
    if pocoes:
        heroi.adicionar_item("pocao_cura", pocoes)
    for item_id, qtd in (extras or {}).items():
        heroi.adicionar_item(item_id, qtd)
    return heroi


def perigosa(intencao):
    return (
        intencao.get("multiplicador", 1.0) > 1
        or intencao.get("ignorar_defesa", False)
        or bool(intencao.get("status"))
        or bool(intencao.get("roubar"))
    )


def item_de_dano(heroi):
    return next(
        (i for i in heroi.inventario if itens.ITENS[i]["tipo"] == "dano"),
        None,
    )


def rendimento(heroi, inimigo, valor, elemento="fisico", ignorar_defesa=False):
    """Dano esperado de um golpe, com afinidade e defesa (sem variação nem crítico)."""
    defesa = 0 if ignorar_defesa else max(0, inimigo.calcular_defesa())
    return valor * afinidade(inimigo, elemento) * CONSTANTE_DEFESA / (CONSTANTE_DEFESA + defesa)


def rendimento_habilidade(heroi, inimigo, hab):
    """Dano esperado da habilidade, somando o sangramento que ela deve causar."""
    total = rendimento(
        heroi,
        inimigo,
        valor_habilidade(heroi, hab),
        hab.get("elemento", "fisico"),
        hab.get("ignorar_defesa", False),
    )
    status = hab.get("status") or {}
    if status.get("id") == "sangramento" and not inimigo.status.get("sangramento"):
        por_rodada = inimigo.vida_maxima * SANGRAMENTO_FRACAO
        total += status.get("chance", 1.0) * status["turnos"] * por_rodada
    return total


def melhor_habilidade(heroi, inimigo, hab_ids):
    """(id, rendimento) da habilidade de dano de `hab_ids` mais forte contra o inimigo."""
    opcoes = [
        (hab_id, rendimento_habilidade(heroi, inimigo, HABILIDADES[hab_id]))
        for hab_id in hab_ids
        if HABILIDADES[hab_id]["tipo"] == "dano"
    ]
    return max(opcoes, key=lambda o: o[1], default=(None, 0))


def acao_ofensiva(heroi, inimigo):
    """'atacar', 'pocao_mana' ou o id da habilidade que rende mais que o ataque comum."""
    if inimigo is None:
        return "atacar"
    ataque = rendimento(heroi, inimigo, heroi.calcular_ataque())
    pagaveis = [h for h in heroi.habilidades if HABILIDADES[h]["custo_mp"] <= heroi.mana]
    hab_id, valor = melhor_habilidade(heroi, inimigo, pagaveis)
    if hab_id and valor > ataque:
        return hab_id
    _, valor_ideal = melhor_habilidade(heroi, inimigo, heroi.habilidades)
    if valor_ideal >= 2 * ataque and heroi.pode_usar_item("pocao_mana"):
        return "pocao_mana"
    return "atacar"


def escolher_acao(heroi, estrategia, intencao=None, inimigo=None):
    fracao = heroi.vida / heroi.vida_maxima
    if fracao < 0.3 and heroi.pode_usar_item("pocao_cura"):
        return "pocao"
    if estrategia == "defensiva" and fracao < 0.5:
        return "defender"
    if estrategia == "reativa" and intencao and perigosa(intencao):
        return "defender"
    if item_de_dano(heroi):
        return "item_dano"
    return acao_ofensiva(heroi, inimigo)


def simular_combate(heroi, inimigo, estrategia="atacar", rng=random):
    """Roda um combate inteiro. Devolve (venceu, turnos); o inimigo fugir conta como vitória."""
    aplicar_modificadores(inimigo, heroi.progresso)
    turnos = 0
    intencao = escolher_acao_inimigo(inimigo, rng)

    def acabou():
        return not heroi.esta_vivo() or not inimigo.esta_vivo() or inimigo_foge(inimigo)

    while not acabou() and turnos < LIMITE_TURNOS:
        turnos += 1
        iniciar_turno(inimigo, turnos)
        acao = "atordoado" if perde_a_vez(heroi) else escolher_acao(
            heroi, estrategia, intencao, inimigo
        )
        if acao == "pocao":
            heroi.usar_item("pocao_cura")
        elif acao == "pocao_mana":
            heroi.usar_item("pocao_mana")
        elif acao in HABILIDADES:
            heroi.mana -= HABILIDADES[acao]["custo_mp"]
            usar_habilidade(heroi, inimigo, HABILIDADES[acao], rng)
        elif acao == "defender":
            defender(heroi)
        elif acao == "item_dano":
            usar_item_de_dano(heroi, inimigo, item_de_dano(heroi), rng)
        elif acao == "atacar":
            golpear(heroi, inimigo, rng=rng)

        if not acabou():
            resolver_turno_inimigo(inimigo, heroi, intencao, acao == "defender", rng)
            intencao = escolher_acao_inimigo(inimigo, rng)
        encerrar_rodada(heroi, inimigo)
    venceu = heroi.esta_vivo() and (not inimigo.esta_vivo() or inimigo_foge(inimigo))
    return venceu, turnos


def rodar(inimigo_id, n, args, rng):
    vitorias = 0
    hp_restante = 0
    turnos_total = 0
    for _ in range(n):
        heroi = criar_heroi(
            args.level,
            args.arma,
            args.armadura,
            args.pocoes,
            args.item,
            args.flag,
            args.acessorio,
            args.habilidade,
        )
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


def _item_qtd(texto):
    item_id, _, qtd = texto.partition(":")
    if item_id not in itens.ITENS:
        raise argparse.ArgumentTypeError(f"item desconhecido: {item_id}")
    return item_id, int(qtd or 1)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Simulador de combate do Despertar.")
    parser.add_argument("inimigo", nargs="?", choices=sorted(INIMIGOS), help="padrão: todos")
    parser.add_argument("-n", type=int, default=1000, help="combates por inimigo (padrão 1000)")
    parser.add_argument("--level", type=int, default=1)
    parser.add_argument("--arma")
    parser.add_argument("--armadura")
    parser.add_argument("--acessorio")
    parser.add_argument(
        "--habilidade",
        action="append",
        default=[],
        choices=sorted(HABILIDADES),
        metavar="ID",
        help="habilidade aprendida (repetível), ex.: chama_sombria",
    )
    parser.add_argument("--pocoes", type=int, default=0)
    parser.add_argument(
        "--item",
        action="append",
        type=_item_qtd,
        default=[],
        metavar="ID[:QTD]",
        help="item extra no inventário (repetível), ex.: oleo_solar:2",
    )
    parser.add_argument(
        "--flag", action="append", default=[], help="flag de progresso ativa (repetível)"
    )
    parser.add_argument("--estrategia", choices=["atacar", "defensiva", "reativa"], default="atacar")
    parser.add_argument("--seed", type=int, help="semente para resultados reproduzíveis")
    args = parser.parse_args(argv)
    args.item = dict(args.item)

    rng = random.Random(args.seed)
    equip = ", ".join(filter(None, [args.arma, args.armadura, args.acessorio]))
    equip = equip or "sem equipamento"
    print(
        f"Herói nível {args.level} ({equip}, {args.pocoes} poção(ões)), "
        f"estratégia '{args.estrategia}', {args.n} combates por inimigo"
    )
    if args.item or args.flag or args.habilidade:
        extras = ", ".join(f"{i} x{q}" for i, q in args.item.items()) or "nenhum"
        print(f"Itens extras: {extras} | Flags: {', '.join(args.flag) or 'nenhuma'}")
        print(f"Habilidades: {', '.join(args.habilidade) or 'nenhuma'}")
    print()
    for inimigo_id in [args.inimigo] if args.inimigo else sorted(INIMIGOS):
        rodar(inimigo_id, args.n, args, rng)


if __name__ == "__main__":
    main()
