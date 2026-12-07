"""
Valida os 9 cenários do Capítulo 1 (3 estados do anel × 3 destinos de Bastião).

Cada campanha começa na Cabana de Bastião com o herói que chega lá (XP, dinheiro e
compras de referência de docs/BALANCO_CAP1.md) e joga o Bosque e a Ponte em sequência:
HP, MP e poções passam de uma luta para a outra; subir de nível cura tudo; a fogueira
de Elara cura tudo antes de Heitor. O Óleo Solar é guardado para Heitor.

Uso (na raiz do projeto):
    python tools/cenarios_cap1.py                       # 3 builds × estratégia reativa
    python tools/cenarios_cap1.py --build nenhuma --estrategia atacar -n 2000
"""

import argparse
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.dados import itens  # noqa: E402
from core.dados.habilidades import custo_ph  # noqa: E402
from core.dados.inimigos import criar_inimigo  # noqa: E402
from tools.simular import criar_heroi, simular_combate  # noqa: E402

XP_ANTES_DA_CABANA = 160  # esqueleto 50 + aberração 70 + lobo 40
MARCO_CABANA = 130
MARCO_FOGUEIRA = 75
POCAO_INICIAL = 1  # loot do esqueleto

ANEL = {
    "sem": {
        "dinheiro": 45,
        "compras": {"pocao_cura": 2},
        "flags": [],
    },
    "guardou": {
        "dinheiro": 95,
        "compras": {"broquel_madeira": 1, "pocao_cura": 2},
        "acessorio": "anel_emblema_apagado",
        "flags": ["anel_revelado"],
    },
    "vendido": {
        "dinheiro": 95 + itens.ITENS["anel_emblema_apagado"]["preco_venda"],
        "compras": {"gibao_couro": 1, "pocao_cura": 4, "pocao_mana": 2},
        "flags": ["sombras_alertadas"],
    },
}

BASTIAO = {
    "misericordia": {
        "recebe": {"amuleto_vigia": 1, "pocao_mana": 2},
        "lutas": ["espectro_nevoa"],
    },
    "pocao": {
        "gasta": {"pocao_cura": 1},
        "recebe": {"oleo_solar": 1},
        "lutas": ["espectro_nevoa", "cacador_corrompido"],
    },
    "abandonado": {
        "lutas": ["espectro_nevoa", "cacador_corrompido", "bastiao_oco"],
    },
}

LOOT = {
    "cacador_corrompido": {"pocao_cura": 1},
    "bastiao_oco": {"couraca_guarda": 1},
}

BUILDS = {
    "nenhuma": [],
    "lamina": ["golpe_pesado", "corte_profundo", "golpe_esmagador"],
    "chama": ["chama_sombria", "lanca_sombra", "inferno"],
}

LUTAS_NOMES = ["espectro_nevoa", "cacador_corrompido", "bastiao_oco", "heitor"]


def custo_compras(compras):
    return sum(itens.ITENS[i]["preco"] * q for i, q in compras.items())


def aprender(heroi, build):
    for hab_id in BUILDS[build]:
        if hab_id in heroi.habilidades:
            continue
        if heroi.pontos_habilidade < custo_ph(hab_id):
            return
        heroi.pontos_habilidade -= custo_ph(hab_id)
        heroi.habilidades.append(hab_id)


def equipar_melhor(heroi, build):
    """Armadura de maior defesa; no acessório, amuleto para magia, anel para o resto."""
    armaduras = [i for i in heroi.inventario if itens.ITENS[i].get("slot") == "armadura"]
    atual = heroi.equipado("armadura")
    for item_id in armaduras:
        if not atual or itens.ITENS[item_id]["bonus"]["defesa"] > itens.ITENS[atual]["bonus"]["defesa"]:
            heroi.equipar(item_id)
            atual = item_id
    if heroi.possui("amuleto_vigia") and (build == "chama" or not heroi.possui("anel_emblema_apagado")):
        if heroi.equipado("acessorio") != "amuleto_vigia":
            heroi.equipar("amuleto_vigia")


def ganhar(heroi, build, xp):
    heroi.ganhar_xp(xp)
    aprender(heroi, build)


def campanha(anel, destino, build, estrategia, rng):
    """Devolve (sobreviveu, {luta: (venceu, hp_fracao)}, nível e poções ao chegar no Heitor).

    Quem cai no Bosque não chega ao Heitor: nível e poções vêm como None.
    """
    a, b = ANEL[anel], BASTIAO[destino]
    assert custo_compras(a["compras"]) <= a["dinheiro"], anel
    heroi = criar_heroi(
        arma="espada_curta_ferro",
        acessorio=a.get("acessorio"),
        flags=a["flags"],
        extras={"pocao_cura": POCAO_INICIAL},
    )
    heroi.ganhar_xp(XP_ANTES_DA_CABANA)
    for item_id, qtd in a["compras"].items():
        heroi.adicionar_item(item_id, qtd)
    for item_id, qtd in b.get("gasta", {}).items():
        heroi.remover_item(item_id, qtd)
    oleo = b.get("recebe", {}).get("oleo_solar", 0)
    for item_id, qtd in b.get("recebe", {}).items():
        if item_id != "oleo_solar":
            heroi.adicionar_item(item_id, qtd)
    ganhar(heroi, build, MARCO_CABANA)
    equipar_melhor(heroi, build)
    heroi.vida, heroi.mana = heroi.vida_maxima, heroi.mana_maxima

    resultado = {}
    for luta in b["lutas"]:
        inimigo = criar_inimigo(luta)
        venceu, _ = simular_combate(heroi, inimigo, estrategia, rng)
        heroi.status.clear()
        resultado[luta] = (venceu, heroi.vida / heroi.vida_maxima)
        if not venceu:
            return False, resultado, None, None
        for item_id, qtd in LOOT.get(luta, {}).items():
            heroi.adicionar_item(item_id, qtd)
        ganhar(heroi, build, inimigo.xp_recompensa)
        equipar_melhor(heroi, build)

    heroi.adicionar_item("pocao_cura")  # deixada na fogueira de Elara
    ganhar(heroi, build, MARCO_FOGUEIRA)
    heroi.vida, heroi.mana = heroi.vida_maxima, heroi.mana_maxima
    if oleo:
        heroi.adicionar_item("oleo_solar", oleo)
    nivel, pocoes = heroi.level, heroi.inventario.get("pocao_cura", 0)
    venceu, _ = simular_combate(heroi, criar_inimigo("heitor"), estrategia, rng)
    resultado["heitor"] = (venceu, heroi.vida / heroi.vida_maxima)
    return venceu, resultado, nivel, pocoes


def rodar(build, estrategia, n, rng):
    print(f"\n=== build '{build}', estratégia '{estrategia}', {n} campanhas por cenário ===")
    cab = " | ".join(f"{luta[:9]:>9}" for luta in LUTAS_NOMES)
    print(f"{'anel':<8} {'Bastião':<13} {'campanha':>8} | {cab} | nív/poções no Heitor")
    for anel in ANEL:
        for destino in BASTIAO:
            vit = 0
            por_luta = {luta: [0, 0, 0.0] for luta in LUTAS_NOMES}  # lutou, venceu, hp
            niveis, pocoes, chegaram = 0, 0, 0
            for _ in range(n):
                ok, res, nivel, poc = campanha(anel, destino, build, estrategia, rng)
                vit += ok
                if nivel is not None:
                    chegaram += 1
                    niveis += nivel
                    pocoes += poc
                for luta, (venceu, hp) in res.items():
                    por_luta[luta][0] += 1
                    if venceu:
                        por_luta[luta][1] += 1
                        por_luta[luta][2] += hp
            cols = []
            for luta in LUTAS_NOMES:
                lutou, venceu, hp = por_luta[luta]
                if not lutou:
                    cols.append(f"{'-':>9}")
                else:
                    cols.append(f"{100 * venceu / lutou:3.0f}%/{100 * hp / max(venceu, 1):3.0f}")
            print(
                f"{anel:<8} {destino:<13} {100 * vit / n:7.1f}% | {' | '.join(cols)} | "
                f"{niveis / max(chegaram, 1):.1f} / {pocoes / max(chegaram, 1):.1f}"
            )
    print("(colunas por luta: vitória % / HP restante médio % nas vitórias)")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Cenários do Capítulo 1.")
    parser.add_argument("-n", type=int, default=1000)
    parser.add_argument("--build", choices=sorted(BUILDS), action="append")
    parser.add_argument("--estrategia", choices=["atacar", "defensiva", "reativa"], default="reativa")
    parser.add_argument("--seed", type=int)
    args = parser.parse_args(argv)
    rng = random.Random(args.seed)
    for build in args.build or list(BUILDS):
        rodar(build, args.estrategia, args.n, rng)


if __name__ == "__main__":
    main()
